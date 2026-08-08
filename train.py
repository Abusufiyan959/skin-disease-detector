"""
train.py - AI Skin Disease Detector Model Training Script (MobileNetV2 Deep Learning)

This script:
1. Automatically scans dataset/train and dataset/test.
2. Auto-detects 10 class names from subdirectories.
3. Applies normalization (0 to 1) and data augmentation.
4. Uses MobileNetV2 pretrained backbone + Dense classification head.
5. Trains the model with early stopping & model checkpointing.
6. Saves model to model/skin_disease_model.keras and class names to model/class_names.json.
7. Saves training vs validation accuracy and loss graphs to results/ directory.
"""

import os
import json
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks

# Global Configuration Parameters
IMG_HEIGHT = 128
IMG_WIDTH = 128
BATCH_SIZE = 32
EPOCHS = 15
DATASET_DIR = "dataset"
TRAIN_DIR = os.path.join(DATASET_DIR, "train")
TEST_DIR = os.path.join(DATASET_DIR, "test")
MODEL_DIR = "model"
RESULTS_DIR = "results"

MODEL_PATH = os.path.join(MODEL_DIR, "skin_disease_model.keras")
CLASS_NAMES_PATH = os.path.join(MODEL_DIR, "class_names.json")


def ensure_directories():
    """Ensure output folders exist."""
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)


def load_dataset():
    """
    Loads image dataset and auto-detects classes from folder structure.
    Supports separate test dataset or automated validation split.
    """
    if not os.path.exists(TRAIN_DIR):
        raise FileNotFoundError(
            f"Training dataset directory '{TRAIN_DIR}' not found. "
            "Please create dataset/train/ with disease subfolders or run 'python create_sample_dataset.py'."
        )

    print("--- Loading Dataset and Detecting Classes ---")
    
    # Check for test/val directory
    has_test_dir = os.path.exists(TEST_DIR) and len(os.listdir(TEST_DIR)) > 0
    
    if has_test_dir:
        print(f"Loading training data from '{TRAIN_DIR}'...")
        train_ds = tf.keras.utils.image_dataset_from_directory(
            TRAIN_DIR,
            image_size=(IMG_HEIGHT, IMG_WIDTH),
            batch_size=BATCH_SIZE,
            shuffle=True
        )
        print(f"Loading validation/test data from '{TEST_DIR}'...")
        val_ds = tf.keras.utils.image_dataset_from_directory(
            TEST_DIR,
            image_size=(IMG_HEIGHT, IMG_WIDTH),
            batch_size=BATCH_SIZE,
            shuffle=False
        )
        class_names = train_ds.class_names
    else:
        print(f"Loading training data with 80-20 validation split from '{TRAIN_DIR}'...")
        train_ds = tf.keras.utils.image_dataset_from_directory(
            TRAIN_DIR,
            validation_split=0.2,
            subset="training",
            seed=42,
            image_size=(IMG_HEIGHT, IMG_WIDTH),
            batch_size=BATCH_SIZE
        )
        val_ds = tf.keras.utils.image_dataset_from_directory(
            TRAIN_DIR,
            validation_split=0.2,
            subset="validation",
            seed=42,
            image_size=(IMG_HEIGHT, IMG_WIDTH),
            batch_size=BATCH_SIZE
        )
        class_names = train_ds.class_names

    print(f"\n[SUCCESS] Automatically detected {len(class_names)} classes: {class_names}")
    
    # Save detected class names
    with open(CLASS_NAMES_PATH, "w") as f:
        json.dump(class_names, f, indent=4)
    print(f"[SAVED] Saved class names list to '{CLASS_NAMES_PATH}'.")

    # Optimize data pipeline performance
    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

    return train_ds, val_ds, class_names


def build_cnn_model(num_classes):
    """
    Constructs Deep Learning CNN model using MobileNetV2 backbone:
    Input -> Rescaling -> MobileNetV2 -> GlobalAveragePooling -> Dense -> Dropout -> Softmax
    """
    print("\n--- Building Deep Transfer Learning CNN Architecture (MobileNetV2) ---")
    
    # Data Augmentation & Normalization Pipeline for MobileNetV2 (-1 to +1 scale)
    data_augmentation = tf.keras.Sequential([
        layers.Rescaling(scale=1.0 / 127.5, offset=-1.0),
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.1)
    ], name="data_augmentation")

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(IMG_HEIGHT, IMG_WIDTH, 3),
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False

    inputs = layers.Input(shape=(IMG_HEIGHT, IMG_WIDTH, 3))
    x = data_augmentation(inputs)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.5)(x)
    outputs = layers.Dense(num_classes, activation='softmax')(x)

    model = models.Model(inputs, outputs, name="Skin_Disease_MobileNetV2")

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    model.summary()
    return model


def plot_and_save_history(history):
    """Generates and saves accuracy.png and loss.png in results/."""
    acc = history.history['accuracy']
    val_acc = history.history.get('val_accuracy', [])
    loss = history.history['loss']
    val_loss = history.history.get('val_loss', [])

    epochs_range = range(1, len(acc) + 1)

    # Plot Training vs Validation Accuracy
    plt.figure(figsize=(8, 6))
    plt.plot(epochs_range, acc, label='Training Accuracy', color='#2563EB', linewidth=2)
    if val_acc:
        plt.plot(epochs_range, val_acc, label='Validation Accuracy', color='#059669', linewidth=2)
    plt.title('Training vs Validation Accuracy', fontsize=14, fontweight='bold')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend(loc='lower right')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, 'accuracy.png'), dpi=300)
    plt.close()
    print(f"[SAVED] Saved accuracy graph to '{RESULTS_DIR}/accuracy.png'.")

    # Plot Training vs Validation Loss
    plt.figure(figsize=(8, 6))
    plt.plot(epochs_range, loss, label='Training Loss', color='#DC2626', linewidth=2)
    if val_loss:
        plt.plot(epochs_range, val_loss, label='Validation Loss', color='#D97706', linewidth=2)
    plt.title('Training vs Validation Loss', fontsize=14, fontweight='bold')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend(loc='upper right')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, 'loss.png'), dpi=300)
    plt.close()
    print(f"[SAVED] Saved loss graph to '{RESULTS_DIR}/loss.png'.")


def main():
    ensure_directories()
    
    # Load dataset
    train_ds, val_ds, class_names = load_dataset()
    num_classes = len(class_names)

    # Build CNN
    model = build_cnn_model(num_classes)

    # Callbacks
    checkpoint_cb = callbacks.ModelCheckpoint(
        MODEL_PATH,
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    )
    early_stopping_cb = callbacks.EarlyStopping(
        monitor='val_loss',
        patience=6,
        restore_best_weights=True
    )

    print(f"\n--- Training Model for up to {EPOCHS} Epochs ---")
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS,
        callbacks=[checkpoint_cb, early_stopping_cb]
    )

    # Save final model
    model.save(MODEL_PATH)
    print(f"\n[SUCCESS] Best trained model saved to '{MODEL_PATH}'.")

    # Plot and save graphs
    plot_and_save_history(history)
    print("\n--- Training Complete! You can now run evaluate.py or app.py ---")


if __name__ == "__main__":
    main()
