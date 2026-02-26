#!/usr/bin/env python3
"""
Script to download ISL videos from Google Drive and organize them
Usage: python download_isl_videos.py
"""

import os
import sys
import json
from pathlib import Path

# Instructions for manual download
print("""
==============================================
ISL VIDEO DOWNLOAD AND SETUP INSTRUCTIONS
==============================================

Since the Google Drive link requires authentication, please follow these steps:

1. DOWNLOAD VIDEOS FROM GOOGLE DRIVE:
   - Open: https://drive.google.com/drive/folders/1cVPV0N1aEmx1AmUTe4Yr0743L7Zr06it?usp=drive_link
   - Click "Download" or download all files
   - Extract if compressed

2. VIDEO ORGANIZATION:
   Create this folder structure in /app/backend/static/isl_videos/
   
   /app/backend/static/isl_videos/
   ├── words/          (for word-level signs like 'hello', 'thank', etc.)
   ├── letters/        (for alphabet A-Z)
   └── phrases/        (for common phrases)

3. VIDEO NAMING CONVENTION:
   - Word videos: hello.mp4, thank.mp4, goodbye.mp4
   - Letter videos: a.mp4, b.mp4, c.mp4, etc.
   - All lowercase, no spaces

4. RUN THIS SCRIPT:
   After organizing videos, run:
   python /app/backend/scripts/download_isl_videos.py

This will:
- Scan the video directories
- Create a mapping JSON file
- Update the ISL service with available signs
==============================================
""")

# Create necessary directories
video_base_path = Path("/app/backend/static/isl_videos")
video_base_path.mkdir(parents=True, exist_ok=True)
(video_base_path / "words").mkdir(exist_ok=True)
(video_base_path / "letters").mkdir(exist_ok=True)
(video_base_path / "phrases").mkdir(exist_ok=True)

# Scan for existing videos
def scan_videos():
    video_mapping = {
        "words": [],
        "letters": [],
        "phrases": []
    }
    
    for category in ["words", "letters", "phrases"]:
        category_path = video_base_path / category
        if category_path.exists():
            for video_file in category_path.glob("*.mp4"):
                sign_name = video_file.stem  # filename without extension
                video_mapping[category].append({
                    "sign": sign_name,
                    "filename": video_file.name,
                    "path": str(video_file.relative_to(video_base_path)),
                    "category": category
                })
    
    return video_mapping

# Scan and save mapping
video_mapping = scan_videos()
mapping_file = video_base_path / "video_mapping.json"
with open(mapping_file, "w") as f:
    json.dump(video_mapping, f, indent=2)

print(f"\n✓ Video directories created at: {video_base_path}")
print(f"✓ Video mapping saved to: {mapping_file}")
print(f"\nFound videos:")
print(f"  - Words: {len(video_mapping['words'])}")
print(f"  - Letters: {len(video_mapping['letters'])}")
print(f"  - Phrases: {len(video_mapping['phrases'])}")
print(f"  - Total: {sum(len(v) for v in video_mapping.values())}")

if sum(len(v) for v in video_mapping.values()) == 0:
    print("\n⚠ No videos found! Please download and organize videos as instructed above.")
else:
    print("\n✓ Setup complete! Videos are ready to use.")
    print("\nAvailable signs:")
    for category, items in video_mapping.items():
        if items:
            print(f"\n{category.upper()}:")
            for item in items[:10]:  # Show first 10
                print(f"  - {item['sign']}")
            if len(items) > 10:
                print(f"  ... and {len(items) - 10} more")
