"""Wie gut passen FRONT und BACK eines Konzeptblatts zueinander (Obergrenze)? python pet_vorlage_passt.py <tier> [...]"""
import numpy as np, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); PETS = os.path.join(HERE, "..", "BubbleSafari", "Pets", "_scan")
def norm(m): r = np.where(m.any(1))[0]; c = np.where(m.any(0))[0]; return m[r[0]:r[-1] + 1, c[0]:c[-1] + 1]
for p in sys.argv[1:]:
    z = np.load(os.path.join(PETS, p + ".npz"), allow_pickle=True); F = norm(z["0_front_m"] > 0); B0 = norm(z["0_back_m"] > 0)[:, ::-1]; N = 460; b = 0
    def leg(m, dy=0, dx=0): C = np.zeros((N, N), bool); y = (N - m.shape[0]) // 2 + dy; x = (N - m.shape[1]) // 2 + dx; C[y:y + m.shape[0], x:x + m.shape[1]] = m; return C
    A = leg(F)
    for s in np.arange(.92, 1.13, .02):
        im = Image.fromarray((B0 * 255).astype("uint8")); B = leg(np.asarray(im.resize((round(im.width * s), round(im.height * s)))) > 127)
        for dy in range(-12, 13, 3):
            for dx in range(-9, 10, 3): C = np.roll(B, (dy, dx), (0, 1)); b = max(b, (A & C).sum() / (A | C).sum())
    print(f"{p}: FRONT <-> BACK der Vorlage {b * 100:.0f}% deckungsgleich")
