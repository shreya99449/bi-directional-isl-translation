import React, { useState, useRef, useEffect } from 'react';
import { Camera, AlertCircle, CheckCircle, XCircle, ArrowLeft } from 'lucide-react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';

const CameraTest = ({ onComplete }) => {
  const [cameraStatus, setCameraStatus] = useState('not-tested');
  const [errorDetails, setErrorDetails] = useState('');
  const [devices, setDevices] = useState([]);
  const [stream, setStream] = useState(null);
  const videoRef = useRef(null);

  useEffect(() => {
    checkCameraSupport();
    listDevices();
    
    return () => {
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }
    };
  }, []);

  const checkCameraSupport = () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setCameraStatus('not-supported');
      setErrorDetails('getUserMedia API not supported in this browser');
      return false;
    }
    return true;
  };

  const listDevices = async () => {
    try {
      const deviceList = await navigator.mediaDevices.enumerateDevices();
      const videoDevices = deviceList.filter(device => device.kind === 'videoinput');
      setDevices(videoDevices);
    } catch (err) {
      console.error('Error listing devices:', err);
    }
  };

  const testCamera = async () => {
    setCameraStatus('testing');
    setErrorDetails('');

    try {
      // Test with most basic settings
      const testStream = await navigator.mediaDevices.getUserMedia({ 
        video: true,
        audio: false
      });

      if (videoRef.current) {
        videoRef.current.srcObject = testStream;
        setStream(testStream);
        setCameraStatus('success');
        
        // Refresh device list after permission granted
        await listDevices();
      }
    } catch (err) {
      console.error('Camera test error:', err);
      setCameraStatus('error');
      
      let details = `Error: ${err.name}\n`;
      details += `Message: ${err.message}\n`;
      details += `\nPossible causes:\n`;
      
      if (err.name === 'NotFoundError' || err.name === 'DevicesNotFoundError') {
        details += '- No camera device detected\n';
        details += '- Camera might be disabled in system settings\n';
        details += '- Try plugging in an external webcam';
      } else if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
        details += '- Camera permission was denied\n';
        details += '- Click the camera icon in address bar to allow\n';
        details += '- Check browser permissions settings';
      } else if (err.name === 'NotReadableError' || err.name === 'TrackStartError') {
        details += '- Camera is being used by another application\n';
        details += '- Close Zoom, Teams, Skype, or other video apps\n';
        details += '- Restart your browser';
      } else if (err.name === 'OverconstrainedError') {
        details += '- Requested settings not supported\n';
        details += '- Camera may have limited capabilities';
      } else {
        details += '- Unknown error occurred\n';
        details += '- Try refreshing the page\n';
        details += '- Update your browser to the latest version';
      }
      
      setErrorDetails(details);
    }
  };

  const stopCamera = () => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
      if (videoRef.current) {
        videoRef.current.srcObject = null;
      }
    }
    setCameraStatus('not-tested');
  };

  const getStatusIcon = () => {
    switch (cameraStatus) {
      case 'success':
        return <CheckCircle className="w-8 h-8 text-green-500" />;
      case 'error':
      case 'not-supported':
        return <XCircle className="w-8 h-8 text-red-500" />;
      case 'testing':
        return <div className="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />;
      default:
        return <AlertCircle className="w-8 h-8 text-slate-500" />;
    }
  };

  const getStatusMessage = () => {
    switch (cameraStatus) {
      case 'success':
        return 'Camera is working perfectly! ✅';
      case 'error':
        return 'Camera test failed ❌';
      case 'not-supported':
        return 'Camera not supported in this browser ⚠️';
      case 'testing':
        return 'Testing camera access...';
      default:
        return 'Click "Test Camera" to check your camera';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 py-12 px-6">
      <div className="max-w-5xl mx-auto">
        {onComplete && (
          <Button
            variant="outline"
            onClick={onComplete}
            className="mb-6 border-slate-700 text-slate-300 hover:bg-slate-800"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to App
          </Button>
        )}
        
        <Card className="bg-slate-900/50 border-slate-800 mb-6">
          <CardHeader>
            <CardTitle className="text-3xl bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent flex items-center gap-3">
              <Camera className="w-8 h-8 text-blue-400" />
              Camera Diagnostic Tool
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="mb-6">
              <div className="flex items-center gap-4 mb-4">
                {getStatusIcon()}
                <div>
                  <p className="text-white text-lg font-semibold">{getStatusMessage()}</p>
                  <p className="text-slate-400 text-sm">
                    {cameraStatus === 'success' ? 'Your camera is ready to use in Beyond ISL' : 'Diagnose camera issues'}
                  </p>
                </div>
              </div>

              <div className="flex gap-3">
                {!stream ? (
                  <Button
                    onClick={testCamera}
                    disabled={cameraStatus === 'testing' || cameraStatus === 'not-supported'}
                    className="bg-blue-600 hover:bg-blue-700 text-white"
                  >
                    <Camera className="w-4 h-4 mr-2" />
                    Test Camera
                  </Button>
                ) : (
                  <Button
                    onClick={stopCamera}
                    variant="outline"
                    className="border-slate-700 text-slate-300 hover:bg-slate-800"
                  >
                    Stop Camera
                  </Button>
                )}
              </div>
            </div>

            {/* Video Preview */}
            <div className="mb-6">
              <h3 className="text-white font-semibold mb-3">Camera Preview:</h3>
              <div className="relative aspect-video bg-slate-950 rounded-lg overflow-hidden border border-slate-800">
                {stream ? (
                  <video
                    ref={videoRef}
                    autoPlay
                    playsInline
                    muted
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="absolute inset-0 flex items-center justify-center">
                    <div className="text-center">
                      <Camera className="w-16 h-16 text-slate-600 mx-auto mb-4" />
                      <p className="text-slate-400">Camera preview will appear here</p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Device Information */}
            <div className="mb-6">
              <h3 className="text-white font-semibold mb-3">Available Cameras:</h3>
              {devices.length === 0 ? (
                <div className="bg-slate-950/50 border border-slate-800 rounded-lg p-4">
                  <p className="text-slate-400 text-sm">
                    No cameras detected or permission not granted yet.
                    {!stream && ' Click "Test Camera" to grant permission.'}
                  </p>
                </div>
              ) : (
                <div className="space-y-2">
                  {devices.map((device, index) => (
                    <div
                      key={device.deviceId}
                      className="bg-slate-950/50 border border-slate-800 rounded-lg p-4"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-white font-medium">
                            {device.label || `Camera ${index + 1}`}
                          </p>
                          <p className="text-slate-500 text-xs font-mono">
                            {device.deviceId.substring(0, 30)}...
                          </p>
                        </div>
                        <CheckCircle className="w-5 h-5 text-green-500" />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Error Details */}
            {errorDetails && (
              <div className="bg-red-900/20 border border-red-500/30 rounded-lg p-4">
                <h3 className="text-red-400 font-semibold mb-2">Error Details:</h3>
                <pre className="text-red-300 text-sm whitespace-pre-wrap font-mono">
                  {errorDetails}
                </pre>
              </div>
            )}

            {/* Browser Information */}
            <div className="mt-6 p-4 bg-slate-950/50 border border-slate-800 rounded-lg">
              <h3 className="text-white font-semibold mb-3">System Information:</h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-slate-400">Browser:</span>
                  <span className="text-white font-mono">{navigator.userAgent.split(' ').slice(-2).join(' ')}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">getUserMedia Support:</span>
                  <span className={`font-semibold ${navigator.mediaDevices ? 'text-green-500' : 'text-red-500'}`}>
                    {navigator.mediaDevices ? 'Yes ✓' : 'No ✗'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Protocol:</span>
                  <span className={`font-semibold ${window.location.protocol === 'https:' ? 'text-green-500' : 'text-yellow-500'}`}>
                    {window.location.protocol}
                  </span>
                </div>
              </div>
            </div>

            {/* Help Links */}
            <div className="mt-6 p-4 bg-blue-900/10 border border-blue-800/30 rounded-lg">
              <h3 className="text-blue-400 font-semibold mb-2">Need Help?</h3>
              <ul className="text-slate-400 text-sm space-y-1">
                <li>• Check browser permissions (click camera icon in address bar)</li>
                <li>• Close other apps using your camera (Zoom, Teams, Skype)</li>
                <li>• Try a different browser (Chrome recommended)</li>
                <li>• Ensure camera is not disabled in system settings</li>
                <li>• If all else fails, use "Demo Mode" in ISL to Text</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default CameraTest;
