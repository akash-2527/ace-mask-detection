import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Model paths
MODELS_DIR = BASE_DIR / 'models'
FACE_MODEL_PATH = MODELS_DIR / 'face_detector.h5'
MASK_MODEL_PATH = MODELS_DIR / 'mask_classifier.h5'

# Dataset paths
DATASET_DIR = BASE_DIR / 'dataset'
WITH_MASK_DIR = DATASET_DIR / 'with_mask'
WITHOUT_MASK_DIR = DATASET_DIR / 'without_mask'

# Training configuration
BATCH_SIZE = 32
EPOCHS = 20
LEARNING_RATE = 0.0001
INPUT_SHAPE = (224, 224, 3)

# API configuration
API_HOST = '0.0.0.0'
API_PORT = 5000
DEBUG = True

# Model cache settings
CACHE_SIZE = 100
CACHE_TTL = 3600  # 1 hour

# Detection settings
MIN_DETECTION_CONFIDENCE = 0.7  # Increased for better face detection
MIN_CLASSIFICATION_CONFIDENCE = 0.6  # Balanced threshold

# Performance settings
DETECTION_INTERVAL = 1000  # milliseconds between detections
MAX_IMAGE_SIZE = 640  # Maximum image dimension for processing
JPEG_QUALITY = 85  # JPEG compression quality for faster processing