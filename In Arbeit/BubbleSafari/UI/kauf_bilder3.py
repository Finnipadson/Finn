"""Kaufbilder (512) fuer die Winterkugeln -> UI/kauf/Winterkugel*.png. Aufruf in UI: python kauf_bilder3.py"""
from PIL import Image, ImageDraw, ImageFont
K = Image.open("winterkugel/Kugel.png").convert("RGBA")
P = {1: [(256, 215, 390)], 3: [(256, 145, 220), (150, 275, 250), (362, 275, 250)],
     10: [(256, 125, 180), (150, 145, 180), (362, 145, 180), (105, 260, 210), (407, 260, 210), (256, 270, 250)],
     50: [(80, 90, 150), (200, 75, 150), (320, 75, 150), (440, 90, 150), (130, 180, 180), (382, 180, 180), (256, 175, 190), (75, 295, 200), (437, 295, 200), (256, 300, 270)]}
F = {1: (24, 120, 236), 3: (0, 176, 200), 10: (124, 40, 236), 50: (250, 150, 10)}
v = Image.new("RGB", (1200, 300))
for j, (n, orte) in enumerate(P.items()):
    o = Image.new("RGBA", (512, 512), F[n] + (255,)); s = Image.open("strahlen.png").convert("RGBA").resize((760, 760)); s.putalpha(s.getchannel("A").point(lambda a: a * 4 // 10)); o.alpha_composite(s.crop((124, 124, 636, 636)))
    for x, y, b in orte:
        i = K.resize((b, b * K.height // K.width), Image.LANCZOS); g = Image.new("RGBA", o.size); g.paste(i, (x - i.width // 2, y - i.height // 2)); o.alpha_composite(g)
    ImageDraw.Draw(o).text((256, 440), f"x{n}", font=ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", 110), fill="white", stroke_width=12, stroke_fill=(16, 24, 60), anchor="mm")
    o.convert("RGB").save(f"kauf/Winterkugel{n}.png"); v.paste(o.convert("RGB").resize((296, 296)), (j * 300, 0))
v.save("kauf/vorschau3.jpg")
