import os
import sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
LETTERS_DIR = os.path.join(ROOT, 'letters')

if not os.path.isdir(LETTERS_DIR):
    print('letters directory not found:', LETTERS_DIR)
    sys.exit(1)

def compose_word_image(word, arr=None):
    if arr is None:
        arr = list('abcdefghijklmnopqrstuvwxyz')
    imgs = []
    for ch in word:
        if ch in arr:
            path = os.path.join(LETTERS_DIR, f"{ch}.jpg")
            if os.path.exists(path):
                try:
                    im = Image.open(path).convert('RGB')
                    imgs.append(im)
                except Exception as e:
                    print('cannot open', path, e)
    if not imgs:
        return None
    heights = [im.height for im in imgs]
    max_h = max(heights)
    resized = []
    # use LANCZOS if available
    resample = getattr(Image, 'Resampling', None)
    if resample is not None:
        res = Image.Resampling.LANCZOS
    else:
        res = getattr(Image, 'LANCZOS', Image.BICUBIC)
    for im in imgs:
        w = int(im.width * (max_h / im.height))
        resized.append(im.resize((w, max_h), resample=res))
    total_w = sum(im.width for im in resized)
    new_im = Image.new('RGB', (total_w, max_h), (255,255,255))
    x = 0
    for im in resized:
        new_im.paste(im, (x,0))
        x += im.width
    return new_im

def compose_sentence(sentence):
    words = sentence.lower().split()
    word_images = []
    for w in words:
        wi = compose_word_image(w)
        if wi is None:
            print('word skipped (no letters):', w)
        else:
            word_images.append(wi)
    if not word_images:
        return None
    max_h = max(im.height for im in word_images)
    gap = int(max_h * 0.2)
    total_w = sum(im.width for im in word_images) + gap*(len(word_images)-1)
    if total_w > 10000:
        print('resulting image too wide:', total_w)
        return None
    out = Image.new('RGB', (total_w, max_h), (255,255,255))
    x = 0
    for idx, im in enumerate(word_images):
        y = (max_h - im.height)//2
        out.paste(im, (x,y))
        x += im.width
        if idx < len(word_images)-1:
            x += gap
    return out

def main():
    if len(sys.argv) > 1:
        sentence = ' '.join(sys.argv[1:])
    else:
        sentence = 'how are you'
    print('Composing sentence:', sentence)
    out = compose_sentence(sentence)
    if out is None:
        print('Could not compose image for sentence')
        sys.exit(2)
    out_path = os.path.join(ROOT, 'out.png')
    out.save(out_path)
    print('Saved composed image to', out_path)

if __name__ == "__main__":
    main()
