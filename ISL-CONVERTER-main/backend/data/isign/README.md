# iSign Dataset Integration Guide

## 📊 Dataset Overview

**iSign Dataset** from Exploration-Lab on Hugging Face:
- 118,000+ video-sentence/phrase pairs
- Indian Sign Language (ISL) videos and pose data
- 170 GB total (videos + poses)
- Supports 5 NLP tasks including SignVideo2Text

## 🔐 Prerequisites

### 1. Hugging Face Account & Token

```bash
# Get your token from: https://huggingface.co/settings/tokens
# Accept dataset terms at: https://huggingface.co/datasets/Exploration-Lab/iSign

export HF_TOKEN="your_huggingface_token_here"
```

### 2. Install Dependencies

```bash
cd /app/backend

# Install required packages
pip install huggingface_hub
pip install datasets
pip install pose-format  # For pose data
pip install opencv-python
pip install torch torchvision  # For deep learning

# Update requirements
pip freeze > requirements.txt
```

## 📥 Download Dataset

### Option 1: Download Full Dataset (170 GB - Not Recommended)

```bash
# This will take hours/days depending on connection
huggingface-cli login
huggingface-cli download Exploration-Lab/iSign --repo-type dataset
```

### Option 2: Download CSV Files Only (Metadata - Recommended for Quick Start)

```bash
# Download just the metadata files
wget https://huggingface.co/datasets/Exploration-Lab/iSign/resolve/main/iSign_v1.1.csv
wget https://huggingface.co/datasets/Exploration-Lab/iSign/resolve/main/word-description-dataset_v1.1.csv
wget https://huggingface.co/datasets/Exploration-Lab/iSign/resolve/main/word-presence-dataset_v1.1.csv

mv *.csv /app/backend/data/isign/
```

### Option 3: Stream Dataset (Best for Training)

```python
from datasets import load_dataset

# Stream without downloading full dataset
dataset = load_dataset(
    "Exploration-Lab/iSign",
    streaming=True,
    use_auth_token=True  # Make sure you're logged in
)
```

## 🤖 Training Options

### Option A: Use Pre-trained Model (Recommended)

Search for pre-trained models on iSign:
```bash
huggingface-cli search models --dataset "Exploration-Lab/iSign"
```

If available, download and use:
```python
from transformers import pipeline

classifier = pipeline(
    "video-classification",
    model="model-name",
    use_auth_token=True
)
```

### Option B: Train Your Own Model

See `/app/backend/training/train_isign_model.py` for complete training script.

**Training Requirements:**
- GPU with 16GB+ VRAM (NVIDIA RTX 3090 or better)
- 100+ GB storage
- 24-48 hours training time
- Or use Google Colab Pro / AWS SageMaker

## 🔄 Integration with Beyond App

Once you have a trained model:

1. **Save model to:**
   ```
   /app/backend/models/ml_models/isign_model.pth
   ```

2. **Update ISL service:**
   See `/app/backend/services/isign_recognizer.py`

3. **Test:**
   ```bash
   python /app/backend/scripts/test_isign_model.py
   ```

## 📋 Quick Integration Checklist

- [ ] Create Hugging Face account
- [ ] Accept iSign dataset terms
- [ ] Get HF token
- [ ] Install dependencies
- [ ] Download dataset metadata
- [ ] Search for pre-trained models
- [ ] OR train your own model
- [ ] Integrate into Beyond app
- [ ] Test with camera
- [ ] Deploy!

## 🎯 Next Steps

1. If you want to **use existing model**: Search HF for iSign models
2. If you want to **train**: Run training script with GPU
3. If you want **quick demo**: Use the recognizer we already have with different dataset

See full training guide in `/app/backend/training/TRAINING_GUIDE.md`
