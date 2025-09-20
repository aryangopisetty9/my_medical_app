from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import os
import torch
import torch.nn as nn
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector, Pauli
import pandas as pd

# Config
CLASSICAL_VECT_FILE = "tfidf_vectorizer.joblib"
CLASSICAL_MODEL_FILE = "logreg_model.joblib"
QUANTUM_MODEL_FILE = "quantum_model.pth"
HYBRID_VECT_FILE = "hybrid_vectorizer.joblib"
HYBRID_MODEL_FILE = "hybrid_model.pth"
LABEL_ENCODER_FILE = "label_encoder.joblib"
MEDICATION_DATA_FILE = "medical_medication.csv"

# ------------------ Classical ------------------
classical_vectorizer = None
classical_clf = None
if os.path.exists(CLASSICAL_VECT_FILE) and os.path.exists(CLASSICAL_MODEL_FILE):
    try:
        classical_vectorizer = joblib.load(CLASSICAL_VECT_FILE)
        classical_clf = joblib.load(CLASSICAL_MODEL_FILE)
        print(f"Loaded classical models: {CLASSICAL_VECT_FILE}, {CLASSICAL_MODEL_FILE}")
    except Exception as e:
        print(f"Error loading classical models: {e}")
else:
    print(f"WARNING: Classical model files ({CLASSICAL_VECT_FILE}, {CLASSICAL_MODEL_FILE}) not found. Run classical_ml.py to train them.")

# ------------------ Label Encoder ------------------
le = None
if os.path.exists(LABEL_ENCODER_FILE):
    try:
        le = joblib.load(LABEL_ENCODER_FILE)
        if le is None or not hasattr(le, 'classes_'):
            print(f"WARNING: Invalid LabelEncoder in {LABEL_ENCODER_FILE}. Run quantum_ml.py or hybrid_ml.py to regenerate.")
        else:
            print(f"Loaded label encoder: {LABEL_ENCODER_FILE}")
    except Exception as e:
        print(f"Error loading label encoder: {e}")
else:
    print(f"WARNING: Label encoder file ({LABEL_ENCODER_FILE}) not found. Run quantum_ml.py or hybrid_ml.py to train and generate it.")

# ------------------ Quantum ------------------
class QuantumNN(nn.Module):
    def __init__(self, n_qubits, num_classes):
        super().__init__()
        self.fc = nn.Linear(n_qubits, num_classes)

    def forward(self, x):
        return self.fc(x)

quantum_model = None
if os.path.exists(QUANTUM_MODEL_FILE) and le is not None:
    try:
        df = pd.read_csv("medical_data.csv")
        n_qubits = min(3, len(df.columns) - 1)  # Assuming 3 numerical features
        quantum_model = QuantumNN(n_qubits, len(le.classes_))
        quantum_model.load_state_dict(torch.load(QUANTUM_MODEL_FILE, map_location=torch.device('cpu')))
        quantum_model.eval()
        print(f"Loaded quantum model: {QUANTUM_MODEL_FILE}")
    except Exception as e:
        print(f"Error loading quantum model: {e}")
else:
    print(f"WARNING: Quantum model file ({QUANTUM_MODEL_FILE}) or label encoder not found. Run quantum_ml.py to train.")

# ------------------ Hybrid ------------------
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
                qc.ry(float(x[i][j]) * np.pi, j)
            for _ in range(2):
                for j in range(self.n_qubits - 1):
                    qc.cx(j, j + 1)
            for j in range(self.n_qubits):
                qc.ry(float(self.params[j]), j)
            state = Statevector.from_instruction(qc)
            exp_vals = []
            for q in range(self.n_qubits):
                pauli_str = 'I' * q + 'Z' + 'I' * (self.n_qubits - q - 1)
                pauli_z = Pauli(pauli_str)
                exp_val = state.expectation_value(pauli_z).real
                exp_vals.append(exp_val)
            results.append(exp_vals)
        return torch.tensor(results, dtype=torch.float32)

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

