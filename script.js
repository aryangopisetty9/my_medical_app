const symptoms = ["anxiety and nervousness", "depression", "shortness of breath", "depressive or psychotic symptoms", "sharp chest pain",
  "dizziness", "insomnia", "abnormal involuntary movements", "chest tightness", "palpitations", "irregular heartbeat",
  "breathing fast", "hoarse voice", "sore throat", "difficulty speaking", "cough", "nasal congestion", "throat swelling",
  "diminished hearing", "lump in throat", "throat feels tight", "difficulty in swallowing", "skin swelling",
  "retention of urine", "groin mass", "leg pain", "hip pain", "suprapubic pain", "blood in stool", "lack of growth",
  "emotional symptoms", "elbow weakness", "back weakness", "pus in sputum", "symptoms of the scrotum and testes",
  "swelling of scrotum", "pain in testicles", "flatulence", "pus draining from ear", "jaundice", "mass in scrotum",
  "white discharge from eye", "irritable infant", "abusing alcohol", "fainting", "hostile behavior", "drug abuse",
  "sharp abdominal pain", "feeling ill", "vomiting", "headache", "nausea", "diarrhea", "vaginal:Vaginal itching",
  "vaginal dryness", "painful urination", "involuntary urination", "pain during intercourse", "frequent urination",
  "lower abdominal pain", "vaginal discharge", "blood in urine", "hot flashes", "intermenstrual bleeding",
  "hand or finger pain", "wrist pain", "hand or finger swelling", "arm pain", "wrist swelling",
  "arm stiffness or tightness", "arm swelling", "hand or finger stiffness or tightness", "wrist stiffness or tightness",
  "lip swelling", "toothache", "abnormal appearing skin", "skin lesion", "acne or pimples", "dry lips", "facial pain",
  "mouth ulcer", "skin growth", "eye deviation", "diminished vision", "double vision", "cross-eyed", "symptoms of eye",
  "pain in eye", "eye moves abnormally", "abnormal movement of eyelid", "foreign body sensation in eye",
  "irregular appearing scalp", "swollen lymph nodes", "back pain", "neck pain", "low back pain", "pain of the anus",
  "pain during pregnancy", "pelvic pain", "impotence", "infant spitting up", "vomiting blood", "regurgitation",
  "burning abdominal pain", "restlessness", "symptoms of infants", "wheezing", "peripheral edema", "neck mass",
  "ear pain", "jaw swelling", "mouth dryness", "neck swelling", "knee pain", "foot or toe pain", "bowlegged or knock-knee",
  "ankle pain", "bones are painful", "knee weakness", "elbow pain", "knee swelling", "skin moles", "knee lump or mass",
  "weight gain", "problems with movement", "knee stiffness or tightness", "leg swelling", "foot or toe swelling",
  "heartburn", "smoking problems", "muscle pain", "infant feeding problem", "recent weight loss",
  "problems with shape or size of breast", "underweight", "difficulty eating", "scanty menstrual flow", "vaginal pain",
  "vaginal redness", "vulvar irritation", "weakness", "decreased heart rate", "increased heart rate",
  "bleeding or discharge from nipple", "ringing in ear", "plugged feeling in ear", "itchy ear(s)", "frontal headache",
  "fluid in ear", "neck stiffness or tightness", "spots or clouds in vision", "eye redness", "lacrimation",
  "itchiness of eye", "blindness", "eye burns or stings", "itchy eyelid", "feeling cold", "decreased appetite",
  "excessive appetite", "excessive anger", "loss of sensation", "focal weakness", "slurring words",
  "symptoms of the face", "disturbance of memory", "paresthesia", "side pain", "fever", "shoulder pain",
  "shoulder stiffness or tightness", "shoulder weakness", "arm cramps or spasms", "shoulder swelling", "tongue lesions",
  "leg cramps or spasms", "abnormal appearing tongue", "ache all over", "lower body pain", "problems during pregnancy",
  "spotting or bleeding during pregnancy", "cramps and spasms", "upper abdominal pain", "stomach bloating",
  "changes in stool appearance", "unusual color or odor to urine", "kidney mass", "swollen abdomen",
  "symptoms of prostate", "leg stiffness or tightness", "difficulty breathing", "rib pain", "joint pain",
  "muscle stiffness or tightness", "pallor", "hand or finger lump or mass", "chills", "groin pain", "fatigue",
  "abdominal distention", "regurgitation.1", "symptoms of the kidneys", "melena", "flushing", "coughing up sputum",
  "seizures", "delusions or hallucinations", "shoulder cramps or spasms", "joint stiffness or tightness",
  "pain or soreness of breast", "excessive urination at night", "bleeding from eye", "rectal bleeding", "constipation",
  "temper problems", "coryza", "wrist weakness", "eye strain", "hemoptysis", "lymphedema",
  "skin on leg or foot looks infected", "allergic reaction", "congestion in chest", "muscle swelling", "pus in urine",
  "abnormal size or shape of ear", "low back weakness", "sleepiness", "apnea", "abnormal breathing sounds",
  "excessive growth", "elbow cramps or spasms", "feeling hot and cold", "blood clots during menstrual periods",
  "absence of menstruation", "pulling at ears", "gum pain", "redness in ear", "fluid retention", "flu-like syndrome",
  "sinus congestion", "painful sinuses", "fears and phobias", "recent pregnancy", "uterine contractions",
  "burning chest pain", "back cramps or spasms", "stiffness all over", "muscle cramps, contractures, or spasms",
  "low back cramps or spasms", "back mass or lump", "nosebleed", "long menstrual periods", "heavy menstrual flow",
  "unpredictable menstruation", "painful menstruation", "infertility", "frequent menstruation", "sweating",
  "mass on eyelid", "swollen eye", "eyelid swelling", "eyelid lesion or rash", "unwanted hair", "symptoms of bladder",
  "irregular appearing nails", "itching of skin", "hurts to breath", "nailbiting",
  "skin dryness, peeling, scaliness, or roughness", "skin on arm or hand looks infected", "skin irritation",
  "itchy scalp", "hip swelling", "incontinence of stool", "foot or toe cramps or spasms", "warts", "bumps on penis",
  "too little hair", "foot or toe lump or mass", "skin rash", "mass or swelling around the anus", "low back swelling",
  "ankle swelling", "hip lump or mass", "drainage in throat", "dry or flaky scalp",
  "premenstrual tension or irritability", "feeling hot", "feet turned in", "foot or toe stiffness or tightness",
  "pelvic pressure", "elbow swelling", "elbow stiffness or tightness", "early or late onset of menopause", "mass on ear",
  "bleeding from ear", "hand or finger weakness", "low self-esteem", "throat irritation", "itching of the anus",
  "swollen or red tonsils", "irregular belly button", "swollen tongue", "lip sore", "vulvar sore",
  "hip stiffness or tightness", "mouth pain", "arm weakness", "leg lump or mass", "disturbance of smell or taste",
  "discharge in stools", "penis pain", "loss of sex drive", "obsessions and compulsions", "antisocial behavior",
  "neck cramps or spasms", "pupils unequal", "poor circulation", "thirst", "sleepwalking", "skin oiliness", "sneezing",
  "bladder mass", "knee cramps or spasms", "premature ejaculation", "leg weakness", "posture problems",
  "bleeding from mouth", "tongue bleeding", "change in skin mole size or color", "penis redness", "penile discharge",
  "shoulder lump or mass", "polyuria", "cloudy eye", "hysterical behavior", "arm lump or mass", "nightmares",
  "bleeding gums", "pain in gums", "bedwetting", "diaper rash", "lump or mass of breast",
  "vaginal bleeding after menopause", "infrequent menstruation", "mass on vulva", "jaw pain", "itching of scrotum",
  "postpartum problems of the breast", "eyelid retracted", "hesitancy", "elbow lump or mass", "muscle weakness",
  "throat redness", "joint swelling", "tongue pain", "redness in or around nose", "wrinkles on skin",
  "foot or toe weakness", "hand or finger cramps or spasms", "back stiffness or tightness", "wrist lump or mass",
  "skin pain", "low back stiffness or tightness", "low urine output", "skin on head or neck looks infected",
  "stuttering or stammering", "problems with orgasm", "nose deformity", "lump over jaw", "sore in nose", "hip weakness",
  "back swelling", "ankle stiffness or tightness", "ankle weakness", "neck weakness"];

