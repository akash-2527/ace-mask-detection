import cv2
import mediapipe as mp
import numpy as np
import logging
from typing import List, Dict, Any
from utils.image_processor import ImageProcessor
import config

logger = logging.getLogger(__name__)

class FaceDetector:
    """Face detection using MediaPipe"""
    
    def __init__(self, model_cache=None):
        self.model_cache = model_cache
        self.mp_face_detection = mp.solutions.face_detection
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize face detection model
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0,  # 0 for short-range (2 meters), 1 for full-range (5 meters)
            min_detection_confidence=config.MIN_DETECTION_CONFIDENCE
        )
        
        self.image_processor = ImageProcessor()
        logger.info("Face detector initialized")
    
    def detect_faces(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect faces in image using MediaPipe
        
        Args:
            image: Input image as numpy array (BGR format)
            
        Returns:
            List of face detection results with bounding boxes and confidence scores
        """
        try:
            if not self.image_processor.validate_image(image):
                logger.warning("Invalid image provided to face detector")
                return []
            
            # Convert BGR to RGB for MediaPipe
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Enhance image quality
            enhanced_image = self.image_processor.enhance_image(rgb_image)
            
            # Process image
            results = self.face_detection.process(enhanced_image)
            
            faces = []
            if results.detections:
                ih, iw = image.shape[:2]
                
                for detection in results.detections:
                    # Get bounding box
                    bboxC = detection.location_data.relative_bounding_box
                    
                    # Convert relative coordinates to absolute
                    bbox = {
                        'x': max(0, int(bboxC.xmin * iw)),
                        'y': max(0, int(bboxC.ymin * ih)),
                        'width': min(iw, int(bboxC.width * iw)),
                        'height': min(ih, int(bboxC.height * ih))
                    }
                    
                    # Ensure bounding box is valid
                    if bbox['width'] > 0 and bbox['height'] > 0:
                        faces.append({
                            'bbox': bbox,
                            'confidence': float(detection.score[0]),
                            'keypoints': self._extract_keypoints(detection)
                        })
            
            logger.info(f"Detected {len(faces)} faces")
            return faces
            
        except Exception as e:
            logger.error(f"Error in face detection: {str(e)}")
            return []
    
    def _extract_keypoints(self, detection) -> Dict[str, Any]:
        """Extract facial keypoints from detection"""
        try:
            keypoints = {}
            
            # MediaPipe provides 6 keypoints for face detection
            if hasattr(detection.location_data, 'relative_keypoints'):
                for i, keypoint in enumerate(detection.location_data.relative_keypoints):
                    keypoints[f'keypoint_{i}'] = {
                        'x': float(keypoint.x),
                        'y': float(keypoint.y)
                    }
            
            return keypoints
            
        except Exception as e:
            logger.error(f"Error extracting keypoints: {str(e)}")
            return {}
    
    def draw_detections(self, image: np.ndarray, faces: List[Dict[str, Any]]) -> np.ndarray:
        """Draw face detection results on image"""
        try:
            result_image = image.copy()
            
            for face in faces:
                bbox = face['bbox']
                confidence = face['confidence']
                
                # Draw bounding box
                cv2.rectangle(
                    result_image,
                    (bbox['x'], bbox['y']),
                    (bbox['x'] + bbox['width'], bbox['y'] + bbox['height']),
                    (0, 255, 0),  # Green color
                    2
                )
                
                # Draw confidence score
                label = f"Face: {confidence:.2f}"
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
                
                cv2.rectangle(
                    result_image,
                    (bbox['x'], bbox['y'] - label_size[1] - 10),
                    (bbox['x'] + label_size[0], bbox['y']),
                    (0, 255, 0),
                    -1
                )
                
                cv2.putText(
                    result_image,
                    label,
                    (bbox['x'], bbox['y'] - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 0),
                    2
                )
            
            return result_image
            
        except Exception as e:
            logger.error(f"Error drawing detections: {str(e)}")
            return image