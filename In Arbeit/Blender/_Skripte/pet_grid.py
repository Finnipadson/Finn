"""Vorlagen-Ansicht vergroessert mit Koordinatengitter (px des Scans): python pet_grid.py <tier> <front|side|back|q34|top> [zoom] -> %TEMP%/grid_<tier>_<v>.png"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
t, v, k = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4
H_ = os.path.dirname(os.path.abspath(__file__)); D = np.load(os.path.join(H_, "..", "BubbleSafari", "Pets", "_scan", f"{t}.npz")); m = D[f"0_{v}_m"]; b = D[f"0_{v}_box"] / float(os.environ.get("SC", ".72"))
a = Image.open(os.path.join(H_, "..", "..", "BubbleSafari", "Konzepte", f"ansichten-{t}.webp")).convert("RGB").crop(tuple(int(round(x)) for x in b)); h, w = m.shape
g = np.asarray(a.resize((w * k, h * k), Image.LANCZOS)).copy(); M = np.kron(m, np.ones((k, k), bool)); g[~M] = g[~M] // 2 + 60; i = Image.fromarray(g); d = ImageDraw.Draw(i); c = w / 2
for x in range(-300, 301, 10):
    X = (c + x) * k
    if 0 <= X < w * k: d.line([(X, 0), (X, h * k)], fill=(255, 0, 0) if x % 50 == 0 else (70, 150, 230) , width=1); x % 20 == 0 and d.text((X + 1, 0), str(x), fill=(255, 255, 0))
for z in range(0, h, 10):
    Y = (h - z) * k; d.line([(0, Y), (w * k, Y)], fill=(255, 0, 0) if z % 50 == 0 else (70, 150, 230), width=1); z % 20 == 0 and d.text((1, Y - 11), str(z), fill=(255, 255, 0))
i.save(os.path.join(os.environ["TEMP"], f"grid_{t}_{v}.png")); print(i.size)
