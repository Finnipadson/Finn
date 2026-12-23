"""Kaufbilder fuer die Staerke-Pakete (Hantel + Prozent) -> UI/kauf/Staerke*.png. Aufruf in UI: python staerke_kaufbilder.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont
F = sorted(glob.glob(os.path.expanduser("~/AppData/Local/Roblox/Versions/*/content/fonts/FredokaOne-Regular.ttf")))[0]
A = Image.open("neu_icons.png").convert("RGBA"); n = A.width // 4; i = 9
H = A.crop((i % 4 * n, i // 4 * n, (i % 4 + 1) * n, (i // 4 + 1) * n)).resize((330, 330), Image.LANCZOS)
for k, s, f in (("Klein", "+10 %", (48, 140, 240)), ("Mittel", "+50 %", (150, 84, 236)), ("Gross", "+150 %", (240, 90, 60))):
    b = Image.new("RGB", (512, 512)); d = ImageDraw.Draw(b)
    for y in range(512):
        t = y / 511; d.line((0, y, 512, y), fill=tuple(int((c + (255 - c) * .25) * (1 - t) + c * .62 * t) for c in f))
    b.paste(H, (91, 20), H)
    d.text((256, 400), s, font=ImageFont.truetype(F, 120), fill="white", anchor="mm", stroke_width=11, stroke_fill=(20, 20, 38))
    b.save(f"kauf/Staerke{k}.png")
