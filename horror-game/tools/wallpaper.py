"""Paint aged, patterned wallpapers and the desaturated linen."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/tex/")
N = 1024
rng = np.random.default_rng(3)
load = lambda n: np.asarray(Image.open(O + n).convert("RGB").resize((N, N)), np.float32) / 255
y, x = np.mgrid[0:N, 0:N] / N
def noise(s, seed):
    n = gaussian_filter(np.random.default_rng(seed).standard_normal((N, N)), s, mode="wrap"); n -= n.min(); return n / n.max()
def damask(k):
    """Mirrored leaf motif in a half-drop repeat."""
    u, v = x * k, y * k * .75
    row = np.floor(u); v = v + .5 * (row % 2); u = (u % 1) - .5; v = (v % 1) - .5
    u = abs(u); r = np.hypot(u, v * .8); a = np.arctan2(v, u + 1e-6)
    petal = r < .30 + .10 * np.cos(6 * a) - .05 * np.cos(12 * a)
    inner = r < .17 + .06 * np.cos(4 * a + np.pi)
    core = r < .06
    vine = abs(u - .40 - .07 * np.sin(v * 4 * np.pi)) < .018
    leaf = np.hypot((u - .40) * 1.1, (abs(v) - .27) * 2.2) < .075
    return ((petal & ~inner) | core | vine | leaf).astype(np.float32)
def stripes(k):
    u = (x * k) % 1
    s = ((u < .5)).astype(np.float32) * .55
    s[(abs(u - .5) < .02) | (u < .02) | (u > .98)] = 1
    d = np.hypot(((x * k - .25) % 1 - .5) * 1.0 + .0, ((y * k * 1.3) % 1) - .5)
    return np.maximum(s, (d < .075) * 1.0)
def floral(k):
    out = np.zeros((N, N), np.float32)
    for ox, oy, s in ((0, 0, 1), (.5, .5, .8), (.27, .74, .45), (.77, .2, .45)):
        u, v = (x * k + ox) % 1 - .5, (y * k + oy) % 1 - .5
        r, a = np.hypot(u, v) / s, np.arctan2(v, u)
        out = np.maximum(out, (r < .14 + .045 * np.cos(5 * a)) * (.9 - 1.6 * r))
        out = np.maximum(out, ((abs(np.sin(a * 2 + 1) * r) < .035) & (r > .16) & (r < .27)) * .45)
    return out
def ducks(k):
    out = np.zeros((N, N), np.float32)
    for ox, oy, f in ((0, 0, 1), (.5, .5, -1)):
        u, v = ((x * k + ox) % 1 - .5) * f, (y * k + oy) % 1 - .5
        body = np.hypot(u / .17, (v - .05) / .10) < 1
        head = np.hypot(u - .12, v + .08) < .065
        beak = (abs(v + .075) < .02) & (u > .15) & (u < .23)
        tail = (u < -.1) & (u > -.21) & (abs(v + (u + .1) * .6 - .0) < .04)
        out = np.maximum(out, np.where(body | head | tail, .9, 0)); out[beak] = .5
    return out
stain = load("decrepit_wallpaper_diff.jpg").mean(2); stain = stain / stain.mean()
plaster = load("grey_plaster_diff.jpg")
peel = load("Wallpaper002B_diff.jpg").mean(2)
def make(name, pat, base, ink, damage=.55, seed=1):
    dx, dy = (noise(40, seed + 9) - .5) * 6, (noise(40, seed + 10) - .5) * 6
    pat = map_coordinates(gaussian_filter(pat, .8, mode="wrap"), [(y * N + dy), (x * N + dx)], order=1, mode="wrap")[..., None]
    c = np.array(base) * (1 - pat) + np.array(ink) * pat
    c = c * (stain[..., None] ** 1.1) * (.72 + .5 * noise(70, seed))[..., None]
    fade = noise(120, seed + 3)[..., None]; c = c * (1 - .25 * fade) + .25 * fade * np.array([.42, .36, .27])
    drip = np.clip(noise(3, seed + 5) - .45, 0, 1); drip = gaussian_filter(drip, (60, 1.5), mode="wrap"); drip = (drip - drip.min()) / (np.ptp(drip))
    c *= (1 - .35 * drip ** 3)[..., None]
    m = np.clip((noise(22, seed + 6) * .75 + noise(5, seed + 7) * .25 - (1 - damage * .42)) * 22, 0, 1)
    edge = np.clip(gaussian_filter(m, 2.2, mode="wrap") * 2, 0, 1) - m
    c = c * (1 - m[..., None]) + plaster * .85 * m[..., None]; c *= (1 - .45 * np.clip(edge, 0, 1))[..., None]
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(O + name + "_diff.jpg", quality=86)
    h = pat[..., 0] * .5 - m * 2.2 + noise(1.5, seed + 8) * .8
    gy, gx = np.gradient(h); n = np.dstack((-gx * 2.2, gy * 2.2, np.ones_like(h))); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).save(O + name + "_nor.jpg", quality=84)
    r = np.clip(.62 + .25 * m - .12 * pat[..., 0] + .1 * drip, 0, 1)
    Image.fromarray((np.dstack((1 - .3 * edge, r, r * 0)) * 255).astype(np.uint8)).resize((512, 512)).save(O + name + "_arm.jpg", quality=82)
make("wp_green", damask(5), (.13, .20, .15), (.25, .30, .18), .5, 1)
make("wp_red", stripes(8), (.26, .10, .09), (.38, .22, .13), .35, 20)
make("wp_yellow", floral(5), (.50, .43, .27), (.40, .20, .15), .62, 40)
make("wp_blue", ducks(6), (.33, .40, .42), (.62, .58, .44), .5, 60)
make("wp_teal", damask(4), (.10, .16, .19), (.27, .25, .17), .4, 80)
im = load("rough_linen_diff.jpg").mean(2, keepdims=True); im = im / im.mean() * .72
Image.fromarray((np.clip(np.repeat(im, 3, 2) * [1, .97, .9], 0, 1) * 255).astype(np.uint8)).save(O + "rough_linen_diff.jpg", quality=84)

# The scanned dark wood is very red. Pull it towards brown (run textures.py first, then this once).
def calm(name, sat, tint):
    p = os.path.join(O, name + "_diff.jpg"); a = np.asarray(Image.open(p).convert("RGB")).astype(float) / 255
    g = a @ (.3, .59, .11); a = (g[..., None] * (1 - sat) + a * sat) * np.array(tint); Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(p, quality=90)
calm("dark_wood", .5, (1.02, 1.0, .92))
