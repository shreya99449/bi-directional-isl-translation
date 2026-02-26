# Camera Troubleshooting Guide

## 🎥 Camera Not Working? Here's How to Fix It

### Quick Solution: Use Demo Mode

If your camera isn't available, **click "Try Demo Mode"** to test the ISL recognition system without a camera. This simulates the recognition feature.

---

## Common Camera Issues & Solutions

### Issue 1: "No Camera Found" Error

**Causes:**
- No physical camera connected to your device
- Camera is disabled in device settings
- Running in a virtual/cloud environment

**Solutions:**

1. **Check Physical Connection:**
   ```
   - Laptop: Built-in camera should work automatically
   - Desktop: Ensure webcam USB is plugged in
   - External webcam: Try different USB ports
   ```

2. **Enable Camera in OS:**
   
   **Windows:**
   - Settings → Privacy → Camera
   - Turn on "Allow apps to access your camera"
   
   **Mac:**
   - System Preferences → Security & Privacy → Camera
   - Check the box next to your browser
   
   **Linux:**
   ```bash
   # Check if camera is detected
   ls -ltrh /dev/video*
   
   # If nothing shows up, install v4l-utils
   sudo apt install v4l-utils
   v4l2-ctl --list-devices
   ```

3. **Use Demo Mode:**
   - Click "Try Demo Mode" button
   - Test the recognition system without camera

---

### Issue 2: "Camera Permission Denied"

**Causes:**
- Browser blocked camera access
- First time using camera on this site
- Browser privacy settings too strict

**Solutions:**

1. **Grant Browser Permission:**
   
   **Chrome/Edge:**
   - Click the camera icon (🎥) in address bar
   - Select "Always allow" → "Done"
   - Refresh the page
   
   **Firefox:**
   - Click the camera icon in address bar
   - Select "Remember this decision"
   - Click "Allow"
   
   **Safari:**
   - Safari menu → Preferences → Websites → Camera
   - Find your site → Select "Allow"

2. **Clear and Retry:**
   ```
   1. Right-click address bar camera icon
   2. Select "Reset permissions"
   3. Refresh page (F5 or Cmd+R)
   4. Click "Start Camera" again
   5. Allow when prompted
   ```

3. **Check Browser Settings:**
   
   **Chrome:**
   - chrome://settings/content/camera
   - Ensure site is not in "Block" list
   
   **Firefox:**
   - about:preferences#privacy
   - Permissions → Camera → Settings
   - Remove site from blocked list

---

### Issue 3: Camera In Use by Another App

**Error:** "Camera already in use" or black screen

**Solutions:**

1. **Close Other Apps:**
   ```
   Common camera-using apps:
   - Zoom, Teams, Skype, Google Meet
   - OBS, Streamlabs
   - Other browser tabs using camera
   - Photo Booth (Mac), Camera app (Windows)
   ```

2. **Restart Browser:**
   - Close ALL browser windows
   - Reopen browser
   - Try camera again

3. **Force Close Camera Processes (Advanced):**
   
   **Windows:**
   ```powershell
   # Open Task Manager (Ctrl+Shift+Esc)
   # Look for processes using camera
   # End those processes
   ```
   
   **Mac:**
   ```bash
   # Find processes using camera
   sudo lsof | grep "AppleCamera"
   
   # Kill those processes (replace PID)
   sudo kill -9 [PID]
   ```
   
   **Linux:**
   ```bash
   # Find processes using video device
   sudo lsof /dev/video0
   
   # Kill process
   sudo kill -9 [PID]
   ```

---

### Issue 4: Black Screen but Camera Light On

**Causes:**
- Camera initialized but stream not displaying
- Browser compatibility issue

**Solutions:**

1. **Refresh the Page:**
   - Press F5 or Cmd+R
   - Try "Start Camera" again

2. **Try Different Browser:**
   - Chrome (recommended)
   - Firefox
   - Edge
   - Safari (Mac)

3. **Update Browser:**
   - Check for browser updates
   - Install latest version
   - Restart browser

