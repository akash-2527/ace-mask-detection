from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image
import time
import os
import logging
from pathlib import Path

from utils.model_cache import ModelCache
from models.face_detector import FaceDetector
from models.mask_classifier import MaskClassifier
from training.dataset_downloader import DatasetDownloader
import config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize components
model_cache = ModelCache()
face_detector = FaceDetector(model_cache)
mask_classifier = MaskClassifier(model_cache)
dataset_downloader = DatasetDownloader()

@app.route('/api/detect', methods=['POST'])
def detect_mask():
    """Main detection endpoint"""
    try:
        data = request.json
        if not data or 'image' not in data:
            return jsonify({'success': False, 'error': 'No image data provided'}), 400
        
        image_data = data['image']
        
        # Decode base64 image
        try:
            if ',' in image_data:
                image_bytes = base64.b64decode(image_data.split(',')[1])
            else:
                image_bytes = base64.b64decode(image_data)
            
            image = Image.open(BytesIO(image_bytes))
            image_np = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        except Exception as e:
            return jsonify({'success': False, 'error': f'Invalid image data: {str(e)}'}), 400
        
        # Detect faces
        faces = face_detector.detect_faces(image_np)
        
        if not faces:
            return jsonify({
                'success': True,
                'detections': [],
                'message': 'No faces detected',
                'timestamp': time.time()
            })
        
        results = []
        for face in faces:
            try:
                # Classify mask for each face
                mask_prediction = mask_classifier.predict(image_np, face)
                
                results.append({
                    'bbox': face['bbox'],
                    'has_mask': mask_prediction['has_mask'],
                    'confidence': float(mask_prediction['confidence']),
                    'face_confidence': float(face['confidence'])
                })
            except Exception as e:
                logger.error(f"Error classifying face: {str(e)}")
                continue
        
        return jsonify({
            'success': True,
            'detections': results,
            'total_faces': len(faces),
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Detection error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'models_loaded': model_cache.get_status(),
        'dataset_ready': dataset_downloader.is_dataset_ready(),
        'timestamp': time.time()
    })

@app.route('/api/train', methods=['POST'])
def train_model():
    """Trigger model training"""
    try:
        if not dataset_downloader.is_dataset_ready():
            return jsonify({
                'success': False,
                'error': 'Dataset not ready. Please download dataset first.'
            }), 400
        
        from training.train_model import MaskCNNTrainer
        trainer = MaskCNNTrainer()
        
        # Start training in background (in production, use Celery or similar)
        import threading
        training_thread = threading.Thread(target=trainer.train, args=(str(config.DATASET_DIR),))
        training_thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Training started in background',
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Training error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/download-dataset', methods=['POST'])
def download_dataset():
    """Download and prepare dataset"""
    try:
        success = dataset_downloader.download_and_prepare()
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Dataset downloaded and prepared successfully',
                'timestamp': time.time()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to download dataset'
            }), 500
            
    except Exception as e:
        logger.error(f"Dataset download error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        stats = {
            'model_cache_size': model_cache.get_cache_size(),
            'dataset_stats': dataset_downloader.get_dataset_stats(),
            'system_info': {
                'tensorflow_version': mask_classifier.get_tf_version(),
                'opencv_version': cv2.__version__
            }
        }
        
        return jsonify({
            'success': True,
            'stats': stats,
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Stats error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Serve static files (for model files, etc.)
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    # Ensure directories exist
    os.makedirs(config.MODELS_DIR, exist_ok=True)
    os.makedirs(config.DATASET_DIR, exist_ok=True)
    os.makedirs(config.WITH_MASK_DIR, exist_ok=True)
    os.makedirs(config.WITHOUT_MASK_DIR, exist_ok=True)
    
    logger.info("Starting Face Mask Detection API Server...")
    logger.info(f"Models directory: {config.MODELS_DIR}")
    logger.info(f"Dataset directory: {config.DATASET_DIR}")
    
    app.run(
        debug=config.DEBUG,
        host=config.API_HOST,
        port=config.API_PORT,
        threaded=True
    )