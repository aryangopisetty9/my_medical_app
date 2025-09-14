import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector, Pauli
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import joblib
import os
from tqdm import tqdm  # For progress bar
from time import time  # For ETA calculation

# Files for saving
MODEL_FILE = "quantum_model.pth"
LABEL_ENCODER_FILE = "label_encoder.joblib"
FEATURE_FILE = "quantum_features.npy"  # Cached quantum features

# Set random seeds for reproducibility
torch.manual_seed(42)
np.random.seed(42)

def needs_training(data_file, *model_files):
    if not all(os.path.exists(f) for f in model_files):
        return True
    data_mtime = os.path.getmtime(data_file)
    model_mtimes = [os.path.getmtime(f) for f in model_files]
    if data_mtime > max(model_mtimes):
        return True
    return False

# Quantum layer (outputs per-qubit expectations) with batch processing
class QuantumLayer(nn.Module):
    def __init__(self, n_qubits):
        super().__init__()
        self.n_qubits = n_qubits
        self.params = nn.Parameter(torch.randn(n_qubits) * 0.1)
        self.backend = AerSimulator()

    def forward(self, x, batch_size=128):
        results = []

        # Process in batches
        for start in range(0, x.shape[0], batch_size):
            end = min(start + batch_size, x.shape[0])
            batch = x[start:end]

            batch_results = []
            for i in range(batch.shape[0]):
                qc = QuantumCircuit(self.n_qubits)
                # Encode classical features
                for j in range(self.n_qubits):
                    qc.ry(float(batch[i][j].detach()) * np.pi, j)
                # Entanglement
                for _ in range(2):
                    for j in range(self.n_qubits - 1):
                        qc.cx(j, j + 1)
                # Parameterized rotations
                for j in range(self.n_qubits):
                    qc.ry(float(self.params[j].detach()), j)

                # Get per-qubit expectation values
                try:
                    state = Statevector.from_instruction(qc)
                    exp_vals = []
                    for q in range(self.n_qubits):
                        pauli_str = 'I' * q + 'Z' + 'I' * (self.n_qubits - q - 1)
                        pauli_z = Pauli(pauli_str)
                        exp_val = state.expectation_value(pauli_z).real
                        exp_vals.append(exp_val)
                    batch_results.append(exp_vals)
                except Exception as e:
                    print(f"Error in quantum circuit execution: {e}")
                    batch_results.append([0.0] * self.n_qubits)

            results.extend(batch_results)

        return torch.tensor(results, dtype=torch.float32, requires_grad=True)

# Full Quantum Neural Network (multi-class)
class QuantumNN(nn.Module):
    def __init__(self, n_qubits, num_classes):
        super().__init__()
        self.q_layer = QuantumLayer(n_qubits)
        self.fc = nn.Linear(n_qubits, num_classes)

    def forward(self, x):
        q_out = self.q_layer(x)
        return self.fc(q_out)

def main():
    model_files = [MODEL_FILE, LABEL_ENCODER_FILE]
    train_needed = needs_training("medical_data.csv", *model_files)

    # Load dataset
    df = pd.read_csv("medical_data.csv")
    numerical_cols = df.columns[1:4]  # Adjust based on dataset
    X_raw = df[numerical_cols].values.astype(np.float32)

    # === Quantum feature caching ===
    if os.path.exists(FEATURE_FILE):
        print("Loading cached quantum features...")
        X = np.load(FEATURE_FILE)
    else:
        print("Generating quantum features... this may take time.")
        q_layer = QuantumLayer(len(numerical_cols))
        X = q_layer(torch.tensor(X_raw, dtype=torch.float32), batch_size=128).detach().numpy()
        np.save(FEATURE_FILE, X)
        print(f"Quantum features saved to {FEATURE_FILE}")

    # Prepare labels correctly
    if train_needed:
        le = LabelEncoder()
        Y = le.fit_transform(df[df.columns[0]]).astype(np.int64)
    else:
        le = joblib.load(LABEL_ENCODER_FILE)
        Y = le.transform(df[df.columns[0]]).astype(np.int64)

    # Decide stratification
    if np.min(np.bincount(Y)) >= 2:
        stratify_val = Y
    else:
        stratify_val = None

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, Y, test_size=0.2, random_state=42, stratify=stratify_val
    )

    X_train_t = torch.tensor(X_train, requires_grad=True)
    X_test_t = torch.tensor(X_test, requires_grad=True)
    y_train_t = torch.tensor(y_train, dtype=torch.long)
    y_test_t = torch.tensor(y_test, dtype=torch.long)

    n_qubits = len(numerical_cols)
    num_classes = len(le.classes_)

    if train_needed:
        print("\nDataset changed or models missing. Training model...")
        model = QuantumNN(n_qubits, num_classes)
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(model.parameters(), lr=0.01)

        epochs = 10
        batch_size = 128  # Faster training
        print("\nTraining Quantum Neural Network with batching...")

        start_time = time()  # Track start time
        for epoch in tqdm(range(epochs), desc="Epochs", ncols=80, unit="epoch"):
            optimizer.zero_grad()
            outputs = model.fc(X_train_t)  # Features already cached
            loss = criterion(outputs, y_train_t)
            loss.backward()
            optimizer.step()

            # Calculate ETA in minutes
            elapsed = time() - start_time
            remaining_sec = elapsed / (epoch + 1) * (epochs - (epoch + 1))
            remaining_min = remaining_sec / 60
            tqdm.write(f"Epoch {epoch+1}/{epochs}, Loss: {loss.item():.4f}, ETA: {remaining_min:.2f} min")

        # Save model and label encoder
        torch.save(model.state_dict(), MODEL_FILE)
        joblib.dump(le, LABEL_ENCODER_FILE)
    else:
        print("\nModels up-to-date. Loading existing model and label encoder...")
        model = QuantumNN(n_qubits, num_classes)
        model.load_state_dict(torch.load(MODEL_FILE))

    # Evaluation on test set
    with torch.no_grad():
        test_outputs = model.fc(X_test_t)
        y_pred = torch.argmax(test_outputs, dim=1).numpy()
        y_test_np = y_test_t.numpy()
        print("\nClassification Report:")
        print(classification_report(
            y_test_np,
            y_pred,
            labels=np.unique(y_test_np),
            target_names=le.inverse_transform(np.unique(y_test_np)),
            zero_division=0
        ))
        print("Confusion Matrix:")
        print(confusion_matrix(y_test_np, y_pred))

    # Predictions on full data for demo
    with torch.no_grad():
        preds = torch.argmax(model.fc(torch.tensor(X, dtype=torch.float32)), dim=1).numpy()
        print("\nDemo Predictions:")
        for i in range(len(df)):
            print(f"Input Numerical: {X_raw[i]}, Predicted: {le.inverse_transform([preds[i]])[0]}, Label: {df[df.columns[0]][i]}")

    print("\nQuantum model saved or loaded successfully.")

if __name__ == "__main__":
    main()
