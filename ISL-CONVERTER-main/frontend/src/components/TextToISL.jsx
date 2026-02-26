import React, { useState, useRef } from 'react';
import { Play, Pause, RotateCcw, Loader2 } from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Card, CardContent } from './ui/card';
import { convertTextToISL } from '../services/islApi';
import SpeechToText from './SpeechToText';

// Generate simple UUID
const generateUUID = () => {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
};

const TextToISL = () => {
  const [inputText, setInputText] = useState('');
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [signs, setSigns] = useState([]);
  const [isConverting, setIsConverting] = useState(false);
  const [sessionId] = useState(() => generateUUID());
  const [currentVideoUrl, setCurrentVideoUrl] = useState('');
  const [playbackSpeed, setPlaybackSpeed] = useState(1.0); // 1.0 = normal, 0.5 = slow, 1.5 = fast
  const videoRef = useRef(null);

  const handleConvert = async () => {
    if (!inputText.trim()) return;
    
    setIsConverting(true);
    try {
      // Call backend API
      const result = await convertTextToISL(inputText, sessionId);
      setSigns(result.signs);
      setCurrentIndex(0);
      setIsPlaying(false);
      
      // Set first video URL
      if (result.signs.length > 0) {
        setCurrentVideoUrl(result.signs[0].video_url);
      }
    } catch (error) {
      console.error('Conversion error:', error);
      alert('Failed to convert text to ISL. Please try again.');
    } finally {
      setIsConverting(false);
    }
  };

  const handlePlay = () => {
    if (signs.length === 0) return;
    
    setIsPlaying(true);
    setCurrentIndex(0);
    setCurrentVideoUrl(signs[0].video_url);
    
    // Start playing from first sign
    setTimeout(() => {
      playNextSign(0);
    }, 100);
  };

  const playNextSign = (index) => {
    if (index >= signs.length) {
      setIsPlaying(false);
      setCurrentIndex(0);
      if (signs.length > 0) {
        setCurrentVideoUrl(signs[0].video_url);
      }
      return;
    }

    setCurrentIndex(index);
    const currentSign = signs[index];
    
    // Handle pause type signs
    if (currentSign.type === 'pause') {
      // Don't set video URL for pause, just wait
      setCurrentVideoUrl(null);
    } else {
      setCurrentVideoUrl(currentSign.video_url);
    }
    
    // Calculate duration with playback speed
    const duration = currentSign.duration * 1000 / playbackSpeed;
    
    setTimeout(() => {
      playNextSign(index + 1);
    }, duration);
  };

  const handlePause = () => {
    setIsPlaying(false);
  };

  const handleVoiceTranscript = (transcript) => {
    // Append voice transcript to existing text
    setInputText(prev => prev ? `${prev} ${transcript}` : transcript);
  };

  const handleReset = () => {
    setIsPlaying(false);
    setCurrentIndex(0);
    setInputText('');
    setSigns([]);
    setCurrentVideoUrl('');
  };

  return (
    <Card className="bg-slate-900/50 border-slate-800">
      <CardContent className="p-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Input Section */}
          <div className="space-y-4">
            <div>
              <label className="text-sm text-slate-400 mb-2 block">Enter Text to Convert</label>
              <Textarea
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder="Type your message in English or use voice input..."
                className="bg-slate-950 border-slate-800 text-white placeholder:text-slate-600 min-h-[150px] resize-none"
                maxLength={200}
              />
              <div className="text-xs text-slate-500 mt-1 text-right">
                {inputText.length}/200 characters
              </div>
            </div>

            {/* Voice Input */}
            <SpeechToText onTranscript={handleVoiceTranscript} />

            <Button 
              onClick={handleConvert}
              disabled={!inputText.trim() || isConverting}
              className="w-full bg-purple-600 hover:bg-purple-700 text-white"
            >
              {isConverting ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Converting...
                </>
              ) : (
                'Convert to ISL'
              )}
            </Button>

            {/* Word List */}
            {signs.length > 0 && (
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm text-slate-400">Signs Sequence</label>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-slate-500">Speed:</span>
                    <button
                      onClick={() => setPlaybackSpeed(0.5)}
                      className={`px-2 py-1 rounded text-xs ${
                        playbackSpeed === 0.5
                          ? 'bg-purple-600 text-white'
                          : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                      }`}
                    >
                      0.5x
                    </button>
                    <button
                      onClick={() => setPlaybackSpeed(1.0)}
                      className={`px-2 py-1 rounded text-xs ${
                        playbackSpeed === 1.0
                          ? 'bg-purple-600 text-white'
                          : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                      }`}
                    >
                      1x
                    </button>
                    <button
                      onClick={() => setPlaybackSpeed(1.5)}
                      className={`px-2 py-1 rounded text-xs ${
                        playbackSpeed === 1.5
                          ? 'bg-purple-600 text-white'
                          : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                      }`}
                    >
                      1.5x
                    </button>
                  </div>
                </div>
                <div className="bg-slate-950 border border-slate-800 rounded-lg p-4 max-h-[200px] overflow-y-auto">
                  <div className="flex flex-wrap gap-2">
                    {signs.map((sign, index) => (
                      <span
                        key={index}
                        className={`px-3 py-1 rounded-full text-sm ${
                          sign.type === 'pause'
                            ? 'bg-slate-700 text-slate-400'
                            : index === currentIndex && isPlaying
                            ? 'bg-purple-600 text-white'
                            : index < currentIndex && isPlaying
                            ? 'bg-green-900/50 text-green-400'
                            : sign.type === 'letter'
                            ? 'bg-blue-900/50 text-blue-300'
                            : 'bg-slate-800 text-slate-300'
                        }`}
                        title={sign.type === 'letter' ? `Letter: ${sign.word}` : sign.type === 'pause' ? 'Pause' : `Word: ${sign.word}`}
                      >
                        {sign.word}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Instructions */}
            <Card className="bg-purple-900/10 border-purple-800/30">
              <CardContent className="p-4">
                <h4 className="text-purple-400 font-semibold mb-2">How to Use:</h4>
                <ul className="text-slate-400 text-sm space-y-1">
                  <li>1. Type your message in English</li>
                  <li>2. Click "Convert to ISL"</li>
                  <li>3. Adjust playback speed (0.5x for slower)</li>
                  <li>4. Watch the animated sign sequence</li>
                  <li>5. Blue badges = individual letters (3s each)</li>
                </ul>
                <div className="mt-3 p-3 bg-blue-900/20 border border-blue-500/30 rounded">
                  <p className="text-blue-300 text-xs">
                    💡 <strong>Tip:</strong> Letters play for 3 seconds each. Use 0.5x speed for even slower playback if needed!
                  </p>
                </div>
                <p className="text-green-500 text-xs mt-3 font-semibold">✓ Connected to Beyond API - Real ISL video serving active</p>
              </CardContent>
            </Card>
          </div>

          {/* Animation Display */}
          <div className="space-y-4">
            <div className="relative aspect-video bg-slate-950 rounded-lg overflow-hidden border border-slate-800 flex items-center justify-center">
              {signs.length === 0 ? (
                <div className="text-center">
                  <Play className="w-16 h-16 text-slate-600 mx-auto mb-4" />
                  <p className="text-slate-400">ISL animation will appear here</p>
                </div>
              ) : (
                <div className="w-full h-full flex flex-col items-center justify-center p-4">
                  {/* Video Display */}
                  <div className="flex-1 flex items-center justify-center w-full">
                    {signs[currentIndex]?.type === 'pause' ? (
                      <div className="text-center">
                        <div className="w-24 h-24 mx-auto bg-slate-800/50 rounded-full flex items-center justify-center mb-4">
                          <span className="text-4xl text-slate-500">⏸</span>
                        </div>
                        <p className="text-slate-400 text-lg">Word Break</p>
                      </div>
                    ) : (
                      <video
                        ref={videoRef}
                        key={currentVideoUrl}
                        src={currentVideoUrl}
                        autoPlay
                        muted
                        className="max-w-full max-h-full object-contain"
                        style={{ maxHeight: '400px' }}
                        onError={(e) => {
                          console.error('Video load error:', e);
                          // Fallback to showing image if video fails
                          e.target.style.display = 'none';
                          const img = document.createElement('img');
                          img.src = currentVideoUrl;
                          img.className = 'max-w-full max-h-full object-contain';
                          img.style.maxHeight = '400px';
                          e.target.parentNode.appendChild(img);
                        }}
                      />
                    )}
                  </div>
                  
                  {/* Sign Info */}
                  <div className="mt-4 text-center">
                    {signs[currentIndex]?.type !== 'pause' && (
                      <>
                        <div className="text-3xl font-bold text-white mb-2">
                          {signs[currentIndex]?.word || ''}
                        </div>
                        <div className="text-sm mb-3">
                          {signs[currentIndex]?.type === 'word' ? (
                            <span className="text-green-400">Word Sign</span>
                          ) : (
                            <span className="text-blue-400">Letter Sign - {signs[currentIndex]?.duration}s</span>
                          )}
                        </div>
                      </>
                    )}
                    
                    {isPlaying && (
                      <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-purple-600/20 border border-purple-500/30">
                        <div className="w-2 h-2 bg-purple-500 rounded-full animate-pulse"></div>
                        <span className="text-purple-400 text-sm">
                          Playing at {playbackSpeed}x... {currentIndex + 1}/{signs.length}
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Playback Controls */}
            {signs.length > 0 && (
              <div className="flex gap-3">
                {!isPlaying ? (
                  <Button 
                    onClick={handlePlay}
                    className="flex-1 bg-purple-600 hover:bg-purple-700 text-white"
                  >
                    <Play className="w-4 h-4 mr-2" />
                    Play Animation
                  </Button>
                ) : (
                  <Button 
                    onClick={handlePause}
                    className="flex-1 bg-orange-600 hover:bg-orange-700 text-white"
                  >
                    <Pause className="w-4 h-4 mr-2" />
                    Pause
                  </Button>
                )}
                <Button 
                  onClick={handleReset}
                  variant="outline"
                  className="border-slate-700 text-slate-300 hover:bg-slate-800"
                >
                  <RotateCcw className="w-4 h-4" />
                </Button>
              </div>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default TextToISL;