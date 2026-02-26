# Example: Integrate TensorFlow/Keras Model for ISL Gesture Recognition

import os
import cv2
import numpy as np
from pathlib import Path
import base64
import io
from PIL import Image
import logging
import json

logger = logging.getLogger(__name__)

# Example for TensorFlow/Keras model
try:
    import tensorflow as tf
except ImportError:
    logger.warning("TensorFlow not installed. Install: pip install tensorflow")
    tf = None


class ISLGestureRecognizer:
    """
    ISL Gesture Recognition using your trained ML model
    
    INSTRUCTIONS:
    1. Replace model path with your actual model file
    2. Adjust preprocessing based on your training
    3. Update label_mapping with your classes
    4. Test with sample images
    """
    
    def __init__(self, model_path=None, label_mapping_path=None):
        self.model = None
        self.label_mapping = {}
        
        # Set default paths
        if model_path is None:
            model_path = Path(__file__).parent.parent / "models" / "ml_models" / "isl_gesture_model.h5"
        
        if label_mapping_path is None:
            label_mapping_path = Path(__file__).parent.parent / "models" / "ml_models" / "label_mapping.json"
        
        # Load model
        self.load_model(model_path, label_mapping_path)
    
    def load_model(self, model_path, label_mapping_path):
        """Load your trained model and label mapping"""
        try:
            if tf is None:
                logger.warning("TensorFlow not available. Using mock recognition.")
                return
            
            # Load TensorFlow/Keras model
            if Path(model_path).exists():
                self.model = tf.keras.models.load_model(str(model_path))
                logger.info(f"Model loaded from {model_path}")
                
                # Get model input shape for validation
                input_shape = self.model.input_shape
                logger.info(f"Model input shape: {input_shape}")
            else:
                logger.warning(f"Model file not found: {model_path}")
            
            # Load label mapping
            if Path(label_mapping_path).exists():
                with open(label_mapping_path, 'r') as f:
                    self.label_mapping = json.load(f)
                logger.info(f"Loaded {len(self.label_mapping)} labels")
            else:
                logger.warning(f"Label mapping not found: {label_mapping_path}")
                # Create example mapping (REPLACE WITH YOUR ACTUAL LABELS)
                self.label_mapping = {
                    "0": "hello",
                    "1": "thank",
                    "2": "you",
                    "3": "please",
                    "4": "sorry",
                    # ... add all your labels
                }
        
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None
    
    def preprocess_image(self, image_base64: str) -> np.ndarray:
        """
        Preprocess image for model inference
        
        ADJUST THESE PARAMETERS BASED ON YOUR TRAINING:
        - Image size
        - Normalization method
        - Color space (RGB, BGR, Grayscale)
        - Any augmentation used during training
        """
        try:
            # Decode base64 to image
            image_data = base64.b64decode(image_base64)
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB (if needed)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert to numpy array
            image_array = np.array(image)
            
            # Resize to model input size (ADJUST TO YOUR MODEL)
            # Common sizes: 224x224, 128x128, 64x64
            target_size = (224, 224)  # CHANGE THIS
            image_resized = cv2.resize(image_array, target_size)
            
            # Normalize (ADJUST BASED ON YOUR TRAINING)
            # Option 1: Scale to [0, 1]
            image_normalized = image_resized.astype(np.float32) / 255.0
            
            # Option 2: Standardize (if you used ImageNet preprocessing)
            # mean = np.array([0.485, 0.456, 0.406])
            # std = np.array([0.229, 0.224, 0.225])
            # image_normalized = (image_resized / 255.0 - mean) / std
            
            # Option 3: Your custom preprocessing
            # image_normalized = your_preprocessing_function(image_resized)
            
            # Add batch dimension
            image_batch = np.expand_dims(image_normalized, axis=0)
            
            return image_batch
        
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise
    
    def recognize(self, image_base64: str) -> tuple[str, float]:
        """
        Recognize ISL gesture from image
        
        Returns:
            (recognized_sign, confidence_score)
        """
        # If model not loaded, return mock result
        if self.model is None:
            return self._mock_recognition()
        
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image_base64)
            
            # Run inference
            predictions = self.model.predict(processed_image, verbose=0)
            
            # Get top prediction
            predicted_class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_idx])
            
            # Map to ISL sign label
            recognized_sign = self.label_mapping.get(
                str(predicted_class_idx),
                f"class_{predicted_class_idx}"
            )
            
            logger.info(f"Recognized: {recognized_sign} (confidence: {confidence:.2f})")
            
            return recognized_sign, confidence
        
        except Exception as e:
            logger.error(f"Error during recognition: {e}")
            return self._mock_recognition()
    
    def _mock_recognition(self) -> tuple[str, float]:
        """Fallback mock recognition"""
        import random
        mock_signs = ['hello', 'thank', 'you', 'please', 'sorry', 'yes', 'no']
        sign = random.choice(mock_signs)
        confidence = random.uniform(0.7, 0.95)
        return sign, confidence
    
    def get_top_k_predictions(self, image_base64: str, k=5) -> list:
        """
        Get top K predictions with confidence scores
        """
        if self.model is None:
            return []
        
        try:
            processed_image = self.preprocess_image(image_base64)
            predictions = self.model.predict(processed_image, verbose=0)
            
            # Get top K indices
            top_k_indices = np.argsort(predictions[0])[-k:][::-1]
            
            results = []
            for idx in top_k_indices:
                sign = self.label_mapping.get(str(idx), f"class_{idx}")
                confidence = float(predictions[0][idx])
                results.append({
                    "sign": sign,
                    "confidence": confidence
                })
            
            return results
        
        except Exception as e:
            logger.error(f"Error getting top K predictions: {e}")
            return []


# Example usage in your ISL service:
"""
# In /app/backend/services/isl_service.py:

from services.gesture_recognizer_example import ISLGestureRecognizer

class ISLService:
    def __init__(self):
        # ... existing code ...
        
        # Initialize gesture recognizer
        self.gesture_recognizer = ISLGestureRecognizer()
    
    def recognize_sign_mock(self, image_data: str) -> Tuple[str, float]:
        # Use your actual model
        recognized_sign, confidence = self.gesture_recognizer.recognize(image_data)
        return recognized_sign, confidence
"""
