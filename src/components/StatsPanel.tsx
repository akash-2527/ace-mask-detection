import React from 'react';
import { Activity, Shield, AlertTriangle, Clock, TrendingUp } from 'lucide-react';

interface StatsPanelProps {
  stats: {
    totalDetections: number;
    maskDetections: number;
    noMaskDetections: number;
    avgConfidence: number;
    sessionTime: number;
  };
  isDetecting: boolean;
}

const StatsPanel: React.FC<StatsPanelProps> = ({ stats, isDetecting }) => {
  const maskPercentage = stats.totalDetections > 0 
    ? (stats.maskDetections / stats.totalDetections) * 100 
    : 0;

  const formatTime = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl p-6 shadow-2xl">
      <div className="flex items-center space-x-2 mb-6">
        <Activity className="w-5 h-5 text-cyan-400" />
        <h2 className="text-xl font-semibold text-white">Detection Analytics</h2>
      </div>

      <div className="space-y-6">
        {/* Session Status */}
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Session Status</span>
          <div className={`flex items-center space-x-2 ${isDetecting ? 'text-green-400' : 'text-gray-400'}`}>
            <div className={`w-2 h-2 rounded-full ${isDetecting ? 'bg-green-400 animate-pulse' : 'bg-gray-400'}`}></div>
            <span className="text-sm font-medium">{isDetecting ? 'Active' : 'Inactive'}</span>
          </div>
        </div>

        {/* Session Time */}
        <div className="flex items-center justify-between">
          <span className="text-gray-400 flex items-center space-x-2">
            <Clock className="w-4 h-4" />
            <span>Session Time</span>
          </span>
          <span className="text-white font-mono text-lg">{formatTime(stats.sessionTime)}</span>
        </div>

        {/* Total Detections */}
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Total Detections</span>
          <span className="text-white text-xl font-bold">{stats.totalDetections}</span>
        </div>

        {/* Mask Detections */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-gray-400 flex items-center space-x-2">
              <Shield className="w-4 h-4 text-green-400" />
              <span>With Mask</span>
            </span>
            <div className="text-right">
              <span className="text-green-400 font-bold">{stats.maskDetections}</span>
              <span className="text-gray-400 text-sm ml-2">({maskPercentage.toFixed(1)}%)</span>
            </div>
          </div>
          <div className="w-full h-2 bg-gray-700 rounded-full overflow-hidden">
            <div 
              className="h-full bg-gradient-to-r from-green-400 to-emerald-500 transition-all duration-500"
              style={{ width: `${maskPercentage}%` }}
            ></div>
          </div>
        </div>

        {/* No Mask Detections */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-gray-400 flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-red-400" />
              <span>Without Mask</span>
            </span>
            <div className="text-right">
              <span className="text-red-400 font-bold">{stats.noMaskDetections}</span>
              <span className="text-gray-400 text-sm ml-2">({(100 - maskPercentage).toFixed(1)}%)</span>
            </div>
          </div>
          <div className="w-full h-2 bg-gray-700 rounded-full overflow-hidden">
            <div 
              className="h-full bg-gradient-to-r from-red-400 to-pink-500 transition-all duration-500"
              style={{ width: `${100 - maskPercentage}%` }}
            ></div>
          </div>
        </div>

        {/* Average Confidence */}
        <div className="flex items-center justify-between">
          <span className="text-gray-400 flex items-center space-x-2">
            <TrendingUp className="w-4 h-4" />
            <span>Avg Confidence</span>
          </span>
          <div className="text-right">
            <span className="text-white font-mono text-lg">
              {stats.totalDetections > 0 ? (stats.avgConfidence * 100).toFixed(1) : '0.0'}%
            </span>
          </div>
        </div>

        {/* Confidence Bar */}
        <div className="w-full h-2 bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-cyan-400 to-blue-500 transition-all duration-500"
            style={{ width: `${stats.totalDetections > 0 ? stats.avgConfidence * 100 : 0}%` }}
          ></div>
        </div>
      </div>
    </div>
  );
};

export default StatsPanel;