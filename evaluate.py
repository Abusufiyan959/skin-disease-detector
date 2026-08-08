"""
evaluate.py - AI Skin Disease Detector Model Evaluation Script

This script:
1. Loads the trained Keras CNN model from model/skin_disease_model.keras.
2. Loads class names from model/class_names.json.
3. Performs evaluation on test dataset (or validation subset).
4. Calculates performance metrics using scikit-learn:
   - Accuracy
   - Macro Precision
   - Macro Recall
   - Macro F1-score
   - Confusion Matrix
5. Generates and saves confusion_matrix.png in results/ directory.
"""

import os
import json
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, precision_recall_fscore_support

# Global Configurations
IMG_HEIGHT = 128
IMG_WIDTH = 128
BATCH_SIZE = 32
MODEL_PATH = os.path.join("model", "skin_disease_model.keras")
CLASS_NAMES_PATH = os.path.join("model", "class_names.json")
RESULTS_DIR = "results"
TEST_DIR = os.path.join("dataset", "test")
TRAIN_DIR = os.path.join("dataset", "train")


def load_model_and_classes():
    """Loads saved Keras model and class name list."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Trained model file '{MODEL_PATH}' not found. "
            "Please run 'python train.py' first to train and save the model."
        )
    if not os.path.exists(CLASS_NAMES_PATH):
        raise FileNotFoundError(
            f"Class names file '{CLASS_NAMES_PATH}' not found. "
            "Please run 'python train.py' first."
        )

    print(f"Loading model from '{MODEL_PATH}'...")
    model = tf.keras.models.load_model(MODEL_PATH)
    
    with open(CLASS_NAMES_PATH, "r") as f:
        class_names = json.load(f)

    print(f"Loaded classes ({len(class_names)}): {class_names}")
    return model, class_names


def load_evaluation_dataset():
    """Loads dataset for evaluation (prefers test set, falls back to train/validation split)."""
    eval_dir = TEST_DIR if (os.path.exists(TEST_DIR) and len(os.listdir(TEST_DIR)) > 0) else TRAIN_DIR
    if not os.path.exists(eval_dir):
        raise FileNotFoundError(f"No evaluation directory found at '{eval_dir}'.")

    print(f"Evaluating model on dataset from '{eval_dir}'...")
    test_ds = tf.keras.utils.image_dataset_from_directory(
        eval_dir,
        image_size=(IMG_HEIGHT, IMG_WIDTH),
        batch_size=BATCH_SIZE,
        shuffle=False
    )
    return test_ds


def plot_confusion_matrix(cm, class_names):
    """Plot and save confusion matrix as results/confusion_matrix.png."""
    plt.figure(figsize=(8, 6))
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title('Confusion Matrix', fontsize=14, fontweight='bold')
    plt.colorbar()

    tick_marks = np.arange(len(class_names))
    plt.xticks(tick_marks, class_names, rotation=45, ha='right')
    plt.yticks(tick_marks, class_names)

    # Add text annotations inside grid boxes
    thresh = cm.max() / 2.0 if cm.max() > 0 else 1.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            plt.text(
                j, i, format(cm[i, j], 'd'),
                horizontalalignment="center",
                color="white" if cm[i, j] > thresh else "black",
                fontweight="bold"
            )

    plt.tight_layout()
    plt.ylabel('True Label', fontweight='bold')
    plt.xlabel('Predicted Label', fontweight='bold')
    
    os.makedirs(RESULTS_DIR, exist_ok=True)
    cm_path = os.path.join(RESULTS_DIR, 'confusion_matrix.png')
    plt.savefig(cm_path, dpi=300)
    plt.close()
    print(f"[SAVED] Confusion matrix plot saved to '{cm_path}'.")


def main():
    # Load model & classes
    model, class_names = load_model_and_classes()

    # Load dataset
    test_ds = load_evaluation_dataset()

    # Extract true labels and compute predictions
    y_true = []
    y_pred = []

    print("\nEvaluating test batches...")
    for images, labels in test_ds:
        predictions = model.predict(images, verbose=0)
        predicted_classes = np.argmax(predictions, axis=1)
        
        y_true.extend(labels.numpy())
        y_pred.extend(predicted_classes)

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    # Calculate Metrics
    acc = accuracy_score(y_true, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='macro', zero_division=0)
    cm = confusion_matrix(y_true, y_pred)

    print("\n" + "=" * 50)
    print("           MODEL EVALUATION SUMMARY           ")
    print("=" * 50)
    print(f" Overall Accuracy : {acc * 100:.2f}%")
    print(f" Macro Precision  : {precision * 100:.2f}%")
    print(f" Macro Recall     : {recall * 100:.2f}%")
    print(f" Macro F1-Score   : {f1 * 100:.2f}%")
    print("=" * 50)
    print("\nDetailed Classification Report:")
    print(classification_report(y_true, y_pred, target_names=class_names, zero_division=0))

    # Save Confusion Matrix Plot
    plot_confusion_matrix(cm, class_names)
    print("\nEvaluation finished successfully!")


if __name__ == "__main__":
    main()
