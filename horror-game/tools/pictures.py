"""Flat pictures for the models: paintings and carpets (Cleveland Museum of Art, CC0), and the dials, labels, sign and grime maps drawn here."""
import io, math, os, random, sys, concurrent.futures as cf
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy.ndimage import gaussian_filter
from materials import get
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.normpath(HERE + "/../assets/tex") + "/"; F = HERE + "/../assets/fonts/"; SRC = HERE + "/_src/art"; os.makedirs(SRC, exist_ok=True)
ft = lambda n, s: ImageFont.truetype(F + n, s); R = random.Random(5); rng = np.random.default_rng(5)
CMA = dict(carpet="2015.61", art_1="1916.794", art_2="1991.134.2", art_3="1977.117", art_4="1962.259", art_5="1922.220", art_6="1916.823", art_7="1969.53", art_8="1967.19", art_9="1920.3919", map="1949.565", sampler="1929.831")
def museum(k):
    p = f"{SRC}/{k}.jpg"
    if not os.path.exists(p): open(p, "wb").write(get(f"https://openaccess-cdn.clevelandart.org/{CMA[k]}/{CMA[k]}_print.jpg"))
    im = Image.open(p).convert("RGB"); im.thumbnail((2400, 2400)); return im
def aged(im, dark=.7, warm=(1.0, .88, .66)):
    a = np.asarray(im, float) / 255; n = blur(im.size[::-1], 60) * .3 + blur(im.size[::-1], 9) * .12; a = a * dark * np.array(warm) * (1.15 - n[..., None]); return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def blur(sh, s, seed=None):
    n = gaussian_filter((np.random.default_rng(seed) if seed is not None else rng).standard_normal(sh), s, mode="wrap"); n -= n.min(); return n / n.max()
def eq(a): q = np.argsort(np.argsort(a.ravel())).reshape(a.shape) / a.size; return q
def grunge():
    N = 1024; r = eq(sum(blur((N, N), s, i) * w for i, (s, w) in enumerate(((90, 1), (40, .8), (16, .45), (6, .25), (2, .12))))); g = eq(blur((N, N), 1.2, 20) + .7 * blur((N, N), 4, 21))
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, a, l = R.random() * N, R.random() * N, R.gauss(.3, .5), R.expovariate(1 / 90); c = R.randint(60, 255)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N): d.line([(x + ox, y + oy), (x + ox + l * math.cos(a) * .5, y + oy + l * math.sin(a) * .5 + R.gauss(0, 2)), (x + ox + l * math.cos(a), y + oy + l * math.sin(a))], fill=c, width=1)
    b = np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), float) / 255 * 1.3 + eq(blur((N, N), 30, 30)) * .35, 0, 1)
    s = gaussian_filter(np.random.default_rng(40).standard_normal((N, N)), (70, 2.2), mode="wrap"); s = eq(s) * .7 + .3 * eq(blur((N, N), 25, 41))
    Image.fromarray((np.stack([r, g, b, s], -1) * 255).astype(np.uint8), "RGBA").save(O + "grunge.png")
def rugs():
    c = museum("carpet"); w, h = c.size; c = c.crop((int(w * .035), int(h * .02), int(w * .965), int(h * .98))); c = aged(c, .72, (1, .9, .8))
    c.rotate(90, expand=True).resize((2048, 1512), Image.LANCZOS).save(O + "rug_persian_diff.jpg", quality=84)
    w, h = c.size; a, b = int(h * .22), int(h * .5); mid = c.crop((0, a, w, b)); k = 3; H = a + k * (b - a) + (h - b) if False else a * 2 + k * (b - a); r = Image.new("RGB", (w, H)); r.paste(c.crop((0, 0, w, a)), (0, 0))
    for i in range(k): r.paste(mid if i % 2 == 0 else mid.transpose(Image.FLIP_TOP_BOTTOM), (0, a + i * (b - a)))
    r.paste(c.crop((0, h - a, w, h)), (0, H - a)); ImageEnhance.Color(r).enhance(.85).resize((640, 2006), Image.LANCZOS).save(O + "rug_runner_diff.jpg", quality=84)
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N * 2 - 1; q = np.hypot(x, y); t = np.arctan2(y, x); ring = np.floor(q * 17); pal = np.array([(92, 42, 34), (130, 112, 84), (48, 56, 62), (112, 80, 46), (70, 34, 34), (90, 92, 72), (138, 122, 96)]) / 255; col = pal[(ring * 5 + (np.floor(t * 3 + ring) % 3 == 0) * 2).astype(int) % 7]
    f = (q * 17) % 1; braid = .62 + .38 * np.sin(np.pi * f) * (.75 + .25 * np.sin(t * (ring + 1) * 14 + (f > .5) * 3)); a = col * braid[..., None] * (.75 + .35 * blur((N, N), 40)[..., None]); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(O + "rug_round_diff.jpg", quality=86)
