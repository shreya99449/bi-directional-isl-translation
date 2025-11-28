import os
import sys

letters_dir = os.path.join(os.path.dirname(__file__), '..', 'letters')
letters_dir = os.path.abspath(letters_dir)

if not os.path.isdir(letters_dir):
    print(f"Directory not found: {letters_dir}")
    sys.exit(1)

existing = [f for f in os.listdir(letters_dir) if f.lower().endswith(('.jpg', '.png'))]
letters = set(os.path.splitext(f)[0].lower() for f in existing)

print('letters dir:', letters_dir)
print('letters file count:', len(existing))
print('available letters (sorted):')
print(sorted(letters))
print()

test = 'how are you'
print(f"Checking characters for: '{test}'")
for ch in test:
    if ch.isspace():
        print("<space>")
    else:
        print(f"{ch} -> {'yes' if ch in letters else 'MISSING'}")

missing = [c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in letters]
print()
print('missing letters count:', len(missing))
print('missing letters (sample):', missing[:50])
