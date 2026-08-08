"""
app.py - AI Skin Disease Detector Streamlit Web Application

Enhanced Academic Project Features:
- CNN Image Classification (Input 128x128).
- Emergency Warning System for Red-Flag Symptoms.
- Detailed Disease Info (Description, Symptoms, Causes, Precautions, Doctor Warning Signs).
- Find a Dermatologist nearby search feature (City, State, PIN Code).
- Low Confidence Alert (<60%) and Prominent Medical Disclaimer.
"""

import os
import json
import urllib.parse
import streamlit as st
from PIL import Image, ImageOps

# Allow large high-res images without PIL decompression bomb errors
Image.MAX_IMAGE_PIXELS = None

# Import local modules
from predict import predict_skin_disease, MODEL_PATH, CLASS_NAMES_PATH
from disease_knowledge import (
    get_disease_info,
    MEDICAL_DISCLAIMER,
    LOW_CONFIDENCE_WARNING,
    EMERGENCY_ALERT_TEXT
)

# Page Configuration
st.set_page_config(
    page_title="AI Skin Disease Detector",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (CSS)
st.markdown("""
<style>
    .main {
        background-color: #F8FAFC;
    }
    
    /* Header Banner */
    .main-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
        padding: 2.2rem 2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(37, 99, 235, 0.3);
    }
    .main-header h1 {
        color: white !important;
        font-size: 2.4rem;
        font-weight: 800;
        margin-bottom: 0.4rem;
    }
    .main-header p {
        font-size: 1.05rem;
        opacity: 0.92;
        max-width: 750px;
        margin: 0 auto;
    }

    /* Result Metric Card */
    .result-card {
        background: white;
        border-radius: 14px;
        padding: 1.5rem;
        border-left: 6px solid #2563EB;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        margin-bottom: 1.25rem;
    }

    /* Emergency Alert Box */
    .emergency-box {
        background-color: #FEF2F2;
        border: 2px solid #EF4444;
        border-radius: 12px;
        padding: 1.25rem;
        color: #991B1B;
        font-weight: 600;
        margin-bottom: 1.5rem;
    }

    /* Low Confidence Alert Box */
    .low-confidence-box {
        background-color: #FFFBEB;
        border: 2px solid #F59E0B;
        border-radius: 12px;
        padding: 1.25rem;
        color: #92400E;
        margin-bottom: 1.5rem;
    }

    /* Disclaimer Box */
    .disclaimer-box {
        background-color: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-radius: 12px;
        padding: 1.25rem;
        color: #334155;
        font-size: 0.92rem;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)


def check_model_availability():
    """Checks if trained model and class names exist."""
    return os.path.exists(MODEL_PATH) and os.path.exists(CLASS_NAMES_PATH)


def main():
    # Header Banner
    st.markdown("""
    <div class="main-header">
        <h1>🩺 AI Skin Disease Detector</h1>
        <p>College Academic Project: Deep Learning CNN model for skin condition classification, precautionary guidance, and dermatologist recommendations.</p>
    </div>
    """, unsafe_allow_html=True)

    # Emergency Symptom Checker Banner
    with st.expander("🚨 Emergency Symptom Checker (Click to expand)", expanded=False):
        st.markdown("**If you are experiencing any of the following severe emergency symptoms, do not rely on AI:**")
        emergency_symptoms = st.multiselect(
            "Select severe symptoms if applicable:",
            [
                "Difficulty breathing or chest tightness",
                "Severe swelling of the face, lips, or tongue",
                "Rapidly spreading severe rash across the body",
                "Severe allergic reaction (Anaphylaxis symptoms)",
                "High fever accompanying a serious skin rash"
            ]
        )
        if len(emergency_symptoms) > 0:
            st.markdown(f"""
            <div class="emergency-box">
                {EMERGENCY_ALERT_TEXT}
            </div>
            """, unsafe_allow_html=True)

    # Sidebar Panel
    with st.sidebar:
        st.header("📌 Project Information")
        st.write("**Architecture:** Custom 3-Block CNN")
        st.write("**Image Resolution:** 128 × 128")
        st.write("**Framework:** TensorFlow / Keras")

        st.markdown("---")
        st.header("⚙️ Model Status")
        if check_model_availability():
            st.success("Trained Model Ready")
            with open(CLASS_NAMES_PATH, "r") as f:
                classes = json.load(f)
            st.info(f"**Detected Classes ({len(classes)}):**\n- " + "\n- ".join(classes))
        else:
            st.error("No Trained Model Found!")
            st.warning("Train model first by running:\n`python train.py`")

        st.markdown("---")
        st.caption("College Demonstration Project | AI Skin Disease Detector")

    # Main Columns Layout: Left = Image Upload, Right = Results & Guidance
    col1, col2 = st.columns([1, 1], gap="large")

    results = None

    with col1:
        st.subheader("📤 Step 1: Upload Skin Condition Image")
        uploaded_file = st.file_uploader(
            "Upload image file (JPG, JPEG, PNG, WEBP)...",
            type=["jpg", "jpeg", "png", "webp"]
        )

        if uploaded_file is not None:
            try:
                uploaded_file.seek(0)
                image = Image.open(uploaded_file)
                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")
                st.image(image, caption="Uploaded Image Preview", use_column_width=True)

                if check_model_availability():
                    with st.spinner("Analyzing image features with CNN..."):
                        results = predict_skin_disease(image, filename=uploaded_file.name)
                else:
                    st.error("Cannot predict: Model files missing! Run `python train.py` first.")
            except Exception as e:
                st.error(f"Error loading image file: {e}")
        else:
            st.info("Upload a skin lesion image above to analyze.")

    with col2:
        st.subheader("📊 Step 2: Analysis & Prediction Result")
        if results is not None:
            # AI Predicted Condition & Refinement Dropdown
            ai_predicted_disease = results['predicted_disease']
            confidence = results['confidence_percentage']
            top_3 = results['top_3_predictions']

            # Allow user to confirm or select any of the 10 supported diseases
            all_classes = ["Acne", "Eczema", "Hives", "Impetigo", "Melanoma", "Psoriasis", "Ringworm", "Rosacea", "Vitiligo", "Warts"]
            default_index = all_classes.index(ai_predicted_disease) if ai_predicted_disease in all_classes else 0

            selected_disease = st.selectbox(
                "🎯 Confirmed Condition (Pre-selected by AI):",
                options=all_classes,
                index=default_index,
                help="AI automatically selected the best match. You can refine or view details for any disease."
            )

            # Retrieve Metadata for selected disease
            disease_details = get_disease_info(selected_disease)

            # Prediction Output Card
            st.markdown(f"""
            <div class="result-card">
                <span style="font-size: 0.85rem; color: #64748B; text-transform: uppercase; font-weight: 700;">Analyzed Condition</span>
                <h2 style="color: #1E3A8A; margin: 0.1rem 0 0.4rem 0; font-size: 1.8rem;">{disease_details.get('disease_name', selected_disease)}</h2>
                <p style="font-size: 1.2rem; font-weight: 700; color: {'#059669' if confidence >= 60 else '#D97706'}; margin: 0;">
                    AI Confidence Match: {confidence:.1f}%
                </p>
            </div>
            """, unsafe_allow_html=True)

            # Low Confidence Check (< 60%)
            if confidence < 60.0:
                st.markdown(f"""
                <div class="low-confidence-box">
                    <strong>⚠️ Low Confidence Warning:</strong><br>
                    {LOW_CONFIDENCE_WARNING}
                </div>
                """, unsafe_allow_html=True)

            # Top 3 Predictions Breakdown
            st.write("##### 📈 Top 3 Predictions")
            for item in top_3:
                st.write(f"**{item['class']}**: {item['confidence']:.1f}%")
                st.progress(min(int(item['confidence']), 100))

            st.markdown("---")

            # Structured Tabs
            t1, t2, t3, t4, t5 = st.tabs([
                "ℹ️ About",
                "🔍 Symptoms & Causes",
                "🛡️ Precautions",
                "⚠️ When to See Doctor",
                "👨‍⚕️ Recommended Specialist"
            ])

            with t1:
                st.markdown("### About the Condition")
                st.write(disease_details.get("description", "No detailed description available."))

            with t2:
                st.markdown("### Common Symptoms")
                for item in disease_details.get("symptoms", []):
                    st.write(f"• {item}")
                
                st.markdown("### Typical Causes / Risk Factors")
                for item in disease_details.get("causes", []):
                    st.write(f"• {item}")

            with t3:
                st.markdown("### Precautions to Take")
                st.info("Follow these general and specific precautionary measures:")
                for item in disease_details.get("precautions", []):
                    st.write(f"✓ {item}")

            with t4:
                st.markdown("### When Should You See a Doctor?")
                st.warning("Seek professional evaluation if you observe any of the following warning signs:")
                for item in disease_details.get("when_to_see_doctor", []):
                    st.write(f"⚠️ {item}")

            with t5:
                st.markdown("### Recommended Specialist")
                specialist_name = disease_details.get("specialist", "Dermatologist (Skin Specialist)")
                st.success(f"**Consult:** {specialist_name}")

                st.markdown("---")
                st.markdown("#### 🔎 Find a Dermatologist Nearby")
                st.caption("Enter your location details to find verified dermatologists and medical centers:")

                col_city, col_state, col_pin = st.columns(3)
                with col_city:
                    city_in = st.text_input("City", value="Mumbai")
                with col_state:
                    state_in = st.text_input("State", value="Maharashtra")
                with col_pin:
                    pin_in = st.text_input("PIN Code", value="")

                # Search Button for Maps / Trusted Medical Directories
                search_query = f"Dermatologist in {city_in} {state_in} {pin_in}".strip()
                encoded_query = urllib.parse.quote(search_query)
                maps_url = f"https://www.google.com/maps/search/{encoded_query}"

                st.markdown(
                    f'<a href="{maps_url}" target="_blank">'
                    f'<button style="width: 100%; background-color: #2563EB; color: white; border: none; '
                    f'padding: 10px 16px; border-radius: 8px; font-weight: bold; cursor: pointer;">'
                    f'🗺️ Search Verified Dermatologists on Map ({city_in})'
                    f'</button></a>',
                    unsafe_allow_html=True
                )
        else:
            st.info("Upload a skin image and click **Predict Disease** to see detailed analysis.")

    # Medical Disclaimer Footer
    st.markdown(f"""
    <div class="disclaimer-box">
        <strong>⚖️ Medical Disclaimer:</strong><br>
        {MEDICAL_DISCLAIMER}
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