let diseases = [];

const button = document.getElementById('checkBtn');
const overlay = document.getElementById('overlay');
const analyzeBtn = document.getElementById('analyzeBtn');
const rightPanel = document.getElementById('rightPanel');
const modeDropdown = document.getElementById('modeDropdown');
const dropdownBtn = modeDropdown.querySelector('.glow-button');
const dropdownOptions = modeDropdown.querySelectorAll('.dropdown-content div');
const closeBtn = document.querySelectorAll('#closeBtn');
const symptomDropdown = document.getElementById('symptomDropdown');
const symptomInput = document.getElementById('symptomInput');
const symptomContent = document.getElementById('symptomContent');
const medicationBtn = document.getElementById('medicationBtn');
const medicationOverlay = document.getElementById('medicationOverlay');
const diseaseDropdown = document.getElementById('diseaseDropdown');
const diseaseInput = document.getElementById('diseaseInput');
const diseaseContent = document.getElementById('diseaseContent');
const medicationRightPanel = document.getElementById('medicationRightPanel');
const precautionsBtn = document.getElementById('precautionsBtn');
const precautionsOverlay = document.getElementById('precautionsOverlay');
const getMedicationBtn = document.getElementById('getMedicationBtn');
const precautionsDiseaseDropdown = document.getElementById('precautionsDiseaseDropdown');
const precautionsDiseaseInput = document.getElementById('precautionsDiseaseInput');
const precautionsDiseaseContent = document.getElementById('precautionsDiseaseContent');
let selectedMode = "classical";
const buttonGroup = document.querySelector('.button-group');
const currentDateTime = new Date('2025-09-15T11:52:00+05:30'); // Updated to 11:52 AM IST, September 15, 2025

