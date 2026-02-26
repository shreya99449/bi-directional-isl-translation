# Quick Integration Guide for Your Trained ISL Model

## 📋 Checklist

### Step 1: Prepare Your Model Files
- [ ] Your trained model file (.h5, .pth, .pkl, etc.)
- [ ] Label mapping (class index → ISL sign name)
- [ ] Know your model's input size (e.g., 224x224)
- [ ] Know your normalization method

### Step 2: Place Files
```bash
cp your_model.h5 /app/backend/models/ml_models/isl_gesture_model.h5
cp label_mapping.json /app/backend/models/ml_models/label_mapping.json
```

### Step 3: Choose Integration Method

#### Option A: TensorFlow/Keras
Use: `/app/backend/services/gesture_recognizer_example.py`

#### Option B: PyTorch
Use: `/app/backend/services/gesture_recognizer_pytorch_example.py`

### Step 4: Update ISL Service

Edit `/app/backend/services/isl_service.py`:

```python
# Add import at top
from services.gesture_recognizer_example import ISLGestureRecognizer
# OR
from services.gesture_recognizer_pytorch_example import ISLGestureRecognizerPyTorch

class ISLService:
    def __init__(self):
        # ... existing code ...
        
        # Add this line:
        self.gesture_recognizer = ISLGestureRecognizer()
        # OR for PyTorch:
        # self.gesture_recognizer = ISLGestureRecognizerPyTorch()
    
    def recognize_sign_mock(self, image_data: str) -> Tuple[str, float]:
        """NOW USING YOUR REAL MODEL!"""
        recognized_sign, confidence = self.gesture_recognizer.recognize(image_data)
        return recognized_sign, confidence
```

### Step 5: Install Dependencies

```bash
cd /app/backend

# For TensorFlow
pip install tensorflow opencv-python pillow

# For PyTorch
pip install torch torchvision opencv-python pillow

# Update requirements.txt
pip freeze > requirements.txt
```

### Step 6: Test Locally

```bash
# Start backend
cd /app/backend
uvicorn server:app --reload --host 0.0.0.0 --port 8001

# Test recognition endpoint
curl -X POST http://localhost:8001/api/isl/recognize-sign \
  -H "Content-Type: application/json" \
  -d '{
    "image": "base64_image_string_here",
    "session_id": "test"
  }'
```

### Step 7: Test with Frontend

```bash
# Start frontend
cd /app/frontend
yarn start

# Open http://localhost:3000
# Go to ISL to Text tab
# Click Start Camera (or Demo Mode)
# Test recognition!
```

## 🔧 Common Adjustments Needed

### Input Size
Change in gesture_recognizer_*.py:
```python
target_size = (224, 224)  # Change to your model's size
```

### Normalization
Change in gesture_recognizer_*.py:
```python
# Option 1: [0, 1] scaling
image_normalized = image_resized / 255.0

# Option 2: ImageNet normalization
mean = [0.485, 0.456, 0.406]
std = [0.229, 0.224, 0.225]

# Option 3: Your custom normalization
image_normalized = your_custom_preprocessing(image_resized)
```

### Label Mapping
Create `/app/backend/models/ml_models/label_mapping.json`:
```json
{
  "0": "hello",
  "1": "thank",
  "2": "you",
  ...
}
```

## 🎯 Quick Test Script

```python
# test_model.py
import base64
from services.gesture_recognizer_example import ISLGestureRecognizer

# Initialize
recognizer = ISLGestureRecognizer()

# Load test image
with open('test_gesture.jpg', 'rb') as f:
    image_data = base64.b64encode(f.read()).decode()

# Test recognition
sign, confidence = recognizer.recognize(image_data)
print(f"Recognized: {sign} (confidence: {confidence:.2%})")
```

## 📝 Example Label Mapping

See: `/app/backend/models/ml_models/label_mapping_example.json`

```json
{
  "0": "a", "1": "b", "2": "c", ...,
  "26": "hello", "27": "goodbye",
  "28": "thank", "29": "you"
}
```

## ✅ Done!

Your model is now integrated! Deploy and test on a device with a camera.
