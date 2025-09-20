import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector, Pauli
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
import joblib
import os
import sys

VECT_FILE = "hybrid_vectorizer.joblib"
MODEL_FILE = "hybrid_model.pth"
LABEL_ENCODER_FILE = "label_encoder.joblib"

torch.manual_seed(42)
np.random.seed(42)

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

class HybridNN(nn.Module):
    def __init__(self, tfidf_dim, n_qubits, num_classes):
        super().__init__()
        self.classical_pre = nn.Linear(tfidf_dim, 16)
        self.q_layer = QuantumLayer(n_qubits)
        self.fc = nn.Linear(16 + n_qubits, num_classes)

    def forward(self, x_tfidf, x_num):
        c_out = torch.relu(self.classical_pre(x_tfidf))
        q_out = self.q_layer(x_num)
        combined = torch.cat([c_out, q_out], dim=1)
        return self.fc(combined)

def main():
    # -------------------- Load dataset -------------------- #
    if not os.path.exists("medical_data.csv"):
        print("ERROR: Dataset 'medical_data.csv' not found.")
        sys.exit(1)
    print("Loading dataset...")
    df = pd.read_csv("medical_data.csv")
    symptom_cols = df.columns[1:]
    df['symptoms'] = df[symptom_cols].apply(
        lambda row: ' '.join([col for col, val in zip(symptom_cols, row) if val == 1]),
        axis=1
    )
    numerical_cols = df.columns[1:4]
    X_num = df[numerical_cols].values.astype(np.float32)

    # -------------------- Vectorizer & Label Encoder -------------------- #
    if os.path.exists(VECT_FILE) and os.path.exists(LABEL_ENCODER_FILE):
        print("Loading existing vectorizer and label encoder...")
        vectorizer = joblib.load(VECT_FILE)
        le = joblib.load(LABEL_ENCODER_FILE)
        if le is None or not hasattr(le, 'transform'):
            print("ERROR: Invalid LabelEncoder in label_encoder.joblib. Regenerating...")
            vectorizer = TfidfVectorizer(lowercase=True, stop_words="english", max_features=100)
            le = LabelEncoder()
            X_tfidf = vectorizer.fit_transform(df['symptoms']).toarray().astype(np.float32)
            Y = le.fit_transform(df[df.columns[0]])
            joblib.dump(vectorizer, VECT_FILE)
            joblib.dump(le, LABEL_ENCODER_FILE)
        else:
            X_tfidf = vectorizer.transform(df['symptoms']).toarray().astype(np.float32)
            Y = le.transform(df[df.columns[0]])
    else:
        print("Creating and fitting vectorizer and label encoder...")
        vectorizer = TfidfVectorizer(lowercase=True, stop_words="english", max_features=100)
        le = LabelEncoder()
        X_tfidf = vectorizer.fit_transform(df['symptoms']).toarray().astype(np.float32)
        Y = le.fit_transform(df[df.columns[0]])
        joblib.dump(vectorizer, VECT_FILE)
        joblib.dump(le, LABEL_ENCODER_FILE)

    X_tfidf_t = torch.tensor(X_tfidf, dtype=torch.float32)
    X_num_t = torch.tensor(X_num, dtype=torch.float32)
    Y_t = torch.tensor(Y, dtype=torch.long)

    # -------------------- Model -------------------- #
    n_qubits = len(numerical_cols)
    num_classes = len(le.classes_)
    model = HybridNN(X_tfidf.shape[1], n_qubits, num_classes)

    # -------------------- Training -------------------- #
    if os.path.exists(MODEL_FILE):
        print("Loading existing hybrid model...")
        model.load_state_dict(torch.load(MODEL_FILE))
    else:
        print("Training hybrid model...")
        optimizer = optim.Adam(model.parameters(), lr=0.001)
        criterion = nn.CrossEntropyLoss()

        batch_size = 128
        epochs = 10
        n_samples = X_tfidf_t.shape[0]

        for epoch in range(epochs):
            perm = torch.randperm(n_samples)
            running_loss = 0.0
            for i in range(0, n_samples, batch_size):
                indices = perm[i:i+batch_size]
                x_batch_tfidf = X_tfidf_t[indices]
                x_batch_num = X_num_t[indices]
                y_batch = Y_t[indices]

                optimizer.zero_grad()
                outputs = model(x_batch_tfidf, x_batch_num)
                loss = criterion(outputs, y_batch)
                loss.backward()
                optimizer.step()

                running_loss += loss.item() * len(indices)

            print(f"Epoch {epoch+1}/{epochs}, Loss: {running_loss/n_samples:.4f}")

        torch.save(model.state_dict(), MODEL_FILE)
        print("Training completed and model saved!")

    # -------------------- Demo Predictions -------------------- #
    with torch.no_grad():
        preds = torch.argmax(model(X_tfidf_t, X_num_t), dim=1).numpy()
        print("\nDemo Predictions:")
        for i in range(len(df)):
            print(f"Input: {df['symptoms'][i]} | Numerical: {X_num[i]}, Predicted: {le.inverse_transform([preds[i]])[0]}, Label: {df[df.columns[0]][i]}")

    print("\nHybrid model loaded and predictions completed successfully.")

if __name__ == "__main__":
    main()