"""Video 5 thumbnail: "4 COFFEE BEANS YOU SHOULD KNOW", 2x2 drawn bean tiles, Sunil pointing. Run: python3 thumb_v5.py <assets_dir> <out_dir>"""
import sys, os
sys.path.insert(0, "/home/user/Coffeezone71/.claude/skills/coffee-longform-video/scripts")
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
import species_anims as sa
A, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED = (242,159,5), (255,244,224), (229,57,53)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    x, y = (im.width - w)//2, (im.height - h)//2; return im.crop((x, y, x+w, y+h))
def outline_cut(im, px=7):
    a = im.split()[-1].filter(ImageFilter.MaxFilter(px*2+1)); o = Image.new("RGBA", im.size, (255,255,255,0)); o.putalpha(a); o.alpha_composite(im); return o
def text(d, xy, s, f, fill, stroke=8, anchor="la"): d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0,0,0), anchor=anchor)

bg = ImageEnhance.Brightness(cover(Image.open(f"{A}/beans_bg.jpg"), W, H).filter(ImageFilter.GaussianBlur(10))).enhance(.35).convert("RGBA")
img = bg.copy(); d = ImageDraw.Draw(img)

# tiles
tw, th = 300, 200; x0, y0 = 450, 210; gx, gy = 24, 22
for i, nm in enumerate(("ARABICA", "ROBUSTA", "LIBERICA", "EXCELSA")):
    col = sa.SP[nm]; x = x0 + (i % 2) * (tw + gx) + (0 if i % 2 == 0 else 0); y = y0 + (i // 2) * (th + gy)
    t = Image.new("RGBA", (tw * 2, th * 2), (0,0,0,0)); td = ImageDraw.Draw(t)
    td.rounded_rectangle([0, 0, tw*2-1, th*2-1], 44, fill=(28,18,12,235), outline=col, width=10)
    # bean coordinates are in 1920 space * S(=2): our tile is tw*2 px, so pass 1920-space = tile px / 2
    sa.bean(td, tw * 0.5, th * 0.42, nm, sc={"LIBERICA": .50, "ROBUSTA": .55, "ARABICA": .55, "EXCELSA": .58}[nm], ang=-12)
    t = t.resize((tw, th), Image.LANCZOS); img.alpha_composite(t, (x, y))
    d = ImageDraw.Draw(img); f = font(34)
    d.text((x + tw//2, y + th - 34), nm, font=f, fill=col, stroke_width=5, stroke_fill=(0,0,0), anchor="mm")
# person
p = Image.open(f"{A}/point_cut_raw.png").convert("RGBA"); p = p.crop(p.getbbox())
s = 640 / p.height; p = outline_cut(p.resize((round(p.width*s), 640), Image.LANCZOS))
img.alpha_composite(p, (-30, H - p.height))
d = ImageDraw.Draw(img)
cx = 450 + (2*tw + gx)//2 + 0
text(d, (cx + 40, 22), "4 COFFEE BEANS", font(92), AMBER, 10, anchor="ma")
text(d, (cx + 40, 128), "YOU SHOULD KNOW", font(56), (255,255,255), 8, anchor="ma")
# badge right of tiles
bx0 = x0 + 2*tw + gx + 26
fb = font(30)
for j, (s_, fill, tc) in enumerate((("BEAN", AMBER, (0,0,0)), ("TO CUP", AMBER, (0,0,0)), ("EP-1", RED, (255,255,255)))):
    yy = 300 + j * 72; d.rounded_rectangle([bx0, yy, W - 24, yy + 58], 29, fill=fill, outline=CREAM, width=3)
    d.text(((bx0 + W - 24)//2, yy + 29), s_, font=fb, fill=tc, anchor="mm")
rgb = img.convert("RGB")
rgb.save(f"{OUT}/CoffeeZone_Video5_thumbnail_1280x720.jpg", quality=92)
rgb.resize((1920,1080), Image.LANCZOS).save(f"{OUT}/CoffeeZone_Video5_thumbnail_1920x1080.jpg", quality=92)
rgb.resize((320,180), Image.LANCZOS).save(f"{OUT}/preview_320px.jpg")
