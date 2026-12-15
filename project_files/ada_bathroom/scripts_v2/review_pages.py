# Final-review ADA room plan v6 + cutaway v8 with their Montserrat titles blanked (the assignment PDF adds a Cormorant title).
import sys
from PIL import Image, ImageDraw
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert('RGB'); w, h = im.size
    ImageDraw.Draw(im).rectangle([0, 0, int(w * 0.45), int(h * 0.125)], fill='white')
    im = im.resize((3400, 2200), Image.LANCZOS); im.save(dst); print(dst)
