"""Kaufbilder (512) fuer Gluecks-Puster, Schatztruhe und Pass-Geschenke -> UI/kauf/*.png. Aufruf in UI: python kauf_bilder2.py"""
from PIL import Image
A = [Image.open("atlas5.png"), Image.open("atlas6.png")]
N = "PGeld PGlueck PStaerke PRucksack PAuto Trank Trank3 TrankBlau SuperBall Puster1 Puster3 Puster10 Puster25 Geld1x Geld2x Geld3x Geld4x Hantel1 Hantel2 Hantel3 Tasche2 Geschenk2 Funke".split()
def icon(n, g): i = N.index(n); k = i % 16; return A[i // 16].crop((k % 4 * 256, k // 4 * 256, k % 4 * 256 + 256, k // 4 * 256 + 256)).resize((g, g), Image.LANCZOS)
def bild(datei, n, f, schenk=False):
    o = Image.new("RGBA", (512, 512), f + (255,)); s = Image.open("strahlen.png").resize((760, 760)); s.putalpha(s.getchannel("A").point(lambda a: a * 4 // 10)); o.alpha_composite(s.crop((124, 124, 636, 636)))
    g = 340 if schenk else 390; i = icon(n, g); o.alpha_composite(i, ((512 - g) // 2 - (20 if schenk else 0), (512 - g) // 2 - (20 if schenk else 0)))
    if schenk: o.alpha_composite(icon("Geschenk2", 190), (300, 300))
    o.convert("RGB").save(f"kauf/{datei}.png"); return o
L = [("Puster1", "Puster1", (120, 210, 20)), ("Puster3", "Puster3", (20, 176, 70)), ("Puster10", "Puster10", (0, 190, 200)), ("Puster25", "Puster25", (140, 30, 240)), ("GeldTruhe", "Geld4x", (250, 104, 10)),
     ("GeschenkGeld", "PGeld", (16, 160, 50), 1), ("GeschenkGlueck", "PGlueck", (130, 30, 226), 1), ("GeschenkStaerke", "PStaerke", (24, 96, 240), 1), ("GeschenkRucksack", "PRucksack", (244, 112, 20), 1), ("GeschenkAutoTraining", "PAuto", (0, 176, 200), 1)]
v = Image.new("RGB", (1000, 400))
for i, x in enumerate(L): v.paste(bild(*x).convert("RGB").resize((196, 196)), (i % 5 * 200, i // 5 * 200))
v.save("kauf/vorschau2.jpg")
