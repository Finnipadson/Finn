"""Vorlage neben Modell: python pet_kontrolle.py <Ordner> ... -> %TEMP%/kontrolle.png (je Pet: Blatt oben, Modell vorne/Seite/hinten/hero + Details)"""
import sys, os
from PIL import Image
KON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Konzepte"); Z = []
for n in sys.argv[1:]:
    R = f"{n}/Renders/"; L = lambda f: Image.open(R + f).convert("RGB")
    def eng(f):
        i = Image.open(R + f).convert("RGBA"); i = i.crop(i.getchannel("A").getbbox()); o = Image.new("RGB", i.size, (240, 241, 248)); o.paste(i, (0, 0), i); return o
    a = Image.open(os.path.join(KON, f"ansichten-{n.lower()}.webp")).convert("RGB"); a = a.resize((1560, 878)); o = Image.new("RGB", (1560, 878 + 420 + 330), (240, 241, 248)); o.paste(a, (0, 0)); x = 0
    for f in (f"{n}_front.png", f"{n}_side.png", f"{n}_back.png"): i = eng(f); i.thumbnail((370, 410)); o.paste(i, (x + 5, 878 + 410 - i.height)); x += 385
    h = L("hero.png"); W, H = h.size; h = h.crop((W // 10, H // 10, W * 9 // 10, H * 9 // 10)); h.thumbnail((400, 415)); o.paste(h, (1158, 880)); x = 0
    for f in ("face.png", "detA.png", "detB.png", "detC.png", f"{n}_top.png"):
        i = eng(f) if "_top" in f else L(f); i.thumbnail((308, 325)); o.paste(i, (x, 878 + 422)); x += 312
    Z.append(o)
g = Image.new("RGB", (sum(z.width for z in Z), 1628)); x = 0
for z in Z: g.paste(z, (x, 0)); x += z.width
g.save(os.path.join(os.environ["TEMP"], "kontrolle.png")); print(g.size)