def ivory(w, h, c=(203, 190, 156)):
    a = np.array(c) / 255 * (1.05 - .22 * blur((h, w), 30)[..., None] - .10 * blur((h, w), 4)[..., None]); return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def small():
    im = ivory(1024, 1024); d = ImageDraw.Draw(im); C = 512; ink = (28, 22, 18)      # clock dial
    for r in (500, 488, 352, 346): d.ellipse((C - r, C - r, C + r, C + r), outline=ink, width=4)
    for i in range(60):
        a = i * math.tau / 60; r0 = 455 if i % 5 else 440; d.line([(C + 485 * math.sin(a), C - 485 * math.cos(a)), (C + r0 * math.sin(a), C - r0 * math.cos(a))], fill=ink, width=5 if i % 5 else 12)
    for i, t in enumerate("XII I II III IIII V VI VII VIII IX X XI".split()):
        a = i * 30; g = Image.new("L", (260, 130), 0); ImageDraw.Draw(g).text((130, 65), t, font=ft("IMFeENrm28P.ttf", 104), fill=255, anchor="mm"); g = g.rotate(-a, expand=True, resample=Image.BICUBIC); im.paste(ink, (int(C + 395 * math.sin(math.radians(a)) - g.width / 2), int(C - 395 * math.cos(math.radians(a)) - g.height / 2)), g)
    d.text((C, 660), "J. Harrow", font=ft("IMFeENit28P.ttf", 52), fill=ink, anchor="mm"); d.text((C, 712), "Malden", font=ft("IMFeENit28P.ttf", 40), fill=ink, anchor="mm"); im.save(O + "clock_dial_diff.jpg", quality=88)
    im = ivory(512, 512, (214, 206, 180)); d = ImageDraw.Draw(im)                    # pressure gauge
    d.ellipse((12, 12, 500, 500), outline=ink, width=5)
    for i in range(41):
        a = math.radians(-135 + i * 270 / 40); r0 = 200 if i % 5 else 180; d.line([(256 + 225 * math.sin(a), 256 - 225 * math.cos(a)), (256 + r0 * math.sin(a), 256 - r0 * math.cos(a))], fill=(140, 20, 14) if i > 32 else ink, width=4 if i % 5 else 8)
        if i % 10 == 0: d.text((256 + 145 * math.sin(a), 256 - 145 * math.cos(a)), str(i * 4), font=ft("Barlow-Medium.ttf", 46), fill=ink, anchor="mm")
    d.text((256, 360), "LBS / SQ IN", font=ft("Barlow-Medium.ttf", 28), fill=ink, anchor="mm"); im.save(O + "gauge_diff.jpg", quality=88)
    im = Image.fromarray((np.array([30, 40, 34]) * (1.1 - .5 * blur((640, 900), 25)[..., None])).astype(np.uint8)); d = ImageDraw.Draw(im); g = (188, 160, 96)    # the sign by the road
    d.rounded_rectangle((26, 26, 874, 614), 30, outline=g, width=8); d.rounded_rectangle((42, 42, 858, 598), 22, outline=g, width=2); d.text((450, 190), "PELL HOUSE", font=ft("IMFeENrm28P.ttf", 112), fill=g, anchor="mm"); d.line((230, 285, 670, 285), fill=g, width=4); d.ellipse((440, 275, 460, 295), fill=g)
    d.text((450, 375), "Guests received", font=ft("IMFeENit28P.ttf", 78), fill=g, anchor="mm"); d.text((450, 505), "ROOMS", font=ft("IMFeENrm28P.ttf", 84), fill=g, anchor="mm"); n = blur((640, 900), 3); m = Image.fromarray(((n > .66) * 255).astype(np.uint8)); im.paste((58, 48, 38), (0, 0), m); im.save(O + "sign_diff.jpg", quality=88)
    for i, (t, s, c, k) in enumerate((("MALDEN CREAM", "Fine Sherry", (196, 176, 128), (120, 26, 20)), ("Garrow's", "STOUT PORT", (40, 50, 40), (206, 178, 110)), ("SOOTHING SYRUP", "one spoonful at night", (190, 178, 146), (30, 34, 60))), 1):
        im = ivory(512, 384, c); d = ImageDraw.Draw(im); d.rectangle((16, 16, 496, 368), outline=k, width=6); d.rectangle((28, 28, 484, 356), outline=k, width=2); d.text((256, 130), t, font=ft("IMFeENrm28P.ttf", 58), fill=k, anchor="mm"); d.text((256, 215), s, font=ft("IMFeENit28P.ttf", 46), fill=k, anchor="mm"); d.line((120, 262, 392, 262), fill=k, width=3); d.text((256, 305), "EST. 1887", font=ft("IMFeENrm28P.ttf", 34), fill=k, anchor="mm"); im.save(O + f"label{i}_diff.jpg", quality=86)
    im = ivory(512, 700, (212, 202, 172)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 512, 150), fill=(96, 30, 26)); d.text((256, 78), "NOVEMBER", font=ft("IMFeENrm28P.ttf", 78), fill=(220, 206, 170), anchor="mm")
    for i in range(35):
        x, y = 44 + i % 7 * 71, 240 + i // 7 * 88
        if 2 <= i < 32: d.text((x, y), str(i - 1), font=ft("IMFeENrm28P.ttf", 44), fill=ink, anchor="mm")
        if 2 <= i < 15: d.line((x - 26, y - 22, x + 26, y + 24), fill=(130, 20, 16), width=5); d.line((x + 24, y - 24, x - 24, y + 20), fill=(130, 20, 16), width=5)
    im.save(O + "calendar_diff.jpg", quality=86)
    a = rng.random((240, 320)) * .35 + .1; a[::2] *= .6; a *= np.linspace(.6, 1.1, 240)[:, None]; Image.fromarray((np.stack([a * .9, a, a * 1.1], -1) * 255).clip(0, 255).astype(np.uint8)).resize((640, 480)).save(O + "tv_diff.jpg", quality=80)
    im = ivory(512, 512, (206, 200, 184)); d = ImageDraw.Draw(im); b = (52, 74, 110)       # transfer-printed plate
    for r in (248, 240, 168, 162): d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), outline=b, width=3)
    for i in range(24):
        a = i * math.tau / 24; x, y = 256 + 205 * math.sin(a), 256 - 205 * math.cos(a); [d.ellipse((x + 13 * math.cos(q) - 8, y + 13 * math.sin(q) - 8, x + 13 * math.cos(q) + 8, y + 13 * math.sin(q) + 8), outline=b, width=2) for q in (0, 1.57, 3.14, 4.71)] if i % 2 else d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=b)
    for i in range(60):
        x, y = R.gauss(256, 60), R.gauss(270, 35); r = R.uniform(4, 16); d.arc((x - r, y - r, x + r, y + r), 180, 360, fill=b, width=2)
    im.save(O + "plate_diff.jpg", quality=86)
    im = Image.new("L", (512, 512), 0); d = ImageDraw.Draw(im); P = [(R.gauss(256, 150), R.gauss(256, 150)) for _ in range(26)]                       # cobweb
    for i in range(13):
        a = i * math.pi / 24; d.line((0, 0, 700 * math.cos(a), 700 * math.sin(a)), fill=150, width=1)
    for r in range(30, 520, 17):
        pt = [((r + R.gauss(0, 3) - (14 if j % 2 else 0) * r / 500) * math.cos(j * math.pi / 48), (r + R.gauss(0, 3) - (14 if j % 2 else 0) * r / 500) * math.sin(j * math.pi / 48)) for j in range(25)]; d.line(pt, fill=R.randint(60, 150), width=1)
    k = np.asarray(im.filter(ImageFilter.GaussianBlur(.6)), float); y, x = np.mgrid[0:512, 0:512]; k *= np.clip(1.15 - np.hypot(x, y) / 500, 0, 1); k += eq(blur((512, 512), 12)) ** 6 * 40 * np.clip(1 - np.hypot(x, y) / 380, 0, 1); Image.merge("LA", (Image.new("L", (512, 512), 190), Image.fromarray(np.clip(k, 0, 255).astype(np.uint8)))).convert("RGBA").save(O + "cobweb_diff.png")
