"""High-energy "full bar" thumbnail: Sunil cut out sharp over his own zoom-blurred bar, big stacked title.
Run: python3 thumbnail_rush_hour.py <frame.png> <out_dir> [EP-5]
Tune BLUR (brand logos, frame coords 1280x720), CENTER (zoom-blur centre = Sunil) for a new frame."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops

SRC, OUT = sys.argv[1], sys.argv[2]
EP = sys.argv[3] if len(sys.argv) > 3 else "EP-5"
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED, GREEN, DARK = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40), (70, 190, 110), (18, 10, 6)
BLUR = [(110, 100, 200, 170), (95, 440, 230, 560), (150, 380, 300, 460), (790, 240, 1090, 485)]   # cap, apron, shirt print, branded cups
CENTER = (250, 380)


def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)


def zoom_blur(im, c, n=14, amt=0.09):
    acc = np.zeros((H, W, 3), np.float32)
    for i in range(n):
        s = 1 + amt * i / (n - 1)
        big = im.resize((round(W * s), round(H * s)), Image.BILINEAR)
        x, y = round(c[0] * s - c[0]), round(c[1] * s - c[1])
        acc += np.asarray(big.crop((x, y, x + W, y + H)), np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))


def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def rot_text(img, xy, s, f, fill, stroke, sc, ang, shadow=None, anchor="mm"):
    L = layer(); d = ImageDraw.Draw(L)
    if shadow:
        d.text((xy[0] + shadow[0], xy[1] + shadow[1]), s, font=f, fill=shadow[2], anchor=anchor, stroke_width=stroke, stroke_fill=shadow[2])
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sc)
    img.alpha_composite(L.rotate(ang, center=xy, resample=Image.BICUBIC))


def badge(d, x, y0, y1, fs):
    fb = font(fs); l = "BARISTA ACADEMY"; rr = (y1 - y0) // 2
    lw = d.textlength(l, font=fb) + fs * 1.6; rw = d.textlength(EP, font=fb) + fs * 1.4
    bx = x
    d.rounded_rectangle([bx - 4, y0 - 4, bx + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
    d.rounded_rectangle([bx, y0, bx + lw + rw, y1], rr, fill=AMBER)
    d.rounded_rectangle([bx + lw, y0, bx + lw + rw, y1], rr, fill=RED); d.rectangle([bx + lw, y0, bx + lw + rr, y1], fill=RED)
    d.text((bx + lw / 2, (y0 + y1) // 2), l, font=fb, fill=(0, 0, 0), anchor="mm")
    d.text((bx + lw + rw / 2, (y0 + y1) // 2), EP, font=fb, fill=(255, 255, 255), anchor="mm")


def ticket(img, cx, cy, lab, ang, sc=1.0):
    w, h = int(150 * sc), int(190 * sc)
    T = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(T)
    d.rounded_rectangle([10, 10, w + 10, h + 10], 10, fill=(252, 248, 238), outline=(60, 40, 30), width=3)
    d.text((w // 2 + 10, 40 * sc), lab, font=font(int(26 * sc)), fill=(50, 30, 18), anchor="mm")
    for k in range(4): d.line([24, 70 * sc + k * 26 * sc, w - 4 - k * 18, 70 * sc + k * 26 * sc], fill=(200, 190, 170), width=4)
    T = T.rotate(ang, expand=True, resample=Image.BICUBIC)
    sh = T.split()[-1].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.6)
    S = Image.new("RGBA", T.size, (0, 0, 0, 0)); S.putalpha(sh)
    img.alpha_composite(S, (cx - T.width // 2 + 8, cy - T.height // 2 + 12))
    img.alpha_composite(T, (cx - T.width // 2, cy - T.height // 2))


# ---- base frame, graded, logos blurred
fr = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m)
for b in BLUR: md.rounded_rectangle(b, 24, fill=255)
fr = Image.composite(fr.filter(ImageFilter.GaussianBlur(9)), fr, m.filter(ImageFilter.GaussianBlur(12)))
fr = ImageEnhance.Contrast(ImageEnhance.Color(fr).enhance(1.25)).enhance(1.15)

# ---- cut-out of Sunil (rembg, human segmentation)
from rembg import remove, new_session
cut = remove(fr, session=new_session("u2net_human_seg"))
alpha = cut.split()[-1].point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
cut.putalpha(alpha)

# ---- background: zoom blur + warm grade + dark right side for the title
bg = zoom_blur(fr, CENTER, amt=0.008)
bg = ImageEnhance.Brightness(bg).enhance(0.92).convert("RGBA")
g = np.zeros((H, W), np.float32); xs = np.linspace(0, 1, W)
ys = np.linspace(0, 1, H)[:, None]
g[:] = np.clip((0.50 - ys) / 0.22, 0, 1) * np.clip((xs - 0.25) / 0.2, 0, 1) * 225
bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 12), Image.new("L", (W, H), 6), Image.new("L", (W, H), 2), Image.fromarray(g.astype(np.uint8)))))
vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: min(255, int(v * 0.6)))
bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (vig,)))
img = bg

# speed streaks
L = layer(); d = ImageDraw.Draw(L)
import random
rnd = random.Random(3)
for _ in range(26):
    y = rnd.uniform(20, 340); x0 = rnd.uniform(420, 1000); ln = rnd.uniform(120, 340)
    d.line([x0, y, x0 + ln, y], fill=(255, 220, 140, rnd.randint(40, 110)), width=rnd.choice([2, 3, 4]))
img.alpha_composite(L.filter(ImageFilter.GaussianBlur(1)))

# amber rim glow + white sticker edge, then Sunil sharp (slightly enlarged for pop)
sc = 1.04
cut = cut.resize((round(W * sc), round(H * sc)), Image.LANCZOS)
ox, oy = round(CENTER[0] - CENTER[0] * sc), round(H - H * sc)
a = cut.split()[-1]
glow = Image.new("RGBA", cut.size, AMBER + (0,)); glow.putalpha(a.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(14)))
edge = Image.new("RGBA", cut.size, (255, 255, 255, 0)); edge.putalpha(a.filter(ImageFilter.MaxFilter(9)))
img.alpha_composite(glow, (ox, oy)); img.alpha_composite(glow, (ox, oy)); img.alpha_composite(edge, (ox, oy)); img.alpha_composite(cut, (ox, oy))

# flying order tickets (rush)
ticket(img, 515, 430, "LATTE", 16, 0.62)
ticket(img, 585, 395, "MOCHA", -10, 0.66)

# ---- title across the top band, bar stays visible below
cx = 845
rot_text(img, (cx - 150, 52), "HOW TO HANDLE", font(54), CREAM, 7, (0, 0, 0), 2)
rot_text(img, (cx, 160), "RUSH HOURS", font(124), YEL, 12, (0, 0, 0), 2, shadow=(9, 11, RED + (255,)))
B = layer(); d = ImageDraw.Draw(B)
d.polygon([(640, 246), (1250, 232), (1244, 318), (634, 330)], fill=RED + (255,), outline=(0, 0, 0, 255))
d.text((942, 282), "BAR WORKFLOW", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
img.alpha_composite(B.rotate(1.5, center=(942, 282), resample=Image.BICUBIC))
d = ImageDraw.Draw(img)
badge(d, 22, 640, 700, 30)

rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, "CoffeeZone_Video7_thumbnail_rush_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, "CoffeeZone_Video7_thumbnail_rush_1920x1080.jpg"), quality=92)
rgb.resize((320, 180), Image.LANCZOS).save(os.path.join(OUT, "preview_rush_320px.jpg"), quality=92)
print("saved", OUT)
