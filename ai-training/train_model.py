"""
AI Virtual Presentation System — Hand Gesture CNN Training Script
=================================================================
Trains a CNN on the Kaggle "LeapGestRecog" hand gesture dataset.
Exports: gesture_model.pkl (pickled), gesture_model.keras, label_map.json

Dataset: https://www.kaggle.com/datasets/gti-upm/leapgestrecog
Structure: leapGestRecog/{subject_00-09}/{01_palm,...,10_down}/images.png
Classes: 01_palm, 02_l, 03_fist, 04_fist_moved, 05_thumb,
         06_index, 07_ok, 08_palm_moved, 09_c, 10_down
"""

import os
import json
import pickle
import numpy as np
import cv2
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ── TensorFlow Setup ──
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import tensorflow as tf
from tensorflow import keras
from keras import layers

# ── Configuration ──
IMG_SIZE = 64          # Resize all images to 64x64
BATCH_SIZE = 32
EPOCHS = 15
OUTPUT_DIR = Path(__file__).parent / "output"

# Gesture classes → presentation actions
GESTURE_ACTIONS = {
    "01_palm":       "undo",
    "02_l":          "none",
    "03_fist":       "idle",
    "04_fist_moved": "idle",
    "05_thumb":      "prev_slide",
    "06_index":      "next_slide",
    "07_ok":         "draw",
    "08_palm_moved": "undo",
    "09_c":          "none",
    "10_down":       "none",
}


def get_dataset_path():
    """Get dataset path — download from Kaggle if needed."""
    try:
        import kagglehub
        path = kagglehub.dataset_download("gti-upm/leapgestrecog")
        dataset_root = Path(path) / "leapGestRecog"
        if dataset_root.exists():
            print(f"✅ Dataset found at: {dataset_root}")
            return dataset_root
        # Maybe the data is directly in the path
        if any(Path(path).iterdir()):
            print(f"✅ Dataset found at: {path}")
            return Path(path)
    except Exception as e:
        print(f"❌ Download failed: {e}")

    # Fallback: check local directory
    local = Path(__file__).parent / "dataset" / "leapGestRecog"
    if local.exists():
        print(f"✅ Dataset found locally: {local}")
        return local

    print("❌ Dataset not found. Please download from:")
    print("   https://www.kaggle.com/datasets/gti-upm/leapgestrecog")
    return None


def load_dataset(dataset_root):
    """Load images from leapGestRecog/{subject}/{gesture}/images structure."""
    images = []
    labels = []

    # Get gesture class names from the first subject folder
    subjects = sorted([d for d in os.listdir(dataset_root)
                       if os.path.isdir(dataset_root / d) and d.isdigit()])

    if not subjects:
        print("❌ No subject folders found")
        return None, None, None, None

    # Get class names from first subject
    first_subject = dataset_root / subjects[0]
    class_names = sorted([d for d in os.listdir(first_subject)
                          if os.path.isdir(first_subject / d) and d[0].isdigit()])

    print(f"\n📂 Subjects: {subjects}")
    print(f"📂 Gesture classes: {class_names}")
    print(f"📂 Loading images (this may take a minute)...")

    label_map = {name: idx for idx, name in enumerate(class_names)}

    for subject in subjects:
        subject_path = dataset_root / subject
        for gesture_class in class_names:
            gesture_path = subject_path / gesture_class
            if not gesture_path.exists():
                continue

            for fname in os.listdir(gesture_path):
                if not fname.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                    continue
                img_path = gesture_path / fname
                img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
                    images.append(img)
                    labels.append(label_map[gesture_class])

        print(f"   ✓ Subject {subject} loaded ({len(images)} total)")

    print(f"\n✅ Total images: {len(images)}")

    X = np.array(images, dtype=np.float32) / 255.0
    X = X.reshape(-1, IMG_SIZE, IMG_SIZE, 1)
    y = np.array(labels)

    return X, y, class_names, label_map


def build_model(num_classes):
    """Build a CNN for gesture classification."""
    model = keras.Sequential([
        layers.Input(shape=(IMG_SIZE, IMG_SIZE, 1)),

        # Block 1
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 2
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 3
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Classifier
        layers.Flatten(),
        layers.Dense(256, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation='softmax')
    ])

    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    return model


def plot_history(history, output_dir):
    """Save training plots."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    ax1.plot(history.history['accuracy'], label='Train', linewidth=2)
    ax1.plot(history.history['val_accuracy'], label='Validation', linewidth=2)
    ax1.set_title('Model Accuracy', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Accuracy')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2.plot(history.history['loss'], label='Train', linewidth=2)
    ax2.plot(history.history['val_loss'], label='Validation', linewidth=2)
    ax2.set_title('Model Loss', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Loss')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "training_history.png", dpi=150)
    plt.close()
    print(f"📊 Training plots saved")


def main():
    print("=" * 60)
    print("   AI Virtual Presentation — Gesture Model Training")
    print("=" * 60)

    # 1. Get dataset
    dataset_root = get_dataset_path()
    if not dataset_root:
        return

    # 2. Load data
    X, y, class_names, label_map = load_dataset(dataset_root)
    if X is None or len(X) == 0:
        print("❌ No images loaded.")
        return

    # 3. Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\n📐 Train: {len(X_train)} | Test: {len(X_test)}")

    # 4. Build model
    model = build_model(len(class_names))
    model.summary()

    # 5. Train
    print(f"\n🚀 Training for {EPOCHS} epochs...\n")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        verbose=1
    )

    # 6. Evaluate
    test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
    print(f"\n📊 Test Accuracy: {test_acc:.4f}")
    print(f"📊 Test Loss:     {test_loss:.4f}")

    y_pred = np.argmax(model.predict(X_test, verbose=0), axis=1)
    print("\n" + classification_report(y_test, y_pred, target_names=class_names))

    # 7. Save
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Keras native format
    model.save(OUTPUT_DIR / "gesture_model.keras")
    print(f"💾 Keras model saved")

    # Pickle
    with open(OUTPUT_DIR / "gesture_model.pkl", 'wb') as f:
        pickle.dump(model, f)
    print(f"💾 Pickled model saved")

    # Label map
    label_info = {
        "class_names": class_names,
        "label_map": label_map,
        "action_map": GESTURE_ACTIONS,
        "img_size": IMG_SIZE,
        "num_classes": len(class_names)
    }
    with open(OUTPUT_DIR / "label_map.json", 'w') as f:
        json.dump(label_info, f, indent=2)
    print(f"💾 Label map saved")

    # Plots
    plot_history(history, OUTPUT_DIR)

    print(f"\n{'=' * 60}")
    print(f"   ✅ Done! Accuracy: {test_acc:.2%}")
    print(f"   📁 Output: {OUTPUT_DIR}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
