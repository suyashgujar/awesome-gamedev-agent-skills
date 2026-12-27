"""Ages and scratches the photograph that tests/portrait.tscn takes of the Pell family, and cuts the film faces from it.
python3 portrait.py photograph.png"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
P = sys.argv[1]; TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/tex")
im = ImageOps.autocontrast(Image.open(P).convert("L").crop((400, 250, 1500, 1020)).resize((1000, 700)).filter(ImageFilter.GaussianBlur(1.1)), 1); im = ImageOps.colorize(im, (26, 18, 12), (214, 190, 148), (104, 78, 54)); SX, SY = 732, 500; d = ImageDraw.Draw(im); r = random.Random(3)
for _ in range(120): a = r.uniform(0, 6.28); x, y = SX + r.gauss(0, 24), SY + r.gauss(0, 28); d.line((x - 46 * math.cos(a), y - 54 * math.sin(a), x + 46 * math.cos(a), y + 54 * math.sin(a)), (222, 206, 172), r.choice((1, 2, 2, 3)))
im = im.filter(ImageFilter.GaussianBlur(.6)); im.save(f"{TEX}/family_diff.jpg", quality=90)

# Three faces for the birthday film: soft, close and overexposed
import numpy as np
src = Image.open(P).convert("L")
def close(name, cx, cy, w):
    h = int(w * .75); a = src.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)).resize((768, 576)).filter(ImageFilter.GaussianBlur(5))
    a = np.asarray(ImageOps.autocontrast(a, 2), float) / 255; y, x = np.mgrid[-1:1:576j, -1:1:768j]; v = np.clip(1.15 - .85 * (x * x + y * y), 0, 1); a = np.clip(a ** 1.5 * v * 1.1, 0, 1)
    ImageOps.colorize(Image.fromarray((a * 255).astype("uint8")), (20, 11, 6), (236, 188, 120), (120, 72, 36)).save(f"{TEX}/film_{name}.jpg", quality=88)
close("edith", 1205, 500, 440); close("clara", 655, 800, 370); close("thomas", 1205, 805, 370)
