"""Video 4 thumbnail v3: Sunil holding a latte, "This -> This" (blob -> heart). Run: python3 thumb_v4.py <assets_dir> <out_dir>"""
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



# --- v2 (Sunil's request): "This -> This" with his pointing photo ---
raw = load("hold_isnet-general-use.png"); a = raw.getchannel("A")
ImageDraw.Draw(a).rectangle([1380, 980, 1648, 1648], fill=0)    # steel pitcher and red bits on the right
ImageDraw.Draw(a).rectangle([1450, 0, 1648, 980], fill=0)       # chalk doodle top right
raw.putalpha(a); raw = raw.crop(raw.getbbox())
blob = load("blob.jpg"); heart = load("heart2.jpg")
bg = ImageEnhance.Brightness(cover(load("heart2.jpg"), W, H).filter(ImageFilter.GaussianBlur(34))).enhance(.30)
EP = "EP-4"

def badge(d, cx, y0, y1, fs):
    fb = font(fs, "Black"); l = "BARISTA ACADEMY"; r = EP; rr = (y1 - y0) // 2
    lw = d.textlength(l, font=fb) + fs * 1.6; rw = d.textlength(r, font=fb) + fs * 1.4
    bx = cx - (lw + rw) // 2
    d.rounded_rectangle([bx - 4, y0 - 4, bx + lw + rw + 4, y1 + 4], rr + 4, fill=CREAM)
    d.rounded_rectangle([bx, y0, bx + lw + rw, y1], rr, fill=AMBER)
    d.rounded_rectangle([bx + lw, y0, bx + lw + rw, y1], rr, fill=RED); d.rectangle([bx + lw, y0, bx + lw + rr, y1], fill=RED)
    d.text((bx + lw / 2, (y0 + y1) // 2), l, font=fb, fill=(0,0,0), anchor="mm")
    d.text((bx + lw + rw / 2, (y0 + y1) // 2), r, font=fb, fill=(255,255,255), anchor="mm")

img = bg.copy()
s = 600 / raw.height; p = raw.resize((round(raw.width * s), 600), Image.LANCZOS)
shadow_paste(img, p, (-40, H - p.height))
d = ImageDraw.Draw(img)
X0 = 440                                                         # right-hand column starts here
text(d, (X0 + (W - X0) // 2, 30), "HOW TO MAKE YOUR FIRST", font(56), (255,255,255), 8, anchor="ma")
text(d, (X0 + (W - X0) // 2, 98), "LATTE ART HEART", font(84), AMBER, 10, anchor="ma")
tw, th, ty = 318, 300, 236
lx, rx = X0 + 20, W - 30 - tw - 12
img.alpha_composite(tile(cover(blob, tw, th, .50, .42, 1.55), tw, th, bcol=RED), (lx, ty))
img.alpha_composite(tile(cover(heart, tw, th, .52, .50, 1.12), tw, th, bcol=GREEN), (rx, ty))
d = ImageDraw.Draw(img)
arrow(d, lx + tw + 22, ty + th // 2 + 6, rx - 4, AMBER, 22)
pill(d, (lx + 40, ty + th - 50, lx + tw - 28, ty + th + 6), RED, "THIS", font(44, "Black"), (255,255,255))
pill(d, (rx + 40, ty + th - 50, rx + tw - 28, ty + th + 6), GREEN, "THIS", font(44, "Black"), (255,255,255))
mark(d, (lx + tw - 6, ty + 14), 42, False); mark(d, (rx + tw - 6, ty + 14), 42, True)
d = ImageDraw.Draw(img)
words = [("HIGH", (255,255,255)), ("  ·  ", AMBER), ("LOW", (255,255,255)), ("  ·  ", AMBER), ("LIFT", AMBER)]; f2 = font(52)
tot = sum(d.textlength(s_, font=f2) for s_, _ in words); cx = X0 + 20 + (W - X0 - 50) // 2; x = cx - tot // 2
d.rounded_rectangle([X0 + 20, 568, W - 30, 632], 32, fill=(0,0,0,210), outline=AMBER, width=4)
for s_, col in words: d.text((x, 600), s_, font=f2, fill=col, anchor="lm"); x += d.textlength(s_, font=f2)
badge(d, cx, 648, 706, 30)
save(img, "CoffeeZone_Video4_thumbnail")
Image.open(os.path.join(OUT, "CoffeeZone_Video4_thumbnail_1280x720.jpg")).resize((320, 180)).save(os.path.join(OUT, "preview_320px.jpg"))
