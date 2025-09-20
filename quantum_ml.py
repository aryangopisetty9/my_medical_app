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
from tqdm import tqdm
from time import time

# Files for saving
MODEL_FILE = "quantum_model.pth"
LABEL_ENCODER_FILE = "label_encoder.joblib"
FEATURE_FILE = "quantum_features.npy"

# Set random seeds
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

# Quantum layer to generate features (used only for preprocessing)
class QuantumLayer(nn.Module):
    def __init__(self, n_qubits):
        super().__init__()
        self.n_qubits = n_qubits
        self.params = nn.Parameter(torch.randn(n_qubits) * 0.1)
        self.backend = AerSimulator()

    def forward(self, x, batch_size=128):
        results = []
        for start in range(0, x.shape[0], batch_size):
            end = min(start + batch_size, x.shape[0])
            batch = x[start:end]
            batch_results = []
            for i in range(batch.shape[0]):
                qc = QuantumCircuit(self.n_qubits)
                for j in range(self.n_qubits):
                    qc.ry(float(batch[i][j].detach()) * np.pi, j)
                for _ in range(2):
                    for j in range(self.n_qubits - 1):
                        qc.cx(j, j + 1)
                for j in range(self.n_qubits):
                    qc.ry(float(self.params[j].detach()), j)
                try:
                    state = Statevector.from_instruction(qc)
                    exp_vals = [state.expectation_value(Pauli('I'*q+'Z'+'I'*(self.n_qubits-q-1))).real for q in range(self.n_qubits)]
                    batch_results.append(exp_vals)
                except:
                    batch_results.append([0.0]*self.n_qubits)
            results.extend(batch_results)
        return torch.tensor(results, dtype=torch.float32)

# Linear model on cached quantum features
class QuantumNN(nn.Module):
    def __init__(self, n_qubits, num_classes):
        super().__init__()
        self.fc = nn.Linear(n_qubits, num_classes)

    def forward(self, x):
        return self.fc(x)

def main():
    model_files = [MODEL_FILE, LABEL_ENCODER_FILE]
    train_needed = needs_training("medical_data.csv", *model_files)

    # Load dataset
    df = pd.read_csv("medical_data.csv")
    numerical_cols = df.columns[1:4]
    X_raw = df[numerical_cols].values.astype(np.float32)

    # Quantum feature caching
    if os.path.exists(FEATURE_FILE):
        print("Loading cached quantum features...")
        X = np.load(FEATURE_FILE)
    else:
        print("Generating quantum features...")
        q_layer = QuantumLayer(len(numerical_cols))
        X = q_layer(torch.tensor(X_raw)).detach().numpy()
        np.save(FEATURE_FILE, X)
        print(f"Quantum features saved to {FEATURE_FILE}")

    # Labels
    if train_needed:
        le = LabelEncoder()
        Y = le.fit_transform(df[df.columns[0]]).astype(np.int64)
    else:
        le = joblib.load(LABEL_ENCODER_FILE)
        Y = le.transform(df[df.columns[0]]).astype(np.int64)

    # Stratified split
    stratify_val = Y if np.min(np.bincount(Y)) >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.2, random_state=42, stratify=stratify_val)

    X_train_t = torch.tensor(X_train)
    X_test_t = torch.tensor(X_test)
    y_train_t = torch.tensor(y_train, dtype=torch.long)
    y_test_t = torch.tensor(y_test, dtype=torch.long)

    n_qubits = X.shape[1]
    num_classes = len(le.classes_)

    if train_needed or not os.path.exists(MODEL_FILE):  # Force retraining if model file exists but is incompatible
        print("\nTraining QuantumNN on cached features...")
        model = QuantumNN(n_qubits, num_classes)
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(model.parameters(), lr=0.01)

        epochs = 10
        batch_size = 128
        start_time = time()
        for epoch in range(epochs):
            permutation = torch.randperm(X_train_t.size()[0])
            for i in range(0, X_train_t.size()[0], batch_size):
                indices = permutation[i:i+batch_size]
                batch_x, batch_y = X_train_t[indices], y_train_t[indices]
                optimizer.zero_grad()
                outputs = model(batch_x)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
            elapsed = time() - start_time
            remaining = elapsed / (epoch+1) * (epochs - (epoch+1))
            print(f"Epoch {epoch+1}/{epochs}, Loss: {loss.item():.4f}, ETA: {remaining/60:.2f} min")

        torch.save(model.state_dict(), MODEL_FILE)
        joblib.dump(le, LABEL_ENCODER_FILE)
    else:
        print("\nModels up-to-date. Loading existing model...")
        model = QuantumNN(n_qubits, num_classes)
        try:
            model.load_state_dict(torch.load(MODEL_FILE))
        except RuntimeError as e:
            print(f"Error loading state dict: {e}. Regenerating model...")
            train_needed = True
            model = QuantumNN(n_qubits, num_classes)
            criterion = nn.CrossEntropyLoss()
            optimizer = optim.Adam(model.parameters(), lr=0.01)

            epochs = 10
            batch_size = 128
            start_time = time()
            for epoch in range(epochs):
                permutation = torch.randperm(X_train_t.size()[0])
                for i in range(0, X_train_t.size()[0], batch_size):
                    indices = permutation[i:i+batch_size]
                    batch_x, batch_y = X_train_t[indices], y_train_t[indices]
                    optimizer.zero_grad()
                    outputs = model(batch_x)
                    loss = criterion(outputs, batch_y)
                    loss.backward()
                    optimizer.step()
                elapsed = time() - start_time
                remaining = elapsed / (epoch+1) * (epochs - (epoch+1))
                print(f"Epoch {epoch+1}/{epochs}, Loss: {loss.item():.4f}, ETA: {remaining/60:.2f} min")

            torch.save(model.state_dict(), MODEL_FILE)
            joblib.dump(le, LABEL_ENCODER_FILE)

    # Evaluation
    with torch.no_grad():
        y_pred = torch.argmax(model(X_test_t), dim=1).numpy()
        # Use unique labels from y_test and y_pred for classification report
        unique_labels = np.unique(np.concatenate((y_test, y_pred)))
        target_names = le.inverse_transform(unique_labels)
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, labels=unique_labels, target_names=target_names, zero_division=0))
        print("Confusion Matrix:")
        print(confusion_matrix(y_test, y_pred))

    # Demo predictions
    with torch.no_grad():
        preds = torch.argmax(model(torch.tensor(X, dtype=torch.float32)), dim=1).numpy()
        print("\nDemo Predictions:")
        for i in range(len(df)):
            print(f"Input Numerical: {X_raw[i]}, Predicted: {le.inverse_transform([preds[i]])[0]}, Label: {df[df.columns[0]][i]}")

    print("\nQuantum model ready.")

if __name__ == "__main__":
    main()