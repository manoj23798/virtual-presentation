"""
Gesture Recognition Service
Loads the pickled CNN model and performs real-time inference on webcam frames.
"""

import os
import json
import pickle
import numpy as np
import cv2
import base64
from pathlib import Path

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'


class GestureService:
    """Loads a pickled Keras CNN model and classifies hand gestures from image frames."""

    def __init__(self):
        self.model = None
        self.label_info = None
        self.class_names = []
        self.action_map = {}
        self.img_size = 64
        self._load_model()

    def _load_model(self):
        """Load the pickled model and label map."""
        # Look for model in ai-training/output relative to backend-python
        base = Path(__file__).parent.parent / "ai-training" / "output"
        pkl_path = base / "gesture_model.pkl"
        label_path = base / "label_map.json"

        if not pkl_path.exists():
            print(f"[!] Model not found at {pkl_path}")
            print("    Run: python ai-training/train_model.py")
            return

        # Load pickled model
        print(f"[*] Loading pickled model from: {pkl_path}")
        with open(pkl_path, 'rb') as f:
            self.model = pickle.load(f)
        print("[+] Model loaded successfully")

        # Load label map
        if label_path.exists():
            with open(label_path, 'r') as f:
                self.label_info = json.load(f)
            self.class_names = self.label_info.get("class_names", [])
            self.action_map = self.label_info.get("action_map", {})
            self.img_size = self.label_info.get("img_size", 64)
            print(f"[+] Label map loaded: {len(self.class_names)} classes")
        else:
            print("[!] Label map not found")

    def is_ready(self):
        """Check if the model is loaded and ready."""
        return self.model is not None

    def preprocess_frame(self, image_base64: str) -> np.ndarray:
        """
        Decode a base64 image frame and preprocess for the CNN.
        Input: base64 encoded image (from frontend canvas/webcam)
        Output: numpy array (1, IMG_SIZE, IMG_SIZE, 1) normalized to [0, 1]
        """
        # Decode base64 → bytes → numpy array
        img_bytes = base64.b64decode(image_base64)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            return None

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Apply preprocessing to improve recognition
        # 1. Histogram equalization for better contrast
        gray = cv2.equalizeHist(gray)

        # 2. Gaussian blur to reduce noise
        gray = cv2.GaussianBlur(gray, (5, 5), 0)

        # 3. Resize to model input size
        resized = cv2.resize(gray, (self.img_size, self.img_size))

        # 4. Normalize to [0, 1]
        normalized = resized.astype(np.float32) / 255.0

        # 5. Reshape for CNN: (1, IMG_SIZE, IMG_SIZE, 1)
        return normalized.reshape(1, self.img_size, self.img_size, 1)

    def predict(self, image_base64: str) -> dict:
        """
        Run inference on a base64-encoded image frame.
        Returns: {gesture, action, confidence}
        """
        if not self.is_ready():
            return {"gesture": "none", "action": "idle", "confidence": 0.0,
                    "error": "Model not loaded"}

        # Preprocess
        processed = self.preprocess_frame(image_base64)
        if processed is None:
            return {"gesture": "none", "action": "idle", "confidence": 0.0,
                    "error": "Invalid image"}

        # Predict
        predictions = self.model.predict(processed, verbose=0)
        class_idx = int(np.argmax(predictions[0]))
        confidence = float(predictions[0][class_idx])

        # Map to gesture name and action
        gesture = self.class_names[class_idx] if class_idx < len(self.class_names) else "unknown"
        action = self.action_map.get(gesture, "none")

        # Only return confident predictions (threshold: 70%)
        if confidence < 0.7:
            action = "idle"

        return {
            "gesture": gesture,
            "action": action,
            "confidence": round(confidence, 4)
        }


# Singleton instance
gesture_service = GestureService()
