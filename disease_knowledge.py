"""
disease_knowledge.py - Disease Information Loader & Knowledge Base

Loads structured disease metadata from disease_information.json.
Provides fallback info for any custom user classes and defines standard disclaimers.
Includes alias mapping for disease terms (e.g. fungal/tinea -> ringworm).
"""

import os
import json

JSON_PATH = os.path.join(os.path.dirname(__file__), "disease_information.json")

# Alias Mappings for Common Clinical Terms & Synonyms
ALIAS_MAP = {
    "fungal": "ringworm",
    "fungal_infection": "ringworm",
    "tinea": "ringworm",
    "tinea_corporis": "ringworm",
    "ringworm": "ringworm",
    "urticaria": "hives",
    "hives": "hives",
    "atopic_dermatitis": "eczema",
    "eczema": "eczema",
    "skin_cancer": "melanoma",
    "melanoma": "melanoma",
    "acne_vulgaris": "acne",
    "acne": "acne",
    "verruca": "warts",
    "warts": "warts",
    "rosacea": "rosacea",
    "vitiligo": "vitiligo",
    "psoriasis": "psoriasis",
    "impetigo": "impetigo"
}

# Default Fallback Template for Custom User Classes
DEFAULT_INFO = {
    "disease_name": "Unknown / Custom Skin Condition",
    "description": "A skin condition identified by the trained Convolutional Neural Network model.",
    "symptoms": [
        "Localized skin redness or discoloration",
        "Visible skin texture changes, spots, or irritation",
        "Mild itching, dryness, or localized sensitivity"
    ],
    "causes": [
        "Multiple potential factors including environment, skin irritation, or allergic reaction."
    ],
    "precautions": [
        "Keep the affected skin area clean and dry.",
        "Avoid picking, scratching, or rubbing the affected skin.",
        "Do not share towels, clothing, or personal skincare items.",
        "Avoid applying unverified home remedies or strong chemical products.",
        "Wash hands thoroughly after touching the affected skin area."
    ],
    "when_to_see_doctor": [
      "Symptoms become progressively worse or spread rapidly.",
      "You experience severe pain, pus formation, or red streaks.",
      "The condition is accompanied by fever or feeling generally unwell.",
      "Symptoms persist for more than 2 weeks without improvement."
    ],
    "specialist": "Dermatologist (Skin Specialist)"
}

MEDICAL_DISCLAIMER = (
    "This AI Skin Disease Detector is an educational and informational tool. "
    "It does not provide a medical diagnosis and should not replace examination or advice "
    "from a qualified healthcare professional. AI predictions can be incorrect, especially "
    "when image quality is poor or the condition is not represented in the training dataset."
)

LOW_CONFIDENCE_WARNING = (
    "The AI has low confidence in this prediction (< 60%). The image may not match the "
    "conditions included in the training dataset. Please consult a qualified dermatologist for proper evaluation."
)

EMERGENCY_ALERT_TEXT = (
    "🚨 SEEK URGENT MEDICAL ATTENTION IMMEDIATELY! "
    "If you are experiencing severe symptoms such as difficulty breathing, facial swelling, "
    "rapidly spreading rash with high fever, or severe allergic reactions, go to the nearest emergency room."
)


def load_disease_database() -> dict:
    """Loads disease information JSON file if available."""
    if os.path.exists(JSON_PATH):
        try:
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARNING] Could not parse disease_information.json: {e}")
    return {}


def get_disease_info(class_name: str) -> dict:
    """
    Returns structured disease metadata for a given class name.
    Supports alias mapping (e.g. fungal/tinea -> ringworm).
    """
    db = load_disease_database()
    raw_key = class_name.lower().strip().replace(" ", "_").replace("-", "_")

    # Check alias mapping
    normalized_key = ALIAS_MAP.get(raw_key, raw_key)

    # 1. Exact match
    if normalized_key in db:
        return db[normalized_key]

    # 2. Fuzzy substring match
    for key, info in db.items():
        if key in normalized_key or normalized_key in key or key in raw_key:
            return info

    # 3. Fallback for custom user classes
    fallback = DEFAULT_INFO.copy()
    fallback["disease_name"] = class_name.replace("_", " ").title()
    return fallback