// Fetch diseases from backend
async function fetchDiseases() {
  try {
    const response = await fetch("http://127.0.0.1:5000/get_diseases", {
      method: "GET",
      headers: { "Content-Type": "application/json" }
    });
    console.log(`Fetch diseases response status at ${currentDateTime.toISOString()}:`, response.status);
    if (!response.ok) {
      const errorText = await response.text();
      console.error("Fetch diseases error:", errorText);
      throw new Error(`HTTP ${response.status}: ${errorText}`);
    }
    const result = await response.json();
    if (result.error) {
      console.error("Backend error fetching diseases:", result.error);
      medicationRightPanel.innerHTML = `<h2>Your Medications</h2><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
      document.querySelector('#precautionsOverlay .right-panel-top').innerHTML = `
        <h2>About the Disease</h2><h3>Name of the Disease:</h3><p>Error</p><h3>About the Disease:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
      document.querySelector('#precautionsOverlay .right-panel-bottom').innerHTML = `
        <h2>Precautions for the Disease</h2><h3>General Precautions:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Lifestyle Advice:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Age-Based Adjustments:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Gender-Specific Considerations:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Warnings:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
      return [];
    }
    diseases = result.diseases;
    console.log("Fetched diseases:", diseases);
    return diseases;
  } catch (err) {
    console.error(`Fetch diseases error details at ${currentDateTime.toISOString()}:`, err);
    medicationRightPanel.innerHTML = `<h2>Your Medications</h2><p>Error: Cannot connect to backend. Is Flask running? Details: ${err.message} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
    document.querySelector('#precautionsOverlay .right-panel-top').innerHTML = `
      <h2>About the Disease</h2><h3>Name of the Disease:</h3><p>Error</p><h3>About the Disease:</h3><p>Error: Cannot connect to backend. Is Flask running? Details: ${err.message} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
    document.querySelector('#precautionsOverlay .right-panel-bottom').innerHTML = `
      <h2>Precautions for the Disease</h2><h3>General Precautions:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Lifestyle Advice:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Age-Based Adjustments:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Gender-Specific Considerations:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Warnings:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
    return [];
  }
}

// Populate disease dropdown
function populateDiseaseDropdown(inputElement, contentElement, dropdownElement) {
  inputElement.addEventListener('input', () => {
    const inputValue = inputElement.value.toLowerCase().trim();
    contentElement.innerHTML = '';
    if (inputValue.length >= 1) {
      const filteredDiseases = diseases.filter(disease =>
        disease.toLowerCase().includes(inputValue)
      );
      if (filteredDiseases.length > 0) {
        filteredDiseases.forEach(disease => {
          const div = document.createElement('div');
          div.textContent = disease;
          div.addEventListener('click', () => {
            inputElement.value = disease; // Limit to one disease
            contentElement.innerHTML = '';
            dropdownElement.classList.remove('active');
          });
          contentElement.appendChild(div);
        });
        dropdownElement.classList.add('active');
      } else {
        dropdownElement.classList.remove('active');
      }
    } else {
      dropdownElement.classList.remove('active');
    }
  });

  inputElement.addEventListener('click', () => {
    if (inputElement.value.trim().length >= 1) {
      inputElement.dispatchEvent(new Event('input'));
    } else if (diseases.length > 0) {
      // Populate all diseases when input is empty and clicked
      contentElement.innerHTML = '';
      diseases.forEach(disease => {
        const div = document.createElement('div');
        div.textContent = disease;
        div.addEventListener('click', () => {
          inputElement.value = disease; // Limit to one disease
          contentElement.innerHTML = '';
          dropdownElement.classList.remove('active');
        });
        contentElement.appendChild(div);
      });
      dropdownElement.classList.add('active');
    }
  });
}

// Initialize disease dropdowns on page load
window.addEventListener('load', async () => {
  await fetchDiseases();
  populateDiseaseDropdown(diseaseInput, diseaseContent, diseaseDropdown);
  populateDiseaseDropdown(precautionsDiseaseInput, precautionsDiseaseContent, precautionsDiseaseDropdown);
});

// Symptom Dropdown Logic
symptomInput.addEventListener('input', () => {
  const inputValue = symptomInput.value.toLowerCase().trim();
  symptomContent.innerHTML = '';
  if (inputValue.length >= 1 || symptomInput.value.includes(',')) {
    const currentSymptoms = symptomInput.value.split(',').map(s => s.trim()).filter(s => s);
    const lastInput = inputValue.split(',').pop().trim();
    const filteredSymptoms = symptoms.filter(symptom =>
      !currentSymptoms.includes(symptom) && symptom.toLowerCase().includes(lastInput)
    );
    if (filteredSymptoms.length > 0) {
      filteredSymptoms.forEach(symptom => {
        const div = document.createElement('div');
        div.textContent = symptom;
        div.addEventListener('click', () => {
          const parts = symptomInput.value.split(',');
          let existingSymptoms = parts.slice(0, -1).map(s => s.trim()).filter(s => s);
          if (existingSymptoms.length > 0) {
            symptomInput.value = existingSymptoms.join(', ') + ', ' + symptom;
          } else {
            symptomInput.value = symptom;
          }
          symptomContent.innerHTML = '';
          symptomDropdown.classList.remove('active');
        });
        symptomContent.appendChild(div);
      });
      symptomDropdown.classList.add('active');
    } else {
      symptomDropdown.classList.remove('active');
    }
  } else {
    symptomDropdown.classList.remove('active');
  }
});

symptomInput.addEventListener('click', () => {
  if (symptomInput.value.trim().length >= 1) {
    symptomInput.dispatchEvent(new Event('input'));
  }
});

// Overlay Logic
button.addEventListener('click', () => {
  overlay.classList.toggle('active');
  buttonGroup.style.display = overlay.classList.contains('active') ? 'none' : 'flex';
});

medicationBtn.addEventListener('click', () => {
  medicationOverlay.classList.toggle('active');
  buttonGroup.style.display = medicationOverlay.classList.contains('active') ? 'none' : 'flex';
});

precautionsBtn.addEventListener('click', () => {
  precautionsOverlay.classList.toggle('active');
  buttonGroup.style.display = precautionsOverlay.classList.contains('active') ? 'none' : 'flex';
});

closeBtn.forEach(btn => {
  btn.addEventListener('click', () => {
    overlay.classList.remove('active');
    medicationOverlay.classList.remove('active');
    precautionsOverlay.classList.remove('active');
    buttonGroup.style.display = 'flex';
  });
});

dropdownBtn.addEventListener('click', () => {
  modeDropdown.classList.toggle('active');
});

dropdownOptions.forEach(option => {
  option.addEventListener('click', () => {
    selectedMode = option.getAttribute('data-mode');
    dropdownBtn.textContent = option.textContent;
    modeDropdown.classList.remove('active');
  });
});

// Get Medication Logic
getMedicationBtn.addEventListener('click', async () => {
  const disease = diseaseInput.value.trim().toLowerCase();
  const age = parseInt(ageInput.value) || 0;
  const gender = document.getElementById('genderSelect').value;

  if (!disease || !diseases.includes(disease) || age <= 0 || !["Male", "Female", "Others"].includes(gender)) {
    medicationRightPanel.innerHTML = `
      <h2>Your Medications</h2>
      <p>Please provide a valid disease, age, and gender to view medication recommendations. (Checked at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
    `;
    console.error("Invalid input:", { disease, age, gender });
    return;
  }

  console.log(`Sending request to /get_medication with data at ${currentDateTime.toISOString()}:`, { disease, age, gender });

  try {
    const response = await fetch("http://127.0.0.1:5000/get_medication", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        disease: disease,
        age: age,
        gender: gender
      })
    });

    console.log("Response status:", response.status);
    if (!response.ok) {
      const errorText = await response.text();
      console.error("Fetch error:", errorText);
      throw new Error(`HTTP ${response.status}: ${errorText}`);
    }

    const result = await response.json();
    console.log("Received response:", result);

    if (result.error) {
      medicationRightPanel.innerHTML = `
        <h2>Your Medications</h2>
        <p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      `;
      console.error("Backend error:", result.error);
      return;
    }

    medicationRightPanel.innerHTML = `
      <h2>Your Medications</h2>
      <h3>Medication Suggestions (General)</h3>
      <ul>
        ${result.medicationSuggestions.map(med => `<li>${med}</li>`).join("")}
      </ul>
      <h3>Age-based Adjustments</h3>
      <p>${result.ageAdjustments}</p>
      <h3>Gender-specific Considerations</h3>
      <p>${result.genderConsiderations}</p>
      <h3>Dosage Guidance (General, Not Personalized Prescription)</h3>
      <p>${result.dosageGuidance}</p>
      <h3>Lifestyle & Non-Medication Advice</h3>
      <p>${result.lifestyleAdvice}</p>
      <h3>Warnings / Precautions</h3>
      <p>${result.warnings}</p>
      <p><strong>Disclaimer:</strong> Consult a doctor before taking any medication. (Updated at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
    `;
  } catch (err) {
    medicationRightPanel.innerHTML = `
      <h2>Your Medications</h2>
      <p>Error: Cannot connect to backend. Is Flask running? Details: ${err.message} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
    `;
    console.error("Fetch error details:", err);
  }
});

