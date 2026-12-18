"""Split thumbnail: drawn messy bar (SLOW, red) vs Sunil's own bar frame (SMOOTH, green).
Run: python3 thumbnail_slow_smooth.py <frame.png> <out_dir> [EP-5]
Brand logos (cups, apron) are blurred via BLUR boxes in right-panel coords: check the result and move them for a new frame."""
import sys, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

SRC, OUT = sys.argv[1], sys.argv[2]
EP = sys.argv[3] if len(sys.argv) > 3 else "EP-5"
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED, GREEN, DARK = (242, 159, 5), (255, 244, 224), (226, 60, 50), (70, 190, 110), (22, 14, 9)
BLUR = [(210, 45, 410, 225), (126, 245, 172, 295)]     # in the right panel (600x460): branded cups, apron print
CROP = (420, 140, 1180, 720)                            # region of the frame shown on the right


def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)


def text(d, xy, s, f, fill, stroke=8, anchor="la"):
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)


def mark(d, c, r, ok):
    x, y = c
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=(255, 255, 255))
    d.ellipse([x - r, y - r, x + r, y + r], fill=GREEN if ok else RED)
    w = max(8, r // 4)
    if ok:
        d.line([(x - r * .45, y + r * .02), (x - r * .1, y + r * .38), (x + r * .5, y - r * .35)], fill="white", width=w, joint="curve")
    else:
        k = r * .4
        d.line([(x - k, y - k), (x + k, y + k)], fill="white", width=w)
        d.line([(x - k, y + k), (x + k, y - k)], fill="white", width=w)


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def panel_mask(w, h, r=28):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    return m


def messy(w, h):
    """drawn messy station, 2x supersampled"""
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (48, 30, 22, 255))
    d = ImageDraw.Draw(im)
    P = lambda *v: [c * S for c in v]
    # back wall + counter
    d.rectangle(P(0, 0, w, h * .45), fill=(36, 23, 17))
    d.rectangle(P(0, h * .45, w, h), fill=(92, 66, 50))
    d.rectangle(P(0, h * .45, w, h * .45 + 10), fill=(120, 90, 70))
    # machine block with dirty wand
    d.rounded_rectangle(P(w * .55, h * .12, w * .95, h * .5), 14 * S, fill=(20, 20, 22), outline=(150, 150, 156), width=4 * S)
    d.text((w * .75 * S, h * .26 * S), "MACHINE", font=font(26 * S, "Bold"), fill=(150, 150, 156), anchor="mm")
    d.rectangle(P(w * .6, h * .5, w * .9, h * .54), fill=(60, 60, 64))
    d.line(P(w * .62, h * .3, w * .58, h * .72), fill=(190, 190, 196), width=12 * S)
    for k in range(5):                                   # dried milk on wand
        y = h * (.5 + k * .04)
        d.ellipse(P(w * .585 - 12, y, w * .585 + 14, y + 18), fill=(205, 180, 140))
    # spills
    rnd = random.Random(7)
    for _ in range(9):
        x, y, r = rnd.uniform(.05, .9) * w, rnd.uniform(.55, .95) * h, rnd.uniform(14, 40)
        d.ellipse(P(x - r * 1.6, y - r * .55, x + r * 1.6, y + r * .55), fill=(150, 105, 70))
    # tipped and scattered cups
    def cup(cx, cy, s, ang):
        c = Image.new("RGBA", (int(120 * s * S), int(120 * s * S)), (0, 0, 0, 0))
        cd = ImageDraw.Draw(c); k = s * S
        cd.polygon([(15 * k, 15 * k), (105 * k, 15 * k), (90 * k, 110 * k), (30 * k, 110 * k)], fill=(240, 232, 218), outline=(120, 100, 80))
        cd.ellipse([15 * k, 5 * k, 105 * k, 25 * k], fill=(200, 190, 175))
        c = c.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(c, (int(cx * S - c.width / 2), int(cy * S - c.height / 2)))
    for cx, cy, s, a in [(80, h * .7, .9, 70), (190, h * .62, .8, 0), (300, h * .8, .9, -95), (150, h * .88, .7, 20),
                         (w * .5, h * .66, .75, 120), (w * .42, h * .9, .8, -30)]:
        cup(cx, cy, s, a)
    # pitchers lying around
    for cx, cy, a in [(w * .75, h * .78, 35), (w * .3, h * .55, -20)]:
        p = Image.new("RGBA", (130 * S, 130 * S), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
        pd.polygon([(25 * S, 20 * S), (100 * S, 20 * S), (95 * S, 115 * S), (30 * S, 115 * S)], fill=(175, 180, 188), outline=(90, 95, 100))
        pd.arc([88 * S, 40 * S, 125 * S, 95 * S], -90, 90, fill=(140, 145, 152), width=8 * S)
        p = p.rotate(a, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(p, (int(cx * S - p.width / 2), int(cy * S - p.height / 2)))
    # crumpled cloth
    d.polygon(P(w * .82, h * .6, w * .95, h * .57, w * .97, h * .68, w * .86, h * .72, w * .8, h * .66), fill=(210, 120, 150))
    im = im.resize((w, h), Image.LANCZOS)
    tint = Image.new("RGBA", (w, h), RED + (28,))
    im.alpha_composite(tint)
    return im


def photo(w, h):
    fr = Image.open(SRC).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = cover(fr.crop(CROP), w, h)
    bl = im.filter(ImageFilter.GaussianBlur(12)); m = Image.new("L", (w, h), 0); md = ImageDraw.Draw(m)
    for b in BLUR: md.rounded_rectangle(b, 20, fill=255)
    im = Image.composite(bl, im, m.filter(ImageFilter.GaussianBlur(10)))
    im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.08)).enhance(1.08).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (w, h), GREEN + (22,)))
    return im


