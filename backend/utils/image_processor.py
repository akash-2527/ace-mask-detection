import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Image processing utilities for face mask detection"""
    
    @staticmethod
    def preprocess_face(face_image: np.ndarray, target_size: Tuple[int, int] = (224, 224)) -> np.ndarray:
        """Preprocess face image for CNN input"""
        try:
            # Resize image
            face_resized = cv2.resize(face_image, target_size)
            
            # Normalize pixel values to [0, 1]
            face_normalized = face_resized.astype(np.float32) / 255.0
            
            # Add batch dimension
            face_batch = np.expand_dims(face_normalized, axis=0)
            
            return face_batch
            
        except Exception as e:
            logger.error(f"Error preprocessing face: {str(e)}")
            raise
    
    @staticmethod
    def extract_face_region(image: np.ndarray, bbox: dict, padding: float = 0.1) -> Optional[np.ndarray]:
        """Extract face region from image with padding"""
        try:
            h, w = image.shape[:2]
            
            # Add padding
            pad_w = int(bbox['width'] * padding)
            pad_h = int(bbox['height'] * padding)
            
            # Calculate coordinates with padding
            x1 = max(0, bbox['x'] - pad_w)
            y1 = max(0, bbox['y'] - pad_h)
            x2 = min(w, bbox['x'] + bbox['width'] + pad_w)
            y2 = min(h, bbox['y'] + bbox['height'] + pad_h)
            
            # Extract face region
            face_region = image[y1:y2, x1:x2]
            
            if face_region.size == 0:
                logger.warning("Empty face region extracted")
                return None
            
            return face_region
            
        except Exception as e:
            logger.error(f"Error extracting face region: {str(e)}")
            return None
    
    @staticmethod
    def enhance_image(image: np.ndarray) -> np.ndarray:
        """Enhance image quality for better detection"""
        try:
            # Convert to LAB color space
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            
            # Apply CLAHE to L channel
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            lab[:, :, 0] = clahe.apply(lab[:, :, 0])
            
            # Convert back to BGR
            enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
            
            return enhanced
            
        except Exception as e:
            logger.error(f"Error enhancing image: {str(e)}")
            return image
    
    @staticmethod
    def validate_image(image: np.ndarray) -> bool:
        """Validate image format and dimensions"""
        try:
            if image is None:
                return False
            
            if len(image.shape) not in [2, 3]:
                return False
            
            if image.shape[0] < 10 or image.shape[1] < 10:
                return False
            
            return True
            
        except Exception:
            return False
    
    @staticmethod
    def convert_to_rgb(image: np.ndarray) -> np.ndarray:
        """Convert image to RGB format"""
        try:
            if len(image.shape) == 3:
                if image.shape[2] == 3:
                    # Assume BGR, convert to RGB
                    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                elif image.shape[2] == 4:
                    # RGBA to RGB
                    return cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
            # Grayscale to RGB
            if len(image.shape) == 2:
                return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            
            return image
            
        except Exception as e:
            logger.error(f"Error converting image to RGB: {str(e)}")
            return image