// Get Precautions Logic
getPrecautionsBtn.addEventListener('click', async () => {
  const disease = precautionsDiseaseInput.value.trim().toLowerCase();
  const age = parseInt(document.getElementById('precautionsAgeInput').value) || 0;
  const gender = document.getElementById('precautionsGenderSelect').value;

  if (!disease || !diseases.includes(disease) || age <= 0 || !["Male", "Female", "Others"].includes(gender)) {
    document.querySelector('#precautionsOverlay .right-panel-top').innerHTML = `
      <h2>About the Disease</h2>
      <h3>Name of the Disease:</h3><p>Please select a valid disease.</p>
      <h3>About the Disease:</h3><p>Please provide a valid disease, age, and gender to view details. (Checked at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
    `;
    document.querySelector('#precautionsOverlay .right-panel-bottom').innerHTML = `
      <h2>Precautions for the Disease</h2>
      <h3>General Precautions:</h3><p>Please provide a valid disease, age, and gender to view details. (Checked at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Lifestyle Advice:</h3><p>Please provide a valid disease, age, and gender to view details. (Checked at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Age-Based Adjustments:</h3><p>Please provide a valid disease, age, and gender to view details. (Checked at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Gender-Specific Considerations:</h3><p>Please provide a valid disease, age, and gender to view details. (Checked at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Warnings:</h3><p>Please provide a valid disease, age, and gender to view details. (Checked at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
    `;
    console.error("Invalid input:", { disease, age, gender });
    return;
  }

  console.log(`Sending request to /get_precautions with data at ${currentDateTime.toISOString()}:`, { disease, age, gender });

  try {
    const response = await fetch("http://127.0.0.1:5000/get_precautions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        disease: disease,
        age: age,
        gender: gender
      })
    });

    console.log("Response status:", response.status);
    if (!response.ok) {
      const errorText = await response.text();
      console.error("Fetch error:", errorText);
      throw new Error(`HTTP ${response.status}: ${errorText}`);
    }

    const result = await response.json();
    console.log("Received response:", result);

    if (result.error) {
      document.querySelector('#precautionsOverlay .right-panel-top').innerHTML = `
        <h2>About the Disease</h2>
        <h3>Name of the Disease:</h3><p>${disease.charAt(0).toUpperCase() + disease.slice(1)}</p>
        <h3>About the Disease:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      `;
      document.querySelector('#precautionsOverlay .right-panel-bottom').innerHTML = `
        <h2>Precautions for the Disease</h2>
        <h3>General Precautions:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Lifestyle Advice:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Age-Based Adjustments:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Gender-Specific Considerations:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
        <h3>Warnings:</h3><p>Error: ${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      `;
      console.error("Backend error:", result.error);
      return;
    }

    document.querySelector('#precautionsOverlay .right-panel-top').innerHTML = `
      <h2>About the Disease</h2>
      <h3>Name of the Disease:</h3><p>${result.diseaseName}</p>
      <h3>About the Disease:</h3><p>${result.aboutDisease}</p>
    `;
    document.querySelector('#precautionsOverlay .right-panel-bottom').innerHTML = `
      <h2>Precautions for the Disease</h2>
      <h3>General Precautions:</h3><p>${result.generalPrecautions}</p>
      <h3>Lifestyle Advice:</h3><p>${result.lifestyleAdvice}</p>
      <h3>Age-Based Adjustments:</h3><p>${result.ageBasedAdjustments}</p>
      <h3>Gender-Specific Considerations:</h3><p>${result.genderSpecificConsiderations}</p>
      <h3>Warnings:</h3><p>${result.warnings}</p>
    `;
  } catch (err) {
    document.querySelector('#precautionsOverlay .right-panel-top').innerHTML = `
      <h2>About the Disease</h2>
      <h3>Name of the Disease:</h3><p>${disease.charAt(0).toUpperCase() + disease.slice(1)}</p>
      <h3>About the Disease:</h3><p>Error: Cannot connect to backend. Is Flask running? Details: ${err.message} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
    `;
    document.querySelector('#precautionsOverlay .right-panel-bottom').innerHTML = `
      <h2>Precautions for the Disease</h2>
      <h3>General Precautions:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Lifestyle Advice:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Age-Based Adjustments:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Gender-Specific Considerations:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
      <h3>Warnings:</h3><p>Error: Cannot connect to backend. Is Flask running? (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>
    `;
    console.error("Fetch error details:", err);
  }
});

