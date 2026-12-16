"""Video 5 thumbnail v2 (Sunil's photos): hand holding a coffee cherry + 4 bean photos.
"4 COFFEE VARIETIES / YOU MUST KNOW" · BARISTA ACADEMY | BEAN TO CUP EP-1. Run: python3 thumb_v5b.py <assets_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
A, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED = (242,159,5), (255,244,224), (229,57,53)
COL = {"ARABICA": AMBER, "ROBUSTA": (226,96,64), "LIBERICA": (70,190,110), "EXCELSA": (110,160,235)}
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def load(n): return Image.open(os.path.join(A, n)).convert("RGBA")
def cover(im, w, h, fx=.5, fy=.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom; im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    x = round((im.width - w) * fx); y = round((im.height - h) * fy); return im.crop((x, y, x+w, y+h))
def tile(im, w, h, r=22, border=6, bcol=CREAM):
    t = Image.new("RGBA", (w + 2*border, h + 2*border), (0,0,0,0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle([0,0,t.width-1,t.height-1], r+border, fill=bcol)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1], r, fill=255)
    t.paste(im.convert("RGB"), (border, border), m); return t
def text(d, xy, s, f, fill, stroke=8, anchor="la"): d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0,0,0), anchor=anchor)

# bean photos cut from the 2x2 collage (its own labels left out; relabelled below)
col = load("beans4.jpg")
crops = {"ROBUSTA": (84, 102, 552, 420), "EXCELSA": (654, 102, 1122, 420), "LIBERICA": (84, 736, 552, 1052), "ARABICA": (654, 736, 1122, 1052)}

bg = ImageEnhance.Brightness(cover(load("branch.jpg"), W, H, .5, .45).filter(ImageFilter.GaussianBlur(14))).enhance(.45)
img = bg.copy()
# left: the hand holding a ripe cherry, fading into the background
lw = 430
hand = cover(load("hand_cherry.jpg"), lw, H, .52, .22, 1.0)
m = Image.new("L", (lw, H), 255); md = ImageDraw.Draw(m)
for i in range(90): md.line([(lw - 90 + i, 0), (lw - 90 + i, H)], fill=255 - int(255 * i / 89))
img.paste(hand, (0, 0), m)
d = ImageDraw.Draw(img)
X0 = 400; cx = X0 + (W - X0) // 2
text(d, (cx, 18), "4 COFFEE VARIETIES", font(76), AMBER, 10, anchor="ma")
text(d, (cx, 112), "YOU MUST KNOW", font(60), (255,255,255), 9, anchor="ma")
tw, th, gx, gy = 392, 182, 22, 20
x0 = cx - (2*tw + gx + 12) // 2; y0 = 200
for i, nm in enumerate(("ARABICA", "ROBUSTA", "LIBERICA", "EXCELSA")):
    x = x0 + (i % 2) * (tw + gx + 12); y = y0 + (i // 2) * (th + gy + 12)
    im = cover(col.crop(crops[nm]), tw, th, .5, .5, 1.05)
    img.alpha_composite(tile(im, tw, th, bcol=COL[nm]), (x, y))
    d = ImageDraw.Draw(img); f = font(34)
    bw = d.textlength(nm, font=f) + 36
    d.rounded_rectangle([x + 6, y + th - 46, x + 6 + bw, y + th + 6], 0, fill=COL[nm])
    d.text((x + 6 + bw / 2, y + th - 20), nm, font=f, fill=(0,0,0) if nm != "ROBUSTA" else (255,255,255), anchor="mm")
# badge: BARISTA ACADEMY | BEAN TO CUP · EP-1
fb = font(30); l, r = "BARISTA ACADEMY", "BEAN TO CUP · EP-1"; y0b, y1b = 650, 704
lwid = d.textlength(l, font=fb) + 44; rwid = d.textlength(r, font=fb) + 44; bx = cx - (lwid + rwid) // 2
d.rounded_rectangle([bx - 4, y0b - 4, bx + lwid + rwid + 4, y1b + 4], 31, fill=CREAM)
d.rounded_rectangle([bx, y0b, bx + lwid + rwid, y1b], 27, fill=AMBER)
d.rounded_rectangle([bx + lwid, y0b, bx + lwid + rwid, y1b], 27, fill=RED); d.rectangle([bx + lwid, y0b, bx + lwid + 27, y1b], fill=RED)
d.text((bx + lwid / 2, (y0b + y1b) // 2), l, font=fb, fill=(0,0,0), anchor="mm")
d.text((bx + lwid + rwid / 2, (y0b + y1b) // 2), r, font=fb, fill=(255,255,255), anchor="mm")
rgb = img.convert("RGB")
rgb.save(f"{OUT}/CoffeeZone_Video5_thumbnail_1280x720.jpg", quality=92)
rgb.resize((1920,1080), Image.LANCZOS).save(f"{OUT}/CoffeeZone_Video5_thumbnail_1920x1080.jpg", quality=92)
rgb.resize((320,180), Image.LANCZOS).save(f"{OUT}/preview_320px.jpg")
