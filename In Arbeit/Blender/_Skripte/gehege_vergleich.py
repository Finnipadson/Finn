# Vorlage oben, Blender-Bilder unten: python gehege_vergleich.py <zielordner>
import sys, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "BubbleSafari", "VoxelBaum", "Renders"); K = os.path.join(H, "..", "..", "BubbleSafari", "Konzepte", "gehege")
for l in ("stein", "silber", "gold"):
    k = Image.open(os.path.join(K, l + ".webp")).convert("RGB"); w = 1400
    t = [k.resize((w, int(k.height * w / k.width)))] + [(lambda i: i.resize((w, int(i.height * w / i.width))))(Image.open(os.path.join(R, f"gehege_{l}_{a}.png")).convert("RGB")) for a in ("vorne", "schraeg")]
    b = Image.new("RGB", (w, sum(i.height for i in t))); y = 0
    for i in t: b.paste(i, (0, y)); y += i.height
    b.save(os.path.join(sys.argv[1], f"vgl_{l}.jpg"), quality=88)
