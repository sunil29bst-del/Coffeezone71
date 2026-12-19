"""Taste-lesson thumbnail built on Sunil's own photo of two real espressos side by side:
"SOUR OR BITTER?" across the top, a "THE FIX" banner, "?" stickers over the cups and the series badge.
The cups are not labelled sour/bitter: the photo doesn't prove which is which, so the question stays a question.
Run: python3 thumbnail_sour_bitter.py <photo.jpg> <out_dir> [EP-7] [video_no]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
EP = sys.argv[3] if len(sys.argv) > 3 else "EP-7"
VN = sys.argv[4] if len(sys.argv) > 4 else "10"
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40)
LEMON = (250, 225, 60)
SERIES = "BARISTA ACADEMY"
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def layer(w=W, h=H): return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def rot_text(img, xy, s, f, fill, stroke, sc, ang, shadow=None):
    L = layer(*img.size); d = ImageDraw.Draw(L)
    if shadow: d.text((xy[0] + shadow[0], xy[1] + shadow[1]), s, font=f, fill=shadow[2], anchor="mm", stroke_width=stroke, stroke_fill=shadow[2])
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sc)
    img.alpha_composite(L.rotate(ang, center=xy, resample=Image.BICUBIC))

def badge(d, x, y0, y1, fs):
    fb = font(fs); rr = (y1 - y0) // 2
    lw = d.textlength(SERIES, font=fb) + fs * 1.6; rw = d.textlength(EP, font=fb) + fs * 1.4
    d.rounded_rectangle([x - 4, y0 - 4, x + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
    d.rounded_rectangle([x, y0, x + lw + rw, y1], rr, fill=AMBER)
    d.rounded_rectangle([x + lw, y0, x + lw + rw, y1], rr, fill=RED); d.rectangle([x + lw, y0, x + lw + rr, y1], fill=RED)
    d.text((x + lw / 2, (y0 + y1) // 2), SERIES, font=fb, fill=(0, 0, 0), anchor="mm")
    d.text((x + lw + rw / 2, (y0 + y1) // 2), EP, font=fb, fill=(255, 255, 255), anchor="mm")

def qmark(img, cx, cy, sz, col, ang):
    r = int(sz * 0.62); T = layer(2 * r + 40, 2 * r + 40); d = ImageDraw.Draw(T); c = r + 20
    d.ellipse([c - r - 6, c - r - 6, c + r + 6, c + r + 6], fill=(255, 255, 255, 255))
    d.ellipse([c - r, c - r, c + r, c + r], fill=col + (255,))
    d.text((c, c + sz * 0.04), "?", font=font(sz), fill=(30, 18, 8) if col in (YEL, LEMON) else (255, 255, 255), anchor="mm")
    T = T.rotate(ang, resample=Image.BICUBIC)
    sh = layer(*T.size); sh.putalpha(T.split()[-1].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.55))
    img.alpha_composite(sh, (cx - T.width // 2 + 6, cy - T.height // 2 + 10)); img.alpha_composite(T, (cx - T.width // 2, cy - T.height // 2))

# photo: crop to 16:9 keeping the cups low, then grade
ph = Image.open(SRC).convert("RGB"); pw, phh = ph.size
ch = round(pw * 9 / 16); top = max(0, phh - ch)
ph = ph.crop((0, top, pw, top + ch)).resize((W, H), Image.LANCZOS)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.2)).enhance(1.12)
img = ph.convert("RGBA")
# dark band at the top for the title + vignette
ys = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
g = np.clip((0.42 - ys) / 0.30, 0, 1) * 215
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 14), Image.new("L", (W, H), 8), Image.new("L", (W, H), 4), Image.fromarray(g.astype(np.uint8)))))
vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: min(255, int(v * 0.5)))
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (vig,)))

rot_text(img, (W // 2, 92), "SOUR OR BITTER?", font(120), YEL, 12, (0, 0, 0), 1.5, shadow=(9, 11, RED + (255,)))
qmark(img, 250, 300, 110, LEMON, -10)
qmark(img, 1040, 300, 110, (150, 70, 30), 10)
B = layer(); d = ImageDraw.Draw(B)
d.polygon([(880, 590), (1250, 578), (1246, 668), (876, 680)], fill=RED + (255,), outline=(0, 0, 0, 255))
d.text((1063, 629), "THE FIX", font=font(72), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
img.alpha_composite(B.rotate(2, center=(1063, 629), resample=Image.BICUBIC))
badge(ImageDraw.Draw(img), 22, 640, 700, 30)
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1920x1080.jpg"), quality=92)
rgb.resize((320, 180), Image.LANCZOS).save(os.path.join(OUT, "preview_320px.jpg"), quality=92)
print("saved", OUT)
