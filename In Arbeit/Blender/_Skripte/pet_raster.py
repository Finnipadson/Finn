# python pet_raster.py <welt> [zeile] [faktor] -> _scan/raster_<welt>_<zeile>.png : FRONT + SIDE vergroessert mit Koordinatennetz (px wie im Bauskript: x/y ab Mitte, z ab Boden)
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, r, f = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0", float(sys.argv[3]) if len(sys.argv) > 3 else 3
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets", "_scan"); S = np.load(os.path.join(D, W + ".npz")); ims = []; F = ImageFont.truetype("arial.ttf", 13)
for v in ("front", "side"):
    c = S[f"{r}_{v}_rgb"].copy(); c[~S[f"{r}_{v}_m"]] = 1; h, w = c.shape[:2]; im = Image.fromarray((c * 255).astype(np.uint8)).resize((int(w * f), int(h * f)), Image.LANCZOS); o = Image.new("RGB", (im.width + 34, im.height + 20), "white"); o.paste(im, (34, 0)); d = ImageDraw.Draw(o, "RGBA")
    for z in range(0, h, 20): y = (h - z) * f; d.line((34, y, o.width, y), fill=(255, 0, 255, 150 if z % 100 == 0 else 70)); d.text((2, y - 14), str(z), fill="black", font=F)
    for x in range(-(w // 40) * 20, w // 2 + 1, 20): X = 34 + (x + w / 2) * f; d.line((X, 0, X, h * f), fill=(255, 0, 255, 150 if x == 0 else 70)); d.text((X - 10, h * f + 2), str(x), fill="black", font=F)
    ims.append(o)
o = Image.new("RGB", (sum(i.width for i in ims) + 10, max(i.height for i in ims)), "white"); x = 0
for i in ims: o.paste(i, (x, o.height - i.height)); x += i.width + 10
o.save(os.path.join(D, f"raster_{W}_{r}.png"))