def badge(d, cx, y0, y1, fs):
    fb = font(fs, "Black"); l = "BARISTA ACADEMY"; rr = (y1 - y0) // 2
    lw = d.textlength(l, font=fb) + fs * 1.6; rw = d.textlength(EP, font=fb) + fs * 1.4
    bx = cx - (lw + rw) // 2
    d.rounded_rectangle([bx - 4, y0 - 4, bx + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
    d.rounded_rectangle([bx, y0, bx + lw + rw, y1], rr, fill=AMBER)
    d.rounded_rectangle([bx + lw, y0, bx + lw + rw, y1], rr, fill=RED); d.rectangle([bx + lw, y0, bx + lw + rr, y1], fill=RED)
    d.text((bx + lw / 2, (y0 + y1) // 2), l, font=fb, fill=(0, 0, 0), anchor="mm")
    d.text((bx + lw + rw / 2, (y0 + y1) // 2), EP, font=fb, fill=(255, 255, 255), anchor="mm")


img = Image.new("RGBA", (W, H), (26, 16, 11, 255))
d = ImageDraw.Draw(img)
text(d, (W // 2, 72), "WORK FAST", font(108), AMBER, 10, "mm")
pw, ph, py = 600, 460, 145
for x, im, col in [(26, messy(pw, ph), RED), (W - 26 - pw, photo(pw, ph), GREEN)]:
    d.rounded_rectangle([x - 7, py - 7, x + pw + 7, py + ph + 7], 34, fill=col)
    img.paste(im, (x, py), panel_mask(pw, ph))
d = ImageDraw.Draw(img)
for x, lab, col, ok in [(26, "SLOW", RED, False), (W - 26 - pw, "SMOOTH", GREEN, True)]:
    text(d, (x + pw // 2, py + ph - 52), lab, font(86), (255, 255, 255), 9, "mm")
    mark(d, (x + pw - 62, py + 62), 44, ok)
# arrow between panels
ax = W // 2; ay = py + ph // 2
d.ellipse([ax - 44, ay - 44, ax + 44, ay + 44], fill=CREAM)
d.polygon([(ax - 16, ay - 26), (ax + 26, ay), (ax - 16, ay + 26)], fill=DARK)
badge(d, W // 2, 632, 700, 34)

rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, "CoffeeZone_Video7_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, "CoffeeZone_Video7_thumbnail_1920x1080.jpg"), quality=92)
rgb.resize((320, 180), Image.LANCZOS).save(os.path.join(OUT, "preview_320px.jpg"), quality=92)
print("saved", OUT)