hybrid_model, hybrid_vectorizer = None, None
if os.path.exists(HYBRID_VECT_FILE) and os.path.exists(HYBRID_MODEL_FILE) and le is not None:
    try:
        hybrid_vectorizer = joblib.load(HYBRID_VECT_FILE)
        df = pd.read_csv("medical_data.csv")
        n_qubits = min(3, len(df.columns) - 1)
        tfidf_dim = getattr(hybrid_vectorizer, 'max_features', hybrid_vectorizer.transform([""]).shape[1])
        hybrid_model = HybridNN(tfidf_dim, n_qubits, len(le.classes_))
        hybrid_model.load_state_dict(torch.load(HYBRID_MODEL_FILE, map_location=torch.device('cpu')))
        hybrid_model.eval()
        print(f"Loaded hybrid models: {HYBRID_VECT_FILE}, {HYBRID_MODEL_FILE}")
    except Exception as e:
        print(f"Error loading hybrid models: {e}")
else:
    print(f"WARNING: Hybrid model files ({HYBRID_VECT_FILE}, {HYBRID_MODEL_FILE}) or label encoder not found. Run hybrid_ml.py to train.")

# ------------------ Medication Data ------------------
medication_df = None
if os.path.exists(MEDICATION_DATA_FILE):
    try:
        medication_df = pd.read_csv(MEDICATION_DATA_FILE)
        print(f"Loaded medication data: {MEDICATION_DATA_FILE}. Columns: {medication_df.columns.tolist()}")
        # Debug: Check unique diagnoses
        unique_diagnoses = medication_df['Diagnosis'].str.lower().dropna().unique()
        print(f"Number of unique diagnoses: {len(unique_diagnoses)}. Diagnoses: {unique_diagnoses.tolist()[:10]}... (showing first 10)")
    except Exception as e:
        print(f"Error loading medication data: {e}")
else:
    print(f"WARNING: Medication data file ({MEDICATION_DATA_FILE}) not found.")

# ------------------ Condition Info ------------------
condition_info = {
    "depression": {
        "description": "A mental health disorder characterized by persistent sadness and loss of interest.",
        "common_symptoms": "anxiety, insomnia, fatigue"
    },
    "anxiety and nervousness": {
        "description": "A condition marked by excessive worry and nervousness.",
        "common_symptoms": "restlessness, shortness of breath, palpitations"
    },
    "shortness of breath": {
        "description": "Difficulty breathing, often linked to respiratory or cardiac issues.",
        "common_symptoms": "chest tightness, wheezing, dizziness"
    },
    "default": {
        "description": "No specific information available for this condition.",
        "common_symptoms": "Unknown"
    }
}

# ------------------ Flask ------------------
app = Flask(__name__)
CORS(app)

# Helper function to check for required columns
def check_required_columns(df, required_columns):
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        return False, f"Missing columns in CSV: {missing_columns}. Available columns: {df.columns.tolist()}"
    return True, None

