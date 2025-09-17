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

### 1. Clone and Setup
```bash
# The project is already set up in this environment!
# Frontend is running on http://localhost:5173
```

### 2. Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Start the Backend Server
```bash
# Option 1: Use the automated setup script (Recommended)
python run_server.py

# Option 2: Start manually
python app.py
```

### 4. Access the Application
- **Frontend**: http://localhost:5173 (Already running!)
- **Backend API**: http://localhost:5000
- **API Health Check**: http://localhost:5000/api/health

## 🎯 Usage Guide

### Real-time Detection
1. **Allow Camera Access** when prompted
2. **Click "Start Detection"** to begin real-time analysis
3. **View Live Results** with bounding boxes and confidence scores
4. **Monitor Statistics** in the analytics panel

### File Upload Detection
1. **Click "Upload"** button in the header
2. **Drag & Drop** or select video/image files
3. **Click "Process"** to analyze uploaded media
4. **View Results** with detailed detection information

### Model Training
1. **Dataset Auto-Download**: The system automatically downloads training data
2. **Custom Training**: Use the `/api/train` endpoint to train with your data
3. **Model Caching**: Trained models are automatically cached for performance

## 🔧 API Endpoints

### Detection
- `POST /api/detect` - Analyze image for face masks
- `GET /api/health` - System health check
- `GET /api/stats` - System statistics

### Training & Dataset
- `POST /api/train` - Start model training
- `POST /api/download-dataset` - Download training dataset

### Example API Usage
```javascript
// Detect masks in image
const response = await fetch('http://localhost:5000/api/detect', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ image: base64ImageData })
});

const result = await response.json();
console.log(result.detections);
```

## 🧠 CNN Model Architecture

The system uses a sophisticated CNN architecture:

```
MobileNetV2 (Base Model)
    ↓
GlobalAveragePooling2D
    ↓
Dense(256) + ReLU + BatchNorm + Dropout(0.5)
    ↓
Dense(128) + ReLU + BatchNorm + Dropout(0.3)
    ↓
Dense(64) + ReLU + Dropout(0.2)
    ↓
Dense(2) + Softmax (mask/no_mask)
```

### Model Features
- **Transfer Learning** with MobileNetV2 for efficiency
- **Data Augmentation** for robust training
- **Early Stopping** and learning rate scheduling
- **Model Checkpointing** for best weights
- **GPU Acceleration** support

## 📊 Dataset Information

The system automatically downloads and prepares the face mask detection dataset:

- **Total Images**: ~10,000+ images
- **With Mask**: ~5,000 images
- **Without Mask**: ~5,000 images
- **Image Size**: 224x224 pixels
- **Format**: JPG/PNG

### Dataset Sources
1. **Primary**: Kaggle Face Mask Detection Dataset
2. **Backup**: GitHub repository with curated images
3. **Fallback**: Auto-generated sample dataset for testing

## 🎨 UI Design Features

### Cyberpunk Theme
- **Color Palette**: Electric blues, neon greens, dark backgrounds
- **Glassmorphism**: Translucent cards with backdrop blur
- **Particle System**: Animated background with connected nodes
- **Glow Effects**: Subtle lighting and shadow effects

### Interactive Elements
- **Smooth Animations**: CSS transitions and transforms
- **Hover States**: Interactive feedback on all buttons
- **Loading States**: Animated spinners and progress indicators
- **Responsive Design**: Mobile-first approach

## ⚡ Performance Optimizations

### Frontend
- **Component Memoization** with React.memo
- **Lazy Loading** for heavy components
- **Image Optimization** with proper formats
- **Bundle Splitting** with Vite

### Backend
- **Model Caching** for faster inference
- **Image Preprocessing** optimization
- **Batch Processing** support
- **GPU Acceleration** when available

## 🔒 Security Features

- **Input Validation** for all API endpoints
- **Error Handling** with proper status codes
- **CORS Configuration** for cross-origin requests
- **File Type Validation** for uploads

## 🐛 Troubleshooting

### Common Issues

1. **Camera Access Denied**
   - Check browser permissions
   - Ensure HTTPS in production
   - Try different browsers

2. **Backend Connection Failed**
   - Verify Python server is running
   - Check port 5000 availability
   - Review firewall settings

3. **Model Loading Errors**
   - Ensure TensorFlow is properly installed
   - Check GPU drivers if using GPU
   - Verify model file integrity

4. **Dataset Download Issues**
   - Check internet connection
   - Verify disk space availability
   - Try manual dataset preparation

## 🚀 Deployment

### Frontend Deployment
```bash
npm run build
# Deploy dist/ folder to your hosting service
```

### Backend Deployment
```bash
# Using Docker (recommended)
docker build -t mask-detection-api .
docker run -p 5000:5000 mask-detection-api

# Or using cloud services like Heroku, AWS, etc.
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **MediaPipe** for face detection
- **TensorFlow** for CNN implementation
- **React** and **Tailwind CSS** for the frontend
- **Kaggle** for the training dataset

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the API documentation

---

**Built with ❤️ for the future of AI-powered safety systems**