import React, { useState, useRef } from 'react';
import { Upload, CheckCircle, XCircle, Loader2, ArrowLeft } from 'lucide-react';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from './ui/card';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const VideoUpload = ({ onComplete }) => {
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [uploadStatus, setUploadStatus] = useState({});
  const [isUploading, setIsUploading] = useState(false);
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = () => {
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    const files = Array.from(e.dataTransfer.files).filter(f => 
      f.type.includes('video') || f.name.toLowerCase().endsWith('.mp4')
    );
    handleFiles(files);
  };

  const handleFileSelect = (e) => {
    const files = Array.from(e.target.files);
    handleFiles(files);
  };

  const handleFiles = (files) => {
    setSelectedFiles(files);
    const initialStatus = {};
    files.forEach(file => {
      initialStatus[file.name] = { status: 'ready', message: 'Ready to upload' };
    });
    setUploadStatus(initialStatus);
  };

  const determineCategory = (filename) => {
    const name = filename.toLowerCase().replace('.mp4', '');
    
    // Single letter files (a.mp4, b.mp4, etc.)
    if (name.length === 1 && /^[a-z]$/.test(name)) {
      return 'letters';
    }
    
    // Files with underscores are phrases
    if (name.includes('_')) {
      return 'phrases';
    }
    
    // Everything else is a word
    return 'words';
  };

  const uploadFiles = async () => {
    if (selectedFiles.length === 0) return;

    setIsUploading(true);

    for (let i = 0; i < selectedFiles.length; i++) {
      const file = selectedFiles[i];
      const category = determineCategory(file.name);

      setUploadStatus(prev => ({
        ...prev,
        [file.name]: { status: 'uploading', message: 'Uploading...' }
      }));

      try {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('category', category);

        await axios.post(`${BACKEND_URL}/api/isl/upload-video`, formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        });

        setUploadStatus(prev => ({
          ...prev,
          [file.name]: { status: 'success', message: `Uploaded to ${category}` }
        }));
      } catch (error) {
        console.error('Upload error:', error);
        setUploadStatus(prev => ({
          ...prev,
          [file.name]: { status: 'error', message: 'Upload failed' }
        }));
      }
    }

    // Refresh video mapping
    try {
      await axios.post(`${BACKEND_URL}/api/isl/refresh-mapping`);
      setUploadStatus(prev => {
        const updated = { ...prev };
        updated['_mapping'] = { status: 'success', message: 'Video mapping refreshed' };
        return updated;
      });
    } catch (error) {
      console.error('Refresh mapping error:', error);
    }

    setIsUploading(false);
    
    // Call onComplete after a short delay
    setTimeout(() => {
      if (onComplete) onComplete();
    }, 2000);
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'ready':
        return <div className="w-5 h-5 rounded-full border-2 border-slate-500"></div>;
      case 'uploading':
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />;
      case 'success':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'error':
        return <XCircle className="w-5 h-5 text-red-500" />;
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 py-12 px-6">
      <div className="max-w-4xl mx-auto">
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
            <CardTitle className="text-3xl bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
              Upload ISL Videos
            </CardTitle>
            <CardDescription className="text-slate-400">
              Upload your ISL animation videos from Google Drive
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-6 p-4 bg-blue-900/10 border border-blue-800/30 rounded-lg">
              <h4 className="text-blue-400 font-semibold mb-3">📋 Instructions</h4>
              <ul className="text-slate-400 text-sm space-y-2">
                <li>• Download videos from your Google Drive folder</li>
                <li>• Supported format: .mp4 files only</li>
                <li>• Naming: Use lowercase (e.g., hello.mp4, a.mp4, thank.mp4)</li>
                <li>• Single letters (a.mp4) → Letters category</li>
                <li>• Words with underscore (good_morning.mp4) → Phrases</li>
                <li>• Other words (hello.mp4) → Words category</li>
              </ul>
            </div>

            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`border-2 border-dashed rounded-lg p-12 text-center transition-all ${
                isDragOver
                  ? 'border-purple-500 bg-purple-500/10'
                  : 'border-slate-700 bg-slate-950/50'
              }`}
            >
              <Upload className="w-16 h-16 text-slate-500 mx-auto mb-4" />
              <p className="text-xl text-slate-300 mb-2">
                Drag & drop your ISL videos here
              </p>
              <p className="text-slate-500 mb-4">or</p>
              <input
                ref={fileInputRef}
                type="file"
                multiple
                accept=".mp4,video/mp4"
                onChange={handleFileSelect}
                className="hidden"
              />
              <Button
                onClick={() => fileInputRef.current?.click()}
                className="bg-blue-600 hover:bg-blue-700 text-white"
              >
                Choose Files
              </Button>
            </div>
          </CardContent>
        </Card>

        {selectedFiles.length > 0 && (
          <Card className="bg-slate-900/50 border-slate-800">
            <CardHeader>
              <CardTitle className="text-white">
                Selected Files ({selectedFiles.length})
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 mb-6 max-h-96 overflow-y-auto">
                {selectedFiles.map((file, index) => {
                  const status = uploadStatus[file.name];
                  return (
                    <div
                      key={index}
                      className="flex items-center justify-between p-3 bg-slate-950/50 rounded-lg"
                    >
                      <div className="flex items-center gap-3 flex-1">
                        {getStatusIcon(status?.status)}
                        <div className="flex-1">
                          <p className="text-slate-200 text-sm">{file.name}</p>
                          <p className="text-slate-500 text-xs">
                            {status?.message || 'Ready'}
                          </p>
                        </div>
                      </div>
                      <span className="text-slate-500 text-xs">
                        {(file.size / 1024 / 1024).toFixed(2)} MB
                      </span>
                    </div>
                  );
                })}
              </div>

              <Button
                onClick={uploadFiles}
                disabled={isUploading}
                className="w-full bg-green-600 hover:bg-green-700 text-white py-6 text-lg"
              >
                {isUploading ? (
                  <>
                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                    Uploading...
                  </>
                ) : (
                  <>
                    <Upload className="w-5 h-5 mr-2" />
                    Upload & Process Videos
                  </>
                )}
              </Button>

              {uploadStatus['_mapping']?.status === 'success' && (
                <div className="mt-4 p-4 bg-green-900/20 border border-green-500/30 rounded-lg text-center">
                  <CheckCircle className="w-8 h-8 text-green-500 mx-auto mb-2" />
                  <p className="text-green-400 font-semibold">
                    ✅ All videos uploaded successfully!
                  </p>
                  <p className="text-green-500 text-sm mt-1">
                    Video mapping refreshed. Ready to use!
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
};

export default VideoUpload;
