"""Video 6 thumbnail: world map with coffee's amber route, ending in a cup; "BANNED 1511" stamp.
"HOW COFFEE CONQUERED THE WORLD" · BARISTA ACADEMY | BEAN TO CUP · EP-2.
Run: GEOJSON=... python3 thumbnail_route_map.py <out_dir>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cup_anims as ca
import species_anims as sa
import history_anims as ha
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
AMBER, CREAM, RED = (242, 159, 5), (255, 244, 224), (229, 57, 53)
def font(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
def text(d, xy, s, f, fill, stroke=8, anchor="la"): d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)

# 1. map + full route, drawn with the video's own helpers (1920x1080, supersampled), lower part of the frame
bg = ca.make_bg(); ov = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
M = sa.Map(-100, 150, -42, 64, (0, 230, 1920, 850))
ha.WORLD = M
sa.draw_map(d, 99, M, {"Ethiopia": ((70, 190, 110), 0)})
for a_, b_ in ha.ROUTE: ha.arrow(d, 99, 0, M, a_, b_, AMBER, dur=0.1, bend=0.18, width=11)
for nm in ("ETHIOPIA", "YEMEN", "ISTANBUL", "VENICE", "LONDON", "INDIA", "JAVA", "CARIBBEAN", "BRAZIL"):
    x, y = M.xy(*ha.STOPS[nm]); r = 13
    d.ellipse(ca.P(x - r, y - r, x + r, y + r), fill=AMBER + (255,), outline=(255, 255, 255, 255), width=4 * ca.S)
bg.paste(ov, (0, 0), ov)
img = ImageEnhance.Brightness(bg.resize((W, H), Image.LANCZOS)).enhance(1.15).convert("RGBA")

# 2. a big cup at the end of the route (Brazil) and a "start" marker on Ethiopia
ov = Image.new("RGBA", (1920 * ca.S, 1080 * ca.S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
ca.cup(d, 9, 600, 1010, 230, 270, 190, [(0.85, ca.COFFEE, "liquid", 0, 0.01)], handle=True, glass=False, a_override=1.0)
ov = ov.resize((W, H), Image.LANCZOS); img.alpha_composite(ov)
d = ImageDraw.Draw(img)
ex, ey = (v * W / 1920 for v in M.xy(*ha.STOPS["ETHIOPIA"]))
text(d, (ex + 22, ey + 6), "START", font(30), (70, 190, 110), 6, anchor="lm")

# 3. title + stamp + badge
text(d, (640, 16), "HOW COFFEE CONQUERED", font(80), (255, 255, 255), 10, anchor="ma")
text(d, (640, 110), "THE WORLD", font(96), AMBER, 11, anchor="ma")
st = Image.new("RGBA", (470, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.rounded_rectangle([8, 8, 462, 142], 18, outline=RED, width=12)
sd.text((235, 76), "BANNED 1511", font=font(66), fill=RED, anchor="mm")
st = st.rotate(-10, expand=True, resample=Image.BICUBIC)
img.alpha_composite(st, (W - st.width - 20, 250))

fb = font(30); l, r = "BARISTA ACADEMY", "BEAN TO CUP · EP-2"; y0b, y1b = 650, 704
lwid = d.textlength(l, font=fb) + 44; rwid = d.textlength(r, font=fb) + 44; bx = W - 24 - (lwid + rwid)
d.rounded_rectangle([bx - 4, y0b - 4, bx + lwid + rwid + 4, y1b + 4], 31, fill=CREAM)
d.rounded_rectangle([bx, y0b, bx + lwid + rwid, y1b], 27, fill=AMBER)
d.rounded_rectangle([bx + lwid, y0b, bx + lwid + rwid, y1b], 27, fill=RED); d.rectangle([bx + lwid, y0b, bx + lwid + 27, y1b], fill=RED)
d.text((bx + lwid / 2, (y0b + y1b) // 2), l, font=fb, fill=(0, 0, 0), anchor="mm")
d.text((bx + lwid + rwid / 2, (y0b + y1b) // 2), r, font=fb, fill=(255, 255, 255), anchor="mm")

rgb = img.convert("RGB")
rgb.save(f"{OUT}/CoffeeZone_Video6_thumbnail_1280x720.jpg", quality=92)
rgb.resize((1920, 1080), Image.LANCZOS).save(f"{OUT}/CoffeeZone_Video6_thumbnail_1920x1080.jpg", quality=92)
rgb.resize((320, 180), Image.LANCZOS).save(f"{OUT}/preview_320px.jpg")
