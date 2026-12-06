# pet_check.py <Renders-Ordner>: Detail-Zeile aus Konzepte/details-<welt>.webp ueber 3/4-Render, Gesicht, Seite, Draufsicht -> check.png
import sys, os, numpy as np
from PIL import Image
out = sys.argv[1]; NAME, world, row = open(os.path.join(out, "info.txt")).read().split(); row = int(row); H = 280
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Konzepte", f"details-{world}.webp")
d = Image.open(K).convert("RGB"); W, Hd = d.size; hdr = int(Hd * 0.045); band = (Hd - hdr) / 4
top = d.crop((int(W * 0.13), int(hdr + row * band), W, int(hdr + (row + 1) * band))); top = top.resize((int(top.width * H / top.height), H), Image.LANCZOS)
def fit(p, bg=(237, 237, 240)):
    if not os.path.exists(p): return Image.new("RGB", (H, H), bg)
    b = Image.open(p).convert("RGBA"); al = np.asarray(b)[..., 3] > 40
    if al.all() or not al.any():                                     # opaque render: crop to what differs from the corner colour
        a = np.asarray(b.convert("RGB")).astype(int); al = np.abs(a - a[2, 2]).sum(-1) > 40; b.putalpha(Image.fromarray((al * 255).astype(np.uint8)))
    ys, xs = np.nonzero(al); b = b.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); s = H / max(b.width, b.height)
    t = Image.new("RGB", (H, H), bg); b = b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))), Image.LANCZOS); t.paste(b, ((H - b.width) // 2, (H - b.height) // 2), b); return t
tiles = [fit(os.path.join(out, n)) for n in ("hero.png", "face.png", f"{NAME}_side.png", f"{NAME}_top.png")]
bot = Image.new("RGB", (sum(t.width for t in tiles) + 30, H), (237, 237, 240)); x = 0
for t in tiles: bot.paste(t, (x, 0)); x += t.width + 10
o = Image.new("RGB", (max(top.width, bot.width), 2 * H + 10), (255, 255, 255)); o.paste(top, (0, 0)); o.paste(bot, (0, H + 10)); o.save(os.path.join(out, "check.png"))
