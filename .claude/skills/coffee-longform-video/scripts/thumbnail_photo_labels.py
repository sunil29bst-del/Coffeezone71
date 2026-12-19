"""Thumbnail from one of Sunil's own photos: a big title across the top, a label chip above each item and the series badge.
Run: python3 thumbnail_photo_labels.py <photo> <out_dir> <video_no> <EP-N> "<TITLE>" "x1:LABEL1" "x2:LABEL2" ...
x = item centre as a fraction of the photo width (0–1). Video 11: "WHICH ONE?" over AMERICANO · LONG BLACK · LUNGO."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SRC, OUT, VN, EP, TITLE = sys.argv[1:6]; LABELS = [a.split(":", 1) for a in sys.argv[6:]]
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

ph = Image.open(SRC).convert("RGB"); pw, phh = ph.size
ch = round(pw * 9 / 16); top = max(0, (phh - ch) // 2)
ph = ph.crop((0, top, pw, top + ch)).resize((W, H), Image.LANCZOS)
img = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.2)).enhance(1.1).convert("RGBA")
ys = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
g = np.clip((0.40 - ys) / 0.28, 0, 1) * 225
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 14), Image.new("L", (W, H), 8), Image.new("L", (W, H), 4), Image.fromarray(g.astype(np.uint8)))))
vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: min(255, int(v * 0.5)))
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (vig,)))

L = layer(); d = ImageDraw.Draw(L); f = font(124)
d.text((W // 2 + 9, 92 + 11), TITLE, font=f, fill=RED, anchor="mm", stroke_width=12, stroke_fill=RED)
d.text((W // 2, 92), TITLE, font=f, fill=YEL, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
img.alpha_composite(L.rotate(1.5, center=(W // 2, 92), resample=Image.BICUBIC))

d = ImageDraw.Draw(img); fl = font(34)
for x, s in LABELS:
    cx = float(x) * W; tw = d.textlength(s, font=fl); y = 222
    d.rounded_rectangle([cx - tw / 2 - 22, y - 30, cx + tw / 2 + 22, y + 30], 16, fill=(0, 0, 0))
    d.rounded_rectangle([cx - tw / 2 - 18, y - 26, cx + tw / 2 + 18, y + 26], 13, fill=CREAM)
    d.text((cx, y + 1), s, font=fl, fill=(30, 18, 8), anchor="mm")
    d.polygon([(cx - 14, y + 30), (cx + 14, y + 30), (cx, y + 50)], fill=(0, 0, 0)); d.polygon([(cx - 10, y + 26), (cx + 10, y + 26), (cx, y + 44)], fill=CREAM)

SERIES = "BARISTA ACADEMY"; fb = font(30); x, y0, y1 = 22, 640, 700; rr = 30
lw = d.textlength(SERIES, font=fb) + 48; rw = d.textlength(EP, font=fb) + 42
d.rounded_rectangle([x - 4, y0 - 4, x + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
d.rounded_rectangle([x, y0, x + lw + rw, y1], rr, fill=AMBER)
d.rounded_rectangle([x + lw, y0, x + lw + rw, y1], rr, fill=RED); d.rectangle([x + lw, y0, x + lw + rr, y1], fill=RED)
d.text((x + lw / 2, 670), SERIES, font=fb, fill=(0, 0, 0), anchor="mm"); d.text((x + lw + rw / 2, 670), EP, font=fb, fill=(255, 255, 255), anchor="mm")
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1920x1080.jpg"), quality=92)
print("saved", OUT)
