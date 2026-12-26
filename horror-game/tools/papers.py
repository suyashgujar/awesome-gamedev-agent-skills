"""Draw the paper props: newspaper, notes, guest book, scratched wall."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = H + "/../assets/tex/"; F = H + "/../assets/fonts/"; r = random.Random(2)
ft = lambda n, s: ImageFont.truetype(F + n, s)
def paper(w, h, c):
    im = Image.effect_noise((w, h), 26).convert("RGB"); im = Image.blend(Image.new("RGB", (w, h), c), im, .12); d = ImageDraw.Draw(im)
    st = Image.new("L", (w, h), 0); sd = ImageDraw.Draw(st)
    for _ in range(7): x, y, q = r.randrange(w), r.randrange(h), r.randrange(30, 160); sd.ellipse((x - q, y - q, x + q, y + q), fill=r.randrange(20, 70))
    im.paste((120, 92, 52), mask=st.filter(ImageFilter.GaussianBlur(30))); return im
def lines(d, x0, y0, x1, y1, font, ink, gap):
    y = y0
    while y < y1:
        s = ""
        while d.textlength(s, font) < x1 - x0 - 30: s += "".join(r.choice("aeionrstlhdmuc") for _ in range(r.randint(2, 8))) + " "
        d.text((x0, y), s if r.random() > .15 else s[:len(s) // 2], ink, font); y += gap
im = paper(512, 700, (188, 176, 148)); d = ImageDraw.Draw(im); ink = (34, 30, 26)
d.text((256, 22), "The Harrowmere Courier", ink, ft("IMFeENrm28P.ttf", 46), anchor="ma"); d.line((20, 84, 492, 84), ink, 3); d.text((256, 96), "TRAGEDY AT GUEST HOUSE", ink, ft("IMFeENrm28P.ttf", 38), anchor="ma"); d.text((256, 140), "Mother and two children lost in the night", ink, ft("IMFeENit28P.ttf", 24), anchor="ma")
d.rectangle((24, 184, 270, 370), (88, 82, 72)); d.polygon([(60, 340), (60, 262), (147, 212), (234, 262), (234, 340)], (52, 47, 42)); [d.rectangle((x, 280, x + 22, 306), (130, 122, 104)) for x in (84, 136, 188)]
f = ft("IMFeENrm28P.ttf", 13); lines(d, 290, 184, 490, 680, f, ink, 16); lines(d, 24, 384, 270, 680, f, ink, 16); im.save(O + "newspaper_diff.jpg", quality=85)
im = paper(384, 512, (206, 192, 158)); d = ImageDraw.Draw(im); lines(d, 36, 40, 350, 470, ft("ReenieBeanie.ttf", 30), (40, 38, 60), 30); im.save(O + "note_diff.jpg", quality=85)
im = paper(1024, 720, (200, 186, 150)); d = ImageDraw.Draw(im)
for p in (0, 512):
    [d.line((p + 40, 90 + i * 48, p + 480, 90 + i * 48), (120, 104, 82), 2) for i in range(13)]; [d.line((p + x, 60, p + x, 690), (150, 84, 70), 2) for x in (150, 380)]
    for i in range(12): d.text((p + 48, 94 + i * 48), f"{r.randint(1, 28)}.{r.randint(1, 12)}.{r.choice(('97', '98', '98'))}", (44, 40, 70), ft("ReenieBeanie.ttf", 34)); d.text((p + 160, 94 + i * 48), "".join(r.choice("aeionrstlhdmuc") for _ in range(r.randint(8, 14))).title(), (44, 40, 70), ft("ReenieBeanie.ttf", 36)); d.text((p + 400, 94 + i * 48), str(r.randint(1, 4)), (44, 40, 70), ft("ReenieBeanie.ttf", 36))
g = Image.linear_gradient("L").rotate(90).resize((60, 720)); im.paste((60, 48, 34), (452, 0), g.point(lambda v: v // 2)); im.paste((60, 48, 34), (512, 0), g.transpose(Image.FLIP_LEFT_RIGHT).point(lambda v: v // 2)); im.save(O + "guestbook_diff.jpg", quality=85)
im = Image.new("RGBA", (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for i in range(46):
    x, y = 26 + (i % 23) * 20 + r.randint(-3, 3), 36 + (i // 23) * 110; d.line((x, y, x + r.randint(-6, 6), y + 74 + r.randint(-9, 9)), (214, 204, 184, 220), 4)
    if i % 5 == 4: d.line((x - 84, y + 60, x + 6, y + 14), (214, 204, 184, 220), 4)
im.save(O + "scratches_diff.png")
r.seed(9); paper(700, 900, (196, 181, 146)).filter(ImageFilter.GaussianBlur(.7)).save(O + "page_diff.jpg", quality=88)      # blank sheet for the reading screen
