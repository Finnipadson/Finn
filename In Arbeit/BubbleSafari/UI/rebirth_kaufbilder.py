"""Kaufbilder fuer die Artikel Rebirth 1..10 (Krone + Zahl) -> UI/kauf/Rebirth<n>.png. Aufruf in UI: python rebirth_kaufbilder.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont
F = sorted(glob.glob(os.path.expanduser("~/AppData/Local/Roblox/Versions/*/content/fonts/FredokaOne-Regular.ttf")))[0]
FARBE = [(110,230,110),(60,210,200),(90,170,255),(120,120,255),(190,110,255),(255,90,200),(255,90,90),(255,140,50),(255,200,50),(255,225,90)]
krone = Image.open("atlas_icons.png").convert("RGBA").crop((0, 256, 128, 384)).resize((270, 270), Image.LANCZOS)
for i, f in enumerate(FARBE):
    b = Image.new("RGB", (512, 512))
    d = ImageDraw.Draw(b)
    for y in range(512):
        t = y / 511
        d.line((0, y, 512, y), fill=tuple(int((c + (255 - c) * .25) * (1 - t) + c * .62 * t) for c in f))
    b.paste(krone, (121, 40), krone)
    s = "x%d" % 2 ** (i + 1)
    d.text((256, 382), s, font=ImageFont.truetype(F, 150 if len(s) < 5 else 128), fill="white", anchor="mm", stroke_width=11, stroke_fill=(20, 20, 38))
    b.save(f"kauf/Rebirth{i + 1}.png")
