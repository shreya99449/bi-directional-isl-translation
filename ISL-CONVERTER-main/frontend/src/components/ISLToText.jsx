import React, { useState, useRef, useEffect } from 'react';
import { Camera, CameraOff, Play, Square, RefreshCw } from 'lucide-react';
import { Button } from './ui/button';
import { Card, CardContent } from './ui/card';
import { recognizeSign, captureFrameAsBase64 } from '../services/islApi';

// Generate simple UUID
const generateUUID = () => {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
};

const ISLToText = () => {
  const [isStreaming, setIsStreaming] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [recognizedText, setRecognizedText] = useState('');
  const [currentSign, setCurrentSign] = useState('');
  const [sessionId] = useState(() => generateUUID());
  const [isProcessing, setIsProcessing] = useState(false);
  const [demoMode, setDemoMode] = useState(false);
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const recognitionIntervalRef = useRef(null);

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
      if (recognitionIntervalRef.current) {
        clearInterval(recognitionIntervalRef.current);
      }
    };
  }, []);

  const startCamera = async () => {
    try {
      // Check if getUserMedia is supported
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert('Camera access is not supported in this browser. Please use a modern browser like Chrome, Firefox, or Safari.');
        return;
      }

      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: { ideal: 1280 },
          height: { ideal: 720 },
          facingMode: 'user'
        } 
      });
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        streamRef.current = stream;
        setIsStreaming(true);
      }
    } catch (err) {
      console.error('Error accessing camera:', err);
      
      let errorMessage = 'Unable to access camera. ';
      
      if (err.name === 'NotFoundError' || err.name === 'DevicesNotFoundError') {
        errorMessage += 'No camera device found. Please connect a camera and try again.';
      } else if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
        errorMessage += 'Camera permission denied. Please allow camera access in your browser settings.';
      } else if (err.name === 'NotReadableError' || err.name === 'TrackStartError') {
        errorMessage += 'Camera is already in use by another application. Please close other apps using the camera.';
      } else if (err.name === 'OverconstrainedError') {
        errorMessage += 'Camera does not support the requested settings. Trying with default settings...';
        
        // Try again with basic settings
        try {
          const basicStream = await navigator.mediaDevices.getUserMedia({ video: true });
          if (videoRef.current) {
            videoRef.current.srcObject = basicStream;
            streamRef.current = basicStream;
            setIsStreaming(true);
          }
          return;
        } catch (retryErr) {
          errorMessage = 'Unable to access camera with any settings.';
        }
      } else {
        errorMessage += err.message || 'Unknown error occurred.';
      }
      
      alert(errorMessage);
    }
  };

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setIsStreaming(false);
    stopRecording();
  };

  const performRecognition = async () => {
    if (!videoRef.current || isProcessing) return;
    
    try {
      setIsProcessing(true);
      
      // Capture frame from video
      const imageBase64 = captureFrameAsBase64(videoRef.current);
      
      // Send to backend for recognition
      const result = await recognizeSign(imageBase64, sessionId);
      
      setCurrentSign(result.recognized_text);
      setRecognizedText(prev => prev ? `${prev} ${result.recognized_text}` : result.recognized_text);
      
    } catch (error) {
      console.error('Recognition error:', error);
    } finally {
      setIsProcessing(false);
    }
  };

  const startRecording = () => {
    setIsRecording(true);
    setRecognizedText('');
    setCurrentSign('');
    
    // Perform ISL recognition every 2 seconds
    recognitionIntervalRef.current = setInterval(() => {
      performRecognition();
    }, 2000);
  };

  const stopRecording = () => {
    setIsRecording(false);
    setCurrentSign('');
    if (recognitionIntervalRef.current) {
      clearInterval(recognitionIntervalRef.current);
      recognitionIntervalRef.current = null;
    }
  };

  const resetSession = () => {
    setRecognizedText('');
    setCurrentSign('');
    stopRecording();
  };

  return (
    <Card className="bg-slate-900/50 border-slate-800">
      <CardContent className="p-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Video Feed */}
          <div className="space-y-4">
            <div className="relative aspect-video bg-slate-950 rounded-lg overflow-hidden border border-slate-800">
              {!isStreaming && !demoMode ? (
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="text-center">
                    <Camera className="w-16 h-16 text-slate-600 mx-auto mb-4" />
                    <p className="text-slate-400">Camera feed will appear here</p>
                    <p className="text-slate-500 text-sm mt-2">No camera? Try Demo Mode</p>
                  </div>
                </div>
              ) : demoMode ? (
                <div className="absolute inset-0 flex items-center justify-center bg-gradient-to-br from-blue-900/20 to-purple-900/20">
                  <div className="text-center p-8">
                    <div className="w-32 h-32 mx-auto mb-4 bg-blue-600/20 rounded-full flex items-center justify-center">
                      <span className="text-6xl">✋</span>
                    </div>
                    <p className="text-white text-xl mb-2">Demo Mode Active</p>
                    <p className="text-slate-400">Simulating ISL sign recognition</p>
                    {isRecording && (
                      <div className="mt-4">
                        <div className="inline-flex items-center gap-2 bg-red-600/90 px-3 py-2 rounded-lg">
                          <div className="w-3 h-3 bg-white rounded-full animate-pulse"></div>
                          <span className="text-white text-sm font-semibold">Recognizing...</span>
                        </div>
                      </div>
                    )}
                    {currentSign && (
                      <div className="mt-4 bg-blue-600/90 px-6 py-3 rounded-lg inline-block">
                        <p className="text-white text-xl font-bold">{currentSign}</p>
                      </div>
                    )}
                  </div>
                </div>
              ) : (
                <>
                  <video 
                    ref={videoRef} 
                    autoPlay 
                    playsInline
                    className="w-full h-full object-cover"
                  />
                  {isRecording && (
                    <div className="absolute top-4 left-4 flex items-center gap-2 bg-red-600/90 px-3 py-2 rounded-lg">
                      <div className="w-3 h-3 bg-white rounded-full animate-pulse"></div>
                      <span className="text-white text-sm font-semibold">Recording</span>
                    </div>
                  )}
                  {currentSign && (
                    <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2 bg-blue-600/90 px-6 py-3 rounded-lg">
                      <p className="text-white text-xl font-bold">{currentSign}</p>
                    </div>
                  )}
                  {isProcessing && (
                    <div className="absolute top-4 right-4 bg-purple-600/90 px-3 py-2 rounded-lg">
                      <span className="text-white text-sm">Processing...</span>
                    </div>
                  )}
                </>
              )}
            </div>

            {/* Camera Controls */}
            <div className="flex gap-3">
              {!isStreaming && !demoMode ? (
                <>
                  <Button 
                    onClick={startCamera}
                    className="flex-1 bg-blue-600 hover:bg-blue-700 text-white"
                  >
                    <Camera className="w-4 h-4 mr-2" />
                    Start Camera
                  </Button>
                  <Button 
                    onClick={() => setDemoMode(true)}
                    variant="outline"
                    className="border-slate-700 text-slate-300 hover:bg-slate-800"
                  >
                    Try Demo Mode
                  </Button>
                </>
              ) : demoMode ? (
                <>
                  <Button 
                    onClick={() => setDemoMode(false)}
                    variant="outline"
                    className="flex-1 border-slate-700 text-slate-300 hover:bg-slate-800"
                  >
                    Exit Demo
                  </Button>
                  {!isRecording ? (
                    <Button 
                      onClick={startRecording}
                      className="flex-1 bg-green-600 hover:bg-green-700 text-white"
                    >
                      <Play className="w-4 h-4 mr-2" />
                      Start Recognition
                    </Button>
                  ) : (
                    <Button 
                      onClick={stopRecording}
                      className="flex-1 bg-red-600 hover:bg-red-700 text-white"
                    >
                      <Square className="w-4 h-4 mr-2" />
                      Stop Recognition
                    </Button>
                  )}
                </>
              ) : (
                <>
                  <Button 
                    onClick={stopCamera}
                    variant="outline"
                    className="flex-1 border-slate-700 text-slate-300 hover:bg-slate-800"
                  >
                    <CameraOff className="w-4 h-4 mr-2" />
                    Stop Camera
                  </Button>
                  {!isRecording ? (
                    <Button 
                      onClick={startRecording}
                      className="flex-1 bg-green-600 hover:bg-green-700 text-white"
                    >
                      <Play className="w-4 h-4 mr-2" />
                      Start Recognition
                    </Button>
                  ) : (
                    <Button 
                      onClick={stopRecording}
                      className="flex-1 bg-red-600 hover:bg-red-700 text-white"
                    >
                      <Square className="w-4 h-4 mr-2" />
                      Stop Recognition
                    </Button>
                  )}
                </>
              )}
            </div>
          </div>

          {/* Results */}
          <div className="space-y-4">
            <div>
              <label className="text-sm text-slate-400 mb-2 block">Recognized Text</label>
              <div className="bg-slate-950 border border-slate-800 rounded-lg p-4 min-h-[200px]">
                {recognizedText ? (
                  <p className="text-white text-lg">{recognizedText}</p>
                ) : (
                  <p className="text-slate-500 italic">Start recognition to see results...</p>
                )}
              </div>
            </div>

            {recognizedText && (
              <Button 
                onClick={resetSession}
                variant="outline"
                className="w-full border-slate-700 text-slate-300 hover:bg-slate-800"
              >
                <RefreshCw className="w-4 h-4 mr-2" />
                Reset
              </Button>
            )}

            {/* Instructions */}
            <Card className="bg-blue-900/10 border-blue-800/30">
              <CardContent className="p-4">
                <h4 className="text-blue-400 font-semibold mb-2">How to Use:</h4>
                <ul className="text-slate-400 text-sm space-y-1">
                  <li>1. Click "Start Camera" to enable webcam</li>
                  <li>2. Position your hands in camera view</li>
                  <li>3. Click "Start Recognition" to begin</li>
                  <li>4. Perform ISL signs clearly</li>
                  <li>5. Watch real-time text conversion</li>
                </ul>
                {demoMode ? (
                  <p className="text-yellow-500 text-xs mt-3 font-semibold">⚡ Demo Mode: Using mock recognition for testing</p>
                ) : (
                  <p className="text-green-500 text-xs mt-3 font-semibold">✓ Connected to Beyond API - Mock recognition active</p>
                )}
                {!isStreaming && !demoMode && (
                  <div className="mt-3 p-3 bg-slate-800/50 rounded border border-slate-700">
                    <p className="text-slate-300 text-xs mb-2">💡 <strong>No Camera Available?</strong></p>
                    <p className="text-slate-400 text-xs">Click "Try Demo Mode" to test the recognition system without a camera.</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default ISLToText;