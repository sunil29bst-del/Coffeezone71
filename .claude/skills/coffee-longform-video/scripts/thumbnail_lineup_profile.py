"""Day 1 thumbnail options A–D (1280x720). Run: python3 options.py <assets_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

A, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED, GREEN, BROWN, DARK = (242,159,5), (255,244,224), (229,57,53), (46,160,67), (59,36,22), (22,14,9)

def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def load(n): return Image.open(os.path.join(A, n)).convert("RGBA")

def cover(im, w, h, fx=.5, fy=.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - w) * fx); y = round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

def text(d, xy, s, f, fill, stroke=8, sc=(0,0,0), anchor="la"):
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc, anchor=anchor)

def shadow_paste(base, im, xy, blur=18, off=(0,10), alpha=170):
    a = im.split()[-1]
    sh = Image.new("RGBA", im.size, (0,0,0,0)); sh.putalpha(a.point(lambda v: v * alpha // 255))
    pad = blur * 3
    big = Image.new("RGBA", (im.width + 2*pad, im.height + 2*pad), (0,0,0,0)); big.paste(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(big, (xy[0] - pad + off[0], xy[1] - pad + off[1]))
    base.alpha_composite(im, xy)

def outline_cut(im, px=7, col=(255,255,255)):
    """white sticker outline around a cut-out"""
    a = im.split()[-1].filter(ImageFilter.MaxFilter(px*2+1))
    o = Image.new("RGBA", im.size, col + (0,)); o.putalpha(a)
    o.alpha_composite(im); return o

def person(name, h):
    im = load(name); im = im.crop(im.getbbox())
    s = h / im.height
    return outline_cut(im.resize((round(im.width*s), h), Image.LANCZOS))

def tile(im, w, h, r=26, border=6, bcol=CREAM):
    t = Image.new("RGBA", (w + 2*border, h + 2*border), (0,0,0,0))
    d = ImageDraw.Draw(t); d.rounded_rectangle([0,0,t.width-1,t.height-1], r+border, fill=bcol)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1], r, fill=255)
    t.paste(im.convert("RGB"), (border, border), m); return t

def pill(d, box, fill, s, f, tc=(0,0,0)):
    d.rounded_rectangle(box, (box[3]-box[1])//2, fill=fill)
    d.text(((box[0]+box[2])//2, (box[1]+box[3])//2), s, font=f, fill=tc, anchor="mm")

def mark(d, c, r, ok):
    x, y = c
    d.ellipse([x-r-5, y-r-5, x+r+5, y+r+5], fill=(255,255,255))
    d.ellipse([x-r, y-r, x+r, y+r], fill=GREEN if ok else RED)
    w = max(8, r // 4)
    if ok: d.line([(x-r*.45, y+r*.02), (x-r*.1, y+r*.38), (x+r*.5, y-r*.35)], fill="white", width=w, joint="curve")
    else:
        k = r * .4; d.line([(x-k, y-k), (x+k, y+k)], fill="white", width=w); d.line([(x-k, y+k), (x+k, y-k)], fill="white", width=w)

def arrow(d, x0, y, x1, col, th=30):
    d.line([(x0, y), (x1 - th*1.4, y)], fill=col, width=th)
    d.polygon([(x1, y), (x1 - th*2, y - th*1.4), (x1 - th*2, y + th*1.4)], fill=col)

def brand(d, x=26, y=H-70):
    pill(d, (x, y, x+236, y+46), AMBER, "COFFEE ZONE", font(26, "ExtraBold"))

def save(img, name):
    rgb = img.convert("RGB")
    rgb.save(os.path.join(OUT, f"{name}_1280x720.jpg"), quality=92)
    rgb.resize((1920,1080), Image.LANCZOS).save(os.path.join(OUT, f"{name}_1920x1080.jpg"), quality=92)

from PIL import ImageOps
lin = Image.open("lineup8.jpg").convert("RGBA")
me = Image.open("profile_cut.png").convert("RGBA"); me = me.crop(me.getbbox()); me = me.crop((int(me.width * 0.12), 0, me.width, me.height))

def cutout(h):
    s = h / me.height; return outline_cut(me.resize((round(me.width * s), h), Image.LANCZOS))

def badge(d, cx, y0, y1, fs, ep="EP-2"):
    fb = font(fs, "Black"); l = "BARISTA ACADEMY"; rr = (y1 - y0) // 2
    lw = d.textlength(l, font=fb) + fs * 1.6; rw = d.textlength(ep, font=fb) + fs * 1.4; bx = cx - (lw + rw) // 2
    d.rounded_rectangle([bx - 4, y0 - 4, bx + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
    d.rounded_rectangle([bx, y0, bx + lw + rw, y1], rr, fill=AMBER)
    d.rounded_rectangle([bx + lw, y0, bx + lw + rw, y1], rr, fill=RED); d.rectangle([bx + lw, y0, bx + lw + rr, y1], fill=RED)
    d.text((bx + lw / 2, (y0 + y1) // 2), l, font=fb, fill=(0, 0, 0), anchor="mm")
    d.text((bx + lw + rw / 2, (y0 + y1) // 2), ep, font=fb, fill=(255, 255, 255), anchor="mm")

def band(box, w):
    c = lin.crop(box); s = w / c.width
    return c.resize((w, round(c.height * s)), Image.LANCZOS)

LINE = "8 DRINKS + THE 2-QUESTION TRICK"

# ---------- 16:9 ----------
img = ImageEnhance.Brightness(cover(lin, W, H).filter(ImageFilter.GaussianBlur(22))).enhance(.45).convert("RGBA")
d = ImageDraw.Draw(img)
p = cutout(600); px = W - p.width + 30
LW = px + 40          # left column width
text(d, (30, 16), "ALL CORE ESPRESSO", font(62), CREAM, 9)
text(d, (30, 92), "BEVERAGES EXPLAINED", font(62), AMBER, 9)
b = band((55, 300, 1775, 665), LW - 50)
img.alpha_composite(tile(b, b.width, b.height, r=22, border=5, bcol=CREAM), (20, 190))
d = ImageDraw.Draw(img)
ly = 190 + b.height + 30; cx = (LW - 20) // 2 + 10
d.rounded_rectangle([30, ly, LW - 40, ly + 58], 29, fill=(0, 0, 0, 210), outline=AMBER, width=3)
d.text((cx, ly + 29), LINE, font=font(29, "ExtraBold"), fill=CREAM, anchor="mm")
badge(d, cx, ly + 86, ly + 154, 34)
shadow_paste(img, p, (px, H - p.height + 8))
img.convert("RGB").save(os.path.join(OUT, "CoffeeZone_Video2_thumbnail_v2_1280x720.jpg"), quality=92)
img.convert("RGB").resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, "CoffeeZone_Video2_thumbnail_v2_1920x1080.jpg"), quality=92)
print("LW", LW, "band h", b.height, "badge bottom", ly + 154)

# ---------- 9:16 ----------
VW, VH = 1080, 1920
img = ImageEnhance.Brightness(cover(lin, VW, VH, .5, .5).filter(ImageFilter.GaussianBlur(26))).enhance(.42).convert("RGBA")
d = ImageDraw.Draw(img)
for i, (s_, col) in enumerate([("ALL CORE", CREAM), ("ESPRESSO", CREAM), ("BEVERAGES", AMBER), ("EXPLAINED", AMBER)]):
    text(d, (VW // 2, 22 + i * 114), s_, font(118), col, 10, anchor="ma")
d.rounded_rectangle([60, 500, VW - 60, 570], 35, fill=(0, 0, 0, 215), outline=AMBER, width=4)
d.text((VW // 2, 535), LINE, font=font(40, "ExtraBold"), fill=CREAM, anchor="mm")
r1 = band((55, 330, 870, 662), 1020); r2 = band((860, 330, 1775, 662), 1020)
y = 592
for r in (r1, r2):
    img.alpha_composite(tile(r, r.width, r.height, r=26, border=6, bcol=CREAM), (24, y)); y += r.height + 22
p = cutout(VH - y - 10); shadow_paste(img, p, ((VW - p.width) // 2, VH - p.height + 10))
d = ImageDraw.Draw(img)
badge(d, VW // 2, VH - 120, VH - 40, 44)
img.convert("RGB").save(os.path.join(OUT, "CoffeeZone_Video2_thumbnail_v2_9x16_1080x1920.jpg"), quality=92)
print("rows end", y)
