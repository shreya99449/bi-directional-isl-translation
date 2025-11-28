import speech_recognition as sr
import numpy as np
import matplotlib.pyplot as plt
import cv2
from easygui import enterbox
import os
from PIL import Image, ImageTk
from itertools import count
import tkinter as tk
import string
import threading
import queue
import re
try:
    import pyttsx3
except Exception:
    pyttsx3 = None

# TTS queue and worker (initialized in main)
tts_queue = None
tts_thread = None

# Display timing (seconds) - adjustable by the user via GUI scale
DISPLAY_PAUSE = 1.2
try:
    from googletrans import Translator
except Exception:
    Translator = None

# Pillow resampling compatibility: Pillow 10 removed Image.ANTIALIAS
try:
    RESAMPLE = Image.Resampling.LANCZOS
except Exception:
    RESAMPLE = getattr(Image, 'LANCZOS', Image.BICUBIC)


# Helper: normalize phrases for matching GIF filenames
def _normalize_phrase(s: str) -> str:
    if s is None:
        return ""
    s = s.lower()
    # remove punctuation
    s = re.sub(r"[{}]".format(re.escape(string.punctuation)), "", s)
    # collapse whitespace
    s = " ".join(s.split())
    return s


# Build a set of available gif base names (normalized)
def get_available_gif_names(gif_dir='ISL_Gifs'):
    names = set()
    mapping = {}
    try:
        for fn in os.listdir(gif_dir):
            base, ext = os.path.splitext(fn)
            if ext.lower() in ['.gif', '.mp4', '.png', '.jpg', '.jpeg']:
                norm = _normalize_phrase(base)
                names.add(norm)
                nospace = norm.replace(' ', '')
                names.add(nospace)
                mapping[norm] = fn
                mapping[nospace] = fn
    except Exception:
        pass
    return names, mapping


