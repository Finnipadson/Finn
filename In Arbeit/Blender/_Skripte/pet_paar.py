# python pet_paar.py <Renders> -> paar.png: Vorlage und Modell gleich gross nebeneinander (FRONT, SIDE), darunter Hero, Gesicht, Draufsicht, hinten
import sys, os, numpy as np
from PIL import Image
out = sys.argv[1]; NAME, world, row = open(os.path.join(out, "info.txt")).read().split()
S = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets", "_scan", f"{world}.npz")); BG = (237, 237, 240); H = 430
def cut(p):
    b = Image.open(p).convert("RGBA"); al = np.asarray(b)[..., 3] > 40
    if al.all() or not al.any(): a = np.asarray(b.convert("RGB")).astype(int); al = np.abs(a - a[2, 2]).sum(-1) > 40; b.putalpha(Image.fromarray((al * 255).astype(np.uint8)))
    ys, xs = np.nonzero(al); return b.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def fit(b, w, h): s = min(w / b.width, h / b.height); return b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))), Image.LANCZOS)
r1 = []
for v in ("front", "side"):
    c = S[f"{row}_{v}_rgb"].copy(); c[~S[f"{row}_{v}_m"]] = np.array(BG) / 255; r1 += [fit(Image.fromarray((c * 255).astype(np.uint8)), 640, H), fit(cut(os.path.join(out, f"{NAME}_{v}.png")), 640, H)]
W1 = sum(i.width for i in r1) + 40; H2 = 360; r2 = [fit(cut(p), W1 / 4 - 10, H2) for p in (os.path.join(out, n) for n in ("hero.png", "face.png", f"{NAME}_top.png", f"{NAME}_back.png")) if os.path.exists(p)]
o = Image.new("RGB", (W1, H + H2 + 20), BG); x = 5
for i in r1: o.paste(i, (x, H - i.height), i if i.mode == "RGBA" else None); x += i.width + 10
for k, i in enumerate(r2): o.paste(i, (int(W1 / 4 * k + (W1 / 4 - i.width) / 2), H + 15 + (H2 - i.height)), i)
o.save(os.path.join(out, "paar.png"))
