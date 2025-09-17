#!/usr/bin/env python3
"""
Face Mask Detection Server Runner
Run this script to start the complete system
"""

import os
import sys
import logging
import subprocess
import time
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from training.dataset_downloader import DatasetDownloader
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if all required dependencies are installed"""
    try:
        import flask
        import cv2
        import tensorflow as tf
        import numpy as np
        import mediapipe as mp
        logger.info("All dependencies are installed")
        return True
    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        logger.info("Please run: pip install -r requirements.txt")
        return False

def setup_directories():
    """Create necessary directories"""
    try:
        os.makedirs(config.MODELS_DIR, exist_ok=True)
        os.makedirs(config.DATASET_DIR, exist_ok=True)
        os.makedirs(config.WITH_MASK_DIR, exist_ok=True)
        os.makedirs(config.WITHOUT_MASK_DIR, exist_ok=True)
        os.makedirs(backend_dir / 'static', exist_ok=True)
        logger.info("Directories created successfully")
        return True
    except Exception as e:
        logger.error(f"Error creating directories: {e}")
        return False

def prepare_dataset():
    """Download and prepare dataset if not available"""
    try:
        downloader = DatasetDownloader()
        
        if not downloader.is_dataset_ready():
            logger.info("Dataset not found. Downloading and preparing...")
            success = downloader.download_and_prepare()
            
            if success:
                logger.info("Dataset prepared successfully")
            else:
                logger.warning("Dataset download failed, but sample dataset created")
        else:
            logger.info("Dataset already available")
            
        return True
        
    except Exception as e:
        logger.error(f"Error preparing dataset: {e}")
        return False

def start_server():
    """Start the Flask server"""
    try:
        logger.info("Starting Face Mask Detection Server...")
        logger.info(f"Server will be available at: http://localhost:{config.API_PORT}")
        logger.info("Press Ctrl+C to stop the server")
        
        # Import and run the Flask app
        from app import app
        app.run(
            debug=config.DEBUG,
            host=config.API_HOST,
            port=config.API_PORT,
            threaded=True
        )
        
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Error starting server: {e}")

def main():
    """Main function to set up and run the system"""
    logger.info("=" * 60)
    logger.info("Face Mask Detection System - Server Setup")
    logger.info("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Setup directories
    if not setup_directories():
        sys.exit(1)
    
    # Prepare dataset
    if not prepare_dataset():
        logger.warning("Dataset preparation failed, but continuing...")
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()