# Function to process text or speech input and show corresponding ISL gif or images
def process_input(a, isl_gif, arr, translator, result_label):
    try:
        # Display recognized Hindi text if it's not ASCII
        if not a.isascii():
            result_label.config(text=f'Recognized (Hindi): {a}')
            result_label.update_idletasks()  # Force update the GUI to show Hindi text

            translated_text = translator.translate(a, src='hi', dest='en').text.lower()
            result_label.config(text=f'Translated Text: {translated_text}')
            a = translated_text

        for c in string.punctuation:
            a = a.replace(c, "")

        if a in ['goodbye', 'good bye', 'bye']:
            result_label.config(text="Oops! Time to say goodbye")
            return False

        # normalize the incoming phrase for matching
        a_norm = _normalize_phrase(a)
        a_nospace = a_norm.replace(' ', '')

        # isl_gif may be a tuple (names_set, mapping) returned from get_available_gif_names
        names_set = None
        mapping = None
        if isinstance(isl_gif, tuple) and len(isl_gif) == 2:
            names_set, mapping = isl_gif
        elif isinstance(isl_gif, (set, list)):
            names_set = set()
            mapping = {}
            for s in isl_gif:
                if not isinstance(s, str):
                    continue
                norm = _normalize_phrase(s)
                names_set.add(norm)
                names_set.add(norm.replace(' ', ''))
                mapping[norm] = s
                mapping[norm.replace(' ', '')] = s

        if (names_set is not None) and (a_norm in names_set or a_nospace in names_set):
            fn = None
            if mapping is not None:
                fn = mapping.get(a_norm) or mapping.get(a_nospace)
            if fn is None:
                cand1 = a_norm
                cand2 = a_nospace
                for cand in (cand1, cand2):
                    for ext in ('.gif', '.mp4', '.png', '.jpg', '.jpeg'):
                        p = os.path.join('ISL_Gifs', cand + ext)
                        if os.path.exists(p):
                            fn = cand + ext
                            break
                    if fn:
                        break
            if fn:
                class ImageLabel(tk.Label):
                    """A label that displays images, and plays them if they are gifs"""

                    def load(self, im):
                        if isinstance(im, str):
                            im = Image.open(im)
                        self.loc = 0
                        self.frames = []

                        try:
                            for i in count(1):
                                self.frames.append(ImageTk.PhotoImage(im.copy()))
                                im.seek(i)
                        except EOFError:
                            pass

                        try:
                            self.delay = im.info['duration']
                        except:
                            self.delay = 100

                        if len(self.frames) == 1:
                            self.config(image=self.frames[0])
                        else:
                            self.next_frame()

                    def unload(self):
                        self.config(image=None)
                        self.frames = None

                    def next_frame(self):
                        if self.frames:
                            self.loc += 1
                            self.loc %= len(self.frames)
                            self.config(image=self.frames[self.loc])
                            self.after(self.delay, self.next_frame)

                gif_window = tk.Toplevel()
                lbl = ImageLabel(gif_window)
                lbl.pack()
                gif_path = os.path.join('ISL_Gifs', fn)
                lbl.load(gif_path)
                # Ensure frames are unloaded when the gif window is closed to avoid
                # Image destructor calling tkinter from non-main threads.
                def _on_gif_close(win=gif_window, label=lbl):
                    try:
                        label.unload()
                    except Exception:
                        pass
                    try:
                        win.destroy()
                    except Exception:
                        pass

                gif_window.protocol('WM_DELETE_WINDOW', _on_gif_close)
                gif_window.mainloop()
        elif a in isl_gif:
            class ImageLabel(tk.Label):
                """A label that displays images, and plays them if they are gifs"""

        else:
            # Helper: compose a word image by concatenating letter images horizontally
            def compose_word_image(word):
                imgs = []
                found = []
                missing = []
                for ch in word:
                    if ch in arr:
                        path = os.path.join('letters', f"{ch}.jpg")
                        if os.path.exists(path):
                            try:
                                im = Image.open(path).convert('RGB')
                                imgs.append(im)
                                found.append(ch)
                            except Exception:
                                missing.append(ch)
                                continue
                    else:
                        missing.append(ch)
                if not imgs:
                    return None

                # Resize images to have same height while keeping aspect ratio
                heights = [im.height for im in imgs]
                max_h = max(heights)
                resized = []
                for im in imgs:
                    w = int(im.width * (max_h / im.height))
                    resized.append(im.resize((w, max_h), resample=RESAMPLE))

                total_w = sum(im.width for im in resized)
                new_im = Image.new('RGB', (total_w, max_h), (255, 255, 255))
                x = 0
                for im in resized:
                    new_im.paste(im, (x, 0))
                    x += im.width
                # attach debug info
                new_im._found = ''.join(found)
                new_im._missing = ''.join(missing)
                # attach debug info
                new_im._found = ''.join(found)
                new_im._missing = ''.join(missing)
                return new_im

            # Compose a whole sentence by concatenating word images with gaps
            def compose_sentence_image(words_list):
                word_images = []
                for w in words_list:
                    wi = compose_word_image(w)
                    if wi is not None:
                        word_images.append(wi)

                if not word_images:
                    return None

                # All images already have heights normalized in compose_word_image
                heights = [im.height for im in word_images]
                max_h = max(heights)
                # gap between words (20% of height)
                gap = int(max_h * 0.2)
                total_w = sum(im.width for im in word_images) + gap * (len(word_images) - 1)

                # If resulting image is extremely wide, return None to avoid enormous windows
                if total_w > 10000:
                    return None

                new_im = Image.new('RGB', (total_w, max_h), (255, 255, 255))
                x = 0
                for idx, im in enumerate(word_images):
                    # vertically center if heights differ
                    y = (max_h - im.height) // 2
                    new_im.paste(im, (x, y))
                    x += im.width
                    if idx < len(word_images) - 1:
                        x += gap
                return new_im

            # Split into words and display each word as a single concatenated image
            words = a.split()
            # First try to compose the whole sentence into one image
            sent_img = compose_sentence_image(words)
            if sent_img is not None:
                try:
                    img_np = np.asarray(sent_img)
                    result_label.config(text=f"Showing sentence as single image")
                    plt.figure(figsize=(max(6, img_np.shape[1] / 100), max(2, img_np.shape[0] / 100)))
                    plt.axis('off')
                    plt.imshow(img_np)
                    plt.draw()
                    plt.pause(max(1.0, DISPLAY_PAUSE * 1.5))
                    plt.close()
                    return True
                except Exception as e:
                    result_label.config(text=f"Error displaying sentence image: {e}")

            # Fallback: show each word as a single composed image
            for w in words:
                try:
                    word_img = compose_word_image(w)
                    if word_img is None:
                        # fallback: show letters one by one
                        result_label.config(text=f"Word '{w}': no letter images found; showing letters")
                        for ch in w:
                            if ch in arr:
                                path = os.path.join('letters', f"{ch}.jpg")
                                if os.path.exists(path):
                                    im = Image.open(path)
                                    plt.imshow(np.asarray(im))
                                    plt.axis('off')
                                    plt.draw()
                                    plt.pause(max(0.3, DISPLAY_PAUSE * 0.6))
                                    plt.clf()
                        continue

                    # show debug info
                    found = getattr(word_img, '_found', '')
                    missing = getattr(word_img, '_missing', '')
                    result_label.config(text=f"Word '{w}': found letters {found} missing {missing}")

                    img_np = np.asarray(word_img)
                    plt.figure(figsize=(max(4, img_np.shape[1] / 100), max(1, img_np.shape[0] / 100)))
                    plt.axis('off')
                    plt.imshow(img_np)
                    plt.draw()
                    plt.pause(DISPLAY_PAUSE)
                    plt.close()
                except Exception as e:
                    result_label.config(text=f"Error displaying '{w}': {e}")
                    continue
            # After displaying the words/sentence, enqueue for TTS if available
            try:
                if pyttsx3 is not None and tts_queue is not None and a.strip():
                    tts_queue.put(a)
            except Exception:
                pass
        plt.close()
        return True

    except Exception as e:
        result_label.config(text="Error: " + str(e))
        return True


