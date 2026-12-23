"""Schneidet Konzepte/winterkugel/teile.webp in freigestellte PNGs -> UI/winterkugel/. Aufruf in UI: python winterkugel_teile.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
B = Image.open("../Konzepte/winterkugel/teile.webp").convert("RGB")
K = {"Banner": (30, 2, 1645, 505), "Kugel": (50, 508, 482, 906), "KugelOffen": (505, 508, 942, 906), "Wecker": (962, 636, 1128, 800), "Rahmen": (1138, 562, 1381, 854), "RahmenBunt": (1382, 562, 1640, 854)}
for n, box in K.items():
    t = B.crop(box); f = Image.new("RGB", (t.width + 2, t.height + 2), (217, 217, 217)); f.paste(t, (1, 1))
    ImageDraw.floodfill(f, (0, 0), (255, 0, 255), thresh=60)
    m = (np.asarray(f) != (255, 0, 255)).any(2)
    a = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)).crop((1, 1, t.width + 1, t.height + 1))
    a = a.point(lambda v: 0 if v < 12 else v)
    o = t.convert("RGBA"); o.putalpha(a); o = o.crop(a.getbbox()); o.save(f"winterkugel/{n}.png"); print(n, o.size)
v = Image.new("RGBA", (1640, 930), (255, 60, 200, 255)); x = 10
for n in K:
    o = Image.open(f"winterkugel/{n}.png")
    if n == "Banner": v.alpha_composite(o, (10, 10))
    else: v.alpha_composite(o, (x, 520)); x += o.width + 15
v.convert("RGB").save("winterkugel/vorschau.jpg")
