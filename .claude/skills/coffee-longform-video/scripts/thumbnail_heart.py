"""Customer-service thumbnail: Sunil cut out sharp over his own bar, "ANGRY CUSTOMER? / USE HEART", a heart of H·E·A·R·T
letter blocks and an angry → smiling face card pair.
Run: python3 thumbnail_heart.py <frame.png 1280x720> <out_dir> [EP-6] [video_no]
Nothing is blurred (Sunil's choice); add boxes to BLUR only if he asks for logos to be hidden."""
import sys, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

SRC, OUT = sys.argv[1], sys.argv[2]
EP = sys.argv[3] if len(sys.argv) > 3 else "EP-6"
VN = sys.argv[4] if len(sys.argv) > 4 else "9"
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED, GREEN = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40), (70, 190, 110)
BLUR = []
CENTER = (150, 330)          # Sunil's face/chest in the frame (zoom-blur centre)
SERIES = "BARISTA ACADEMY"


def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def layer(w=W, h=H): return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def zoom_blur(im, c, n=14, amt=0.01):
    w, h = im.size; acc = np.zeros((h, w, 3), np.float32)
    for i in range(n):
        s = 1 + amt * i / (n - 1)
        big = im.resize((round(w * s), round(h * s)), Image.BILINEAR)
        x, y = round(c[0] * s - c[0]), round(c[1] * s - c[1])
        acc += np.asarray(big.crop((x, y, x + w, y + h)), np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))


def rot_text(img, xy, s, f, fill, stroke, sc, ang, shadow=None):
    L = layer(*img.size); d = ImageDraw.Draw(L)
    if shadow: d.text((xy[0] + shadow[0], xy[1] + shadow[1]), s, font=f, fill=shadow[2], anchor="mm", stroke_width=stroke, stroke_fill=shadow[2])
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sc)
    img.alpha_composite(L.rotate(ang, center=xy, resample=Image.BICUBIC))


def badge(d, x, y0, y1, fs, cx=None):
    fb = font(fs); rr = (y1 - y0) // 2
    lw = d.textlength(SERIES, font=fb) + fs * 1.6; rw = d.textlength(EP, font=fb) + fs * 1.4
    bx = x if cx is None else cx - (lw + rw) / 2
    d.rounded_rectangle([bx - 4, y0 - 4, bx + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
    d.rounded_rectangle([bx, y0, bx + lw + rw, y1], rr, fill=AMBER)
    d.rounded_rectangle([bx + lw, y0, bx + lw + rw, y1], rr, fill=RED); d.rectangle([bx + lw, y0, bx + lw + rr, y1], fill=RED)
    d.text((bx + lw / 2, (y0 + y1) // 2), SERIES, font=fb, fill=(0, 0, 0), anchor="mm")
    d.text((bx + lw + rw / 2, (y0 + y1) // 2), EP, font=fb, fill=(255, 255, 255), anchor="mm")


def qmark(img, cx, cy, sz, col, ang):
    """question mark in a round sticker"""
    r = int(sz * 0.62); T = layer(2 * r + 40, 2 * r + 40); d = ImageDraw.Draw(T); c = r + 20
    d.ellipse([c - r - 6, c - r - 6, c + r + 6, c + r + 6], fill=(255, 255, 255, 255))
    d.ellipse([c - r, c - r, c + r, c + r], fill=col + (255,))
    d.text((c, c + sz * 0.04), "?", font=font(sz), fill=(255, 255, 255) if col != YEL else (30, 18, 8), anchor="mm")
    T = T.rotate(ang, resample=Image.BICUBIC)
    sh = layer(*T.size); sh.putalpha(T.split()[-1].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.55))
    img.alpha_composite(sh, (cx - T.width // 2 + 6, cy - T.height // 2 + 10)); img.alpha_composite(T, (cx - T.width // 2, cy - T.height // 2))


def sticker_cut(img, cut, ox, oy):
    a = cut.split()[-1]
    glow = Image.new("RGBA", cut.size, AMBER + (0,)); glow.putalpha(a.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(14)))
    edge = Image.new("RGBA", cut.size, (255, 255, 255, 0)); edge.putalpha(a.filter(ImageFilter.MaxFilter(9)))
    for L in (glow, glow, edge, cut): img.alpha_composite(L, (ox, oy))


# ---- frame + cut-out
fr = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m)
for b in BLUR: md.rounded_rectangle(b, 24, fill=255)
fr = Image.composite(fr.filter(ImageFilter.GaussianBlur(9)), fr, m.filter(ImageFilter.GaussianBlur(12)))
fr = ImageEnhance.Contrast(ImageEnhance.Color(fr).enhance(1.25)).enhance(1.15)
from rembg import remove, new_session
cut = remove(fr, session=new_session("u2net_human_seg"))
alpha = cut.split()[-1].point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
cut.putalpha(alpha)


import math
def heart_poly(cx, cy, r):
    pts = []
    for i in range(90):
        th = 2 * math.pi * i / 90
        hx = 16 * math.sin(th) ** 3; hy = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append((cx + hx * r / 16, cy + hy * r / 16))
    return pts

def face_card(img, cx, cy, mood, ang):
    T = layer(190, 190); d = ImageDraw.Draw(T)
    col = (226, 60, 50) if mood == "angry" else GREEN
    d.ellipse([8, 8, 182, 182], fill=(255, 255, 255, 255)); d.ellipse([16, 16, 174, 174], fill=col + (255,))
    for ex in (65, 125): d.ellipse([ex - 10, 70, ex + 10, 92], fill=(30, 15, 8, 255))
    if mood == "angry":
        d.line([48, 56, 82, 70], fill=(30, 15, 8, 255), width=9); d.line([142, 56, 108, 70], fill=(30, 15, 8, 255), width=9)
        d.arc([60, 118, 130, 168], 200, 340, fill=(30, 15, 8, 255), width=9)
    else:
        d.arc([52, 92, 138, 150], 20, 160, fill=(30, 15, 8, 255), width=9)
    T = T.rotate(ang, resample=Image.BICUBIC)
    img.alpha_composite(T, (cx - 95, cy - 95))

bg = ImageEnhance.Brightness(zoom_blur(fr, CENTER)).enhance(0.9).convert("RGBA")
g = np.zeros((H, W), np.float32); xs = np.linspace(0, 1, W); ys = np.linspace(0, 1, H)[:, None]
g[:] = np.clip((0.62 - ys) / 0.25, 0, 1) * np.clip((xs - 0.30) / 0.18, 0, 1) * 225
bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 12), Image.new("L", (W, H), 6), Image.new("L", (W, H), 2), Image.fromarray(g.astype(np.uint8)))))
vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: min(255, int(v * 0.55)))
bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (vig,)))
img = bg
sc = 1.06; c2 = cut.resize((round(W * sc), round(H * sc)), Image.LANCZOS)
sticker_cut(img, c2, round(CENTER[0] - CENTER[0] * sc), round(H - H * sc))

