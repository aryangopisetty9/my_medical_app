"""
classical_ml.py
Robust TF-IDF + Logistic Regression pipeline for the sample medical dataset.

How to run:
    py classical_ml.py

What it does:
 - Loads medical_data.csv (expects columns: first column as label, rest as binary symptoms)
 - Cleans data
 - Builds TF-IDF features from symptom column indices
 - Splits train/test safely (stratify when possible)
 - Trains Logistic Regression
 - Prints classification report + confusion matrix
 - Demonstrates prediction + probabilities on a custom input
 - Saves model + vectorizer to disk (joblib)
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
import joblib

DATA_FILE = "medical_data.csv"
VECT_FILE = "tfidf_vectorizer.joblib"
MODEL_FILE = "logreg_model.joblib"
LABEL_ENCODER_FILE = "label_encoder.joblib"  # Added for consistency with other models


def load_data(path):
    if not os.path.exists(path):
        print(f"ERROR: Dataset file not found: {path}")
        sys.exit(1)
    df = pd.read_csv(path)
    expected_cols = set(df.columns)
    if len(df.columns) < 2:
        print(f"ERROR: CSV must contain at least one label and one symptom column. Found: {list(df.columns)}")
        sys.exit(1)
    df = df.dropna().reset_index(drop=True)
    if df.shape[0] == 0:
        print("ERROR: No data after dropping missing values.")
        sys.exit(1)
    # Convert binary symptoms to text representation (e.g., "1,0,1" -> "symptom1 symptom3")
    symptom_cols = df.columns[1:]
    df['symptoms'] = df[symptom_cols].apply(lambda row: ' '.join([col for col, val in zip(symptom_cols, row) if val == 1]), axis=1)
    df['label'] = df[df.columns[0]]  # First column as label
    return df[['symptoms', 'label']]


def prepare_features(text_series, max_features=100):  # Reduced max_features for small dataset
    vectorizer = TfidfVectorizer(lowercase=True, stop_words="english", max_features=max_features)
    X_tfidf = vectorizer.fit_transform(text_series)
    return vectorizer, X_tfidf


def safe_train_test_split(X, y, test_size=0.2, random_state=42):
    """
    Safe train/test split:
    - Stratify only if each class has >=2 samples AND test_size allows at least 1 sample per class
    """
    y_series = pd.Series(y)
    class_counts = y_series.value_counts()
    n_classes = len(class_counts)
    min_test_samples = max(1, int(len(y) * test_size))

    can_stratify = (class_counts >= 2).all() and (min_test_samples >= n_classes)
    stratify = y if can_stratify else None
    if not can_stratify:
        print("WARNING: Stratified split not possible, performing non-stratified split.")
    return train_test_split(X, y, test_size=test_size, random_state=random_state, stratify=stratify)


def train_logistic_regression(X_train, y_train):
    clf = LogisticRegression(solver="lbfgs", max_iter=5000, multi_class="auto")  # Explicit multi_class
    clf.fit(X_train, y_train)
    return clf


def needs_training(data_file, *model_files):
    if not all(os.path.exists(f) for f in model_files):
        return True
    data_mtime = os.path.getmtime(data_file)
    model_mtimes = [os.path.getmtime(f) for f in model_files]
    if data_mtime > max(model_mtimes):
        return True
    return False


def main():
    model_files = [VECT_FILE, MODEL_FILE, LABEL_ENCODER_FILE]
    train_needed = needs_training(DATA_FILE, *model_files)

    print("Loading dataset...")
    df = load_data(DATA_FILE)

    print(f"Total samples: {len(df)}")
    print("Class distribution:")
    print(df['label'].value_counts())

    if train_needed:
        print("\nDataset changed or models missing. Training model...")
        print("\nBuilding TF-IDF features...")
        vectorizer, X_tfidf = prepare_features(df['symptoms'])

        print("\nSplitting data (train/test)...")
        X_train, X_test, y_train, y_test = safe_train_test_split(X_tfidf, df['label'], test_size=0.2)

        print(f"Train samples: {X_train.shape[0]}, Test samples: {X_test.shape[0]}")

        unique_train = pd.Series(y_train).unique()
        if len(unique_train) == 1:
            only_label = unique_train[0]
            print(f"WARNING: Only one class ('{only_label}') present in training set. Model will always predict that class.")
            def predict_always(texts):
                return [only_label] * len(texts)
            sample_text = "patient has chest pain and dizziness"
            print("\nSample prediction (always the single class):")
            print(predict_always([sample_text])[0])
            sys.exit(0)

        print("\nTraining Logistic Regression...")
        clf = train_logistic_regression(X_train, y_train)

        print(f"\nSaving vectorizer -> {VECT_FILE}, model -> {MODEL_FILE}, label_encoder -> {LABEL_ENCODER_FILE}")
        joblib.dump(vectorizer, VECT_FILE)
        joblib.dump(clf, MODEL_FILE)
        # No LabelEncoder needed for classical (strings), but save dummy for consistency
        joblib.dump(None, LABEL_ENCODER_FILE)
    else:
        print("\nModels up-to-date. Loading existing model and vectorizer...")
        vectorizer = joblib.load(VECT_FILE)
        clf = joblib.load(MODEL_FILE)
        # Ignore LABEL_ENCODER_FILE since dummy

        print("\nRe-building TF-IDF features for current data...")
        X_tfidf = vectorizer.transform(df['symptoms'])

        print("\nSplitting data (train/test) for evaluation...")
        X_train, X_test, y_train, y_test = safe_train_test_split(X_tfidf, df['label'], test_size=0.2)

    print("\nEvaluating on test set...")
    y_pred = clf.predict(X_test)
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    sample_texts = [
        "patient has chest pain and dizziness",
        "frequent urination and increased thirst",
        "fever, cough and sore throat"
    ]
    print("\nDemo predictions for sample inputs:")
    X_demo = vectorizer.transform(sample_texts)
    preds = clf.predict(X_demo)
    probs = clf.predict_proba(X_demo) if hasattr(clf, "predict_proba") else None

    for i, txt in enumerate(sample_texts):
        print("-" * 60)
        print("Input:", txt)
        print("Predicted label:", preds[i])
        if probs is not None:
            class_prob_pairs = sorted(zip(clf.classes_, probs[i]), key=lambda x: -x[1])
            print("Top probabilities:")
            for label, p in class_prob_pairs[:3]:
                print(f"  {label}: {p:.3f}")

    print("\nAll done. You can now use the saved files in your app.")


if __name__ == "__main__":
    main()