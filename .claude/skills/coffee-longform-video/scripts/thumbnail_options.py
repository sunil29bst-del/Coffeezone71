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

cups = load("cups.png")                       # 1920x1080: left = sour (fast), right = balanced
sour = cups.crop((0, 300, 860, 1080)); good = cups.crop((900, 300, 1760, 1080))
bg_dark = ImageEnhance.Brightness(cover(cups, W, H).filter(ImageFilter.GaussianBlur(28))).enhance(.38)

# ---------- A · transformation: SOUR → PERFECT with both reactions ----------
img = bg_dark.copy(); d = ImageDraw.Draw(img)
f = font(112); gap = 150
sw = d.textlength("SOUR", font=f); pw = d.textlength("PERFECT", font=f)
x0 = (W - sw - gap - pw) // 2
text(d, (x0, 22), "SOUR", f, RED, 10); text(d, (x0 + sw + gap, 22), "PERFECT", f, AMBER, 10)
arrow(d, x0 + sw + 22, 92, x0 + sw + gap - 18, CREAM, 22)
img.alpha_composite(tile(cover(sour, 330, 330, .42, .55), 330, 330, bcol=RED), (290, 190))
img.alpha_composite(tile(cover(good, 330, 330, .5, .55), 330, 330, bcol=GREEN), (660, 190))
d = ImageDraw.Draw(img)
mark(d, (330, 230), 40, False); mark(d, (950, 230), 40, True)
g = person("grim_cut.png", 540); shadow_paste(img, g, (-40, H - g.height + 30))
u = person("up_cut.png", 540); shadow_paste(img, u, (W - u.width + 60, H - u.height + 30))
d = ImageDraw.Draw(img)
pill(d, (W//2 - 170, 560, W//2 + 170, 630), CREAM, "IN 5 STEPS", font(42, "Black"))
save(img, "A_sour_to_perfect")

# ---------- B · the goal numbers: 18 g → 36 g → 25–32 s ----------
img = Image.new("RGBA", (W, H), DARK + (255,))
img.alpha_composite(ImageEnhance.Brightness(cover(load("pour.png"), W, H, .5, .5).filter(ImageFilter.GaussianBlur(14))).enhance(.33))
d = ImageDraw.Draw(img)
text(d, (40, 26), "DIAL IN", font(104), CREAM, 9); text(d, (40, 128), "ESPRESSO", font(104), AMBER, 9)
tiles = [("grind.png", .35, .5, "18 g", "IN"), ("scale.png", .5, .62, "36 g", "OUT"), ("pour.png", .5, .55, "25–32", "SEC")]
tw, th, y = 236, 236, 300
for i, (n, fx, fy, big, small) in enumerate(tiles):
    x = 40 + i * (tw + 44)
    img.alpha_composite(tile(cover(load(n), tw, th, fx, fy, 1.15), tw, th), (x, y))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x+6, y+th-78, x+tw+6, y+th+6], 0, fill=(0,0,0,0))
    pill(d, (x + 14, y + th - 62, x + tw - 2, y + th - 6), AMBER, f"{big} {small}", font(32 if len(big) < 5 else 28, "Black"))
    if i < 2: arrow(d, x + tw + 10, y + th//2, x + tw + 44, CREAM, 12)
u = person("up_cut.png", 600); shadow_paste(img, u, (W - u.width + 110, H - u.height + 30))
d = ImageDraw.Draw(img); brand(d, 40, H - 72)
pill(d, (330, H - 72, 640, H - 26), CREAM, "THE 1:2 RATIO", font(26, "Black"))
save(img, "B_goal_numbers")

# ---------- C · problem → fix: SOUR SHOT? GRIND FINER ----------
img = cover(load("pour.png"), W, H, .5, .45, 1.08)
img = ImageEnhance.Contrast(ImageEnhance.Brightness(img).enhance(.62)).enhance(1.15)
shade = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(shade)
for x in range(W): sd.line([(x,0),(x,H)], fill=(0,0,0, int(200 * max(0, 1 - x / 760))))
img.alpha_composite(shade); d = ImageDraw.Draw(img)
text(d, (40, 34), "SOUR", font(150), RED, 11); text(d, (40, 190), "SHOT?", font(150), CREAM, 11)
pill(d, (44, 382, 520, 462), GREEN, "", font(10))
text(d, (282, 422), "FIX THE GRIND", font(48), (255,255,255), 0, anchor="mm")
gi = tile(cover(load("grind.png"), 330, 230, .35, .45, 1.1), 330, 230, bcol=AMBER)
img.alpha_composite(gi, (60, 482)); d = ImageDraw.Draw(img)
pill(d, (230, 650, 420, 700), AMBER, "FINER", font(32, "Black"))
g = person("grim_cut.png", 560); shadow_paste(img, g, (W - g.width - 40, H - g.height + 30))
d = ImageDraw.Draw(img); mark(d, (W - 300, 110), 50, False)
save(img, "C_sour_fix_grind")

# ---------- D · 5-step checklist + perfect cup ----------
img = Image.new("RGBA", (W, H), BROWN + (255,))
img.alpha_composite(ImageEnhance.Brightness(cover(good, W, H).filter(ImageFilter.GaussianBlur(30))).enhance(.45))
d = ImageDraw.Draw(img)
text(d, (40, 24), "PERFECT", font(96), AMBER, 9); text(d, (40, 116), "ESPRESSO", font(96), CREAM, 9)
steps = ["DOSE", "1:2 RATIO", "PUCK PREP", "TIME", "GRIND"]
for i, s in enumerate(steps):
    y = 252 + i * 84
    d.rounded_rectangle([40, y, 470, y + 70], 16, fill=(0,0,0,170))
    d.text((70, y + 35), f"{i+1}", font=font(40), fill=AMBER, anchor="lm")
    d.text((120, y + 35), s, font=font(40, "ExtraBold"), fill=CREAM, anchor="lm")
    mark(d, (430, y + 35), 22, True)
cup = tile(cover(good, 400, 380, .5, .55), 400, 380, bcol=GREEN)
img.alpha_composite(cup, (505, 200))
u = person("up_cut.png", 540); shadow_paste(img, u, (W - u.width + 120, H - u.height + 30))
d = ImageDraw.Draw(img); mark(d, (560, 250), 44, True)
pill(d, (505, 610, 915, 670), CREAM, "5 STEPS · NO GUESSING", font(28, "Black"))
save(img, "D_five_steps")

# ---------- E · chosen brief: DIAL IN ESPRESSO · bad shot vs good shot · reactions · all steps ----------
img = bg_dark.copy(); d = ImageDraw.Draw(img)
f = font(104); a = "DIAL IN "; b = "ESPRESSO"
aw = d.textlength(a, font=f); bw = d.textlength(b, font=f); x0 = (W - aw - bw) // 2
text(d, (x0, 14), a, f, CREAM, 10); text(d, (x0 + aw, 14), b, f, AMBER, 10)
tw, th, ty = 330, 300, 168
lx, rx = 300, W - 300 - tw - 12
img.alpha_composite(tile(cover(sour, tw, th, .42, .55), tw, th, bcol=RED), (lx, ty))
img.alpha_composite(tile(cover(good, tw, th, .5, .55), tw, th, bcol=GREEN), (rx, ty))
d = ImageDraw.Draw(img)
pill(d, (lx + 20, ty + th - 50, lx + tw - 8, ty + th + 6), RED, "BAD SHOT", font(38, "Black"), (255,255,255))
pill(d, (rx + 20, ty + th - 50, rx + tw - 8, ty + th + 6), GREEN, "GOOD SHOT", font(38, "Black"), (255,255,255))
g = person("grim_cut.png", 520); shadow_paste(img, g, (-50, H - g.height + 20))
u = person("up_cut.png", 520); shadow_paste(img, u, (W - u.width + 70, H - u.height + 20))
d = ImageDraw.Draw(img)
mark(d, (205, 175), 52, False); mark(d, (W - 205, 175), 52, True)
d.rounded_rectangle([300, 560, W - 300, 616], 28, fill=(0,0,0,200), outline=AMBER, width=3)
d.text((W//2, 588), "DOSE · RATIO · PUCK PREP · TIME · GRIND", font=font(27, "ExtraBold"), fill=CREAM, anchor="mm")
# series badge: two-tone pill "BARISTA ACADEMY | EP-1"
fb = font(34, "Black"); l = "BARISTA ACADEMY"; r = "EP-1"
lw = d.textlength(l, font=fb) + 56; rw = d.textlength(r, font=fb) + 48
bx = (W - lw - rw) // 2; by0, by1 = 632, 700
d.rounded_rectangle([bx - 4, by0 - 4, bx + lw + rw + 4, by1 + 4], 38, fill=CREAM)
d.rounded_rectangle([bx, by0, bx + lw + rw, by1], 34, fill=AMBER)
d.rounded_rectangle([bx + lw, by0, bx + lw + rw, by1], 34, fill=RED)
d.rectangle([bx + lw, by0, bx + lw + 34, by1], fill=RED)
d.text((bx + lw / 2, (by0 + by1) // 2), l, font=fb, fill=(0,0,0), anchor="mm")
d.text((bx + lw + rw / 2, (by0 + by1) // 2), r, font=fb, fill=(255,255,255), anchor="mm")
save(img, "E_dial_in_bad_vs_good")

# ---------- F · Facebook series episode: Barista Academy · Barista Learning Series · EP-1 ----------
img = bg_dark.copy(); d = ImageDraw.Draw(img)
# top series strip
d.rectangle([0, 0, W, 50], fill=AMBER)
d.text((W//2, 25), "BARISTA LEARNING SERIES  ·  EPISODE 1", font=font(30, "Black"), fill=DARK, anchor="mm")
f = font(98); a = "DIAL IN "; b = "ESPRESSO"
aw = d.textlength(a, font=f); bw = d.textlength(b, font=f); x0 = (W - aw - bw) // 2
text(d, (x0, 62), a, f, CREAM, 10); text(d, (x0 + aw, 62), b, f, AMBER, 10)
tw, th, ty = 320, 290, 196
lx, rx = 305, W - 305 - tw - 12
img.alpha_composite(tile(cover(sour, tw, th, .42, .55), tw, th, bcol=RED), (lx, ty))
img.alpha_composite(tile(cover(good, tw, th, .5, .55), tw, th, bcol=GREEN), (rx, ty))
d = ImageDraw.Draw(img)
pill(d, (lx + 20, ty + th - 50, lx + tw - 8, ty + th + 6), RED, "BAD SHOT", font(38, "Black"), (255,255,255))
pill(d, (rx + 20, ty + th - 50, rx + tw - 8, ty + th + 6), GREEN, "GOOD SHOT", font(38, "Black"), (255,255,255))
g = person("grim_cut.png", 500); shadow_paste(img, g, (-50, H - g.height + 20))
u = person("up_cut.png", 500); shadow_paste(img, u, (W - u.width + 70, H - u.height + 20))
d = ImageDraw.Draw(img)
mark(d, (90, 230), 46, False); mark(d, (W - 90, 230), 46, True)
d.rounded_rectangle([300, 566, W - 300, 620], 27, fill=(0,0,0,200), outline=AMBER, width=3)
d.text((W//2, 593), "DOSE · RATIO · PUCK PREP · TIME · GRIND", font=font(27, "ExtraBold"), fill=CREAM, anchor="mm")
fb = font(34, "Black"); l = "BARISTA ACADEMY"; r = "EP-1"
lw = d.textlength(l, font=fb) + 56; rw = d.textlength(r, font=fb) + 48
bx = (W - lw - rw) // 2; by0, by1 = 634, 700
d.rounded_rectangle([bx - 4, by0 - 4, bx + lw + rw + 4, by1 + 4], 37, fill=CREAM)
d.rounded_rectangle([bx, by0, bx + lw + rw, by1], 33, fill=AMBER)
d.rounded_rectangle([bx + lw, by0, bx + lw + rw, by1], 33, fill=RED)
d.rectangle([bx + lw, by0, bx + lw + 33, by1], fill=RED)
d.text((bx + lw / 2, (by0 + by1) // 2), l, font=fb, fill=(0,0,0), anchor="mm")
d.text((bx + lw + rw / 2, (by0 + by1) // 2), r, font=fb, fill=(255,255,255), anchor="mm")
save(img, "F_facebook_barista_academy_ep1")

# ---------- G · vertical 9:16 version of F (Facebook reel / Shorts cover) ----------
VW, VH = 1080, 1920
img = ImageEnhance.Brightness(cover(cups, VW, VH).filter(ImageFilter.GaussianBlur(30))).enhance(.36).convert("RGBA")
d = ImageDraw.Draw(img)
d.rectangle([0, 0, VW, 84], fill=AMBER)
d.text((VW//2, 42), "BARISTA LEARNING SERIES · EPISODE 1", font=font(40, "Black"), fill=DARK, anchor="mm")
text(d, (VW//2, 120), "DIAL IN", font(190), CREAM, 12, anchor="ma")
text(d, (VW//2, 310), "ESPRESSO", font(176), AMBER, 12, anchor="ma")
tw, th, ty = 470, 430, 540
lx, rx = 40, VW - 40 - tw - 12
img.alpha_composite(tile(cover(sour, tw, th, .42, .55), tw, th, bcol=RED), (lx, ty))
img.alpha_composite(tile(cover(good, tw, th, .5, .55), tw, th, bcol=GREEN), (rx, ty))
d = ImageDraw.Draw(img)
pill(d, (lx + 30, ty + th - 64, lx + tw - 18, ty + th + 6), RED, "BAD SHOT", font(50, "Black"), (255,255,255))
pill(d, (rx + 30, ty + th - 64, rx + tw - 18, ty + th + 6), GREEN, "GOOD SHOT", font(50, "Black"), (255,255,255))
d.rounded_rectangle([40, 1010, VW - 40, 1086], 38, fill=(0,0,0,210), outline=AMBER, width=4)
d.text((VW//2, 1048), "DOSE · RATIO · PUCK PREP · TIME · GRIND", font=font(38, "ExtraBold"), fill=CREAM, anchor="mm")
g = person("grim_cut.png", 760); shadow_paste(img, g, (-110, VH - g.height + 20))
u = person("up_cut.png", 760); shadow_paste(img, u, (VW - u.width + 120, VH - u.height + 20))
d = ImageDraw.Draw(img)
mark(d, (120, 1180), 62, False); mark(d, (VW - 120, 1180), 62, True)
fb = font(46, "Black"); l = "BARISTA ACADEMY"; r = "EP-1"
lw = d.textlength(l, font=fb) + 64; rw = d.textlength(r, font=fb) + 56
bx = (VW - lw - rw) // 2; by0, by1 = VH - 150, VH - 62
d.rounded_rectangle([bx - 5, by0 - 5, bx + lw + rw + 5, by1 + 5], 49, fill=CREAM)
d.rounded_rectangle([bx, by0, bx + lw + rw, by1], 44, fill=AMBER)
d.rounded_rectangle([bx + lw, by0, bx + lw + rw, by1], 44, fill=RED)
d.rectangle([bx + lw, by0, bx + lw + 44, by1], fill=RED)
d.text((bx + lw / 2, (by0 + by1) // 2), l, font=fb, fill=(0,0,0), anchor="mm")
d.text((bx + lw + rw / 2, (by0 + by1) // 2), r, font=fb, fill=(255,255,255), anchor="mm")
img.convert("RGB").save(os.path.join(OUT, "G_vertical_9x16_barista_academy_ep1_1080x1920.jpg"), quality=92)

# ---------- overview sheet ----------
names = ["A_sour_to_perfect", "B_goal_numbers", "C_sour_fix_grind", "D_five_steps"]
sheet = Image.new("RGB", (2 * 640 + 30, 2 * 360 + 30), (255,255,255))
for i, n in enumerate(names):
    t = Image.open(os.path.join(OUT, n + "_1280x720.jpg")).resize((640, 360))
    sheet.paste(t, (10 + (i % 2) * 650, 10 + (i // 2) * 370))
sheet.save(os.path.join(OUT, "options_overview.jpg"), quality=90)
small = Image.new("RGB", (4 * 330, 190), (255,255,255))
for i, n in enumerate(names):
    small.paste(Image.open(os.path.join(OUT, n + "_1280x720.jpg")).resize((320, 180)), (i * 330, 5))
small.save(os.path.join(OUT, "options_320px.jpg"), quality=90)
print("ok")
