# 🚀 Futuristic Face Mask Detection System

A cutting-edge, production-ready face mask detection system with a stunning cyberpunk-themed UI and advanced CNN backend. This project combines React frontend with Python CNN backend for real-time face mask detection.

![Face Mask Detection Demo](https://via.placeholder.com/800x400/1a1a2e/16213e?text=Futuristic+Face+Mask+Detection+System)

## ✨ Features

### 🎨 Frontend (React)
- **Futuristic Cyberpunk UI** with glassmorphism effects
- **Real-time Camera Feed** with live detection overlays
- **Interactive Particle Background** animation system
- **Live Analytics Dashboard** with detection statistics
- **Detection History** with confidence scores
- **File Upload System** for video/image processing
- **Responsive Design** optimized for all devices
- **Audio Alerts** and visual feedback system

### 🧠 Backend (Python + CNN)
- **Advanced CNN Model** using MobileNetV2 architecture
- **Real-time Face Detection** using MediaPipe
- **Model Caching System** for optimal performance
- **Automatic Dataset Download** from Kaggle
- **Custom Model Training** with data augmentation
- **RESTful API** with comprehensive endpoints
- **GPU Support** for accelerated inference
- **Model Performance Analytics**

## 🏗️ Project Structure

```
face-mask-detection/
├── 📁 src/                          # React Frontend
│   ├── 📁 components/
│   │   ├── CameraFeed.tsx           # Camera component with detection
│   │   ├── StatsPanel.tsx           # Analytics dashboard
│   │   ├── DetectionHistory.tsx     # Detection history
│   │   ├── ParticleBackground.tsx   # Animated background
│   │   └── UploadModal.tsx          # File upload interface
│   ├── App.tsx                      # Main application
│   ├── index.css                    # Styling with Tailwind
│   └── main.tsx                     # Application entry point
│
├── 📁 backend/                      # Python Backend
│   ├── 📁 models/
│   │   ├── face_detector.py         # MediaPipe face detection
│   │   └── mask_classifier.py       # CNN mask classification
│   ├── 📁 utils/
│   │   ├── model_cache.py           # Model caching system
│   │   └── image_processor.py       # Image preprocessing
│   ├── 📁 training/
│   │   ├── train_model.py           # CNN model trainer
│   │   └── dataset_downloader.py    # Automatic dataset setup
│   ├── 📁 dataset/                  # Training dataset
│   │   ├── with_mask/               # Images with masks
│   │   └── without_mask/            # Images without masks
│   ├── app.py                       # Flask API server
│   ├── config.py                    # Configuration settings
│   ├── requirements.txt             # Python dependencies
│   └── run_server.py                # Server startup script
│
├── package.json                     # Node.js dependencies
├── tailwind.config.js               # Tailwind CSS configuration
├── vite.config.ts                   # Vite configuration
└── README.md                        # This file
```

## 🚀 Quick Start Guide

### Prerequisites
- **Node.js** (v16 or higher)
- **Python** (3.8 or higher)
- **Webcam** for real-time detection
