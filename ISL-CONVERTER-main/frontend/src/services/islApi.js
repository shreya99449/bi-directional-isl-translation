import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${BACKEND_URL}/api/isl`;

/**
 * Convert text to ISL signs
 */
export const convertTextToISL = async (text, sessionId = null) => {
  try {
    const response = await axios.post(`${API_BASE}/text-to-isl`, {
      text,
      language: 'en',
      session_id: sessionId
    });
    return response.data;
  } catch (error) {
    console.error('Error converting text to ISL:', error);
    throw error;
  }
};

/**
 * Recognize ISL sign from image
 */
export const recognizeSign = async (imageBase64, sessionId = null) => {
  try {
    const response = await axios.post(`${API_BASE}/recognize-sign`, {
      image: imageBase64,
      session_id: sessionId,
      model_type: 'auto'
    });
    return response.data;
  } catch (error) {
    console.error('Error recognizing sign:', error);
    throw error;
  }
};

/**
 * Get available ISL signs
 */
export const getAvailableSigns = async () => {
  try {
    const response = await axios.get(`${API_BASE}/available-signs`);
    return response.data;
  } catch (error) {
    console.error('Error getting available signs:', error);
    throw error;
  }
};

/**
 * Get ISL statistics
 */
export const getISLStats = async () => {
  try {
    const response = await axios.get(`${API_BASE}/stats`);
    return response.data;
  } catch (error) {
    console.error('Error getting ISL stats:', error);
    throw error;
  }
};

/**
 * Get recognition history
 */
export const getRecognitionHistory = async (sessionId = null, limit = 50) => {
  try {
    const params = { limit };
    if (sessionId) params.session_id = sessionId;
    
    const response = await axios.get(`${API_BASE}/history/recognition`, { params });
    return response.data;
  } catch (error) {
    console.error('Error getting recognition history:', error);
    throw error;
  }
};

/**
 * Get translation history
 */
export const getTranslationHistory = async (sessionId = null, limit = 50) => {
  try {
    const params = { limit };
    if (sessionId) params.session_id = sessionId;
    
    const response = await axios.get(`${API_BASE}/history/translation`, { params });
    return response.data;
  } catch (error) {
    console.error('Error getting translation history:', error);
    throw error;
  }
};

/**
 * Capture frame from video element and convert to base64
 */
export const captureFrameAsBase64 = (videoElement) => {
  const canvas = document.createElement('canvas');
  canvas.width = videoElement.videoWidth;
  canvas.height = videoElement.videoHeight;
  
  const ctx = canvas.getContext('2d');
  ctx.drawImage(videoElement, 0, 0, canvas.width, canvas.height);
  
  // Convert to base64 (remove data:image/png;base64, prefix)
  return canvas.toDataURL('image/jpeg', 0.8).split(',')[1];
};
