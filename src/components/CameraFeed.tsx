import React, { useRef, useEffect, useState, useCallback } from 'react';
import { Camera, AlertCircle } from 'lucide-react';
import type { DetectionResult } from '../App';

interface CameraFeedProps {
  isDetecting: boolean;
  onDetection: (result: DetectionResult) => void;
  currentDetection: DetectionResult | null;
}

const CameraFeed: React.FC<CameraFeedProps> = ({ isDetecting, onDetection, currentDetection }) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [backendConnected, setBackendConnected] = useState(false);
  const detectionInterval = useRef<NodeJS.Timeout | null>(null);
  const lastDetectionTime = useRef<number>(0);

  // Check backend connection on component mount
  useEffect(() => {
    const checkBackendConnection = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/health');
        if (response.ok) {
          setBackendConnected(true);
          console.log('✅ Backend connected successfully');
        } else {
          setBackendConnected(false);
          console.error('❌ Backend health check failed');
        }
      } catch (error) {
        setBackendConnected(false);
        console.error('❌ Backend connection failed:', error);
      }
    };

    checkBackendConnection();
    // Check connection every 30 seconds
    const connectionCheck = setInterval(checkBackendConnection, 30000);
    
    return () => clearInterval(connectionCheck);
  }, []);
  const startCamera = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: { ideal: 640 },  // Reduced resolution for better performance
          height: { ideal: 480 },
          facingMode: 'user'
        } 
      });
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setHasPermission(true);
        setError(null);
        console.log('📹 Camera started successfully');
      }
    } catch (err) {
      setHasPermission(false);
      setError('Failed to access camera. Please check permissions.');
      console.error('Camera access error:', err);
    }
  }, []);

  const stopCamera = useCallback(() => {
    if (videoRef.current?.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach(track => track.stop());
      videoRef.current.srcObject = null;
      console.log('📹 Camera stopped');
    }
  }, []);

  // Real face mask detection with backend API
  const detectMask = useCallback(async () => {
    if (!videoRef.current || !canvasRef.current || isProcessing || !backendConnected) return;

    // Throttle detection to prevent overload
    const now = Date.now();
    if (now - lastDetectionTime.current < 1000) return; // Minimum 1 second between detections
    
    setIsProcessing(true);
    lastDetectionTime.current = now;

    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');

    if (!ctx) return;

    // Draw current frame to canvas
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);

    // Get image data for processing with compression
    const imageData = canvas.toDataURL('image/jpeg', 0.8); // Compress for faster upload

    try {
      console.log('🔍 Sending detection request...');
      const response = await fetch('http://localhost:5000/api/detect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image: imageData }),
        signal: AbortSignal.timeout(5000) // 5 second timeout
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const result = await response.json();
      console.log('📊 Detection result:', result);
      
      if (result.success && result.detections.length > 0) {
        // Process the most confident detection
        const detection = result.detections[0];
        const detectionResult: DetectionResult = {
          id: Date.now().toString(),
          timestamp: new Date(),
          hasMask: detection.has_mask,
          confidence: detection.confidence,
          boundingBox: {
            x: detection.bbox.x || 0,
            y: detection.bbox.y || 0,
            width: detection.bbox.width,
            height: detection.bbox.height
          }
        };
        
        onDetection(detectionResult);
        
        // Draw bounding box
        if (detectionResult.boundingBox) {
          const { x, y, width, height } = detectionResult.boundingBox;
          ctx.strokeStyle = detectionResult.hasMask ? '#10B981' : '#EF4444';
          ctx.lineWidth = 3;
          ctx.strokeRect(x, y, width, height);
        
          // Draw label
          const label = `${detectionResult.hasMask ? 'Mask' : 'No Mask'} (${(detectionResult.confidence * 100).toFixed(1)}%)`;
          ctx.fillStyle = detectionResult.hasMask ? '#10B981' : '#EF4444';
          ctx.fillRect(x, y - 30, ctx.measureText(label).width + 20, 25);
          ctx.fillStyle = 'white';
          ctx.font = '14px Arial';
          ctx.fillText(label, x + 10, y - 10);
        }
      } else {
        console.log('👤 No faces detected in frame');
        // Clear any previous bounding boxes
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(video, 0, 0);
      }
    } catch (err) {
      console.error('❌ Detection API error:', err);
      setBackendConnected(false);
      
      // Show error in UI
      if (err instanceof Error && err.name === 'AbortError') {
        setError('Detection timeout - please check your connection');
      } else {
        setError('Backend connection failed - please start the Python server');
      }
    } finally {
      setIsProcessing(false);
    }
  }, [onDetection, isProcessing, backendConnected]);

  useEffect(() => {
    startCamera();
    return () => {
      stopCamera();
      if (detectionInterval.current) {
        clearInterval(detectionInterval.current);
      }
    };
  }, [startCamera, stopCamera]);

  useEffect(() => {
    if (isDetecting && hasPermission && backendConnected) {
      detectionInterval.current = setInterval(detectMask, 1500); // Detect every 1.5 seconds for better performance
    } else if (detectionInterval.current) {
      clearInterval(detectionInterval.current);
      detectionInterval.current = null;
    }

    return () => {
      if (detectionInterval.current) {
        clearInterval(detectionInterval.current);
      }
    };
  }, [isDetecting, hasPermission, backendConnected, detectMask]);

  if (hasPermission === false || error) {
    return (
      <div className="aspect-video bg-gray-800/50 backdrop-blur-sm border-2 border-dashed border-gray-600 rounded-xl flex flex-col items-center justify-center space-y-4">
        <AlertCircle className="w-16 h-16 text-red-400" />
        <div className="text-center">
          <h3 className="text-lg font-semibold text-white mb-2">Camera Access Required</h3>
          <p className="text-gray-400 max-w-sm">
            {error || 'Please allow camera access to use face mask detection.'}
          </p>
          {!backendConnected && (
            <p className="text-red-400 text-sm mt-2">
              ⚠️ Backend server not running. Please start: python backend/run_server.py
            </p>
          )}
          <button
            onClick={startCamera}
            className="mt-4 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg transition-colors"
          >
            Retry Camera Access
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="relative">
      <div className="aspect-video bg-black rounded-xl overflow-hidden relative">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          muted
          className="w-full h-full object-cover"
        />
        
        <canvas
          ref={canvasRef}
          className="absolute inset-0 w-full h-full object-cover"
          style={{ display: isDetecting ? 'block' : 'none' }}
        />

        {/* Camera indicator */}
        <div className="absolute top-4 left-4">
          <div className="flex items-center space-x-2 px-3 py-1 bg-black/50 backdrop-blur-sm rounded-full">
            <Camera className="w-4 h-4 text-white" />
            <span className="text-white text-sm">Live Feed</span>
            {backendConnected && (
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            )}
          </div>
        </div>

        {/* Backend status indicator */}
        <div className="absolute top-4 right-4">
          <div className={`flex items-center space-x-2 px-3 py-1 backdrop-blur-sm rounded-full ${
            backendConnected ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
          }`}>
            <div className={`w-2 h-2 rounded-full ${
              backendConnected ? 'bg-green-400' : 'bg-red-400'
            }`}></div>
            <span className="text-xs">
              {backendConnected ? 'AI Connected' : 'AI Offline'}
            </span>
          </div>
        </div>
        {/* Detection overlay */}
        {isDetecting && (
          <div className="absolute inset-0 border-2 border-cyan-400/50 rounded-xl animate-pulse">
            <div className="absolute bottom-2 left-2 px-2 py-1 bg-cyan-500/80 backdrop-blur-sm rounded text-white text-xs">
              {isProcessing ? 'Analyzing...' : 'Monitoring...'}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default CameraFeed;