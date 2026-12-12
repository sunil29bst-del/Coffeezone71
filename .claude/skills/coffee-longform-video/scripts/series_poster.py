"""Barista Academy series artwork (square). Run: python3 series_poster.py <assets_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

A, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
S = 1440
FD = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED, GREEN, DARK = (242,159,5), (255,244,224), (229,57,53), (46,160,67), (22,14,9)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def load(n): return Image.open(os.path.join(A, n)).convert("RGBA")
def cover(im, w, h, fx=.5, fy=.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - w) * fx); y = round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

def circle_photo(im, d, ring=AMBER, rw=10):
    im = cover(im, d, d).convert("RGB")
    m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse([0, 0, d-1, d-1], fill=255)
    out = Image.new("RGBA", (d + 2*rw, d + 2*rw), (0,0,0,0))
    ImageDraw.Draw(out).ellipse([0, 0, d + 2*rw - 1, d + 2*rw - 1], fill=ring)
    out.paste(im, (rw, rw), m); return out

def shadow_paste(base, im, xy, blur=24, off=(0,14), alpha=180):
    a = im.split()[-1]
    sh = Image.new("RGBA", im.size, (0,0,0,0)); sh.putalpha(a.point(lambda v: v * alpha // 255))
    pad = blur * 3
    big = Image.new("RGBA", (im.width + 2*pad, im.height + 2*pad), (0,0,0,0)); big.paste(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(big, (xy[0] - pad + off[0], xy[1] - pad + off[1])); base.alpha_composite(im, xy)

def person(name, h, px=9):
    im = load(name); im = im.crop(im.getbbox()); s = h / im.height
    im = im.resize((round(im.width*s), h), Image.LANCZOS)
    a = im.split()[-1].filter(ImageFilter.MaxFilter(px*2+1))
    o = Image.new("RGBA", im.size, (255,255,255,0)); o.putalpha(a); o.alpha_composite(im); return o

def centered(d, y, s, f, fill, stroke=0, sc=(0,0,0)):
    d.text((S//2, y), s, font=f, fill=fill, anchor="ma", stroke_width=stroke, stroke_fill=sc)

# background: blurred espresso pour, darkened, warm vignette
bg = ImageEnhance.Brightness(cover(load("pour.png"), S, S, .5, .5).filter(ImageFilter.GaussianBlur(22))).enhance(.32)
img = bg.convert("RGBA")
glow = Image.new("RGBA", (S, S), (0,0,0,0)); gd = ImageDraw.Draw(glow)
gd.ellipse([S*.18, S*.36, S*.82, S*1.0], fill=AMBER + (70,)); glow = glow.filter(ImageFilter.GaussianBlur(140))
img.alpha_composite(glow)
d = ImageDraw.Draw(img)

# top label + title
pill_w = 760; d.rounded_rectangle([(S-pill_w)//2, 70, (S+pill_w)//2, 140], 35, fill=AMBER)
d.text((S//2, 105), "COFFEE ZONE PRESENTS", font=font(40, "Black"), fill=DARK, anchor="mm")
centered(d, 165, "BARISTA", font(220), CREAM, 14)
centered(d, 380, "ACADEMY", font(220), AMBER, 14)
d.rounded_rectangle([(S-900)//2, 618, (S+900)//2, 700], 41, fill=(0,0,0,210), outline=CREAM, width=4)
d.text((S//2, 659), "BARISTA LEARNING SERIES", font=font(50, "Black"), fill=CREAM, anchor="mm")

# topic circles on both sides, Sunil in the middle
cups = load("cups.png"); good = cups.crop((900, 300, 1760, 1080))
CD = 230
circles = [(good, "ESPRESSO", 60, 740), (load("grind.png"), "GRIND", 60, 1020),
           (load("scale.png"), "RATIO", S - 60 - CD - 20, 740), (load("pour.png"), "EXTRACTION", S - 60 - CD - 20, 1020)]
for im, lab, x, y in circles:
    c = circle_photo(im, CD); shadow_paste(img, c, (x, y))
    d = ImageDraw.Draw(img)
    tw = d.textlength(lab, font=font(30, "Black")) + 40
    cx = x + c.width // 2
    d.rounded_rectangle([cx - tw/2, y + c.width - 26, cx + tw/2, y + c.width + 22], 24, fill=AMBER)
    d.text((cx, y + c.width - 2), lab, font=font(30, "Black"), fill=DARK, anchor="mm")
u = person("up_cut.png", 720); shadow_paste(img, u, ((S - u.width) // 2 + 20, S - u.height + 10))

# bottom band
d = ImageDraw.Draw(img)
d.rectangle([0, S - 120, S, S], fill=(0,0,0,225)); d.rectangle([0, S - 124, S, S - 118], fill=AMBER)
d.text((S//2, S - 60), "NEW EPISODES EVERY WEEK  ·  @barista.sunil", font=font(42, "ExtraBold"), fill=CREAM, anchor="mm")

rgb = img.convert("RGB")
rgb.save(os.path.join(OUT, "BaristaAcademy_series_artwork_1440.jpg"), quality=92)
rgb.resize((1080, 1080), Image.LANCZOS).save(os.path.join(OUT, "BaristaAcademy_series_artwork_1080.jpg"), quality=92)
rgb.resize((300, 300), Image.LANCZOS).save(os.path.join(OUT, "preview_300.jpg"), quality=90)
print("ok")
