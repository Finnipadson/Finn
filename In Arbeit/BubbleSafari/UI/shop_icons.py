"""Schneidet die Shop-Icons aus Finns Bildern (Konzepte/shop-design/*.webp) -> UI/atlas5.png, UI/atlas6.png (je 4x4 Zellen a 256).
Alles innerhalb der weissen Sticker-Kontur bleibt stehen. Aufruf in UI: python shop_icons.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import minind as nd
Q = "../Konzepte/shop-design/"
W = {  # Name: (Bild, x0, y0, x1, y1)
 "PGeld": ("paesse",150,315,452,580), "PGlueck": ("paesse",860,305,1180,590), "PStaerke": ("paesse",100,650,362,858), "PRucksack": ("paesse",605,645,828,868),
 "PAuto": ("paesse",1104,670,1345,850), "Trank": ("boosts",165,318,372,582), "Trank3": ("boosts",862,328,1175,575), "TrankBlau": ("boosts",150,610,365,886),
 "SuperBall": ("boosts",872,640,1122,880), "Puster1": ("glueck",185,460,405,668), "Puster3": ("glueck",525,462,785,672), "Puster10": ("glueck",870,465,1155,672),
 "Puster25": ("glueck",1215,450,1530,676), "Geld1x": ("geld",135,405,440,650), "Geld2x": ("geld",500,415,798,662), "Geld3x": ("geld",838,415,1185,672),
 "Geld4x": ("geld",1218,385,1548,680), "Hantel1": ("staerke",170,430,530,680), "Hantel3": ("staerke",1125,435,1535,690),
}
BRUECKE = { # Funken/Blitze unterbrechen die Kontur: hier von Hand geschlossen (Bildkoordinaten)
 "PGlueck": [[(904,449),(921,466),(916,500),(932,526)]],
 "Geld4x": [[(1246,585),(1246,635),(1278,648),(1310,652)],[(1492,555),(1492,608),(1470,650),(1440,660)]],
 "Geld3x": [[(930, 450), (943, 434), (972, 433), (1074, 446), (1082, 457), (1082, 493), (1108, 501), (1113, 526), (1157, 550), (1159, 600), (1055, 642), (1030, 645), (992, 621), (968, 632), (858, 606), (854, 597), (856, 555), (866, 546), (896, 545), (896, 511), (909, 503), (932, 498), (930, 450)]],
}
def lade(b): return Image.open(Q + b + ".webp").convert("RGB")
def zelle(rgb, a):
    im = Image.fromarray(np.dstack([rgb, a]).astype("uint8"), "RGBA"); im = im.crop(im.getchannel("A").getbbox())
    f = 244 / max(im.size); im = im.convert("RGBa").resize((round(im.width * f), round(im.height * f)), Image.LANCZOS).convert("RGBA")
    z = Image.new("RGBA", (256, 256)); z.paste(im, ((256 - im.width) // 2, (256 - im.height) // 2)); return z
def aussen(sperre):
    lab, _ = nd.label(~sperre); rand = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1]); rand.discard(0); return np.isin(lab, list(rand))
def groesste(m):
    if not m.any(): print("leer!"); return ~m
    lab, n = nd.label(m); return lab == 1 + np.argmax(nd.sum(m, lab, range(1, n + 1)))
def sticker(name):
    b, *k = W[name]; g = np.asarray(lade(b).crop(k)).astype(int)
    hell = g.min(2) > SCHWELLE.get(name, 200)
    if name == "SuperBall":  # Leuchten ueber dem Rand: Kreis
        y, x = np.mgrid[:g.shape[0], :g.shape[1]]; m = (x - KREIS[0] + k[0]) ** 2 + (y - KREIS[1] + k[1]) ** 2 < KREIS[2] ** 2; r = g.copy()
        return zelle(r, np.clip(nd.gaussian_filter(m.astype(float), .8) * 255, 0, 255))
    if name in BRUECKE:
        t = Image.new("L", (k[2] - k[0], k[3] - k[1])); d = ImageDraw.Draw(t)
        for l in BRUECKE[name]: (d.polygon([(x - k[0], y - k[1]) for x, y in l], fill=255) if l[0] == l[-1] else 0); d.line([(x - k[0], y - k[1]) for x, y in l], fill=255, width=5, joint="curve")
        hell = hell | (np.asarray(t) > 0)
    m = ~aussen(hell | (g.max(2) < DUNKEL.get(name, 60))); m = nd.binary_opening(m, iterations=OEFFNEN.get(name, 4)); m = nd.binary_fill_holes(groesste(m)) if name not in LOCH else groesste(m)
    m = nd.binary_erosion(m, iterations=1)
    rand = m & ~nd.binary_erosion(m, iterations=3); r = g.copy(); r[rand & (g.min(2) > 120)] = 255; r[~m] = 255
    return zelle(r, np.clip(nd.gaussian_filter(m.astype(float), .8) * 255, 0, 255))
KREIS = (997, 759, 109)
SCHWELLE, OEFFNEN, DUNKEL, LOCH = {}, {}, {}, set()
def dunkel(b, k, o, loch=None):  # Icons mit schwarzer Kontur (Tasche, Geschenk)
    g = np.asarray(lade(b).crop(k)).astype(int); m = ~aussen(g.max(2) < 70); m = groesste(nd.binary_opening(m, iterations=o)); m = nd.binary_fill_holes(m)
    if loch:
        lab, _ = nd.label(~(g.max(2) < 70)); m &= lab != lab[loch[1], loch[0]]
    r = g.copy(); r[~m] = 0
    return zelle(r, np.clip(nd.gaussian_filter(m.astype(float), .8) * 255, 0, 255))
def lila(z):  # blaue Hantel umgefaerbt: im Original laufen Blitze ueber die Kontur
    h, sa, va = z.convert("RGB").convert("HSV").split(); h = h.point(lambda x: (x + 42) % 256); o = Image.merge("HSV", (h, sa, va)).convert("RGBA"); o.putalpha(z.getchannel("A")); return o
def funke():
    im = Image.new("RGBA", (1024, 1024)); d = ImageDraw.Draw(im)
    def st(r, c, f): d.polygon([(512 + (r if i % 2 == 0 else r * f) * np.sin(i * np.pi / 4), 512 - (r if i % 2 == 0 else r * f) * np.cos(i * np.pi / 4)) for i in range(8)], fill=c)
    st(500, (255, 150, 20, 255), .30); st(400, (255, 226, 70, 255), .29); st(270, (255, 255, 240, 255), .30); return im.resize((256, 256), Image.LANCZOS)
def band():  # 512 x 160, weiss/grau zum Einfaerben
    s = 4; im = Image.new("RGBA", (512 * s, 160 * s)); d = ImageDraw.Draw(im); P = lambda l: [(x * s, y * s) for x, y in l]
    def form(p, c, w=7):
        d.polygon(P(p), fill=c); d.line(P(p + [p[0], p[1]]), fill=(20, 16, 36, 255), width=w * s, joint="curve")
    def bogen(y, x0, x1): return [(x, y + 16 * ((x - 256) / 200) ** 2) for x in np.linspace(x0, x1, 30)]
    for sx in (1, -1):
        X = lambda x: 256 + sx * (x - 256)
        form([(X(100), 58), (X(8), 74), (X(38), 108), (X(20), 148), (X(108), 136)], (188, 188, 188, 255)); form([(X(66), 112), (X(106), 132), (X(106), 108)], (90, 90, 90, 255))
    form(bogen(10, 62, 450) + bogen(94, 62, 450)[::-1], (236, 236, 236, 255)); d.line(P(bogen(19, 72, 440)), fill=(255, 255, 255, 255), width=7 * s)
    return im.resize((512, 160), Image.LANCZOS)
if __name__ == "__main__":
    n = list(W); z = [sticker(x) for x in n] + [dunkel("glueck", (135, 0, 272, 142), 5, (66, 32)), dunkel("glueck", (1070, 40, 1155, 124), 2), funke()]
    i = n.index("Hantel1"); n.insert(i + 1, "Hantel2"); z.insert(i + 1, lila(z[i])); n += ["Tasche", "Geschenk2", "Funke"]
    for a in (0, 1):
        im = Image.new("RGBA", (1024, 1024))
        for i, x in enumerate(z[a * 16:a * 16 + 16]): im.paste(x, (i % 4 * 256, i // 4 * 256))
        if a: im.paste(band(), (0, 768))
        im.save(f"atlas{5 + a}.png")
    v = Image.new("RGB", (2048, 1024), (200, 40, 160)); 
    for a in (0, 1): x = Image.open(f"atlas{5 + a}.png"); v.paste(x, (a * 1024, 0), x)
    v.save("atlas56_vorschau.jpg", quality=88); print(n)
