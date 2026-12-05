# Bubble Safari Pets: Masse eines Tiers aus dem Ansichten-Blatt (fuer das Bauskript).
# python pet_mass.py <welt> <zeile 0..3> [ausgabe.png]
# Koordinaten (Pixel des Blatts): x = Spalte - Mitte FRONT-Box, y = Spalte - Mitte SIDE-Box (minus = vorne), z = Boden - Zeile.
import sys, os, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, r = sys.argv[1], int(sys.argv[2])
S = dict(np.load(os.path.join(HERE, "..", "BubbleSafari", "Pets", "_scan", f"{W}.npz")))

def segs(row):
    xs = np.nonzero(row)[0]
    if not len(xs): return []
    out = []; s = p = xs[0]
    for x in xs[1:]:
        if x != p + 1: out.append((s, p)); s = x
        p = x
    out.append((s, p)); return out

for v in ("front", "side", "back", "top"):
    m = S[f"{r}_{v}_m"]; b = S[f"{r}_{v}_box"]; H, Wd = m.shape; c = Wd / 2
    print(f"{v}: box {b.tolist()}  size {Wd} x {H}")
    if v == "top": continue
    for z in range(0, H, 8):
        sg = [(a - c, e - c) for a, e in segs(m[H - 1 - z]) if e - a > 1]
        print(f"  z{z:4d} " + "  ".join(f"{a:+.0f}..{e:+.0f}" for a, e in sg))
if len(sys.argv) > 3:
    a = Image.open(os.path.join(HERE, "..", "..", "BubbleSafari", "Konzepte", f"ansichten-{W}.webp")).convert("RGB"); ims = []
    for v in ("front", "side", "back", "top"):
        x0, y0, x1, y1 = S[f"{r}_{v}_box"]; im = a.crop((x0 - 4, y0 - 4, x1 + 4, y1 + 4)); ims.append(im.resize((im.width * 2, im.height * 2), Image.LANCZOS))
    o = Image.new("RGB", (sum(i.width for i in ims) + 30, max(i.height for i in ims)), (255, 255, 255)); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + 10
    o.save(sys.argv[3])
