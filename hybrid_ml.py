import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector, Pauli
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import joblib
import os
import time
from tqdm import tqdm  # ✅ progress bar

# Files for saving
VECT_FILE = "hybrid_vectorizer.joblib"
MODEL_FILE = "hybrid_model.pth"
LABEL_ENCODER_FILE = "label_encoder.joblib"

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

# Quantum layer
class QuantumLayer(nn.Module):
    def __init__(self, n_qubits):
        super().__init__()
        self.n_qubits = n_qubits
        self.params = nn.Parameter(torch.randn(n_qubits) * 0.1)
        self.backend = AerSimulator()

    def forward(self, x):
        batch_size = x.shape[0]
        results = []
        
        for i in range(batch_size):
            qc = QuantumCircuit(self.n_qubits)
            for j in range(self.n_qubits):
                qc.ry(float(x[i][j].detach()) * np.pi, j)
            for _ in range(2):
                for j in range(self.n_qubits - 1):
                    qc.cx(j, j + 1)
            for j in range(self.n_qubits):
                qc.ry(float(self.params[j].detach()), j)
            
            try:
                state = Statevector.from_instruction(qc)
                exp_vals = []
                for q in range(self.n_qubits):
                    pauli_str = 'I' * q + 'Z' + 'I' * (self.n_qubits - q - 1)
                    pauli_z = Pauli(pauli_str)
                    exp_val = state.expectation_value(pauli_z).real
                    exp_vals.append(exp_val)
                results.append(exp_vals)
            except Exception as e:
                print(f"Error: {e}")
                results.append([0.0] * self.n_qubits)
            
        return torch.tensor(results, dtype=torch.float32, requires_grad=True)

# Hybrid Neural Network
class HybridNN(nn.Module):
    def __init__(self, tfidf_dim, n_qubits, num_classes):
        super().__init__()
        self.classical_pre = nn.Linear(tfidf_dim, 16)  # Reduce TF-IDF dims
        self.q_layer = QuantumLayer(n_qubits)
        self.fc = nn.Linear(16 + n_qubits, num_classes)

    def forward(self, x_tfidf, x_num):
        c_out = torch.relu(self.classical_pre(x_tfidf))
        q_out = self.q_layer(x_num)
        combined = torch.cat([c_out, q_out], dim=1)
        return self.fc(combined)