@app.route("/")
def home():
    return "Medical Prediction API is running! Supported models: classical, quantum, hybrid"

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        if not data or "symptoms" not in data:
            return jsonify({"error": "Please provide 'symptoms' in JSON payload."}), 400

        symptoms_text = data["symptoms"]
        numerical = data.get("numerical", [0.5, 0.5, 0.5])
        if len(numerical) != 3:
            return jsonify({"error": "'numerical' must be a list of 3 floats [age, bp, sugar]."}), 400
        
        model_type = data.get("model", "classical").lower()

        # ---------------- Classical ----------------
        if model_type == "classical":
            if classical_clf is None or classical_vectorizer is None:
                return jsonify({"error": "Classical model not loaded. Run classical_ml.py to train."}), 500
            X_input = classical_vectorizer.transform([symptoms_text])
            prediction = classical_clf.predict(X_input)[0]
            proba = classical_clf.predict_proba(X_input)[0]
            class_prob_pairs = sorted(zip(classical_clf.classes_, proba), key=lambda x: -x[1])[:3]
            top_probs = [{"label": str(l), "probability": float(round(p, 3))} for l, p in class_prob_pairs]

        # ---------------- Quantum ----------------
        elif model_type == "quantum":
            if quantum_model is None or le is None:
                return jsonify({"error": "Quantum model not loaded. Run quantum_ml.py to train."}), 500
            X_num = torch.tensor([numerical], dtype=torch.float32)
            with torch.no_grad():
                outputs = quantum_model(X_num)
                prediction_idx = torch.argmax(outputs, dim=1).item()
                prediction = le.inverse_transform([prediction_idx])[0]
                proba = torch.softmax(outputs, dim=1)[0].numpy()
                class_prob_pairs = sorted(zip(le.classes_, proba), key=lambda x: -x[1])[:3]
                top_probs = [{"label": str(l), "probability": float(round(p, 3))} for l, p in class_prob_pairs]

        # ---------------- Hybrid ----------------
        elif model_type == "hybrid":
            if hybrid_model is None or hybrid_vectorizer is None or le is None:
                return jsonify({"error": "Hybrid model not loaded. Run hybrid_ml.py to train."}), 500
            X_tfidf = hybrid_vectorizer.transform([symptoms_text]).toarray().astype(np.float32)
            X_tfidf_t = torch.tensor(X_tfidf, dtype=torch.float32)
            X_num = torch.tensor([numerical], dtype=torch.float32)
            with torch.no_grad():
                outputs = hybrid_model(X_tfidf_t, X_num)
                prediction_idx = torch.argmax(outputs, dim=1).item()
                prediction = le.inverse_transform([prediction_idx])[0]
                proba = torch.softmax(outputs, dim=1)[0].numpy()
                class_prob_pairs = sorted(zip(le.classes_, proba), key=lambda x: -x[1])[:3]
                top_probs = [{"label": str(l), "probability": float(round(p, 3))} for l, p in class_prob_pairs]

        else:
            return jsonify({"error": "Invalid model type. Use 'classical', 'quantum', or 'hybrid'"}), 400

        cond_info = condition_info.get(prediction, condition_info["default"])

        return jsonify({
            "model": model_type,
            "input_symptoms": symptoms_text,
            "input_numerical": numerical,
            "predicted_label": str(prediction),
            "probability": float(round(max(proba), 3)) if 'proba' in locals() else 0.0,
            "top_probabilities": top_probs,
            "description": cond_info["description"],
            "common_symptoms": cond_info["common_symptoms"]
        })

    except Exception as e:
        print(f"Error in predict endpoint: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route("/get_diseases", methods=["GET", "OPTIONS"])
def get_diseases():
    if request.method == "OPTIONS":
        print("Received OPTIONS request for /get_diseases")
        response = jsonify({"status": "OK"})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Methods", "GET, OPTIONS")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type")
        return response, 200

    try:
        print("Received GET request to /get_diseases")
        if medication_df is None:
            print("Medication data not loaded")
            return jsonify({"error": "Medication data not loaded. Ensure medical_medication.csv exists."}), 500

        if 'Diagnosis' not in medication_df.columns:
            error_msg = f"'Diagnosis' column not found in CSV. Available columns: {medication_df.columns.tolist()}"
            print(f"Error: {error_msg}")
            return jsonify({"error": f"Internal server error: {error_msg}"}), 500

        diagnoses = list(set(medication_df['Diagnosis'].str.lower().dropna()))
        print(f"Returning {len(diagnoses)} diagnoses: {diagnoses[:10]}... (showing first 10)")
        return jsonify({"diseases": diagnoses}), 200

    except Exception as e:
        print(f"Error in get_diseases endpoint: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route("/get_medication", methods=["POST", "OPTIONS"])
def get_medication():
    if request.method == "OPTIONS":
        print("Received OPTIONS request for /get_medication")
        response = jsonify({"status": "OK"})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type")
        return response, 200

    try:
        print("Received POST request to /get_medication")
        print(f"Request data: {request.get_json()}")
        data = request.get_json()
        if not data or "disease" not in data or "age" not in data or "gender" not in data:
            return jsonify({"error": "Please provide 'disease', 'age', and 'gender' in JSON payload."}), 400

        disease = data["disease"].lower().strip()
        age = data["age"]
        gender = data["gender"]

        if not isinstance(age, int) or age <= 0:
            return jsonify({"error": "'age' must be a positive integer."}), 400
        if gender not in ["Male", "Female", "Others"]:
            return jsonify({"error": "'gender' must be 'Male', 'Female', or 'Others'."}), 400

        if medication_df is None:
            print("Medication data not loaded")
            return jsonify({"error": "Medication data not loaded. Ensure medical_medication.csv exists."}), 500

        required_columns = ['Diagnosis', 'Recommended_Medication', 'Dosage', 'Adverse_Reactions']
        is_valid, error_msg = check_required_columns(medication_df, required_columns)
        if not is_valid:
            print(f"Error: {error_msg}")
            return jsonify({"error": f"Internal server error: {error_msg}"}), 500

        print(f"Filtering for diagnosis: {disease}")
        filtered_df = medication_df[medication_df['Diagnosis'].str.lower() == disease]

        if filtered_df.empty:
            print(f"No data found for diagnosis: {disease}")
            return jsonify({
                "medicationSuggestions": ["No specific medications available"],
                "ageAdjustments": "Consult a doctor for age-specific recommendations.",
                "genderConsiderations": "Consult a doctor for gender-specific recommendations.",
                "dosageGuidance": "No general dosage guidance available. Consult a doctor.",
                "lifestyleAdvice": "Maintain a healthy lifestyle and consult a doctor for specific advice.",
                "warnings": "Consult a doctor before taking any medication."
            })

        # Aggregate medication data
        medication_suggestions = list(set(filtered_df['Recommended_Medication'].dropna()))
        dosage_guidance = list(set(filtered_df['Dosage'].dropna()))
        adverse_reactions = list(set(filtered_df['Adverse_Reactions'].dropna()))

        # Default values if data is missing
        medication_suggestions = medication_suggestions if medication_suggestions else ["No specific medications available"]
        dosage_guidance = dosage_guidance[0] if dosage_guidance else "No general dosage guidance available. Consult a doctor."
        adverse_reactions = adverse_reactions[0] if adverse_reactions else "No specific adverse reactions listed. Consult a doctor."

        # Age-based adjustments
        age_adjustments = "Consult a doctor for age-specific recommendations."
        if age < 18:
            age_adjustments = "For children: Avoid Aspirin for fever; use Paracetamol instead. Consult pediatrician for specific dosing."
            if disease == "hypertension":
                age_adjustments = "Hypertension in children is rare; consult pediatrician for specialized treatment."
            elif disease == "diabetes":
                age_adjustments = "Insulin preferred for children with diabetes. Consult pediatrician for dosing."
        elif age >= 65:
            age_adjustments = "For elderly: Start with lower doses to avoid adverse effects. Monitor closely."
            if disease == "hypertension":
                age_adjustments = "Start with lower doses (e.g., Amlodipine 2.5mg) to avoid hypotension in elderly."
            elif disease == "diabetes":
                age_adjustments = "Monitor renal function closely in elderly before starting Metformin."

        # Gender-specific considerations
        gender_considerations = "Consult a doctor for gender-specific recommendations."
        if gender == "Female":
            if disease == "hypertension":
                gender_considerations = "Avoid ACE inhibitors (e.g., Lisinopril) in pregnant or lactating women due to risk of fetal harm. Consider calcium channel blockers."
            elif disease == "diabetes":
                gender_considerations = "For women with gestational diabetes or during pregnancy/lactation: Insulin is often safer than oral medications."
            elif disease == "arthritis":
                gender_considerations = "Women with osteoporosis risk may benefit from calcium + vitamin D supplements."

        # Lifestyle advice
        lifestyle_advice = "Maintain a healthy lifestyle and consult a doctor for specific advice."
        if disease == "hypertension":
            lifestyle_advice = "Reduce salt intake, avoid smoking/alcohol, exercise 30 min daily, monitor blood pressure regularly."
        elif disease == "diabetes":
            lifestyle_advice = "Follow a low-sugar diet, exercise 30 min daily, monitor blood glucose regularly."

        # Warnings
        warnings = f"Potential adverse reactions: {adverse_reactions}. Consult a doctor before taking any medication."
        if disease == "hypertension":
            warnings = f"Avoid NSAIDs if you have kidney issues. Potential adverse reactions: {adverse_reactions}. Consult a doctor before taking any medication."
        elif disease == "diabetes":
            warnings = f"Avoid Metformin in severe kidney disease. Risk of lactic acidosis with Metformin. Potential adverse reactions: {adverse_reactions}. Consult a doctor before taking any medication."

        print(f"Returning response for diagnosis: {disease}")
        return jsonify({
            "medicationSuggestions": medication_suggestions,
            "ageAdjustments": age_adjustments,
            "genderConsiderations": gender_considerations,
            "dosageGuidance": dosage_guidance,
            "lifestyleAdvice": lifestyle_advice,
            "warnings": warnings
        })

    except Exception as e:
        print(f"Error in get_medication endpoint: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route("/get_precautions", methods=["POST", "OPTIONS"])
def get_precautions():
    if request.method == "OPTIONS":
        print("Received OPTIONS request for /get_precautions")
        response = jsonify({"status": "OK"})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type")
        return response, 200

    try:
        print("Received POST request to /get_precautions")
        print(f"Request data: {request.get_json()}")
        data = request.get_json()
        if not data or "disease" not in data or "age" not in data or "gender" not in data:
            return jsonify({"error": "Please provide 'disease', 'age', and 'gender' in JSON payload."}), 400

        disease = data["disease"].lower().strip()
        age = data["age"]
        gender = data["gender"]

        if not isinstance(age, int) or age <= 0:
            return jsonify({"error": "'age' must be a positive integer."}), 400
        if gender not in ["Male", "Female", "Others"]:
            return jsonify({"error": "'gender' must be 'Male', 'Female', or 'Others'."}), 400

        if medication_df is None:
            print("Medication data not loaded")
            return jsonify({"error": "Medication data not loaded. Ensure medical_medication.csv exists."}), 500

        required_columns = ['Diagnosis', 'Symptoms', 'Chronic_Conditions', 'Adverse_Reactions']
        is_valid, error_msg = check_required_columns(medication_df, required_columns)
        if not is_valid:
            print(f"Error: {error_msg}")
            return jsonify({"error": f"Internal server error: {error_msg}"}), 500

        print(f"Filtering for diagnosis: {disease}")
        filtered_df = medication_df[medication_df['Diagnosis'].str.lower() == disease]

        if filtered_df.empty:
            print(f"No data found for diagnosis: {disease}")
            return jsonify({
                "diseaseName": disease.capitalize(),
                "aboutDisease": "No information available for this diagnosis.",
                "generalPrecautions": "Consult a doctor for specific precautions.",
                "lifestyleAdvice": "Maintain a healthy lifestyle and consult a doctor.",
                "ageBasedAdjustments": "Consult a doctor for age-specific recommendations.",
                "genderSpecificConsiderations": "Consult a doctor for gender-specific recommendations.",
                "warnings": "Consult a doctor before making health decisions."
            })

        # Aggregate symptoms for "About the Diagnosis"
        symptoms = filtered_df['Symptoms'].dropna().str.split(',').explode().str.strip().unique()
        about_disease = f"{disease.capitalize()}: A condition characterized by symptoms like {', '.join(symptoms[:5]) + (' and more' if len(symptoms) > 5 else '')}." if symptoms.size > 0 else f"{disease.capitalize()}: No specific symptom information available."

        # General Precautions (inferred from Chronic_Conditions)
        chronic_conditions = list(set(filtered_df['Chronic_Conditions'].dropna())) if 'Chronic_Conditions' in filtered_df.columns else []
        general_precautions = "Consult a doctor for specific precautions."
        if chronic_conditions:
            general_precautions = f"Monitor {', '.join(chronic_conditions)} regularly; maintain hygiene; consider relevant vaccinations (e.g., flu, pneumococcal)."
        if disease == "hypertension":
            general_precautions = "Monitor blood pressure daily; maintain hand hygiene; get annual flu vaccination."
        elif disease == "diabetes":
            general_precautions = "Monitor blood glucose levels regularly; practice good hygiene to prevent infections; ensure up-to-date vaccinations."
        elif disease == "asthma":
            general_precautions = "Monitor respiratory symptoms; use a mask in polluted areas; get seasonal flu vaccination."

        # Lifestyle Advice (inferred from BMI)
        lifestyle_advice = "Maintain a healthy lifestyle and consult a doctor."
        bmi_avg = filtered_df['BMI'].mean() if 'BMI' in filtered_df.columns else 25.0
        if bmi_avg > 25:
            lifestyle_advice = "Adopt a low-calorie diet; engage in 30 min daily exercise (e.g., walking, cycling); manage stress."
        if disease == "hypertension":
            lifestyle_advice = "Reduce salt intake; exercise 30 min daily (e.g., brisk walking); practice stress management (e.g., meditation)."
        elif disease == "diabetes":
            lifestyle_advice = "Follow a low-sugar, low-carb diet; exercise 30 min daily; monitor stress levels to stabilize blood sugar."
        elif disease == "asthma":
            lifestyle_advice = "Avoid smoking; maintain a healthy weight; practice breathing exercises (e.g., yoga)."

        # Age-Based Adjustments
        age_based_adjustments = "Consult a doctor for age-specific recommendations."
        if age < 18:
            age_based_adjustments = "For children: Consult a pediatrician for specialized care."
            if disease == "hypertension":
                age_based_adjustments = "Hypertension in children is rare; consult a pediatrician for monitoring and lifestyle adjustments."
            elif disease == "diabetes":
                age_based_adjustments = "Children with diabetes require insulin therapy; consult a pediatrician for dosing and monitoring."
            elif disease == "asthma":
                age_based_adjustments = "Use child-appropriate inhalers; monitor for asthma triggers; consult a pediatrician."
        elif age >= 65:
            age_based_adjustments = "For elderly: Regular monitoring for complications; adjust lifestyle to avoid overexertion."
            if disease == "hypertension":
                age_based_adjustments = "Monitor for hypotension; start with low-dose lifestyle changes; regular check-ups."
            elif disease == "diabetes":
                age_based_adjustments = "Monitor renal function and blood sugar closely; avoid hypoglycemia."
            elif disease == "asthma":
                age_based_adjustments = "Use low-dose inhalers; monitor for respiratory infections."
        else:
            age_based_adjustments = "For adults: Follow standard monitoring and lifestyle recommendations."
            if disease == "hypertension":
                age_based_adjustments = "Maintain healthy weight; monitor blood pressure regularly."
            elif disease == "diabetes":
                age_based_adjustments = "Regular blood sugar checks; maintain a balanced diet and exercise routine."
            elif disease == "asthma":
                age_based_adjustments = "Use prescribed inhalers; avoid environmental triggers."

        # Gender-Specific Considerations
        gender_specific_considerations = "Consult a doctor for gender-specific recommendations."
        if gender == "Female":
            if disease == "hypertension":
                gender_specific_considerations = "Monitor during pregnancy; avoid certain medications (e.g., ACE inhibitors) if pregnant or planning pregnancy."
            elif disease == "diabetes":
                gender_specific_considerations = "For gestational diabetes or pregnancy: Insulin preferred; monitor closely during pregnancy."
            elif disease == "asthma":
                gender_specific_considerations = "Monitor asthma control during pregnancy; consult for safe inhaler use."
        elif gender == "Male":
            if disease == "hypertension":
                gender_specific_considerations = "Monitor for cardiovascular risks; maintain healthy lifestyle."
            elif disease == "diabetes":
                gender_specific_considerations = "Regular screening for complications like neuropathy; maintain healthy diet."
            elif disease == "asthma":
                gender_specific_considerations = "Avoid occupational triggers; follow prescribed treatment plans."
        else:
            gender_specific_considerations = "Consult a doctor for specific considerations based on individual health profile."

        # Warnings (inferred from Adverse_Reactions)
        adverse_reactions = list(set(filtered_df['Adverse_Reactions'].dropna())) if 'Adverse_Reactions' in filtered_df.columns else []
        warnings = "Consult a doctor before making health decisions."
        if adverse_reactions:
            warnings = f"Avoid known triggers; be cautious of {', '.join(adverse_reactions)}."
        if disease == "hypertension":
            warnings = "Avoid NSAIDs if kidney issues present; risk of stroke or heart attack if uncontrolled."
        elif disease == "diabetes":
            warnings = "Avoid high-sugar foods; risk of hypoglycemia or ketoacidosis if poorly managed."
        elif disease == "asthma":
            warnings = "Avoid exposure to allergens or pollutants; risk of severe asthma attacks."

        print(f"Returning response for diagnosis: {disease}")
        return jsonify({
            "diseaseName": disease.capitalize(),
            "aboutDisease": about_disease,
            "generalPrecautions": general_precautions,
            "lifestyleAdvice": lifestyle_advice,
            "ageBasedAdjustments": age_based_adjustments,
            "genderSpecificConsiderations": gender_specific_considerations,
            "warnings": warnings
        })

    except Exception as e:
        print(f"Error in get_precautions endpoint: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

if __name__ == "__main__":
    print("Starting Flask API at http://127.0.0.1:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)