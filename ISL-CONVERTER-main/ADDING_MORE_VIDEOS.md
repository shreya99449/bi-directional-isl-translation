# Adding More ISL Videos Later

## 🎯 Yes! You Can Add Videos Anytime

There are 3 easy methods to add more ISL videos:

---

## Method 1: Using the Upload Interface (Easiest)

1. **Click "Upload Videos"** button (purple button in navigation)
2. **Select new videos** or drag & drop them
3. **Click "Upload & Process Videos"**
4. **Done!** Videos automatically integrated

**Benefits:**
- No technical knowledge needed
- Automatic categorization (words/letters/phrases)
- Instant refresh of video mapping
- Works from anywhere in the app

---

## Method 2: Manual Upload via Command Line

```bash
# 1. Copy your new video to the appropriate folder
cp ~/Downloads/new_word.mp4 /app/backend/static/isl_videos/words/

# 2. Refresh the video mapping
python /app/backend/scripts/download_isl_videos.py

# 3. Tell backend to reload (choose one):
# Option A: Via API
curl -X POST http://localhost:8001/api/isl/refresh-mapping

# Option B: Restart backend
sudo supervisorctl restart backend
```

**Folder Structure:**
```
/app/backend/static/isl_videos/
├── words/          # Single word signs (hello.mp4, thanks.mp4)
├── letters/        # Alphabet (a.mp4, b.mp4, c.mp4)
└── phrases/        # Multi-word (good_morning.mp4, how_are_you.mp4)
```

---

## Method 3: Bulk Upload Multiple Videos

```bash
# If you have many videos in a folder
SOURCE="/path/to/new/videos"

# Copy all word videos
cp $SOURCE/words/*.mp4 /app/backend/static/isl_videos/words/

# Copy all letter videos
cp $SOURCE/letters/*.mp4 /app/backend/static/isl_videos/letters/

# Refresh mapping
python /app/backend/scripts/download_isl_videos.py

# Reload backend
sudo supervisorctl restart backend
```

---

## 📝 Video Naming Rules (Important)

**For proper auto-categorization:**

### Words
- ✅ `hello.mp4`
- ✅ `goodbye.mp4`
- ✅ `water.mp4`
- ❌ `Hello.mp4` (use lowercase)
- ❌ `hello world.mp4` (no spaces)

### Letters
- ✅ `a.mp4`, `b.mp4`, `z.mp4`
- ❌ `A.mp4` (use lowercase)

### Phrases
- ✅ `good_morning.mp4`
- ✅ `thank_you.mp4`
- ✅ `how_are_you.mp4`
- ❌ `good morning.mp4` (use underscores, not spaces)

---

## 🔄 What Happens When You Add Videos

1. **Video is saved** to appropriate category folder
2. **Video mapping updated** (JSON file regenerated)
3. **Backend service refreshed** (new signs available)
4. **Immediately available** in Text-to-ISL converter

---

## 📊 Check Your Videos

### View Current Count
```bash
curl http://localhost:8001/api/isl/stats
```

**Output shows:**
```json
{
  "videos_available": {
    "words": 125,      ← Your word videos
    "letters": 26,     ← Your letter videos
    "phrases": 0       ← Your phrase videos
  },
  "total_signs": 151   ← Total available
}
```

### List All Available Signs
```bash
curl http://localhost:8001/api/isl/available-signs
```

---

## ⚡ Quick Test After Adding

```bash
# 1. Add a new video
cp new_sign.mp4 /app/backend/static/isl_videos/words/

# 2. Refresh
curl -X POST http://localhost:8001/api/isl/refresh-mapping

# 3. Test it works
curl -I http://localhost:8001/api/isl/isl-video/new_sign
# Should return: HTTP/1.1 200 OK

# 4. Try in the app
# Type "new sign" in Text-to-ISL and it should work!
```

---

## 🎨 Best Practices

### Video Quality
- **Resolution:** 720p or 1080p recommended
- **Format:** .mp4 (H.264 codec)
- **Size:** Keep under 5MB per video for fast loading
- **Duration:** 1-3 seconds per sign is ideal

### Naming Convention
- Always use **lowercase**
- Replace spaces with **underscores** for phrases
- Keep names **short and clear**
- Match the **actual ISL sign** name

### Organization
- **Words:** Common vocabulary, verbs, nouns
- **Letters:** A-Z alphabet signs
- **Phrases:** Multi-word expressions (use underscores)

---

## 🔧 Troubleshooting

### Video not showing after upload?
```bash
# Check if file exists
ls -lh /app/backend/static/isl_videos/words/yourfile.mp4

# Regenerate mapping
python /app/backend/scripts/download_isl_videos.py

# Hard refresh backend
sudo supervisorctl restart backend
```

### Video exists but not playing?
- Check video format is .mp4
- Verify video isn't corrupted
- Try re-encoding: `ffmpeg -i input.mp4 -c:v libx264 output.mp4`

### Can't find the video in app?
- Check spelling matches exactly (lowercase!)
- Refresh mapping endpoint
- Clear browser cache and reload

---

## 📈 Scaling Your Library

You can add as many videos as you want! The system will:
- ✅ Handle hundreds or thousands of videos
- ✅ Automatically categorize based on filename
- ✅ Keep track in video_mapping.json
- ✅ Serve them efficiently via backend API

**Current Capacity:** Unlimited (limited only by disk space)

---

## 💡 Pro Tips

1. **Batch Upload:** Use the upload interface to add multiple videos at once
2. **Organize First:** Rename videos before uploading for easier management
3. **Test Individual:** Add and test one video first before bulk uploading
4. **Backup Mapping:** Keep a copy of video_mapping.json after updates
5. **Document New Signs:** Keep a list of what you've added

---

## 🎯 Example: Adding a New Sign

**Scenario:** You get a new ISL video for "computer"

```bash
# 1. Upload via interface (easiest)
- Click "Upload Videos"
- Select computer.mp4
- Upload done!

# OR via command line:
cp ~/Downloads/computer.mp4 /app/backend/static/isl_videos/words/
python /app/backend/scripts/download_isl_videos.py
sudo supervisorctl restart backend

# 2. Test it
# Go to app → Text to ISL → Type "computer" → Convert → Play
# You should see your new ISL sign!
```

---

## ✅ Summary

**Yes, you can add videos anytime!**
- Use the "Upload Videos" button (easiest)
- Or manually copy to folders
- System auto-detects and refreshes
- No limit on number of videos
- Changes take effect immediately

Your ISL library can grow infinitely! 🚀