cx = 870
rot_text(img, (cx, 95), "ANGRY", font(130), YEL, 12, (0, 0, 0), 2, shadow=(9, 11, RED + (255,)))
rot_text(img, (cx, 225), "CUSTOMER?", font(118), YEL, 12, (0, 0, 0), 2, shadow=(9, 11, RED + (255,)))
B = layer(); d = ImageDraw.Draw(B)
d.polygon([(600, 318), (1190, 304), (1185, 392), (594, 406)], fill=RED + (255,), outline=(0, 0, 0, 255))
d.text((892, 355), "USE HEART", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
img.alpha_composite(B.rotate(1.5, center=(892, 355), resample=Image.BICUBIC))

# heart made of H·E·A·R·T blocks
Hh = layer(); d = ImageDraw.Draw(Hh); hx, hy = 1040, 530
d.polygon(heart_poly(hx, hy + 6, 140), fill=(255, 255, 255, 255)); d.polygon(heart_poly(hx, hy, 130), fill=(214, 40, 40, 255))
cols = [(226, 60, 50), (232, 90, 60), (238, 120, 60), (242, 150, 50), (242, 175, 40)]
for i, Lt in enumerate("HEART"):
    x = hx - 2 * 54 + i * 54; y = hy - 24
    d.rounded_rectangle([x - 24, y - 28, x + 24, y + 28], 8, fill=(255, 255, 255, 255))
    d.rounded_rectangle([x - 20, y - 24, x + 20, y + 24], 7, fill=cols[i] + (255,))
    d.text((x, y + 1), Lt, font=font(34), fill=(255, 255, 255), anchor="mm")
sh = layer(); sh.putalpha(Hh.split()[-1].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.6))
img.alpha_composite(sh, (6, 10)); img.alpha_composite(Hh)

face_card(img, 610, 560, "angry", 10)
A = layer(); d = ImageDraw.Draw(A)
d.arc([650, 470, 840, 640], 200, 330, fill=(255, 255, 255, 255), width=10)
d.polygon([(828, 515), (858, 548), (818, 560)], fill=(255, 255, 255, 255))
img.alpha_composite(A)
face_card(img, 800, 610, "happy", -8)

badge(ImageDraw.Draw(img), 22, 640, 700, 30)
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1920x1080.jpg"), quality=92)
rgb.resize((320, 180), Image.LANCZOS).save(os.path.join(OUT, "preview_320px.jpg"), quality=92)
print("saved", OUT)