def decals():
    """Marks thrown on walls and floors: damp, drips, cracks, scuffs."""
    N = 512; y, x = np.mgrid[0:N, 0:N] / N * 2 - 1; rr = np.hypot(x, y)
    def put(n, a, c): Image.fromarray(np.dstack([np.full((N, N), q, np.uint8) for q in c] + [(np.clip(a, 0, 1) * 255).astype(np.uint8)]), "RGBA").save(O + f"decal_{n}.png")
    n = blur((N, N), 34, 1) * 1.0 + blur((N, N), 10, 2) * .35 + blur((N, N), 3, 3) * .1; f = n - rr * .75; f = (f - np.percentile(f, 52)) * 6; body = np.clip(f, 0, 1); edge = np.exp(-((f - .15) / .16) ** 2); put("damp", (body * .38 + edge * .5) * (rr < .97) * np.clip((1 - rr) * 6, 0, 1), (62, 46, 24))
    st = eq(gaussian_filter(np.random.default_rng(6).standard_normal((N, N)), (110, 3.2))); top = np.clip((y + 1) * 9, 0, 1); ln = blur((1, N), 7, 8)[0] * 1.9 - .25; dr = np.clip((ln[None] - (y + 1) / 2) * 4, 0, 1); side = np.clip((1 - abs(x)) * 5, 0, 1); put("drips", np.clip(st * 1.7 - .55, 0, 1) * dr * top * side * .85, (40, 30, 20))
    im = Image.new("L", (N * 2, N * 2), 0); d = ImageDraw.Draw(im); q = random.Random(12)
    def crack(px, py, a, l, w):
        while l > 0:
            a += q.gauss(0, .22) - (a - .6) * .05; s = q.uniform(8, 26); nx, ny = px + s * math.cos(a), py + s * math.sin(a); d.line((px, py, nx, ny), fill=255, width=max(1, int(w))); px, py = nx, ny; l -= s; w *= .97
            if q.random() < .11: crack(px, py, a + q.choice((-1, 1)) * q.uniform(.5, 1.2), l * .55, w * .6)
    crack(80, 150, .55, 1100, 5); c = np.asarray(im.resize((N, N), Image.LANCZOS), float) / 255; put("crack", c * .9 + gaussian_filter(c, 5) * .7, (24, 19, 15))
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
    for _ in range(46):
        a = q.gauss(.12, .28); px, py, l = q.uniform(20, 480), q.gauss(256, 90), q.uniform(20, 170); d.line((px, py, px + l * math.cos(a), py + l * math.sin(a)), fill=q.randint(60, 230), width=q.choice((1, 1, 2, 3)))
    put("scuffs", np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), float) / 255 * np.clip((1 - rr) * 4, 0, 1), (30, 22, 16))
    n = eq(blur((N, N), 22, 14) + .5 * blur((N, N), 7, 15) + .2 * blur((N, N), 2, 16)); put("mould", np.clip((n - rr * .5 - .38) * 3.2, 0, 1) * (.45 + .55 * eq(blur((N, N), 1.6, 17))) * .9, (22, 25, 17))
    put("soot", np.clip(1.15 - np.hypot(x * 1.25, (y - .35) * .85) * (1.2 - .5 * blur((N, N), 40, 18)), 0, 1) ** 1.5 * .9 * np.clip((1 - rr) * 4, 0, 1), (9, 7, 6))
    put("dirt", np.clip(1 - rr, 0, 1) ** .8 * eq(blur((N, N), 9, 19) + .6 * blur((N, N), 40, 22)) ** 1.6 * 1.1, (34, 27, 19))
    f = eq(blur((N, N), 26, 25) + .25 * blur((N, N), 7, 26)); put("puddle", np.clip((f - rr * .55 - .33) * 9, 0, 1), (12, 13, 13))
def art():
    with cf.ThreadPoolExecutor(6) as x: list(x.map(museum, CMA))
    for k in CMA:
        if k == "carpet": continue
        im = museum(k); w, h = im.size
        if k == "sampler": im = im.crop((int(w * .06), int(h * .05), int(w * .94), int(h * .95)))
        im.thumbnail((900, 900), Image.LANCZOS); aged(im, .74 if k.startswith("art") else .8).save(O + k + "_diff.jpg", quality=86); print(k, "%.2f" % (im.width / im.height), end="  ")
if __name__ == "__main__":
    for f in (sys.argv[1:] or ["grunge", "rugs", "small", "decals", "art"]): globals()[f]()
