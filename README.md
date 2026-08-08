# AI Skin Disease Detector 🩺

A clean, beginner-friendly college academic project built using **Python, TensorFlow/Keras, OpenCV, Scikit-learn, Matplotlib, and Streamlit**. The application utilizes a Convolutional Neural Network (CNN) to classify skin conditions, provide confidence scores, display disease information, precautions, red flag warning signs, and offer a location-based **Find a Dermatologist** feature.

---

## 📁 Complete Project Structure

```text
AI-Skin-Disease-Detector/
│
├── dataset/
│   ├── train/                   # Subdirectories for each skin disease class (e.g., Acne, Eczema, Melanoma, Psoriasis, Ringworm)
│   └── test/                    # Subdirectories for testing images
├── model/
│   ├── skin_disease_model.keras  # Saved Keras trained CNN model
│   └── class_names.json          # Automatically saved class names list
│
├── results/
│   ├── accuracy.png             # Training vs Validation Accuracy Graph
│   ├── loss.png                 # Training vs Validation Loss Graph
│   └── confusion_matrix.png     # Evaluation Confusion Matrix Plot
│
├── disease_information.json     # Structured JSON metadata (descriptions, symptoms, causes, precautions, doctor signs)
├── disease_knowledge.py         # Knowledge loader module with fallback templates & disclaimers
├── train.py                     # Trains CNN model, auto-detects classes, saves model & accuracy/loss graphs
├── evaluate.py                  # Evaluates test dataset, computes metrics & saves confusion matrix
├── predict.py                   # Single image prediction CLI and inference pipeline
├── app.py                       # Streamlit web user interface
├── create_sample_dataset.py     # Helper script to generate sample dataset for instant testing
├── requirements.txt             # Project Python dependencies
└── README.md                    # Project documentation & presentation points
```

---

## 🌟 Key Features

1. **CNN Deep Learning Classification**:
   - Resizes input images to `128x128`.
   - Normalizes pixels to `[0, 1]`.
   - Performs data augmentation (horizontal flip, small rotation, zoom).
   - 3-Block Conv2D architecture with ReLU, MaxPooling, Dense, Dropout (50%), and Softmax.

2. **Automated Class Detection**:
   - Automatically detects disease/class names from `dataset/train/` subfolders. No hardcoded disease names.

3. **Structured Disease Knowledge Base (`disease_information.json`)**:
   - Condition name and detailed description.
   - Common symptoms list.
   - Typical causes & risk factors.
   - Precautions to take.
   - When to see a doctor (warning signs / red flags).
   - Recommended specialist (*Dermatologist*).

4. **Emergency Warning System**:
   - Interactive checkbox for severe emergency symptoms (difficulty breathing, face swelling, high fever).
   - Displays prominent red alert: **"Seek urgent medical attention."**

5. **Find a Dermatologist Feature**:
   - Allows users to enter their City, State, and PIN code.
   - Generates direct map query links to search verified local dermatologists nearby without inventing fake doctor names or phone numbers.

6. **Low-Confidence Alert (< 60%)**:
   - Displays warning when confidence score is under 60%: *"The AI has low confidence in this prediction..."*

7. **Prominent Medical Disclaimer**:
   - Clearly states that the application is for educational/informational purposes only and does not replace professional diagnosis.

---

## 🛠️ Installation Instructions

### 1. Prerequisites
- Python 3.9, 3.10, or 3.11 installed.
- VS Code or any preferred code editor.

### 2. Open Project Directory
```bash
cd "ai skin"
```

### 3. Create & Activate Virtual Environment
```bash
# On Windows PowerShell / Command Prompt:
python -m venv venv
venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 📂 Dataset Placement Instructions

Place your dataset inside the `dataset/` directory:

```text
dataset/
├── train/
│   ├── Acne/
│   ├── Eczema/
│   ├── Melanoma/
│   ├── Psoriasis/
│   └── Ringworm/
│
└── test/
    ├── Acne/
    ├── Eczema/
    ├── Melanoma/
    ├── Psoriasis/
    └── Ringworm/
```

> 💡 **Instant Testing with Sample Dataset:**  
> Run the sample dataset generator script:
> ```bash
> python create_sample_dataset.py
> ```

---

## 🚀 Execution Commands

### 1. Model Training Command
```bash
python train.py
```
- Trains CNN on dataset.
- Saves model to `model/skin_disease_model.keras`.
- Saves class list to `model/class_names.json`.
- Saves graphs to `results/accuracy.png` and `results/loss.png`.

---

### 2. Model Evaluation Command
```bash
python evaluate.py
```
- Calculates Accuracy, Macro Precision, Recall, and F1-score.
- Saves `results/confusion_matrix.png`.

---

### 3. CLI Prediction Command
```bash
python predict.py --image "dataset/test/Acne/test_Acne_1.jpg"
```

---

### 4. Streamlit Application Command
```bash
streamlit run app.py
```
- Opens in web browser at `http://localhost:8501`.

---

## 🧠 Explanation of the CNN Architecture

```text
Input (128x128x3)
   │
   ▼
[Rescaling (1./255) + Data Augmentation]
   │
   ▼
[Conv2D (32, 3x3) + ReLU] ──► [MaxPooling (2x2)]
   │
   ▼
[Conv2D (64, 3x3) + ReLU] ──► [MaxPooling (2x2)]
   │
   ▼
[Conv2D (128, 3x3) + ReLU] ──► [MaxPooling (2x2)]
   │
   ▼
[Flatten Layer]
   │
   ▼
[Dense (128, ReLU)] ──► [Dropout (0.5)]
   │
   ▼
[Dense Output (Softmax)]
```

---

## 🎤 College Project Presentation Points

1. **End-to-End Deep Learning Architecture**: Explains feature extraction using 3 convolutional blocks followed by dense classification layers.
2. **Dynamic Class Detection**: Demonstrates how folder names in `dataset/train/` are auto-mapped without hardcoded array constants.
3. **Clinical Guidance Integration**: Combines AI predictions with actionable precautions, red flag warning signs, and dermatologist locator features.
4. **Safety & Ethical AI**: Emphasizes confidence thresholding (<60% warning), emergency symptom alerts, and mandatory medical disclaimers.
5. **Empirical Evaluation**: Results (Accuracy, Loss, Confusion Matrix) are calculated directly from model evaluation scripts.
