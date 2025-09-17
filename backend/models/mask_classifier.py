import tensorflow as tf
import numpy as np
import cv2
import logging
from typing import Dict, Any
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.preprocessing.image import img_to_array
from utils.image_processor import ImageProcessor
import config
import os

logger = logging.getLogger(__name__)

class MaskClassifier:
    """Face mask classification using CNN"""
    
    def __init__(self, model_cache=None):
        self.model_cache = model_cache
        self.model = None
        self.input_size = (224, 224)
        self.image_processor = ImageProcessor()
        
        # Load or create model
        self._initialize_model()
        logger.info("Mask classifier initialized")
    
    def _initialize_model(self):
        """Initialize the CNN model"""
        try:
            # Try to load pre-trained model
            if os.path.exists(config.MASK_MODEL_PATH):
                logger.info(f"Loading pre-trained model from {config.MASK_MODEL_PATH}")
                self.model = tf.keras.models.load_model(str(config.MASK_MODEL_PATH))
            else:
                logger.info("Building new CNN model")
                self.model = self._build_model()
                
        except Exception as e:
            logger.error(f"Error initializing model: {str(e)}")
            logger.info("Falling back to default model")
            self.model = self._build_model()
    
    def _build_model(self):
        """Build CNN model architecture"""
        try:
            # Use MobileNetV2 as base model for efficiency
            base_model = tf.keras.applications.MobileNetV2(
                input_shape=(*self.input_size, 3),
                include_top=False,
                weights='imagenet'
            )
            
            # Freeze base model layers
            base_model.trainable = False
            
            # Add custom classification layers
            model = tf.keras.Sequential([
                base_model,
                tf.keras.layers.GlobalAveragePooling2D(),
                tf.keras.layers.Dense(256, activation='relu'),
                tf.keras.layers.BatchNormalization(),
                tf.keras.layers.Dropout(0.5),
                tf.keras.layers.Dense(128, activation='relu'),
                tf.keras.layers.BatchNormalization(),
                tf.keras.layers.Dropout(0.3),
                tf.keras.layers.Dense(64, activation='relu'),
                tf.keras.layers.Dropout(0.2),
                tf.keras.layers.Dense(2, activation='softmax')  # mask/no_mask
            ])
            
            # Compile model
            model.compile(
                optimizer=tf.keras.optimizers.Adam(learning_rate=config.LEARNING_RATE),
                loss='categorical_crossentropy',
                metrics=['accuracy', 'precision', 'recall']
            )
            
            logger.info("CNN model built successfully")
            return model
            
        except Exception as e:
            logger.error(f"Error building model: {str(e)}")
            raise
    
    def predict(self, image: np.ndarray, face_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict mask presence for detected face
        
        Args:
            image: Full image as numpy array
            face_info: Face detection information with bounding box
            
        Returns:
            Dictionary with prediction results
        """
        try:
            # Extract face region
            face_region = self.image_processor.extract_face_region(image, face_info['bbox'])
            
            if face_region is None:
                logger.warning("Could not extract face region")
                return {
                    'has_mask': False,
                    'confidence': 0.0,
                    'error': 'Could not extract face region'
                }
            
            # Preprocess face image
            processed_face = self.image_processor.preprocess_face(face_region, self.input_size)
            
            # Make prediction
            prediction = self.model.predict(processed_face, verbose=0)
            
            # Parse results - Fix the logic for better accuracy
            # Apply softmax to ensure probabilities sum to 1
            probs = tf.nn.softmax(prediction[0]).numpy()
            no_mask_prob = float(probs[0])
            mask_prob = float(probs[1])
            
            # More strict threshold for mask detection to reduce false positives
            has_mask = mask_prob > 0.7  # Increased threshold from 0.5 to 0.7
            confidence = mask_prob if has_mask else no_mask_prob
            
            # Apply confidence threshold
            if confidence < config.MIN_CLASSIFICATION_CONFIDENCE:
                logger.warning(f"Low confidence prediction: {confidence}")
                # If confidence is too low, default to no mask to reduce false positives
                has_mask = False
                confidence = no_mask_prob
            
            result = {
                'has_mask': bool(has_mask),
                'confidence': confidence,
                'mask_probability': mask_prob,
                'no_mask_probability': no_mask_prob,
                'raw_prediction': prediction[0].tolist()
            }
            
            logger.debug(f"Mask prediction: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error in mask prediction: {str(e)}")
            return {
                'has_mask': False,
                'confidence': 0.0,
                'error': str(e)
            }
    
    def predict_batch(self, images: list, faces_info: list) -> list:
        """Predict masks for multiple faces"""
        try:
            results = []
            
            for image, face_info in zip(images, faces_info):
                result = self.predict(image, face_info)
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Error in batch prediction: {str(e)}")
            return []
    
    def save_model(self, path: str = None):
        """Save the trained model"""
        try:
            if path is None:
                path = str(config.MASK_MODEL_PATH)
            
            self.model.save(path)
            logger.info(f"Model saved to {path}")
            
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
    
    def get_model_summary(self) -> str:
        """Get model architecture summary"""
        try:
            import io
            import sys
            
            # Capture model summary
            old_stdout = sys.stdout
            sys.stdout = buffer = io.StringIO()
            
            self.model.summary()
            
            sys.stdout = old_stdout
            summary = buffer.getvalue()
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting model summary: {str(e)}")
            return "Model summary not available"
    
    def get_tf_version(self) -> str:
        """Get TensorFlow version"""
        return tf.__version__