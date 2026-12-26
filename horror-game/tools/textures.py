"""Resize the scanned materials into ../assets/tex as <name>_diff/_nor/_arm.jpg"""
import os, glob
from PIL import Image
from fetch_assets import SRC, TEX, ACG
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/tex")
os.makedirs(OUT, exist_ok=True)
SMALL = {"arm"}
for a in TEX + ACG:
    for k in ("diff", "nor", "arm"):
        p = f"{SRC}/tex/{a}_{k}.jpg"
        if k == "arm" and not os.path.exists(p):
            r = Image.open(f"{SRC}/tex/{a}_rough.jpg").convert("L")
            im = Image.merge("RGB", (Image.new("L", r.size, 255), r, Image.new("L", r.size, 0)))
        else:
            im = Image.open(p).convert("RGB")
        s = 512 if k in SMALL else 1024
        im.resize((s, s), Image.LANCZOS).save(f"{OUT}/{a}_{k}.jpg", quality=80 if k == "nor" else 84)
