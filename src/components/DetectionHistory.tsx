import React from 'react';
import { History, Shield, AlertTriangle, Clock } from 'lucide-react';
import type { DetectionResult } from '../App';

interface DetectionHistoryProps {
  history: DetectionResult[];
}

const DetectionHistory: React.FC<DetectionHistoryProps> = ({ history }) => {
  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('en-US', { 
      hour12: false,
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  };

  return (
    <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl p-6 shadow-2xl">
      <div className="flex items-center space-x-2 mb-6">
        <History className="w-5 h-5 text-cyan-400" />
        <h2 className="text-xl font-semibold text-white">Detection History</h2>
        {history.length > 0 && (
          <span className="text-gray-400 text-sm">({history.length})</span>
        )}
      </div>

      {history.length === 0 ? (
        <div className="text-center py-8">
          <Clock className="w-12 h-12 text-gray-500 mx-auto mb-4" />
          <p className="text-gray-400">No detections yet</p>
          <p className="text-gray-500 text-sm">Start detection to see results</p>
        </div>
      ) : (
        <div className="space-y-3 max-h-96 overflow-y-auto custom-scrollbar">
          {history.map((detection, index) => (
            <div
              key={detection.id}
              className={`p-4 rounded-xl border transition-all duration-300 hover:scale-105 ${
                detection.hasMask
                  ? 'bg-green-500/10 border-green-500/30 hover:bg-green-500/20'
                  : 'bg-red-500/10 border-red-500/30 hover:bg-red-500/20'
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  {detection.hasMask ? (
                    <Shield className="w-5 h-5 text-green-400" />
                  ) : (
                    <AlertTriangle className="w-5 h-5 text-red-400" />
                  )}
                  <div>
                    <p className={`font-medium ${detection.hasMask ? 'text-green-400' : 'text-red-400'}`}>
                      {detection.hasMask ? 'Mask Detected' : 'No Mask'}
                    </p>
                    <p className="text-gray-400 text-xs">
                      {formatTime(detection.timestamp)}
                    </p>
                  </div>
                </div>
                
                <div className="text-right">
                  <div className={`text-sm font-mono ${detection.hasMask ? 'text-green-400' : 'text-red-400'}`}>
                    {(detection.confidence * 100).toFixed(1)}%
                  </div>
                  <div className="w-16 h-1 bg-gray-700 rounded-full overflow-hidden mt-1">
                    <div 
                      className={`h-full transition-all duration-300 ${
                        detection.hasMask ? 'bg-green-400' : 'bg-red-400'
                      }`}
                      style={{ width: `${detection.confidence * 100}%` }}
                    ></div>
                  </div>
                </div>
              </div>
              
              {index === 0 && (
                <div className="absolute -top-1 -right-1">
                  <div className="w-3 h-3 bg-cyan-400 rounded-full animate-pulse"></div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default DetectionHistory;