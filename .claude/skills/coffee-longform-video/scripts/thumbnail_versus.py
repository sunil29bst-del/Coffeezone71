"""Versus thumbnail: two photos stacked on the right (top vs bottom, with a VS disc and labels), dark panel left with
a big word + question, Sunil's profile cut-out bottom-left, series badge top-left. Built for Video 14 (Nepal: chiya vs
coffee). Run:
python3 thumbnail_versus.py <out_dir> <video_no> <top.jpg> x0,y0,x1 <TOPLABEL> <bottom.jpg> x0,y0,x1 <BOTLABEL> \
    <BIG WORD> <line2> <badge> [profile_cutout.png]
Crops are fractions of the source (x0, y0, x1); the height follows the panel's 760x360 aspect.
Set VS_TEXT to change the disc text (e.g. an arrow for a before/after pair)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
OUT, VN = sys.argv[1], sys.argv[2]
TOP, TC, TL, BOT, BC, BL, BIG, L2, BADGE = sys.argv[3:12]
PROF = sys.argv[12] if len(sys.argv) > 12 else None
os.makedirs(OUT, exist_ok=True)
W, H, PW, PH = 1280, 720, 760, 360; FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED, GREEN = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40), (70, 190, 110)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def panel(src, crop):
    ph = Image.open(src).convert("RGB"); iw, ih = ph.size
    x0, y0, x1 = (float(v) for v in crop.split(",")); x0, x1, y0 = x0 * iw, x1 * iw, y0 * ih; y1 = y0 + (x1 - x0) * PH / PW
    ph = ph.crop((int(x0), int(y0), int(x1), int(y1))).resize((PW, PH), Image.LANCZOS)
    return ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.2)).enhance(1.08)
img = Image.new("RGBA", (W, H), (22, 14, 8, 255))
img.paste(panel(TOP, TC), (W - PW, 0)); img.paste(panel(BOT, BC), (W - PW, PH))
g = np.zeros((H, W), np.float32); xs = np.arange(W)
g[:] = np.clip(1 - (xs - (W - PW)) / 150, 0, 1) * 255
img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 22), Image.new("L", (W, H), 14), Image.new("L", (W, H), 8), Image.fromarray(g.astype(np.uint8)))))
d = ImageDraw.Draw(img)
d.rectangle([W - PW + 120, PH - 4, W, PH + 4], fill=(0, 0, 0))
def st(xy, s, f, fill, red=True, anchor="lm"):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(l)
    if red: dd.text((xy[0] + 7, xy[1] + 9), s, font=f, fill=RED, anchor=anchor, stroke_width=10, stroke_fill=RED)
    dd.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=10, stroke_fill=(0, 0, 0)); img.alpha_composite(l)
def label(s, x, y, col, tcol):
    f = font(40); w = d.textlength(s, font=f)
    d.rounded_rectangle([x - w - 56, y - 36, x + 6, y + 36], 36, fill=(0, 0, 0))
    d.rounded_rectangle([x - w - 50, y - 30, x, y + 30], 30, fill=col); d.text((x - 25 - w / 2, y), s, font=f, fill=tcol, anchor="mm")
label(TL, 1250, 300, AMBER, (20, 12, 6)); label(BL, 1250, 660, CREAM, (20, 12, 6))
vx, vy = W - PW + 300, PH
d.ellipse([vx - 56, vy - 56, vx + 56, vy + 56], fill=(0, 0, 0)); d.ellipse([vx - 48, vy - 48, vx + 48, vy + 48], fill=RED)
d.text((vx, vy + 2), os.environ.get("VS_TEXT", "VS"), font=font(44), fill=(255, 255, 255), anchor="mm")
if PROF:
    cut = Image.open(PROF).convert("RGBA"); cut = cut.crop(cut.getbbox())
    ch = 410; cut = cut.resize((int(cut.width * ch / cut.height), ch), Image.LANCZOS)
    a = cut.split()[-1]
    glow = Image.new("RGBA", cut.size, AMBER + (0,)); glow.putalpha(a.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(12)))
    edge = Image.new("RGBA", cut.size, (255, 255, 255, 0)); edge.putalpha(a.filter(ImageFilter.MaxFilter(9)))
    for Lr in (glow, edge, cut): img.alpha_composite(Lr, (-20, H - ch))
    st((36, 175), BIG, font(118), YEL); st((40, 275), L2, font(54), (240, 240, 245))
else:
    st((36, 300), BIG, font(140), YEL); st((40, 420), L2, font(62), (240, 240, 245))
d = ImageDraw.Draw(img)
fb = font(30); lw = d.textlength(BADGE, font=fb) + 50
d.rounded_rectangle([18, 18, 22 + lw + 4, 82], 34, fill=CREAM); d.rounded_rectangle([22, 22, 22 + lw, 78], 30, fill=AMBER)
d.text((22 + lw / 2, 50), BADGE, font=fb, fill=(0, 0, 0), anchor="mm")
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1920x1080.jpg"), quality=92)
print("saved", OUT)
