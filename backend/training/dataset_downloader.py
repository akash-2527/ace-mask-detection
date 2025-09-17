import os
import requests
import zipfile
import gdown
import shutil
import logging
from pathlib import Path
from typing import Dict, Any
import config

logger = logging.getLogger(__name__)

class DatasetDownloader:
    """Download and prepare face mask detection dataset"""
    
    def __init__(self):
        self.dataset_urls = {
            'kaggle_dataset': 'https://drive.google.com/uc?id=1UlOk6EtiaXTHylRUx2mySgvJX9ycoeBp',
            'backup_dataset': 'https://github.com/prajnasb/observations/raw/master/experiements/data/face-mask-detection-dataset.zip'
        }
        
    def download_and_prepare(self) -> bool:
        """Download and prepare the complete dataset"""
        try:
            logger.info("Starting dataset download and preparation...")
            
            # Create sample dataset if download fails
            if not self._download_real_dataset():
                logger.warning("Failed to download real dataset, creating sample dataset")
                self._create_sample_dataset()
            
            # Verify dataset structure
            if self._verify_dataset():
                logger.info("Dataset prepared successfully")
                return True
            else:
                logger.error("Dataset verification failed")
                return False
                
        except Exception as e:
            logger.error(f"Error preparing dataset: {str(e)}")
            return False
    
    def _download_real_dataset(self) -> bool:
        """Download real dataset from online sources"""
        try:
            # Try Google Drive download first
            logger.info("Attempting to download from Google Drive...")
            
            temp_zip = config.DATASET_DIR / 'temp_dataset.zip'
            
            try:
                gdown.download(
                    self.dataset_urls['kaggle_dataset'],
                    str(temp_zip),
                    quiet=False
                )
                
                if temp_zip.exists():
                    self._extract_and_organize(temp_zip)
                    temp_zip.unlink()  # Remove temp file
                    return True
                    
            except Exception as e:
                logger.warning(f"Google Drive download failed: {str(e)}")
            
            # Try backup URL
            logger.info("Attempting backup download...")
            return self._download_from_url(self.dataset_urls['backup_dataset'])
            
        except Exception as e:
            logger.error(f"Error downloading real dataset: {str(e)}")
            return False
    
    def _download_from_url(self, url: str) -> bool:
        """Download dataset from direct URL"""
        try:
            temp_zip = config.DATASET_DIR / 'temp_dataset.zip'
            
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            with open(temp_zip, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            if temp_zip.exists():
                self._extract_and_organize(temp_zip)
                temp_zip.unlink()
                return True
                
            return False
            
        except Exception as e:
            logger.error(f"Error downloading from URL: {str(e)}")
            return False
    
    def _extract_and_organize(self, zip_path: Path):
        """Extract and organize dataset"""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(config.DATASET_DIR)
            
            # Organize files into proper structure
            self._organize_dataset_structure()
            
        except Exception as e:
            logger.error(f"Error extracting dataset: {str(e)}")
            raise
    
    def _organize_dataset_structure(self):
        """Organize dataset into proper folder structure"""
        try:
            # Look for extracted folders and organize them
            for root, dirs, files in os.walk(config.DATASET_DIR):
                for file in files:
                    if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                        file_path = Path(root) / file
                        
                        # Determine if image has mask based on filename or folder
                        if any(keyword in file.lower() for keyword in ['mask', 'with_mask', 'masked']):
                            target_dir = config.WITH_MASK_DIR
                        elif any(keyword in file.lower() for keyword in ['no_mask', 'without_mask', 'nomask']):
                            target_dir = config.WITHOUT_MASK_DIR
                        else:
                            # Try to determine from folder name
                            if any(keyword in root.lower() for keyword in ['mask', 'with_mask', 'masked']):
                                target_dir = config.WITH_MASK_DIR
                            else:
                                target_dir = config.WITHOUT_MASK_DIR
                        
                        # Move file to appropriate directory
                        target_path = target_dir / file
                        if not target_path.exists():
                            shutil.move(str(file_path), str(target_path))
            
        except Exception as e:
            logger.error(f"Error organizing dataset: {str(e)}")
    
    def _create_sample_dataset(self):
        """Create a sample dataset for testing"""
        try:
            logger.info("Creating sample dataset...")
            
            # Create sample images (placeholder colored rectangles)
            import cv2
            import numpy as np
            
            # Sample with mask images (green rectangles)
            for i in range(50):
                img = np.zeros((224, 224, 3), dtype=np.uint8)
                img[:, :] = [0, 255, 0]  # Green for mask
                
                # Add some noise to make it more realistic
                noise = np.random.randint(0, 50, img.shape, dtype=np.uint8)
                img = cv2.add(img, noise)
                
                cv2.imwrite(str(config.WITH_MASK_DIR / f'sample_mask_{i}.jpg'), img)
            
            # Sample without mask images (red rectangles)
            for i in range(50):
                img = np.zeros((224, 224, 3), dtype=np.uint8)
                img[:, :] = [0, 0, 255]  # Red for no mask
                
                # Add some noise
                noise = np.random.randint(0, 50, img.shape, dtype=np.uint8)
                img = cv2.add(img, noise)
                
                cv2.imwrite(str(config.WITHOUT_MASK_DIR / f'sample_no_mask_{i}.jpg'), img)
            
            logger.info("Sample dataset created successfully")
            
        except Exception as e:
            logger.error(f"Error creating sample dataset: {str(e)}")
    
    def _verify_dataset(self) -> bool:
        """Verify dataset structure and content"""
        try:
            # Check if directories exist
            if not config.WITH_MASK_DIR.exists() or not config.WITHOUT_MASK_DIR.exists():
                return False
            
            # Check if directories have images
            with_mask_count = len(list(config.WITH_MASK_DIR.glob('*.jpg'))) + len(list(config.WITH_MASK_DIR.glob('*.png')))
            without_mask_count = len(list(config.WITHOUT_MASK_DIR.glob('*.jpg'))) + len(list(config.WITHOUT_MASK_DIR.glob('*.png')))
            
            if with_mask_count == 0 or without_mask_count == 0:
                return False
            
            logger.info(f"Dataset verified: {with_mask_count} with mask, {without_mask_count} without mask")
            return True
            
        except Exception as e:
            logger.error(f"Error verifying dataset: {str(e)}")
            return False
    
    def is_dataset_ready(self) -> bool:
        """Check if dataset is ready for training"""
        return self._verify_dataset()
    
    def get_dataset_stats(self) -> Dict[str, Any]:
        """Get dataset statistics"""
        try:
            with_mask_count = len(list(config.WITH_MASK_DIR.glob('*.jpg'))) + len(list(config.WITH_MASK_DIR.glob('*.png')))
            without_mask_count = len(list(config.WITHOUT_MASK_DIR.glob('*.jpg'))) + len(list(config.WITHOUT_MASK_DIR.glob('*.png')))
            
            return {
                'with_mask_images': with_mask_count,
                'without_mask_images': without_mask_count,
                'total_images': with_mask_count + without_mask_count,
                'dataset_ready': self.is_dataset_ready()
            }
            
        except Exception as e:
            logger.error(f"Error getting dataset stats: {str(e)}")
            return {
                'with_mask_images': 0,
                'without_mask_images': 0,
                'total_images': 0,
                'dataset_ready': False
            }