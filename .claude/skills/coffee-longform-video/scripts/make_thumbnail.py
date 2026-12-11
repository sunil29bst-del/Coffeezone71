#!/usr/bin/env python3
"""Coffee Zone thumbnail builder.

python3 make_thumbnail.py thumb.json
{
  "out": "out/CoffeeZone_DayX_thumbnail",          # writes _1280x720.jpg, _1920x1080.jpg, _preview_320.png
  "background": "frames/cups.png",                 # a still from Sunil's footage (ffmpeg -ss T -i clip -frames:v 1)
  "bg_crop": [60, 150, 1920, 1080],                # optional crop of the background (x0,y0,x1,y1)
  "bg_width": 1540,                                 # width of the sharp background panel (left side); rest is blurred fill
  "person": "frames/face.png", "person_crop": [500, 30, 830, 720],   # optional: Sunil's reaction, placed right
  "headline": [["SOUR", "red", 180], ["vs", "cream", 105], ["PERFECT", "amber", 180]],
  "markers": [[366, 560, "x"], [1130, 560, "check"]],             # optional, canvas coordinates (1920x1080)
  "tag": "COFFEE ZONE"
}
Keep the headline to 2-5 words and check the 320 px preview: if you can't read it there, it's too long.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1920, 1080
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
COL = {"amber": (242, 159, 5), "cream": (255, 244, 224), "red": (235, 55, 45), "green": (40, 170, 80), "white": (255, 255, 255)}

def main():
    pj = sys.argv[1]; base = os.path.dirname(os.path.abspath(pj)); S = json.load(open(pj))
    rp = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    src = Image.open(rp(S["background"])).convert("RGB")
    src = ImageEnhance.Color(ImageEnhance.Contrast(src).enhance(1.12)).enhance(1.2)
    canvas = ImageEnhance.Brightness(src.resize((W, H)).filter(ImageFilter.GaussianBlur(28))).enhance(0.35)
    crop = src.crop(tuple(S["bg_crop"])) if S.get("bg_crop") else src
    bw = S.get("bg_width", W); fg = crop.resize((bw, int(crop.height * bw / crop.width)), Image.LANCZOS)
    if fg.height > H: fg = fg.crop((0, fg.height - H, bw, fg.height))
    mask = Image.new("L", fg.size, 255); md = ImageDraw.Draw(mask)
    for i in range(120): md.line([0, i, fg.width, i], fill=int(255 * i / 120))
    canvas.paste(fg, (0, H - fg.height), mask)
    if S.get("person"):
        p = Image.open(rp(S["person"])).convert("RGB")
        if S.get("person_crop"): p = p.crop(tuple(S["person_crop"]))
        p = p.resize((int(p.width * H / p.height), H), Image.LANCZOS)
        p = ImageEnhance.Contrast(ImageEnhance.Sharpness(p).enhance(1.4)).enhance(1.08)
        pm = Image.new("L", p.size, 255); pd = ImageDraw.Draw(pm)
        for i in range(110): pd.line([i, 0, i, H], fill=int(255 * i / 110))
        canvas.paste(p, (W - p.width + 20, 0), pm)
    d = ImageDraw.Draw(canvas)
    for cx, cy, kind in S.get("markers", []):
        r = 80; col = COL["red"] if kind == "x" else COL["green"]
        d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill="white"); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        if kind == "x":
            for a, b in (((-.45, -.45), (.45, .45)), ((-.45, .45), (.45, -.45))):
                d.line([cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r], fill="white", width=int(r * .28))
        else:
            d.line([cx - .45 * r, cy + .02 * r, cx - .1 * r, cy + .38 * r, cx + .5 * r, cy - .35 * r], fill="white", width=int(r * .26), joint="curve")
    x = 60
    big = max(s for _, _, s in S["headline"])
    for word, col, size in S["headline"]:
        f = ImageFont.truetype(F, size); y = 30 + (big - size) * 0.55
        d.text((x, y), word, font=f, fill=COL.get(col, col), stroke_width=10 if size > 120 else 8, stroke_fill=(0, 0, 0))
        x += d.textlength(word, font=f) + 35
    if S.get("tag"):
        f = ImageFont.truetype(F, 42); tw = d.textlength(S["tag"], font=f)
        d.rounded_rectangle([50, H - 110, 50 + tw + 56, H - 40], 18, fill=COL["amber"]); d.text((78, H - 103), S["tag"], font=f, fill=(20, 12, 6))
    out = rp(S["out"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    canvas.save(out + "_1920x1080.jpg", quality=90)
    canvas.resize((1280, 720), Image.LANCZOS).save(out + "_1280x720.jpg", quality=92)
    canvas.resize((320, 180), Image.LANCZOS).save(out + "_preview_320.png")
    print("wrote", out + "_1280x720.jpg")

if __name__ == "__main__":
    main()
