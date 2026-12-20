"""Coffee Knowledge thumbnail: Sunil cut out sharp over his own bar, "COMMERCIAL vs SPECIALTY", a grey bag vs an amber
origin bag, an "80+" score seal and a "YOU ANSWERED" speech bubble (the video is built from his Facebook post's comments).
Run: python3 thumbnail_vs_specialty.py <frame.png 1280x720> <out_dir> [video_no]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from rembg import remove, new_session

SRC, OUT = sys.argv[1], sys.argv[2]; VN = sys.argv[3] if len(sys.argv) > 3 else "12"
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720; FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED, GREEN, GREY = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40), (70, 190, 110), (150, 150, 160)
CENTER = (150, 330)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

fr = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
fr = ImageEnhance.Contrast(ImageEnhance.Color(fr).enhance(1.2)).enhance(1.12)
cut = remove(fr, session=new_session("u2net_human_seg"))
al = cut.split()[-1].point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)); cut.putalpha(al)
bg = ImageEnhance.Brightness(fr.filter(ImageFilter.GaussianBlur(6))).enhance(0.55).convert("RGBA")
g = np.zeros((H, W), np.float32); xs = np.linspace(0, 1, W)
g[:] = np.clip((xs - 0.30) / 0.2, 0, 1) * 170
bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 12), Image.new("L", (W, H), 6), Image.new("L", (W, H), 2), Image.fromarray(g.astype(np.uint8)))))
img = bg
a = cut.split()[-1]
glow = Image.new("RGBA", cut.size, AMBER + (0,)); glow.putalpha(a.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(14)))
edge = Image.new("RGBA", cut.size, (255, 255, 255, 0)); edge.putalpha(a.filter(ImageFilter.MaxFilter(9)))
for L in (glow, glow, edge, cut): img.alpha_composite(L)

def shadow_text(xy, s, f, fill):
    L = layer(); d = ImageDraw.Draw(L)
    d.text((xy[0] + 8, xy[1] + 10), s, font=f, fill=RED, anchor="mm", stroke_width=11, stroke_fill=RED)
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0)); img.alpha_composite(L)
cx = 880
shadow_text((cx, 95), "COMMERCIAL", font(98), (235, 235, 240))
d = ImageDraw.Draw(img); d.text((cx, 192), "vs", font=font(64), fill=CREAM, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
shadow_text((cx, 290), "SPECIALTY", font(124), YEL)

def bag(x, y, col, lab, sc=1.0):
    w, h = 150 * sc, 210 * sc
    d.rounded_rectangle([x - w / 2 - 5, y - h / 2 - 5, x + w / 2 + 5, y + h / 2 + 5], 20, fill=(0, 0, 0))
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 16, fill=col)
    d.rectangle([x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 26 * sc], fill=tuple(int(c * 0.75) for c in col))
    d.rounded_rectangle([x - w / 2 + 16, y - 30 * sc, x + w / 2 - 16, y + 52 * sc], 8, fill=CREAM)
    for k, ln in enumerate(lab.split("\n")): d.text((x, y - 8 * sc + k * 30 * sc), ln, font=font(int(24 * sc)), fill=(52, 32, 18), anchor="mm")
bag(700, 520, GREY, "BLEND\n???", 1.1)
bag(980, 520, AMBER, "FARM\nREGION", 1.1)
# 80+ seal
sx, sy, r = 1170, 470, 92
d.ellipse([sx - r - 6, sy - r - 6, sx + r + 6, sy + r + 6], fill=(255, 255, 255)); d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=GREEN)
d.text((sx, sy - 6), "80+", font=font(70), fill=(255, 255, 255), anchor="mm"); d.text((sx, sy + 50), "SCORE", font=font(24), fill=(255, 255, 255), anchor="mm")
# YOU ANSWERED bubble
bx, by = 840, 660; s = "YOU ANSWERED 💬".replace(" 💬", ""); fb = font(42); tw = d.textlength(s, font=fb)
d.rounded_rectangle([bx - tw / 2 - 30, by - 36, bx + tw / 2 + 30, by + 36], 36, fill=(255, 255, 255), outline=(0, 0, 0), width=4)
d.polygon([(bx - tw / 2, by + 20), (bx - tw / 2 - 40, by + 50), (bx - tw / 2 + 30, by + 30)], fill=(255, 255, 255))
d.text((bx, by), s, font=fb, fill=(52, 32, 18), anchor="mm")
# series badge
fb = font(30); lab = "COFFEE KNOWLEDGE"; lw = d.textlength(lab, font=fb) + 50
d.rounded_rectangle([18, 18, 22 + lw + 4, 82], 34, fill=CREAM); d.rounded_rectangle([22, 22, 22 + lw, 78], 30, fill=AMBER)
d.text((22 + lw / 2, 50), lab, font=fb, fill=(0, 0, 0), anchor="mm")
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, f"CoffeeZone_Video{VN}_thumbnail_1920x1080.jpg"), quality=92)
print("saved", OUT)