def main():
    model_files = [VECT_FILE, MODEL_FILE, LABEL_ENCODER_FILE]
    train_needed = needs_training("medical_data.csv", *model_files)

    # Load dataset
    df = pd.read_csv("medical_data.csv")
    symptom_cols = df.columns[1:]
    df['symptoms'] = df[symptom_cols].apply(lambda row: ' '.join([col for col, val in zip(symptom_cols, row) if val == 1]), axis=1)
    numerical_cols = df.columns[1:4]
    X_num = df[numerical_cols].values.astype(np.float32)

    # -------------------- FIXED LABEL ENCODER --------------------
    if train_needed:
        le = LabelEncoder()
        Y = le.fit_transform(df[df.columns[0]])
    else:
        le = joblib.load(LABEL_ENCODER_FILE)
        Y = le.transform(df[df.columns[0]])  # Transform labels using loaded encoder

    if train_needed:
        print("\nDataset changed or models missing. Training model...")
        vectorizer = TfidfVectorizer(lowercase=True, stop_words="english", max_features=100)
        X_tfidf = vectorizer.fit_transform(df['symptoms']).toarray().astype(np.float32)
    else:
        print("\nModels up-to-date. Loading existing model, vectorizer, and label encoder...")
        vectorizer = joblib.load(VECT_FILE)
        X_tfidf = vectorizer.transform(df['symptoms']).toarray().astype(np.float32)

    indices = np.arange(len(df))
    rare_classes = [c for c in np.unique(Y) if np.sum(Y == c) < 2]
    rare_idx = np.isin(Y, rare_classes)

    train_idx = indices[rare_idx]
    if np.sum(~rare_idx) > 0:
        strat_train, strat_test, y_train_part, y_test_part = train_test_split(
            indices[~rare_idx], Y[~rare_idx], test_size=0.2, random_state=42, stratify=Y[~rare_idx]
        )
        train_idx = np.concatenate([train_idx, strat_train])
        test_idx = strat_test
        y_train = np.concatenate([Y[rare_idx], y_train_part])
        y_test = y_test_part
    else:
        test_idx = np.array([], dtype=int)
        y_train = Y
        y_test = np.array([], dtype=int)

    X_tfidf_train = torch.tensor(X_tfidf[train_idx], dtype=torch.float32)
    X_tfidf_test = torch.tensor(X_tfidf[test_idx], dtype=torch.float32) if len(test_idx) > 0 else torch.empty((0, X_tfidf.shape[1]))
    X_num_train = torch.tensor(X_num[train_idx], requires_grad=True)
    X_num_test = torch.tensor(X_num[test_idx], requires_grad=True) if len(test_idx) > 0 else torch.empty((0, X_num.shape[1]))
    y_train_t = torch.tensor(y_train, dtype=torch.long)
    y_test_t = torch.tensor(y_test, dtype=torch.long) if len(test_idx) > 0 else torch.empty((0,), dtype=torch.long)

    n_qubits = len(numerical_cols)
    num_classes = len(le.classes_)
    tfidf_dim = X_tfidf.shape[1]

    if train_needed:
        model = HybridNN(tfidf_dim, n_qubits, num_classes)
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(model.parameters(), lr=0.01)

        epochs = 10  # ✅ reduced from 200 to 10
        batch_size = 128  # ✅ mini-batch size
        epoch_times = []

        # ✅ tqdm progress bar
        with tqdm(total=epochs, desc="Training Progress", unit="epoch") as pbar:
            for epoch in range(epochs):
                start_time = time.time()
                perm = torch.randperm(X_tfidf_train.size(0))

                # mini-batch loop
                for i in range(0, X_tfidf_train.size(0), batch_size):
                    idx = perm[i:i + batch_size]
                    batch_tfidf = X_tfidf_train[idx]
                    batch_num = X_num_train[idx]
                    batch_labels = y_train_t[idx]

                    optimizer.zero_grad()
                    outputs = model(batch_tfidf, batch_num)
                    loss = criterion(outputs, batch_labels)
                    loss.backward()
                    optimizer.step()

                end_time = time.time()
                epoch_duration = end_time - start_time
                epoch_times.append(epoch_duration)

                avg_time = np.mean(epoch_times)
                remaining_epochs = epochs - (epoch + 1)
                eta = remaining_epochs * avg_time

                # ✅ update tqdm
                pbar.set_postfix({
                    "Loss": f"{loss.item():.4f}",
                    "ETA": f"{eta/60:.2f} min"
                })
                pbar.update(1)

        joblib.dump(vectorizer, VECT_FILE)
        torch.save(model.state_dict(), MODEL_FILE)
        joblib.dump(le, LABEL_ENCODER_FILE)
    else:
        model = HybridNN(tfidf_dim, n_qubits, num_classes)
        model.load_state_dict(torch.load(MODEL_FILE))

    # ---------- Evaluation: include all diseases ----------
    if len(test_idx) > 0:
        with torch.no_grad():
            test_outputs = model(X_tfidf_test, X_num_test)
            y_pred = torch.argmax(test_outputs, dim=1).numpy()
            y_test_np = y_test_t.numpy()

            all_labels = np.arange(len(le.classes_))  # include all classes
            print("\nClassification Report (all diseases):")
            print(classification_report(
                y_test_np,
                y_pred,
                labels=all_labels,
                target_names=le.classes_,
                zero_division=0
            ))
            print("Confusion Matrix (all diseases):")
            print(confusion_matrix(
                y_test_np,
                y_pred,
                labels=all_labels
            ))
    else:
        print("\n⚠️ No test set available (all classes too rare). Model trained only.")

    with torch.no_grad():
        preds = torch.argmax(model(torch.tensor(X_tfidf, dtype=torch.float32), torch.tensor(X_num, dtype=torch.float32)), dim=1).numpy()
        print("\nDemo Predictions:")
        for i in range(len(df)):
            print(f"Input: {df['symptoms'][i]} | Numerical: {X_num[i]}, Predicted: {le.inverse_transform([preds[i]])[0]}, Label: {df[df.columns[0]][i]}")

    print("\nHybrid model saved or loaded successfully.")

if __name__ == "__main__":
    main()