4. **Use Demo Mode:**
   - Works without camera
   - Click "Try Demo Mode"

---

### Issue 5: Poor Camera Quality / Laggy Feed

**Solutions:**

1. **Close Resource-Heavy Apps:**
   - Close unnecessary browser tabs
   - Stop video streaming apps
   - Close heavy software

2. **Improve Lighting:**
   - Face a light source
   - Avoid backlighting
   - Use consistent lighting

3. **Clean Camera Lens:**
   - Gently wipe with microfiber cloth
   - Check for dust/smudges

4. **Lower Video Quality (if needed):**
   - Browser automatically adjusts
   - Ensure stable internet connection

---

## Browser Compatibility

### ✅ Fully Supported
- Chrome 87+ (recommended)
- Firefox 85+
- Edge 87+
- Safari 14+ (Mac)
- Opera 73+

### ⚠️ Limited Support
- Internet Explorer (not recommended)
- Old browser versions (update required)

### ❌ Not Supported
- Text-only browsers
- Server environments without display

---

## Testing Your Camera

### Quick Camera Test

1. **Visit:** https://webcamtests.com/
2. **Click "Test my cam"**
3. **Check if camera works**

If camera works there but not in Beyond:
- Clear browser cache
- Reset site permissions
- Try incognito/private mode

---

## Using Demo Mode (No Camera Needed)

Perfect for:
- ✅ Testing the app without camera
- ✅ Demonstrating ISL recognition
- ✅ Environments without camera
- ✅ Privacy-conscious testing

**How to use:**
1. Go to ISL to Text tab
2. Click "Try Demo Mode"
3. Click "Start Recognition"
4. Watch simulated ISL signs appear

**Note:** Demo mode uses mock data but shows how the real system works!

---

## HTTPS Requirement

**Important:** Camera access requires HTTPS (secure connection)

**Local Development:**
- `http://localhost` ✅ (works)
- `http://127.0.0.1` ✅ (works)

**Production:**
- `https://your-domain.com` ✅ (required)
- `http://your-domain.com` ❌ (won't work)

---

## Still Not Working?

### Debugging Steps

1. **Open Browser Console:**
   - Press F12 (Windows/Linux)
   - Press Cmd+Option+I (Mac)
   - Go to "Console" tab

2. **Look for Errors:**
   ```
   Common errors:
   - NotFoundError: No camera device
   - NotAllowedError: Permission denied
   - NotReadableError: Camera in use
   - OverconstrainedError: Settings not supported
   ```

3. **Try Each Solution:**
   - Grant permissions
   - Close other apps
   - Restart browser
   - Update browser
   - **Use Demo Mode**

4. **Contact Support:**
   - Share console errors
   - Mention browser and OS version
   - Describe what happens when you click "Start Camera"

---

## Pro Tips

### For Best Results:

1. **Lighting:**
   - Face a window or light source
   - Avoid shadows on hands
   - Consistent, bright lighting

2. **Camera Position:**
   - Camera at eye level
   - Hands visible in frame
   - Neutral background

3. **Performance:**
   - Close unnecessary tabs
   - Good internet connection
   - Updated browser

4. **Privacy:**
   - Camera only activates when you click "Start Camera"
   - Red "Recording" indicator shows when active
   - Click "Stop Camera" to turn off
   - No video is saved or transmitted (except for recognition)

---

## Quick Reference

| Problem | Quick Fix |
|---------|-----------|
| No camera found | Use Demo Mode or connect camera |
| Permission denied | Click camera icon in address bar → Allow |
| Black screen | Refresh page, check if another app is using camera |
| Laggy feed | Close other apps, improve lighting |
| Not working at all | **Click "Try Demo Mode"** |

---

## ✅ Demo Mode is Always Available!

**Can't get camera working?** No problem!

Just click **"Try Demo Mode"** and you can still:
- ✅ Test ISL recognition system
- ✅ See how text conversion works
- ✅ Demo the app to others
- ✅ Learn ISL signs

The demo mode simulates the exact functionality without needing a camera!

---

**Need more help?** Check browser console (F12) for specific error messages.
