# Quick Start: Upload Your ISL Videos

## 🚀 Simple 3-Step Process

### Step 1: Access Upload Page
Open this URL in your browser:
```
http://localhost:3000/upload.html
```
OR
```
https://your-app-url/upload.html
```

### Step 2: Upload Videos
1. Download all videos from your Google Drive folder
2. Drag and drop them onto the upload page
3. OR click "Choose Files" and select all videos at once
4. Click "Upload & Process Videos"

### Step 3: Done!
The app will automatically:
- Upload all videos to the correct folders
- Generate the video mapping
- Refresh the service
- Redirect you back to the main app

---

## 📝 Video Naming Guide

**For best results, rename your videos before uploading:**

### Letters (A-Z)
- `a.mp4`, `b.mp4`, `c.mp4` ... `z.mp4`

### Common Words
- `hello.mp4`
- `thank.mp4`  
- `you.mp4`
- `please.mp4`
- `sorry.mp4`
- `yes.mp4`
- `no.mp4`
- `help.mp4`
- `water.mp4`
- `food.mp4`

### Phrases (use underscores)
- `good_morning.mp4`
- `how_are_you.mp4`
- `thank_you.mp4`

---

## 🎯 Expected Result

After uploading, try typing in the Text to ISL section:
- "hello" → Shows hello.mp4 animation
- "abc" → Shows a.mp4, b.mp4, c.mp4 in sequence
- "thank you" → Shows thank.mp4 and y, o, u letter animations

---

## ⚡ Quick Commands (Alternative Method)

If you prefer command line:

```bash
# 1. Create a folder with your downloaded videos
mkdir ~/isl_videos_to_upload

# 2. Copy videos into categorized folders
mkdir -p ~/isl_videos_to_upload/{words,letters,phrases}

# 3. Move videos to appropriate folders
mv ~/Downloads/hello.mp4 ~/isl_videos_to_upload/words/
mv ~/Downloads/a.mp4 ~/isl_videos_to_upload/letters/
mv ~/Downloads/good_morning.mp4 ~/isl_videos_to_upload/phrases/

# 4. Copy all to backend
cp -r ~/isl_videos_to_upload/* /app/backend/static/isl_videos/

# 5. Generate mapping
python /app/backend/scripts/download_isl_videos.py

# 6. Restart backend
sudo supervisorctl restart backend
```

---

## 🔍 Verify Upload

Check how many videos were uploaded:
```bash
curl http://localhost:8001/api/isl/stats
```

You should see:
```json
{
  "videos_available": {
    "words": 10,
    "letters": 26,
    "phrases": 5
  }
}
```

---

## 🐛 Troubleshooting

**Issue: Videos not playing**
- Ensure videos are .mp4 format
- Check file names are lowercase
- Try re-uploading

**Issue: Upload page not loading**
- Make sure frontend is running
- Access directly: `http://localhost:3000/upload.html`

**Issue: Videos upload but don't show**
- Click refresh mapping: `POST /api/isl/refresh-mapping`
- OR restart backend: `sudo supervisorctl restart backend`

---

## ✅ Ready to Test!

Once uploaded, go to the main app and try:
1. Enter "hello world" in Text to ISL
2. Click "Convert to ISL"  
3. Click "Play Animation"
4. Watch the ISL signs play in sequence!

---

**Need the upload page?** 
It's already created at: `/app/frontend/public/upload.html`
Just visit it in your browser!
