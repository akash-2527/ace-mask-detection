import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
import matplotlib.pyplot as plt
import os
import logging
from pathlib import Path
import config

logger = logging.getLogger(__name__)

class MaskCNNTrainer:
    """CNN model trainer for face mask detection"""
    
    def __init__(self):
        self.input_shape = config.INPUT_SHAPE
        self.batch_size = config.BATCH_SIZE
        self.epochs = config.EPOCHS
        self.learning_rate = config.LEARNING_RATE
        
        # Set up GPU if available
        self._setup_gpu()
        
    def _setup_gpu(self):
        """Configure GPU settings"""
        try:
            gpus = tf.config.experimental.list_physical_devices('GPU')
            if gpus:
                for gpu in gpus:
                    tf.config.experimental.set_memory_growth(gpu, True)
                logger.info(f"GPU available: {len(gpus)} device(s)")
            else:
                logger.info("No GPU available, using CPU")
        except Exception as e:
            logger.warning(f"Error setting up GPU: {str(e)}")
    
    def create_model(self):
        """Create CNN architecture for mask detection"""
        try:
            # Use MobileNetV2 as base model for efficiency
            base_model = MobileNetV2(
                input_shape=self.input_shape,
                include_top=False,
                weights='imagenet'
            )
            
            # Freeze base model initially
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
                optimizer=tf.keras.optimizers.Adam(learning_rate=self.learning_rate),
                loss='categorical_crossentropy',
                metrics=['accuracy', 'precision', 'recall']
            )
            
            logger.info("Model created successfully")
            return model
            
        except Exception as e:
            logger.error(f"Error creating model: {str(e)}")
            raise
    
    def prepare_data_generators(self, dataset_path: str):
        """Prepare data generators with augmentation"""
        try:
            # Data augmentation for training
            train_datagen = ImageDataGenerator(
                rescale=1./255,
                rotation_range=20,
                width_shift_range=0.2,
                height_shift_range=0.2,
                horizontal_flip=True,
                zoom_range=0.2,
                shear_range=0.2,
                brightness_range=[0.8, 1.2],
                fill_mode='nearest',
                validation_split=0.2
            )
            
            # Validation data (no augmentation)
            val_datagen = ImageDataGenerator(
                rescale=1./255,
                validation_split=0.2
            )
            
            # Training generator
            train_generator = train_datagen.flow_from_directory(
                dataset_path,
                target_size=self.input_shape[:2],
                batch_size=self.batch_size,
                class_mode='categorical',
                subset='training',
                shuffle=True
            )
            
            # Validation generator
            validation_generator = val_datagen.flow_from_directory(
                dataset_path,
                target_size=self.input_shape[:2],
                batch_size=self.batch_size,
                class_mode='categorical',
                subset='validation',
                shuffle=False
            )
            
            logger.info(f"Training samples: {train_generator.samples}")
            logger.info(f"Validation samples: {validation_generator.samples}")
            logger.info(f"Classes: {train_generator.class_indices}")
            
            return train_generator, validation_generator
            
        except Exception as e:
            logger.error(f"Error preparing data generators: {str(e)}")
            raise
    
    def create_callbacks(self):
        """Create training callbacks"""
        try:
            callbacks = [
                EarlyStopping(
                    monitor='val_accuracy',
                    patience=5,
                    restore_best_weights=True,
                    verbose=1
                ),
                ModelCheckpoint(
                    str(config.MASK_MODEL_PATH),
                    monitor='val_accuracy',
                    save_best_only=True,
                    verbose=1
                ),
                ReduceLROnPlateau(
                    monitor='val_loss',
                    factor=0.5,
                    patience=3,
                    min_lr=1e-7,
                    verbose=1
                )
            ]
            
            return callbacks
            
        except Exception as e:
            logger.error(f"Error creating callbacks: {str(e)}")
            return []
    
    def train(self, dataset_path: str):
        """Train the mask detection model"""
        try:
            logger.info("Starting model training...")
            
            # Prepare data
            train_gen, val_gen = self.prepare_data_generators(dataset_path)
            
            # Create model
            model = self.create_model()
            
            # Create callbacks
            callbacks = self.create_callbacks()
            
            # Train model
            history = model.fit(
                train_gen,
                epochs=self.epochs,
                validation_data=val_gen,
                callbacks=callbacks,
                verbose=1
            )
            
            # Fine-tune model (unfreeze some layers)
            logger.info("Starting fine-tuning...")
            self._fine_tune_model(model, train_gen, val_gen, history)
            
            # Save final model
            model.save(str(config.MASK_MODEL_PATH))
            logger.info(f"Model saved to {config.MASK_MODEL_PATH}")
            
            # Plot training history
            self._plot_training_history(history)
            
            # Evaluate model
            self._evaluate_model(model, val_gen)
            
            return model, history
            
        except Exception as e:
            logger.error(f"Error during training: {str(e)}")
            raise
    
    def _fine_tune_model(self, model, train_gen, val_gen, initial_history):
        """Fine-tune the model by unfreezing some layers"""
        try:
            # Unfreeze the top layers of the base model
            base_model = model.layers[0]
            base_model.trainable = True
            
            # Fine-tune from this layer onwards
            fine_tune_at = 100
            
            # Freeze all the layers before fine_tune_at
            for layer in base_model.layers[:fine_tune_at]:
                layer.trainable = False
            
            # Use a lower learning rate for fine-tuning
            model.compile(
                optimizer=tf.keras.optimizers.Adam(learning_rate=self.learning_rate/10),
                loss='categorical_crossentropy',
                metrics=['accuracy', 'precision', 'recall']
            )
            
            # Continue training
            fine_tune_epochs = 10
            total_epochs = initial_history.epoch[-1] + fine_tune_epochs
            
            history_fine = model.fit(
                train_gen,
                epochs=total_epochs,
                initial_epoch=initial_history.epoch[-1],
                validation_data=val_gen,
                callbacks=self.create_callbacks()
            )
            
            logger.info("Fine-tuning completed")
            
        except Exception as e:
            logger.error(f"Error during fine-tuning: {str(e)}")
    
    def _plot_training_history(self, history):
        """Plot training history"""
        try:
            plt.figure(figsize=(12, 4))
            
            # Plot accuracy
            plt.subplot(1, 2, 1)
            plt.plot(history.history['accuracy'], label='Training Accuracy')
            plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
            plt.title('Model Accuracy')
            plt.xlabel('Epoch')
            plt.ylabel('Accuracy')
            plt.legend()
            
            # Plot loss
            plt.subplot(1, 2, 2)
            plt.plot(history.history['loss'], label='Training Loss')
            plt.plot(history.history['val_loss'], label='Validation Loss')
            plt.title('Model Loss')
            plt.xlabel('Epoch')
            plt.ylabel('Loss')
            plt.legend()
            
            plt.tight_layout()
            plt.savefig(str(config.MODELS_DIR / 'training_history.png'))
            plt.close()
            
            logger.info("Training history plot saved")
            
        except Exception as e:
            logger.error(f"Error plotting training history: {str(e)}")
    
    def _evaluate_model(self, model, val_gen):
        """Evaluate the trained model"""
        try:
            # Evaluate on validation set
            val_loss, val_accuracy, val_precision, val_recall = model.evaluate(val_gen, verbose=0)
            
            # Calculate F1 score
            f1_score = 2 * (val_precision * val_recall) / (val_precision + val_recall)
            
            logger.info(f"Validation Results:")
            logger.info(f"  Loss: {val_loss:.4f}")
            logger.info(f"  Accuracy: {val_accuracy:.4f}")
            logger.info(f"  Precision: {val_precision:.4f}")
            logger.info(f"  Recall: {val_recall:.4f}")
            logger.info(f"  F1 Score: {f1_score:.4f}")
            
            # Save evaluation results
            eval_results = {
                'val_loss': float(val_loss),
                'val_accuracy': float(val_accuracy),
                'val_precision': float(val_precision),
                'val_recall': float(val_recall),
                'f1_score': float(f1_score)
            }
            
            import json
            with open(config.MODELS_DIR / 'evaluation_results.json', 'w') as f:
                json.dump(eval_results, f, indent=2)
            
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")

# Usage example
if __name__ == "__main__":
    trainer = MaskCNNTrainer()
    model, history = trainer.train(str(config.DATASET_DIR))