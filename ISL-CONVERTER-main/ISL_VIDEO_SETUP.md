# ISL Video Setup Guide

## 📥 Downloading Videos from Google Drive

### Step 1: Access the Google Drive Folder
Open the Google Drive link: https://drive.google.com/drive/folders/1cVPV0N1aEmx1AmUTe4Yr0743L7Zr06it?usp=drive_link

### Step 2: Download All Videos
1. Click the three dots menu (⋮) in the top right
2. Select "Download" to download all files
3. Wait for the download to complete (will be a .zip file if multiple files)
4. Extract the downloaded files to your local machine

---

## 📁 Organizing Videos

### Directory Structure
Create the following folder structure in your backend:

```
/app/backend/static/isl_videos/
├── words/          # Word-level ISL signs
├── letters/        # Alphabet A-Z ISL signs  
└── phrases/        # Common phrase ISL signs
```

### Naming Convention
**IMPORTANT: All video files must follow this naming:**

- **Word videos**: `hello.mp4`, `thank.mp4`, `goodbye.mp4`, `yes.mp4`, etc.
- **Letter videos**: `a.mp4`, `b.mp4`, `c.mp4`, ..., `z.mp4`
- **Phrase videos**: `good_morning.mp4`, `how_are_you.mp4`, etc.

**Rules:**
- All lowercase
- No spaces (use underscores for phrases)
- .mp4 format only
- Match the sign/word exactly

---

## 🚀 Setup Script

### Option 1: Manual Setup
1. Copy downloaded videos to the appropriate folders:
   ```bash
   # Example for word videos
   cp ~/Downloads/hello.mp4 /app/backend/static/isl_videos/words/
   cp ~/Downloads/thank.mp4 /app/backend/static/isl_videos/words/
   
   # Example for letter videos
   cp ~/Downloads/a.mp4 /app/backend/static/isl_videos/letters/
   cp ~/Downloads/b.mp4 /app/backend/static/isl_videos/letters/
   ```

2. Run the setup script to generate mapping:
   ```bash
   python /app/backend/scripts/download_isl_videos.py
   ```

### Option 2: Bulk Upload Script
Save this script as `upload_videos.sh`:

```bash
#!/bin/bash

# Path to your downloaded videos
SOURCE_DIR="$HOME/Downloads/ISL_Videos"

# Destination paths
WORDS_DIR="/app/backend/static/isl_videos/words"
LETTERS_DIR="/app/backend/static/isl_videos/letters"
PHRASES_DIR="/app/backend/static/isl_videos/phrases"

# Create directories
mkdir -p "$WORDS_DIR" "$LETTERS_DIR" "$PHRASES_DIR"

# Copy word videos (assuming they're in a 'words' subfolder in downloads)
if [ -d "$SOURCE_DIR/words" ]; then
    cp "$SOURCE_DIR/words"/*.mp4 "$WORDS_DIR/"
    echo "✓ Copied word videos"
fi

# Copy letter videos  
if [ -d "$SOURCE_DIR/letters" ]; then
    cp "$SOURCE_DIR/letters"/*.mp4 "$LETTERS_DIR/"
    echo "✓ Copied letter videos"
fi

# Copy phrase videos
if [ -d "$SOURCE_DIR/phrases" ]; then
    cp "$SOURCE_DIR/phrases"/*.mp4 "$PHRASES_DIR/"
    echo "✓ Copied phrase videos"
fi

# Generate mapping
python /app/backend/scripts/download_isl_videos.py

echo "✓ Setup complete!"
```

Run it:
```bash
chmod +x upload_videos.sh
./upload_videos.sh
```

---

## 🔄 Verifying Setup

### Check Videos Are in Place
```bash
# Count videos by category
echo "Words: $(ls -1 /app/backend/static/isl_videos/words/*.mp4 2>/dev/null | wc -l)"
echo "Letters: $(ls -1 /app/backend/static/isl_videos/letters/*.mp4 2>/dev/null | wc -l)"
echo "Phrases: $(ls -1 /app/backend/static/isl_videos/phrases/*.mp4 2>/dev/null | wc -l)"
```

### Check Video Mapping
```bash
cat /app/backend/static/isl_videos/video_mapping.json
```

### Test API Endpoint
```bash
# Test if video is accessible
curl -I http://localhost:8001/api/isl/isl-video/hello

# Should return 200 OK with video/mp4 content-type
```

---

## 🎯 Expected Video List

Based on common ISL signs, you should have videos for:

### Essential Words (Priority)
- **Greetings**: hello, goodbye, namaste
- **Courtesy**: please, thank, sorry, welcome  
- **Yes/No**: yes, no
- **Help**: help, need
- **Family**: mother, father, brother, sister, family
- **Common**: water, food, home, friend, love

### Alphabet (A-Z)
All 26 letter videos: a.mp4 through z.mp4

### Numbers (Optional)
- one through ten (one.mp4 ... ten.mp4)

---

## 🐛 Troubleshooting

### Issue: "Video not yet available" message
**Solution:** 
- Check file exists in correct folder
- Verify filename matches exactly (lowercase, correct spelling)
- Run the mapping script again: `python /app/backend/scripts/download_isl_videos.py`
- Restart backend: `sudo supervisorctl restart backend`

### Issue: Videos not playing in browser
**Solution:**
- Ensure videos are .mp4 format
- Check video codecs are browser-compatible (H.264)
- Try re-encoding: `ffmpeg -i input.mp4 -c:v libx264 -c:a aac output.mp4`

### Issue: Slow video loading
**Solution:**
- Optimize video size: Keep under 5MB per video
- Reduce resolution: 720p (1280x720) or lower
- Compress: `ffmpeg -i input.mp4 -crf 28 output.mp4`

---

## 📊 Video Statistics

After setup, check the stats endpoint:
```bash
curl http://localhost:8001/api/isl/stats
```

Expected output:
```json
{
  "total_recognitions": 0,
  "total_translations": 0,
  "available_words": 50,
  "available_letters": 26,
  "total_signs": 76
}
```

---

## 🔄 Adding New Videos Later

1. Add new video file to appropriate folder:
   ```bash
   cp new_sign.mp4 /app/backend/static/isl_videos/words/
   ```

2. Regenerate mapping:
   ```bash
   python /app/backend/scripts/download_isl_videos.py
   ```

3. Refresh service (or restart backend):
   ```bash
   curl -X POST http://localhost:8001/api/isl/refresh-mapping
   # OR
   sudo supervisorctl restart backend
   ```

---

## ✅ Final Checklist

- [ ] Downloaded all videos from Google Drive
- [ ] Created folder structure: words/, letters/, phrases/
- [ ] Renamed videos to match naming convention
- [ ] Copied videos to correct folders
- [ ] Ran setup script: `python /app/backend/scripts/download_isl_videos.py`
- [ ] Verified video_mapping.json exists
- [ ] Restarted backend: `sudo supervisorctl restart backend`
- [ ] Tested at least one video in the browser
- [ ] Checked /api/isl/stats endpoint shows correct counts

---

## 📞 Need Help?

If you encounter issues:
1. Check backend logs: `tail -f /var/log/supervisor/backend.*.log`
2. Verify folder permissions: `ls -la /app/backend/static/isl_videos/`
3. Test file access: `file /app/backend/static/isl_videos/words/hello.mp4`

---

**Ready to test?** Try converting "hello world" in the Beyond app! 🎉
