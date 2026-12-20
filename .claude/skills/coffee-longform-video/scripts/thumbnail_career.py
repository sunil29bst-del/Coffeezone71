"""Barista Academy career thumbnail: portrait photo on the right, dark panel left with "WHO IS A BARISTA?" and a
3-step ladder BARISTA → MANAGER → CAFÉ OWNER (key). Same photo-split look as thumbnail_photo_split.py.
Run: python3 thumbnail_career.py <photo> <out_dir> <video_no> [crop x0,y0,x1 as fractions]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import numpy as np
SRC, OUT, VN = sys.argv[1], sys.argv[2], sys.argv[3]
cx0, cy0, cx1 = (float(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "0.25,0.11,0.92").split(","))
os.makedirs(OUT, exist_ok=True)
W, H, PW = 1280, 720, 760; FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED, GREEN, TEAL = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40), (70, 190, 110), (70, 180, 170)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
ph = Image.open(SRC).convert("RGB"); iw, ih = ph.size
x0, x1, y0 = cx0 * iw, cx1 * iw, cy0 * ih; y1 = y0 + (x1 - x0) * H / PW
ph = ph.crop((int(x0), int(y0), int(x1), int(y1))).resize((PW, H), Image.LANCZOS)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.15)).enhance(1.08)
img = Image.new("RGBA", (W, H), (22, 14, 8, 255)); img.paste(ph, (W - PW, 0))
g = np.zeros((H, W), np.float32); xs = np.arange(W)
g[:] = np.clip(1 - (xs - (W - PW)) / 150, 0, 1) * 255
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 22), Image.new("L", (W, H), 14), Image.new("L", (W, H), 8), Image.fromarray(g.astype(np.uint8)))))
def st(xy, s, f, fill, red=True):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    if red: d.text((xy[0] + 7, xy[1] + 9), s, font=f, fill=RED, anchor="lm", stroke_width=10, stroke_fill=RED)
    d.text(xy, s, font=f, fill=fill, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0)); img.alpha_composite(l)
st((36, 200), "WHO IS A", font(84), (240, 240, 245))
st((36, 300), "BARISTA?", font(104), YEL)
d = ImageDraw.Draw(img)
# ladder: 3 rising steps
steps = [("BARISTA", AMBER), ("MANAGER", TEAL), ("CAFÉ OWNER", GREEN)]
for i, (s, col) in enumerate(steps):
    x = 40 + i * 145; y = 650 - i * 92; w = 150 if i < 2 else 230
    d.rounded_rectangle([x, y - 34, x + w, y + 34], 12, fill=col, outline=(0, 0, 0), width=4)
    d.text((x + w / 2, y), s, font=font(24 if i < 2 else 28), fill=(20, 12, 6), anchor="mm")
# key above the last step
kx, ky = 360, 405
d.ellipse([kx - 26, ky - 26, kx + 26, ky + 26], outline=YEL, width=10)
d.rectangle([kx + 22, ky - 6, kx + 110, ky + 6], fill=YEL); d.rectangle([kx + 80, ky, kx + 92, ky + 24], fill=YEL); d.rectangle([kx + 98, ky, kx + 110, ky + 18], fill=YEL)
fb = font(30); lab = "BARISTA ACADEMY"; lw = d.textlength(lab, font=fb) + 50
d.rounded_rectangle([18, 18, 22 + lw + 4, 82], 34, fill=CREAM); d.rounded_rectangle([22, 22, 22 + lw, 78], 30, fill=AMBER)
d.text((22 + lw / 2, 50), lab, font=fb, fill=(0, 0, 0), anchor="mm")
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1920x1080.jpg"), quality=92)
print("saved", OUT)