# Function to handle voice input through GUI
def func_voice_input(result_label):
    r = sr.Recognizer()
    translator = Translator() if Translator is not None else None  # Create a Translator object for translation (optional)
    # build available gif names dynamically from the ISL_Gifs folder
    isl_gif = get_available_gif_names('ISL_Gifs')
    arr = list(string.ascii_lowercase)
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        result_label.config(text="I am Listening...")
        result_label.update_idletasks()  # Force update the GUI to show "Listening"
        audio = r.listen(source)

        try:
            a = r.recognize_google(audio, language='hi-IN')  # Recognize Hindi and English input
            result_label.config(text='You Said: ' + a)

            if not process_input(a, isl_gif, arr, translator, result_label):
                return

        except Exception as e:
            result_label.config(text="Error: " + str(e))
        plt.close()


# Function to handle text input
def handle_text_input(result_label):
    # build available gif names dynamically from the ISL_Gifs folder
    isl_gif = get_available_gif_names('ISL_Gifs')
    arr = list(string.ascii_lowercase)
    text_input = enterbox("Enter your text:")

    if text_input:
        result_label.config(text='You Typed: ' + text_input)
        translator = Translator() if Translator is not None else None
        process_input(text_input.lower(), isl_gif, arr, translator, result_label)


# Main GUI setup
def main():
    root = tk.Tk()
    root.title("Audio to Sign Language Converter")

    # Clean shutdown handler: close matplotlib figures and destroy root
    def _on_main_close():
        try:
            plt.close('all')
        except Exception:
            pass
        try:
            # Stop TTS thread gracefully
            try:
                if tts_queue is not None:
                    tts_queue.put(None)
            except Exception:
                pass
            root.destroy()
        except Exception:
            pass

    root.protocol('WM_DELETE_WINDOW', _on_main_close)
    # Start TTS background worker if available
    global tts_queue, tts_thread
    if pyttsx3 is not None:
        tts_queue = queue.Queue()

        def _tts_worker(q):
            try:
                engine = pyttsx3.init()
            except Exception as e:
                print('TTS engine init failed:', e)
                return
            while True:
                try:
                    text = q.get()
                    if text is None:
                        break
                    try:
                        print('TTS speak start:', text)
                        engine.say(text)
                        engine.runAndWait()
                        print('TTS speak done')
                    except Exception as ee:
                        print('Error in TTS speak:', ee)
                except Exception:
                    break
            try:
                engine.stop()
            except Exception:
                pass

        tts_thread = threading.Thread(target=_tts_worker, args=(tts_queue,), daemon=True)
        tts_thread.start()

    result_label = tk.Label(root, text="Welcome! Press a button to start", padx=20, pady=20)
    result_label.pack()
    # Display speed control
    speed_frame = tk.Frame(root)
    speed_frame.pack()
    tk.Label(speed_frame, text='Display speed (sec per word):').pack(side=tk.LEFT)
    speed_var = tk.DoubleVar(value=DISPLAY_PAUSE)
    def _on_speed_change(val):
        global DISPLAY_PAUSE
        try:
            DISPLAY_PAUSE = float(val)
            result_label.config(text=f'Display speed set to {DISPLAY_PAUSE:.2f}s')
        except Exception:
            pass
    speed_scale = tk.Scale(speed_frame, from_=0.5, to=4.0, resolution=0.1, orient=tk.HORIZONTAL, variable=speed_var, command=_on_speed_change)
    speed_scale.pack(side=tk.LEFT, padx=8)
    img = Image.open('signlang.png')
    photo = ImageTk.PhotoImage(img)
    img_label = tk.Label(root, image=photo)
    img_label.pack(pady=20)  # Center the image with padding
    voice_button = tk.Button(root, text="Speak", command=lambda: func_voice_input(result_label))
    voice_button.pack(side=tk.LEFT, padx=10)

    text_button = tk.Button(root, text="Enter Text", command=lambda: handle_text_input(result_label))
    text_button.pack(side=tk.RIGHT, padx=10)

    root.mainloop()


if __name__ == "__main__":
    main()
