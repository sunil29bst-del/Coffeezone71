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

latte = load("latte.png"); flat = load("flat.png")
bg_dark = ImageEnhance.Brightness(cover(flat, W, H).filter(ImageFilter.GaussianBlur(28))).enhance(.36)
EP = "EP-2"; LINE = "+ 6 MORE ESPRESSO DRINKS EXPLAINED"

def qmark(d, c, r):
    x, y = c
    d.ellipse([x-r-5, y-r-5, x+r+5, y+r+5], fill=(255,255,255)); d.ellipse([x-r, y-r, x+r, y+r], fill=AMBER)
    d.text((x, y + 3), "?", font=font(int(r * 1.5)), fill="white", anchor="mm")

def badge(d, cx, y0, y1, fs):
    fb = font(fs, "Black"); l = "BARISTA ACADEMY"; r = EP; rr = (y1 - y0) // 2
    lw = d.textlength(l, font=fb) + fs * 1.6; rw = d.textlength(r, font=fb) + fs * 1.4
    bx = cx - (lw + rw) // 2
    d.rounded_rectangle([bx - 4, y0 - 4, bx + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
    d.rounded_rectangle([bx, y0, bx + lw + rw, y1], rr, fill=AMBER)
    d.rounded_rectangle([bx + lw, y0, bx + lw + rw, y1], rr, fill=RED); d.rectangle([bx + lw, y0, bx + lw + rr, y1], fill=RED)
    d.text((bx + lw / 2, (y0 + y1) // 2), l, font=fb, fill=(0,0,0), anchor="mm")
    d.text((bx + lw + rw / 2, (y0 + y1) // 2), r, font=fb, fill=(255,255,255), anchor="mm")

def title(d, y, f):
    parts = [("LATTE ", CREAM), ("vs ", (255,255,255)), ("FLAT WHITE", AMBER)]
    tot = sum(d.textlength(s, font=f) for s, _ in parts); x = (W - tot) // 2
    for s, col in parts: text(d, (x, y), s, f, col, 10); x += d.textlength(s, font=f)

def body(img, top, tw, th, ty, ph, strip=False):
    lx, rx = 300, W - 300 - tw - 12
    img.alpha_composite(tile(cover(latte, tw, th, .32, .55), tw, th, bcol=BROWN), (lx, ty))
    img.alpha_composite(tile(cover(flat, tw, th, .28, .6), tw, th, bcol=AMBER), (rx, ty))
    d = ImageDraw.Draw(img)
    pill(d, (lx + 20, ty + th - 50, lx + tw - 8, ty + th + 6), BROWN, "LATTE", font(40, "Black"), (255,255,255))
    pill(d, (rx + 20, ty + th - 50, rx + tw - 8, ty + th + 6), AMBER, "FLAT WHITE", font(38, "Black"), DARK)
    g = person("grim_cut.png", ph); shadow_paste(img, g, (-50, H - g.height + 20))
    u = person("up_cut.png", ph); shadow_paste(img, u, (W - u.width + 70, H - u.height + 20))
    d = ImageDraw.Draw(img)
    mx = 90 if strip else 205; my = 230 if strip else 175
    qmark(d, (mx, my), 50); mark(d, (W - mx, my), 50, True)
    return d

# E · YouTube
img = bg_dark.copy(); d = ImageDraw.Draw(img); title(d, 18, font(96))
d = body(img, 0, 330, 300, 168, 520)
d.rounded_rectangle([300, 560, W - 300, 616], 28, fill=(0,0,0,200), outline=AMBER, width=3)
d.text((W//2, 588), LINE, font=font(27, "ExtraBold"), fill=CREAM, anchor="mm")
badge(d, W // 2, 632, 700, 34); save(img, "CoffeeZone_Video2_thumbnail")

# F · Facebook episode
img = bg_dark.copy(); d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 50], fill=AMBER)
d.text((W//2, 25), "BARISTA LEARNING SERIES  ·  EPISODE 2", font=font(30, "Black"), fill=DARK, anchor="mm")
title(d, 64, font(90))
d = body(img, 0, 320, 290, 196, 500, True)
d.rounded_rectangle([300, 566, W - 300, 620], 27, fill=(0,0,0,200), outline=AMBER, width=3)
d.text((W//2, 593), LINE, font=font(27, "ExtraBold"), fill=CREAM, anchor="mm")
badge(d, W // 2, 634, 700, 34); save(img, "CoffeeZone_Video2_facebook_EP2")

# overview at 320 px
s = Image.new("RGB", (660, 190), "white")
for i, n in enumerate(["CoffeeZone_Video2_thumbnail", "CoffeeZone_Video2_facebook_EP2"]):
    s.paste(Image.open(os.path.join(OUT, n + "_1280x720.jpg")).resize((320, 180)), (i * 330 + 5, 5))
s.save(os.path.join(OUT, "preview_320px.jpg"))
