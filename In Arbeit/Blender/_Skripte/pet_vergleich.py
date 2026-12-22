# pet_vergleich.py <Renders-Ordner>: Konzept-Zeile (maskiert) ueber den Ortho-Renders -> vergleich.png (System-Python)
import sys, os, numpy as np
from PIL import Image
out = sys.argv[1]; NAME, world, row = open(os.path.join(out, "info.txt")).read().split(); row = int(row); H = 300
S = dict(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets", "_scan", f"{world}.npz"))); tiles = []
for v in [v for v in ("front", "side", "back", "top") if f"{row}_{v}_m" in S]:
    c = S[f"{row}_{v}_rgb"].copy(); c[~S[f"{row}_{v}_m"]] = (0.93, 0.93, 0.94); a = Image.fromarray((c * 255).astype(np.uint8)); a = a.resize((max(1, int(a.width * H / a.height)), H), Image.LANCZOS)
    b = Image.open(os.path.join(out, f"{NAME}_{v}.png")).convert("RGBA"); al = np.asarray(b)[..., 3] > 40; ys, xs = np.nonzero(al)
    b = b.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); b = b.resize((max(1, int(b.width * H / b.height)), H), Image.LANCZOS)
    t = Image.new("RGB", (max(a.width, b.width) + 10, 2 * H + 10), (237, 237, 240)); t.paste(a, (5, 0)); t.paste(b, (5, H + 10), b); tiles.append(t)
o = Image.new("RGB", (sum(t.width for t in tiles), 2 * H + 10), (237, 237, 240)); x = 0
for t in tiles: o.paste(t, (x, 0)); x += t.width
o.save(os.path.join(out, "vergleich.png"))
