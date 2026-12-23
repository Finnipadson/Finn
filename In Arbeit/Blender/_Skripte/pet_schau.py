"""pet_schau.py <Ordner> - Vergleichsbild + Nahaufnahmen + Einzelbild in EINEM kleinen Bild (Renders/schau.jpg)."""
import sys, os
from PIL import Image
d = os.path.join(sys.argv[1], "Renders"); O = lambda n: Image.open(os.path.join(d, n)).convert("RGB")
v = O("vergleich.png"); v = v.resize((1500, int(v.height * 1500 / v.width))); T = []
for n in ("hero.png", "face.png", "detA.png", "detB.png", "detC.png", "detD.png"):
    if os.path.exists(os.path.join(d, n)): i = O(n); T.append(i.resize((int(i.width * 420 / i.height), 420)))
W = sum(t.width for t in T); r = Image.new("RGB", (W, 420)); x = 0
for t in T: r.paste(t, (x, 0)); x += t.width
r = r.resize((1500, int(420 * 1500 / W))); o = Image.new("RGB", (1500, v.height + r.height)); o.paste(v, (0, 0)); o.paste(r, (0, v.height)); o.save(os.path.join(d, "schau.jpg"), quality=88)
