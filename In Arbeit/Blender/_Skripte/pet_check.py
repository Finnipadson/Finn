# pet_check.py <Renders-Ordner>: Vergleichsbild check.png
#   Zeile 1: Konzept-Zeile aus Konzepte/details-<welt>.webp (3/4 | FACE | DETAIL A | DETAIL B)
#   Zeile 2: Modell direkt darunter (hero | face | detA | detB) - jede Kachel unter ihrem Kasten
#   Zeile 3: Modell Seite | Draufsicht (gegen die Ansichten-Blaetter)
import sys, os, numpy as np
from PIL import Image
out = sys.argv[1]; NAME, world, row = open(os.path.join(out, "info.txt")).read().split(); row = int(row); H = 280; BG = (237, 237, 240)
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets", "_scan", f"{world}_check.json")
if os.path.exists(J):                                                  # single-animal sheet (e.g. kristallwolf-v2): boxes from <world>_check.json
    import json; cfg = json.load(open(J)); KD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Konzepte")
    def tile(im, h=H):
        im = im.convert("RGBA"); al = np.asarray(im)[..., 3] > 40
        if al.all() or not al.any():
            a = np.asarray(im.convert("RGB")).astype(int); al = np.abs(a - a[2, 2]).sum(-1) > 40; im.putalpha(Image.fromarray((al * 255).astype(np.uint8)))
        ys, xs = np.nonzero(al); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); s = h / max(im.width, im.height)
        t = Image.new("RGB", (h, h), BG); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS); t.paste(im, ((h - im.width) // 2, (h - im.height) // 2), im); return t
    cols = cfg["concept"]; o = Image.new("RGB", (len(cols) * (H + 6), 3 * H + 20), (255, 255, 255))
    for i, (f, box, m) in enumerate(cols):
        o.paste(tile(Image.open(os.path.join(KD, f)).crop(tuple(box))), (i * (H + 6), 0))
        p = os.path.join(out, m)
        if os.path.exists(p):
            im = Image.open(p)
            if m.startswith("det"): t = Image.new("RGB", im.size, BG); t.paste(im.convert("RGBA"), (0, 0), im.convert("RGBA")); o.paste(t.resize((H, H), Image.LANCZOS), (i * (H + 6), H + 10))
            else: o.paste(tile(im), (i * (H + 6), H + 10))
    f, box = cfg["top"]
    for i, im in enumerate((Image.open(os.path.join(out, f"{NAME}_side.png")), Image.open(os.path.join(KD, f)).crop(tuple(box)), Image.open(os.path.join(out, f"{NAME}_top.png")))):
        o.paste(tile(im), (i * (H + 6), 2 * H + 20))
    o.save(os.path.join(out, "check.png")); sys.exit(0)
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Konzepte", f"details-{world}.webp")
NR = 3 if world.endswith("-selten") else 4                      # seltene Tiere: 3 Zeilen je Blatt
d = Image.open(K).convert("RGB"); W, Hd = d.size; hdr = int(Hd * 0.045) if NR == 4 else 14; band = (Hd - hdr) / NR
top = d.crop((int(W * (0.13 if NR == 4 else 0.11)), int(hdr + row * band), W, int(hdr + (row + 1) * band))); top = top.resize((int(top.width * H / top.height), H), Image.LANCZOS)
def fit(p, h=H):
    if not os.path.exists(p): return Image.new("RGB", (h, h), (255, 220, 220))          # rosa = Kachel fehlt (shots= im Bauskript setzen)
    b = Image.open(p).convert("RGBA"); al = np.asarray(b)[..., 3] > 40
    if al.all() or not al.any():                                     # opaque render: crop to what differs from the corner colour
        a = np.asarray(b.convert("RGB")).astype(int); al = np.abs(a - a[2, 2]).sum(-1) > 40; b.putalpha(Image.fromarray((al * 255).astype(np.uint8)))
    ys, xs = np.nonzero(al); b = b.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); s = h / max(b.width, b.height)
    t = Image.new("RGB", (h, h), BG); b = b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))), Image.LANCZOS); t.paste(b, ((h - b.width) // 2, (h - b.height) // 2), b); return t
def fit_full(p, h=H):
    """detail close-ups: keep the framing (no auto-crop), like the concept boxes"""
    if not os.path.exists(p): return Image.new("RGB", (h, h), (255, 220, 220))
    b = Image.open(p).convert("RGBA"); t = Image.new("RGB", b.size, BG); t.paste(b, (0, 0), b); return t.resize((h, h), Image.LANCZOS)
cw = top.width / 4
row2 = [fit(os.path.join(out, "hero.png")), fit(os.path.join(out, "face.png")), fit_full(os.path.join(out, "detA.png")), fit_full(os.path.join(out, "detB.png"))]
row3 = [fit(os.path.join(out, f"{NAME}_side.png")), fit(os.path.join(out, f"{NAME}_top.png"))]
o = Image.new("RGB", (top.width, 3 * H + 20), (255, 255, 255)); o.paste(top, (0, 0))
for i, t in enumerate(row2): o.paste(t, (int(cw * i + (cw - H) / 2), H + 10))
for i, t in enumerate(row3): o.paste(t, (int(cw * i + (cw - H) / 2), 2 * H + 20))
o.save(os.path.join(out, "check.png"))
