**Quick Run Guide (Windows PowerShell)**

This file contains step-by-step PowerShell commands and troubleshooting notes to run the GUI app in `main2.py` on Windows.

Prerequisites
- Python 3.8+ installed and on PATH
- Internet access (used by Google speech recognition and `googletrans`)

1) Open PowerShell and change to the project folder

```powershell
cd 'C:\Users\ADMIN\Desktop\Automatic-Indian-Sign-Language-Translator-main'
```

2) Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

3) Install PyTorch (CPU) — choose the correct command from https://pytorch.org if you have a GPU. For CPU:

```powershell
pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision torchaudio
```

4) Install remaining Python dependencies

```powershell
pip install -r requirements.txt
```

Notes on problem packages
- `pyaudio`: Commonly fails on Windows due to missing build tools. Install via `pipwin`:

```powershell
pip install pipwin
pipwin install pyaudio
```

- `pocketsphinx`: May require Visual C++ build tools. If `pip install pocketsphinx` fails, install the Visual Studio Build Tools (C++). Alternatively skip offline recognition and use online Google recognizer (used by `main2.py`).

- `googletrans`: The free `googletrans` package (`3.1.0a0`) sometimes breaks due to upstream changes. If translation fails, you can:
  - Remove translation calls (the app still works for English), or
  - Replace with a paid Google Translate API or `deep-translator`.

5) Run the GUI

```powershell
python main2.py
```

Behavior and tips
- The GUI has two buttons: `Speak` (uses microphone) and `Enter Text` (manual text).
- Microphone access: ensure Windows Settings → Privacy → Microphone allows apps to use the mic.
- If audio recognition errors appear, check your selected input device and try again.
- `ISL_Gifs/` and `letters/` must exist in the same folder; missing assets will raise errors when trying to show a GIF or letter image.

If you want a fully offline flow
- Use `recognize_sphinx` from `SpeechRecognition` (requires `pocketsphinx`) but expect lower accuracy.

Advanced: Running smoke-check of imports
You can quickly check that all required Python packages import correctly (this will not test microphone or GUI):

```powershell
python - <<'PY'
import importlib
pkgs = ['speech_recognition','numpy','matplotlib','cv2','easygui','PIL','googletrans','torch','timm','transformers','xgboost']
for p in pkgs:
    try:
        importlib.import_module(p)
        print(p, 'OK')
    except Exception as e:
        print(p, 'IMPORT ERROR:', e)
PY
```

If you want, I can:
- Run a smoke import test in this workspace to list missing packages (I can't access your microphone here, but I can run import checks). 
- Pin a more conservative `requirements.txt` with versions matching your environment.

---
File: `README-RUN.md` — created to help run `main2.py` on Windows PowerShell.
