"""Coffee Knowledge thumbnail from a portrait photo: photo crop on the right, dark text panel on the left with
"COMMERCIAL vs SPECIALTY", an 80+ score seal and the series badge (Video 12, cupping/aroma photo).
Run: python3 thumbnail_photo_split.py <photo> <out_dir> <video_no> <crop x0,y0,x1 (fraction of width/height)>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
SRC, OUT, VN = sys.argv[1], sys.argv[2], sys.argv[3]
cx0, cy0, cx1 = (float(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "0.25,0.11,0.92").split(","))
os.makedirs(OUT, exist_ok=True)
W, H, PW = 1280, 720, 760; FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED, GREEN = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40), (70, 190, 110)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
ph = Image.open(SRC).convert("RGB"); iw, ih = ph.size
x0, x1, y0 = cx0 * iw, cx1 * iw, cy0 * ih; y1 = y0 + (x1 - x0) * H / PW
ph = ph.crop((int(x0), int(y0), int(x1), int(y1))).resize((PW, H), Image.LANCZOS)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.15)).enhance(1.08)
img = Image.new("RGBA", (W, H), (22, 14, 8, 255)); img.paste(ph, (W - PW, 0))
# fade from dark panel into photo
g = np.zeros((H, W), np.float32); xs = np.arange(W)
g[:] = np.clip(1 - (xs - (W - PW)) / 150, 0, 1) * 255
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 22), Image.new("L", (W, H), 14), Image.new("L", (W, H), 8), Image.fromarray(g.astype(np.uint8)))))
def L(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def st(xy, s, f, fill, red=True):
    l = L(); d = ImageDraw.Draw(l)
    if red: d.text((xy[0] + 7, xy[1] + 9), s, font=f, fill=RED, anchor="lm", stroke_width=10, stroke_fill=RED)
    d.text(xy, s, font=f, fill=fill, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0)); img.alpha_composite(l)
st((36, 215), "COMMERCIAL", font(70), (235, 235, 240))
st((36, 297), "vs", font(54), CREAM, red=False)
st((36, 380), "SPECIALTY", font(84), YEL)
d = ImageDraw.Draw(img)
d.text((40, 462), "WHO DECIDES? HOW IS IT SCORED?", font=font(25, "Bold"), fill=CREAM, anchor="lm")
# 80+ seal
sx, sy, r = 175, 600, 82
d.ellipse([sx - r - 6, sy - r - 6, sx + r + 6, sy + r + 6], fill=(255, 255, 255)); d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=GREEN)
d.text((sx, sy - 8), "80+", font=font(62), fill=(255, 255, 255), anchor="mm"); d.text((sx, sy + 42), "SCORE", font=font(22), fill=(255, 255, 255), anchor="mm")
bx, by = 440, 560; sb = "YOU ANSWERED"; fq = font(34); tw = d.textlength(sb, font=fq)
d.rounded_rectangle([bx - tw / 2 - 24, by - 32, bx + tw / 2 + 24, by + 32], 32, fill=(255, 255, 255), outline=(0, 0, 0), width=4)
d.polygon([(bx - tw / 2 - 4, by + 18), (bx - tw / 2 - 44, by + 46), (bx - tw / 2 + 26, by + 28)], fill=(255, 255, 255))
d.text((bx, by), sb, font=fq, fill=(52, 32, 18), anchor="mm")
fb = font(30); lab = "COFFEE KNOWLEDGE"; lw = d.textlength(lab, font=fb) + 50
d.rounded_rectangle([18, 18, 22 + lw + 4, 82], 34, fill=CREAM); d.rounded_rectangle([22, 22, 22 + lw, 78], 30, fill=AMBER)
d.text((22 + lw / 2, 50), lab, font=fb, fill=(0, 0, 0), anchor="mm")
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1920x1080.jpg"), quality=92)
print("saved", OUT)
