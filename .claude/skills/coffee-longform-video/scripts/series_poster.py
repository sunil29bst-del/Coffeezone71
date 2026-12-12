"""Square series artwork for Facebook / YouTube series.

python3 series_poster.py <assets_dir> <out_dir> [academy|beverage]

Layouts
- academy  : BARISTA ACADEMY title, four topic photo circles around a cut-out of Sunil
- processing : COFFEE PROCESSING METHODS, method chips, 4 stage circles (not numbered: natural process skips pulping) (stock farm footage)
- beverage : COFFEE BEVERAGE SERIES title, a hero photo of the drinks lineup, drink names, Sunil cut-out
Assets expected in <assets_dir>: pour.png, grind.png, scale.png, cups.png, up_cut.png (rembg cut-out),
lineup.jpg (drinks lineup photo), shots.jpg (espresso shots photo).
"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

A, OUT = sys.argv[1], sys.argv[2]
LAYOUT = sys.argv[3] if len(sys.argv) > 3 else "academy"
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

def rounded_photo(im, w, h, r=40, border=10, bcol=CREAM):
    im = cover(im, w, h).convert("RGB").filter(ImageFilter.UnsharpMask(2, 80, 2))
    t = Image.new("RGBA", (w + 2*border, h + 2*border), (0,0,0,0))
    ImageDraw.Draw(t).rounded_rectangle([0, 0, t.width-1, t.height-1], r + border, fill=bcol)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w-1, h-1], r, fill=255)
    t.paste(im, (border, border), m); return t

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

def background(src, fx=.5, fy=.5):
    img = ImageEnhance.Brightness(cover(load(src), S, S, fx, fy).filter(ImageFilter.GaussianBlur(22))).enhance(.32).convert("RGBA")
    glow = Image.new("RGBA", (S, S), (0,0,0,0))
    ImageDraw.Draw(glow).ellipse([S*.18, S*.36, S*.82, S*1.0], fill=AMBER + (70,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(140))); return img

def top_label(d, s="COFFEE ZONE PRESENTS"):
    f = font(40, "Black"); w = d.textlength(s, font=f) + 90
    d.rounded_rectangle([(S-w)//2, 70, (S+w)//2, 140], 35, fill=AMBER)
    d.text((S//2, 105), s, font=f, fill=DARK, anchor="mm")

def subtitle_pill(d, y, s, size=50):
    f = font(size, "Black"); w = d.textlength(s, font=f) + 110
    d.rounded_rectangle([(S-w)//2, y, (S+w)//2, y + 82], 41, fill=(0,0,0,210), outline=CREAM, width=4)
    d.text((S//2, y + 41), s, font=f, fill=CREAM, anchor="mm")

def bottom_band(d, s="NEW EPISODES EVERY WEEK  ·  @barista.sunil"):
    d.rectangle([0, S - 120, S, S], fill=(0,0,0,225)); d.rectangle([0, S - 124, S, S - 118], fill=AMBER)
    d.text((S//2, S - 60), s, font=font(42, "ExtraBold"), fill=CREAM, anchor="mm")

def finish(img, name):
    rgb = img.convert("RGB")
    rgb.save(os.path.join(OUT, f"{name}_1440.jpg"), quality=92)
    rgb.resize((1080, 1080), Image.LANCZOS).save(os.path.join(OUT, f"{name}_1080.jpg"), quality=92)
    rgb.resize((300, 300), Image.LANCZOS).save(os.path.join(OUT, f"{name}_preview_300.jpg"), quality=90)

if LAYOUT == "academy":
    img = background("pour.png"); d = ImageDraw.Draw(img)
    top_label(d)
    centered(d, 165, "BARISTA", font(220), CREAM, 14)
    centered(d, 380, "ACADEMY", font(220), AMBER, 14)
    subtitle_pill(d, 618, "BARISTA LEARNING SERIES")
    cups = load("cups.png"); good = cups.crop((900, 300, 1760, 1080))
    CD = 230
    circles = [(good, "ESPRESSO", 60, 740), (load("grind.png"), "GRIND", 60, 1020),
               (load("scale.png"), "RATIO", S - 60 - CD - 20, 740), (load("pour.png"), "EXTRACTION", S - 60 - CD - 20, 1020)]
    for im, lab, x, y in circles:
        c = circle_photo(im, CD); shadow_paste(img, c, (x, y)); d = ImageDraw.Draw(img)
        tw = d.textlength(lab, font=font(30, "Black")) + 40; cx = x + c.width // 2
        d.rounded_rectangle([cx - tw/2, y + c.width - 26, cx + tw/2, y + c.width + 22], 24, fill=AMBER)
        d.text((cx, y + c.width - 2), lab, font=font(30, "Black"), fill=DARK, anchor="mm")
    u = person("up_cut.png", 720); shadow_paste(img, u, ((S - u.width) // 2 + 20, S - u.height + 10))
    d = ImageDraw.Draw(img); bottom_band(d)
    finish(img, "BaristaAcademy_series_artwork")

elif LAYOUT == "beverage":
    img = background("lineup.jpg", .5, .6); d = ImageDraw.Draw(img)
    top_label(d)
    centered(d, 160, "COFFEE", font(200), CREAM, 13)
    centered(d, 352, "BEVERAGES", font(200), AMBER, 13)
    subtitle_pill(d, 575, "SERIES · EVERY DRINK EXPLAINED", 46)
    # hero: the drinks lineup photo (your own)
    hero = rounded_photo(load("lineup.jpg"), 900, 505, bcol=AMBER)
    shadow_paste(img, hero, (70, 700))
    # espresso shots circle = where every drink starts
    cy0 = 640; c = circle_photo(load("shots.jpg"), 230, ring=CREAM); shadow_paste(img, c, (28, cy0))
    d = ImageDraw.Draw(img)
    tw = d.textlength("IT STARTS HERE", font=font(26, "Black")) + 36; cx = 28 + c.width // 2
    d.rounded_rectangle([cx - tw/2, cy0 + c.width - 20, cx + tw/2, cy0 + c.width + 20], 20, fill=AMBER)
    d.text((cx, cy0 + c.width), "IT STARTS HERE", font=font(26, "Black"), fill=DARK, anchor="mm")
    u = person("up_cut.png", 700); shadow_paste(img, u, (S - u.width + 60, S - u.height + 10))
    d = ImageDraw.Draw(img)
    # drink names strip
    names = "ESPRESSO · MACCHIATO · CORTADO · FLAT WHITE · CAPPUCCINO · LATTE · MOCHA"
    d.rounded_rectangle([40, 1228, S - 40, 1296], 34, fill=(0,0,0,220), outline=AMBER, width=3)
    d.text((S//2, 1262), names, font=font(30, "ExtraBold"), fill=CREAM, anchor="mm")
    bottom_band(d)
    finish(img, "CoffeeBeverage_series_artwork")
elif LAYOUT == "processing":
    img = background("harvest.png", .5, .5); d = ImageDraw.Draw(img)
    top_label(d)
    centered(d, 160, "COFFEE", font(190), CREAM, 13)
    centered(d, 345, "PROCESSING", font(168), AMBER, 13)
    subtitle_pill(d, 540, "METHODS EXPLAINED", 50)
    f = font(36, "Black"); chips = ["WASHED", "NATURAL", "HONEY"]
    ws = [d.textlength(c, font=f) + 56 for c in chips]; gap = 22
    x = (S - sum(ws) - gap * (len(ws) - 1)) / 2
    for c, w, col in zip(chips, ws, [(64,148,200), RED, AMBER]):
        d.rounded_rectangle([x, 640, x + w, 700], 30, fill=col)
        d.text((x + w / 2, 670), c, font=f, fill=(255,255,255) if col != AMBER else DARK, anchor="mm"); x += w + gap
    CD = 230
    circles = [(load("cherry.png"), "CHERRY", 60, 740), (load("pulped.png"), "PULPING", 60, 1020),
               (load("drying.png"), "DRYING", S - 60 - CD - 20, 740), (load("green.png"), "GREEN BEAN", S - 60 - CD - 20, 1020)]
    for im, lab, x, y in circles:
        c = circle_photo(im, CD); shadow_paste(img, c, (x, y)); d = ImageDraw.Draw(img)
        tw = d.textlength(lab, font=font(28, "Black")) + 36; cx = x + c.width // 2
        d.rounded_rectangle([cx - tw/2, y + c.width - 24, cx + tw/2, y + c.width + 20], 22, fill=AMBER)
        d.text((cx, y + c.width - 2), lab, font=font(28, "Black"), fill=DARK, anchor="mm")
    u = person("up_cut.png", 600); shadow_paste(img, u, ((S - u.width) // 2 + 20, S - u.height + 10))
    d = ImageDraw.Draw(img); bottom_band(d, "FROM CHERRY TO CUP  ·  @barista.sunil")
    finish(img, "CoffeeProcessing_series_artwork")
print("ok", LAYOUT)