analyzeBtn.addEventListener('click', async () => {
  const selectedSymptoms = symptomInput.value.trim().split(',').map(s => s.trim()).filter(s => s);
  if (selectedSymptoms.length === 0) {
    alert("Please select at least one symptom before analyzing!");
    return;
  }
  const severity = document.querySelectorAll('.left-panel select')[0].value;
  const additionalInfo = document.querySelector('.left-panel textarea').value.trim();
  const symptomsText = selectedSymptoms.join(', ') + (severity ? `, ${severity}` : '') + (additionalInfo ? `, ${additionalInfo}` : '');
  const numerical = [0.5, 0.5, 0.5];
  try {
    const response = await fetch("http://127.0.0.1:5000/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        symptoms: symptomsText,
        numerical: numerical,
        model: selectedMode
      })
    });
    const result = await response.json();
    if (result.error) {
      rightPanel.innerHTML = `<h2>Error</h2><p>${result.error} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
      return;
    }
    const conditionInfo = {
      "depression": {
        "description": "A mental health disorder characterized by persistent sadness and loss of interest.",
        "commonSymptoms": "anxiety, insomnia, fatigue",
        "severityMapping": { "Mild": "Mild", "Moderate": "Moderate", "Severe": "Severe" }
      },
      "anxiety and nervousness": {
        "description": "A condition marked by excessive worry and nervousness.",
        "commonSymptoms": "restlessness, shortness of breath, palpitations",
        "severityMapping": { "Mild": "Mild", "Moderate": "Moderate", "Severe": "Severe" }
      },
      "shortness of breath": {
        "description": "Difficulty breathing, often linked to respiratory or cardiac issues.",
        "commonSymptoms": "chest tightness, wheezing, dizziness",
        "severityMapping": { "Mild": "Mild", "Moderate": "Moderate", "Severe": "Severe" }
      },
      "default": {
        "description": "No specific information available for this condition.",
        "commonSymptoms": "Unknown",
        "severityMapping": { "Mild": "Mild", "Moderate": "Moderate", "Severe": "Severe" }
      }
    };

    const condition = conditionInfo[result.predicted_label] || conditionInfo["default"];
    const severityLevel = severity || "Mild";

    rightPanel.innerHTML = `
      <h2>Analysis / Prediction</h2>
      <p><strong>Mode Used:</strong> ${result.model || 'N/A'}</p>
      <p><strong>Input Symptoms:</strong> ${selectedSymptoms.join(', ') || 'N/A'}</p>
      <p><strong>Predicted Condition and Probability %:</strong> ${result.predicted_label || 'N/A'} (${(result.top_probabilities && result.top_probabilities[0] ? (result.top_probabilities[0].probability * 100).toFixed(1) : 'N/A')}%)</p>
      <p><strong>Top 3 Possible Conditions with Probabilities:</strong></p>
      <ul>
        ${result.top_probabilities ? result.top_probabilities.map(p => `<li>${p.label}: ${(p.probability * 100).toFixed(1)}%</li>`).join("") : '<li>No data</li>'}
      </ul>
      <p><strong>Description (short explanation of the disease):</strong> ${condition.description}</p>
      <p><strong>Common Symptoms (why it matched):</strong> ${condition.commonSymptoms}</p>
      <p><strong>Severity Level (mild / moderate / severe):</strong> ${condition.severityMapping[severityLevel] || severityLevel}</p>
      <p><strong>Analysis Time:</strong> ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })}</p>
    `;
  } catch (err) {
    rightPanel.innerHTML = `<h2>Error</h2><p>Cannot connect to backend. Is Flask running? Details: ${err.message} (Logged at ${currentDateTime.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })})</p>`;
  }
});

// Fact rotation logic
const facts = document.querySelectorAll('.fact');
let factIndex = 0;

function rotateFacts() {
  facts.forEach(fact => fact.classList.remove('active'));
  facts[factIndex].classList.add('active');
  factIndex = (factIndex + 1) % facts.length;
}

setInterval(rotateFacts, 3000);
rotateFacts();