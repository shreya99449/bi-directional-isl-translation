# Ishaara ISL Translator - Backend Integration Contracts

## Overview
This document outlines the integration plan for connecting the frontend mock implementation with real ISL datasets and backend processing.

## Current Frontend Implementation (Mock Data)

### 1. ISL to Text Component (`/src/components/ISLToText.jsx`)
**Current Mock Behavior:**
- Uses `mockISLRecognition()` function to randomly generate sign words/letters
- Simulates recognition every 2 seconds during recording
- No actual computer vision or ML model integration

**Mock Data Location:** `/src/utils/mockData.js`
- Random selection from predefined words and alphabet arrays

### 2. Text to ISL Component (`/src/components/TextToISL.jsx`)
**Current Mock Behavior:**
- Uses `getISLSignsForText()` to break down text into words/letters
- Displays placeholder hand emoji animation
- Shows word/letter sequence with basic UI animation

**Mock Data Location:** `/src/utils/mockData.js`
- Word dictionary: 40+ common ISL words
- Alphabet array: A-Z letters
- Falls back to letter-by-letter spelling for unknown words

---

## Backend Integration Plan

### A. ISL to Text (Sign Recognition)

**Dataset Integration:**
1. **Primary Dataset:** Kaggle ISL Character Dataset
   - Source: https://www.kaggle.com/datasets/vaishnaviasonawane/indian-sign-language-dataset
   - Contains: 41,000+ images of ISL alphabets and words
   
2. **Alternative:** Roboflow ISL Dataset
   - 6,770 gesture images with object detection annotations

**Backend API Endpoints:**

```python
POST /api/recognize-sign
Request:
{
  "image": "base64_encoded_image",
  "model_type": "alphabet" | "word"
}

Response:
{
  "recognized_text": "hello",
  "confidence": 0.98,
  "timestamp": "2025-01-05T12:00:00Z"
}
```

**Frontend Changes Required:**
- Capture video frames from webcam (already implemented)
- Send frames to backend API every 2 seconds
- Replace `mockISLRecognition()` with actual API call
- Display confidence scores alongside recognized text

**ML Model Requirements:**
- TensorFlow/PyTorch model for ISL gesture recognition
- Image preprocessing pipeline (resize, normalize)
- Real-time inference capability
- Model files stored in `/app/backend/models/`

---

### B. Text to ISL (Animation Display)

**Dataset Integration:**
1. **Primary Dataset:** Kaggle ISL Animated Videos
   - Source: https://www.kaggle.com/datasets/koushikchouhan/indian-sign-language-animated-videos
   - Contains: 150+ animated ISL sign videos (1280x720)
   - Format: MP4 files

**Backend API Endpoints:**

```python
POST /api/text-to-isl
Request:
{
  "text": "hello world",
  "language": "en"
}

Response:
{
  "signs": [
    {
      "word": "hello",
      "type": "word",
      "video_url": "/static/isl_videos/hello.mp4",
      "duration": 2.0
    },
    {
      "word": "world",
      "type": "word",
      "video_url": "/static/isl_videos/world.mp4",
      "duration": 2.0
    }
  ],
  "total_duration": 4.0
}

GET /api/isl-video/{sign_name}
Response: Video file stream
```

**Frontend Changes Required:**
- Replace mock animation with actual video player
- Load and play videos sequentially from backend URLs
- Implement proper video buffering and playback controls
- Replace emoji with actual ISL video display

**Video Storage:**
- Store ISL videos in `/app/backend/static/isl_videos/`
- Serve via FastAPI StaticFiles middleware
- Implement video caching for performance

---

## Database Schema

### Collections:

#### 1. `isl_gestures`
```javascript
{
  "_id": ObjectId,
  "sign": "hello",
  "type": "word" | "letter",
  "video_path": "/static/isl_videos/hello.mp4",
  "thumbnail": "/static/thumbnails/hello.jpg",
  "duration": 2.0,
  "difficulty": "easy" | "medium" | "hard",
  "category": "greeting" | "alphabet" | "number",
  "created_at": ISODate
}
```

#### 2. `recognition_history`
```javascript
{
  "_id": ObjectId,
  "session_id": "uuid",
  "recognized_text": "hello world",
  "confidence_scores": [0.98, 0.95],
  "timestamp": ISODate,
  "user_agent": "string"
}
```

#### 3. `translation_history`
```javascript
{
  "_id": ObjectId,
  "session_id": "uuid",
  "input_text": "hello world",
  "signs_sequence": ["hello", "world"],
  "timestamp": ISODate
}
```

---

## Integration Steps

### Phase 1: Backend Setup
1. Download ISL datasets from Kaggle
2. Set up video storage and serving
3. Create FastAPI endpoints for both directions
4. Implement basic text-to-ISL mapping logic
5. Test endpoints with Postman/curl

### Phase 2: ISL Recognition Model
1. Load pre-trained ISL gesture recognition model
2. Implement image preprocessing pipeline
3. Create real-time inference endpoint
4. Test with sample images
5. Optimize for latency (<500ms per frame)

### Phase 3: Frontend Integration
1. Replace mock functions with API calls
2. Implement video player for ISL animations
3. Add loading states and error handling
4. Test end-to-end workflow
5. Add user feedback mechanisms

### Phase 4: Optimization
1. Implement video caching
2. Add model confidence thresholds
3. Optimize video compression
4. Add progressive loading
5. Performance testing and monitoring

---

## Environment Variables Required

```env
# ML Model Configuration
ISL_MODEL_PATH=/app/backend/models/isl_recognition_model.h5
ISL_MODEL_CONFIDENCE_THRESHOLD=0.85

# Video Storage
ISL_VIDEOS_PATH=/app/backend/static/isl_videos/
ISL_THUMBNAILS_PATH=/app/backend/static/thumbnails/

# Processing
MAX_VIDEO_SIZE_MB=50
FRAME_CAPTURE_INTERVAL=2000
```

---

## Testing Strategy

### Unit Tests
- Test text-to-ISL word/letter breakdown logic
- Test video serving endpoints
- Test model inference accuracy

### Integration Tests
- End-to-end ISL to Text workflow
- End-to-end Text to ISL workflow
- Video playback in frontend

### Performance Tests
- Recognition latency (<500ms target)
- Video loading time (<2s target)
- Concurrent users handling

---

## Known Limitations & Future Enhancements

### Current Limitations:
1. ISL recognition mock is random (no actual ML)
2. Text to ISL uses emoji placeholders (no real videos)
3. No sentence-level ISL grammar support
4. Limited vocabulary (150+ signs)

### Future Enhancements:
1. Train custom ISL model on larger dataset
2. Add sentence-level ISL translation
3. Support Hindi text input
4. Add user contribution system for new signs
5. Real-time collaborative translation
6. Mobile app version with better camera access
7. Offline mode with downloaded models
