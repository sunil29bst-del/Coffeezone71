"""Career-series thumbnail: Sunil cut out sharp over his own bar, big "GET HIRED", question marks around him,
plus a 9:16 cover (1080x1920) for Shorts / Reels from the same cut-out.
Run: python3 thumbnail_get_hired.py <frame.png 1280x720> <out_dir> [EP-1]
Nothing is blurred (Sunil's choice); add boxes to BLUR only if he asks for logos to be hidden."""
import sys, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

SRC, OUT = sys.argv[1], sys.argv[2]
EP = sys.argv[3] if len(sys.argv) > 3 else "EP-1"
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, YEL, CREAM, RED, GREEN = (242, 159, 5), (255, 206, 40), (255, 244, 224), (226, 45, 40), (70, 190, 110)
BLUR = []
CENTER = (150, 330)          # Sunil's face/chest in the frame (zoom-blur centre)
SERIES = "BARISTA CAREER"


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

# =============== 16:9 ===============
bg = ImageEnhance.Brightness(zoom_blur(fr, CENTER)).enhance(0.9).convert("RGBA")
g = np.zeros((H, W), np.float32); xs = np.linspace(0, 1, W); ys = np.linspace(0, 1, H)[:, None]
g[:] = np.clip((0.58 - ys) / 0.25, 0, 1) * np.clip((xs - 0.30) / 0.18, 0, 1) * 225
bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 12), Image.new("L", (W, H), 6), Image.new("L", (W, H), 2), Image.fromarray(g.astype(np.uint8)))))
vig = Image.radial_gradient("L").resize((W, H)).point(lambda v: min(255, int(v * 0.55)))
bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (vig,)))
img = bg
sc = 1.06; c2 = cut.resize((round(W * sc), round(H * sc)), Image.LANCZOS)
sticker_cut(img, c2, round(CENTER[0] - CENTER[0] * sc), round(H - H * sc))
qmark(img, 345, 120, 110, YEL, 12); qmark(img, 430, 250, 80, RED, -10); qmark(img, 60, 70, 64, AMBER, -14)

cx = 880
rot_text(img, (cx, 120), "GET", font(150), YEL, 12, (0, 0, 0), 2, shadow=(9, 11, RED + (255,)))
rot_text(img, (cx, 265), "HIRED", font(170), YEL, 13, (0, 0, 0), 2, shadow=(10, 12, RED + (255,)))
B = layer(); d = ImageDraw.Draw(B)
d.polygon([(560, 368), (1240, 352), (1234, 440), (554, 456)], fill=RED + (255,), outline=(0, 0, 0, 255))
d.text((897, 404), "BARISTA INTERVIEW", font=font(60), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
img.alpha_composite(B.rotate(1.5, center=(897, 404), resample=Image.BICUBIC))
# "10 QUESTIONS" sticker
S = layer(); d = ImageDraw.Draw(S)
d.rounded_rectangle([890, 492, 1236, 566], 37, fill=(255, 255, 255, 255)); d.rounded_rectangle([896, 498, 1230, 560], 31, fill=GREEN + (255,))
d.text((1063, 529), "10 QUESTIONS", font=font(36), fill=(255, 255, 255), anchor="mm")
img.alpha_composite(S.rotate(-2, center=(1063, 529), resample=Image.BICUBIC))
badge(ImageDraw.Draw(img), 22, 640, 700, 30)
rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, "CoffeeZone_Video8_thumbnail_1280x720.jpg"), quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, "CoffeeZone_Video8_thumbnail_1920x1080.jpg"), quality=92)
rgb.resize((320, 180), Image.LANCZOS).save(os.path.join(OUT, "preview_320px.jpg"), quality=92)

# =============== 9:16 cover ===============
VW, VH = 1080, 1920
k = VH / H; big = fr.resize((round(W * k), VH), Image.LANCZOS)
bgv = zoom_blur(big.crop((0, 0, VW, VH)), (CENTER[0] * k, CENTER[1] * k), amt=0.012)
bgv = ImageEnhance.Brightness(bgv.filter(ImageFilter.GaussianBlur(6))).enhance(0.55).convert("RGBA")
gv = np.clip((0.50 - np.linspace(0, 1, VH)) / 0.3, 0, 1)[:, None] * np.ones((1, VW)) * 200
bgv.alpha_composite(Image.merge("RGBA", (Image.new("L", (VW, VH), 12), Image.new("L", (VW, VH), 6), Image.new("L", (VW, VH), 2), Image.fromarray(gv.astype(np.uint8)))))
bb = alpha.getbbox()                                   # Sunil's box in the frame
person = cut.crop((max(0, bb[0] - 10), bb[1], min(W, bb[2] + 10), H))
s2 = 1200 / person.height; person = person.resize((round(person.width * s2), 1200), Image.LANCZOS)
sticker_cut(bgv, person, (VW - person.width) // 2 - 60, VH - person.height)
qmark(bgv, 860, 900, 150, YEL, 12); qmark(bgv, 930, 1150, 110, RED, -10); qmark(bgv, 120, 760, 90, AMBER, -14)
rot_text(bgv, (VW // 2, 260), "GET", font(200), YEL, 14, (0, 0, 0), 2, shadow=(10, 13, RED + (255,)))
rot_text(bgv, (VW // 2, 450), "HIRED", font(230), YEL, 15, (0, 0, 0), 2, shadow=(11, 14, RED + (255,)))
B = layer(VW, VH); d = ImageDraw.Draw(B)
d.polygon([(70, 578), (1010, 560), (1006, 660), (66, 678)], fill=RED + (255,), outline=(0, 0, 0, 255))
d.text((538, 619), "BARISTA INTERVIEW", font=font(76), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
bgv.alpha_composite(B.rotate(1.5, center=(538, 619), resample=Image.BICUBIC))
badge(ImageDraw.Draw(bgv), 0, 120, 180, 30, cx=VW // 2)
bgv.convert("RGB").save(os.path.join(OUT, "CoffeeZone_Video8_cover_9x16_1080x1920.jpg"), quality=92)
print("saved", OUT)
