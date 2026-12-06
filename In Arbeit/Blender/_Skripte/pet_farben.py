# pet_farben.py <Tier> [k]: misst die Hauptfarben im Konzept (Kaesten 3/4 + FACE aus details-<welt>.webp) und im Modell
# (hero.png + face.png) und gibt pro Konzeptfarbe die naechste Modellfarbe mit Delta E (CIE76) aus. Ziel: dE < 10.
# Bild: <Tier>/Renders/farben.png (oben Konzept-Farben nach Flaeche, darunter die passende Modellfarbe + dE).
import sys, os, numpy as np
from PIL import Image, ImageDraw
PETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets")
KON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Konzepte")

def lab(rgb):
    c = rgb / 255.0; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def figure_pixels(im):
    """Pixels of the figure: background = flood fill from the border (works for white pets too), ink outline left out."""
    im = im.convert("RGB"); w, h = im.size; f = im.copy(); key = (255, 0, 255)
    for t in range(0, w, 24): ImageDraw.floodfill(f, (t, 0), key, thresh=30); ImageDraw.floodfill(f, (t, h - 1), key, thresh=30)
    for t in range(0, h, 24): ImageDraw.floodfill(f, (0, t), key, thresh=30); ImageDraw.floodfill(f, (w - 1, t), key, thresh=30)
    a, b = np.asarray(im).reshape(-1, 3).astype(float), np.asarray(f).reshape(-1, 3)
    keep = ~np.all(b == key, 1) & (a.sum(1) > 60)
    return a[keep]

def kmeans(x, k, it=25, seed=1):
    L = lab(x); rnd = np.random.default_rng(seed); c = L[rnd.choice(len(L), k, replace=False)]
    for _ in range(it):
        d = ((L[:, None] - c[None]) ** 2).sum(-1); g = d.argmin(1)
        c = np.array([L[g == i].mean(0) if (g == i).any() else c[i] for i in range(k)])
    share = np.bincount(g, minlength=k) / len(g); rgb = np.array([x[g == i].mean(0) if (g == i).any() else [0, 0, 0] for i in range(k)])
    o = share.argsort()[::-1]; return c[o], rgb[o], share[o]

def boxes(world, row):
    d = Image.open(os.path.join(KON, f"details-{world}.webp")).convert("RGB"); W, H = d.size; hdr = int(H * 0.045); band = (H - hdr) / 4
    x0 = int(W * 0.13); bw = (W - x0) / 4; y0, y1 = hdr + row * band, hdr + (row + 1) * band
    return [d.crop((int(x0 + bw * i + bw * 0.06), int(y0 + band * 0.12), int(x0 + bw * (i + 1) - bw * 0.06), int(y1 - band * 0.08))) for i in range(2)]

def main(name, k=7):
    out = os.path.join(PETS, name, "Renders"); _, world, row = open(os.path.join(out, "info.txt")).read().split()
    con = np.concatenate([figure_pixels(b) for b in boxes(world, int(row))])
    mod = np.concatenate([figure_pixels(Image.open(os.path.join(out, n))) for n in ("hero.png", "face.png")])
    cl, cr, cs = kmeans(con, k); ml, mr, ms = kmeans(mod, k + 2)
    S = 70; img = Image.new("RGB", (S * k, 2 * S + 40), "white"); dr = ImageDraw.Draw(img); res = []
    for i in range(k):
        if cs[i] < 0.03: continue
        de = np.sqrt(((ml - cl[i]) ** 2).sum(1)); j = de.argmin(); res.append((cs[i], cr[i], mr[j], de[j]))
        dr.rectangle((i * S, 0, i * S + S - 4, S), fill=tuple(int(v) for v in cr[i])); dr.rectangle((i * S, S + 4, i * S + S - 4, 2 * S + 4), fill=tuple(int(v) for v in mr[j]))
        dr.text((i * S + 4, 2 * S + 10), f"{cs[i]*100:.0f}% dE{de[j]:.0f}", fill="black")
    img.save(os.path.join(out, "farben.png"))
    hx = lambda c: "#%02X%02X%02X" % tuple(int(v) for v in c)
    print(f"FARBEN {name}: Konzeptfarbe (Flaeche) -> naechste Modellfarbe, dE")
    for s, c, m, de in res: print(f"  {hx(c)} {s*100:4.0f}%  -> {hx(m)}  dE {de:5.1f} {'OK' if de < 10 else 'ABWEICHUNG'}")
    w = sum(s * de for s, _, _, de in res) / sum(s for s, *_ in res); print(f"  gewichtetes dE {w:.1f}")

if __name__ == "__main__": main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 7)
