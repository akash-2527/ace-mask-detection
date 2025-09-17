import React, { useState, useRef, useEffect, useCallback } from 'react';
import { Camera, Play, Pause, Upload, Download, Shield, AlertTriangle, CheckCircle, Activity } from 'lucide-react';
import CameraFeed from './components/CameraFeed';
import StatsPanel from './components/StatsPanel';
import DetectionHistory from './components/DetectionHistory';
import ParticleBackground from './components/ParticleBackground';
import UploadModal from './components/UploadModal';

export interface DetectionResult {
  id: string;
  timestamp: Date;
  hasMask: boolean;
  confidence: number;
  boundingBox?: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
}

function App() {
  const [isDetecting, setIsDetecting] = useState(false);
  const [currentDetection, setCurrentDetection] = useState<DetectionResult | null>(null);
  const [detectionHistory, setDetectionHistory] = useState<DetectionResult[]>([]);
  const [stats, setStats] = useState({
    totalDetections: 0,
    maskDetections: 0,
    noMaskDetections: 0,
    avgConfidence: 0,
    sessionTime: 0
  });
  const [showUploadModal, setShowUploadModal] = useState(false);
  const sessionStartTime = useRef<Date | null>(null);
  const [backendStatus, setBackendStatus] = useState<'connected' | 'disconnected' | 'checking'>('checking');

  // Check backend status
  useEffect(() => {
    const checkBackend = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/health');
        if (response.ok) {
          setBackendStatus('connected');
        } else {
          setBackendStatus('disconnected');
        }
      } catch {
        setBackendStatus('disconnected');
      }
    };

    checkBackend();
    const interval = setInterval(checkBackend, 10000); // Check every 10 seconds
    return () => clearInterval(interval);
  }, []);
  const updateStats = useCallback(() => {
    if (detectionHistory.length === 0) return;

    const maskCount = detectionHistory.filter(d => d.hasMask).length;
    const noMaskCount = detectionHistory.length - maskCount;
    const avgConf = detectionHistory.reduce((sum, d) => sum + d.confidence, 0) / detectionHistory.length;

    setStats({
      totalDetections: detectionHistory.length,
      maskDetections: maskCount,
      noMaskDetections: noMaskCount,
      avgConfidence: avgConf,
      sessionTime: sessionStartTime.current ? 
        Math.floor((Date.now() - sessionStartTime.current.getTime()) / 1000) : 0
    });
  }, [detectionHistory]);

  useEffect(() => {
    updateStats();
  }, [detectionHistory, updateStats]);

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (isDetecting && sessionStartTime.current) {
      interval = setInterval(updateStats, 1000);
    }
    return () => clearInterval(interval);
  }, [isDetecting, updateStats]);

  const handleStartDetection = () => {
    if (backendStatus !== 'connected') {
      alert('⚠️ Backend server is not running!\n\nPlease start the Python server:\ncd backend && python run_server.py');
      return;
    }
    setIsDetecting(true);
    if (!sessionStartTime.current) {
      sessionStartTime.current = new Date();
    }
  };

  const handleStopDetection = () => {
    setIsDetecting(false);
  };

  const handleNewDetection = (result: DetectionResult) => {
    setCurrentDetection(result);
    setDetectionHistory(prev => [result, ...prev.slice(0, 99)]); // Keep last 100 results
  };

  const exportResults = () => {
    const dataStr = JSON.stringify(detectionHistory, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `mask_detection_results_${new Date().toISOString()}.json`;
    link.click();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-purple-900 relative overflow-hidden">
      <ParticleBackground />
      
      {/* Backend Status Banner */}
      {backendStatus === 'disconnected' && (
        <div className="fixed top-0 left-0 right-0 bg-red-500/90 backdrop-blur-sm text-white text-center py-2 z-50">
          <span className="text-sm">
            ⚠️ Backend server offline - Start with: <code className="bg-black/20 px-2 py-1 rounded">cd backend && python run_server.py</code>
          </span>
        </div>
      )}

      {/* Header */}
      <header className={`relative z-10 p-6 ${backendStatus === 'disconnected' ? 'pt-16' : ''}`}>
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="p-2 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-500 shadow-lg">
                <Shield className="w-8 h-8 text-white" />
              </div>
              <div>
                <h1 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
                  MaskGuard AI
                </h1>
                <p className="text-gray-400 text-sm">Advanced Face Mask Detection System</p>
                <div className="flex items-center space-x-2 mt-1">
                  <div className={`w-2 h-2 rounded-full ${
                    backendStatus === 'connected' ? 'bg-green-400' : 
                    backendStatus === 'disconnected' ? 'bg-red-400' : 'bg-yellow-400'
                  }`}></div>
                  <span className="text-xs text-gray-500">
                    {backendStatus === 'connected' ? 'AI Online' : 
                     backendStatus === 'disconnected' ? 'AI Offline' : 'Checking...'}
                  </span>
                </div>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setShowUploadModal(true)}
                className="flex items-center space-x-2 px-4 py-2 bg-white/10 backdrop-blur-sm border border-white/20 rounded-lg hover:bg-white/20 transition-all duration-300 text-white"
              >
                <Upload className="w-4 h-4" />
                <span>Upload</span>
              </button>
              
              <button
                onClick={exportResults}
                disabled={detectionHistory.length === 0}
                className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-green-500 to-emerald-500 rounded-lg hover:from-green-600 hover:to-emerald-600 transition-all duration-300 text-white disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Download className="w-4 h-4" />
                <span>Export</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10 p-6">
        <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* Camera Feed Section */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl p-6 shadow-2xl">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-semibold text-white flex items-center space-x-2">
                  <Camera className="w-5 h-5" />
                  <span>Live Detection</span>
                </h2>
                
                <div className="flex items-center space-x-3">
                  <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-sm ${
                    isDetecting 
                      ? 'bg-red-500/20 text-red-400 border border-red-500/30' 
                      : 'bg-gray-500/20 text-gray-400 border border-gray-500/30'
                  }`}>
                    <div className={`w-2 h-2 rounded-full ${isDetecting ? 'bg-red-400 animate-pulse' : 'bg-gray-400'}`}></div>
                    <span>{isDetecting ? 'LIVE' : 'OFFLINE'}</span>
                  </div>
                  
                  <button
                    onClick={isDetecting ? handleStopDetection : handleStartDetection}
                    disabled={backendStatus !== 'connected'}
                    className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed ${
                      isDetecting
                        ? 'bg-red-500 hover:bg-red-600 text-white'
                        : 'bg-gradient-to-r from-cyan-500 to-blue-500 hover:from-cyan-600 hover:to-blue-600 text-white'
                    }`}
                  >
                    {isDetecting ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                    <span>{isDetecting ? 'Stop' : 'Start'}</span>
                  </button>
                </div>
              </div>
              
              <CameraFeed 
                isDetecting={isDetecting}
                onDetection={handleNewDetection}
                currentDetection={currentDetection}
              />
              
              {/* Current Detection Display */}
              {currentDetection && (
                <div className="mt-6 p-4 bg-white/10 backdrop-blur-sm border border-white/20 rounded-xl">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      {currentDetection.hasMask ? (
                        <CheckCircle className="w-6 h-6 text-green-400" />
                      ) : (
                        <AlertTriangle className="w-6 h-6 text-red-400" />
                      )}
                      <div>
                        <p className={`font-semibold ${currentDetection.hasMask ? 'text-green-400' : 'text-red-400'}`}>
                          {currentDetection.hasMask ? 'Mask Detected' : 'No Mask Detected'}
                        </p>
                        <p className="text-gray-400 text-sm">
                          Confidence: {(currentDetection.confidence * 100).toFixed(1)}%
                        </p>
                      </div>
                    </div>
                    
                    <div className="text-right">
                      <p className="text-white text-lg font-mono">
                        {(currentDetection.confidence * 100).toFixed(1)}%
                      </p>
                      <div className="w-20 h-2 bg-gray-700 rounded-full overflow-hidden">
                        <div 
                          className={`h-full transition-all duration-300 ${
                            currentDetection.hasMask ? 'bg-green-400' : 'bg-red-400'
                          }`}
                          style={{ width: `${currentDetection.confidence * 100}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Stats and History Panel */}
          <div className="space-y-6">
            <StatsPanel stats={stats} isDetecting={isDetecting} />
            <DetectionHistory history={detectionHistory} />
          </div>
        </div>
      </main>

      {showUploadModal && (
        <UploadModal onClose={() => setShowUploadModal(false)} />
      )}
    </div>
  );
}

export default App;