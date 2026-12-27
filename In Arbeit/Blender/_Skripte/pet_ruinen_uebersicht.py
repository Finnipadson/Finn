"""Uebersicht der Ruinen-Pets: Vorlage oben, Modell unten, Prozent je Ansicht. Aufruf im Ordner Pets."""
from PIL import Image, ImageDraw, ImageFont
N = [("Steinskarabaeus", "Stein-Skarabäus", (95, 95, 96)), ("Tempelaffe", "Tempel-Affe", (92, 91, 94)), ("Mumienschakal", "Mumien-Schakal", (88, 93, 92)), ("Gargoyle", "Gargoyle", (91, 90, 93)), ("Skelettschlachtross", "Skelett-Schlachtross", (91, 90, 91)), ("Steinwaechtertitan", "Steinwächter-Titan", (94, 93, 96)), ("Kettensteinloewe", "Ketten-Steinlöwe (Boss)", (92, 92, 93))]
f = lambda s: ImageFont.truetype("arialbd.ttf", s); W, H = 1240, 500; o = Image.new("RGB", (W * 2, H * 4), (250, 250, 252)); d = ImageDraw.Draw(o)
for i, (n, t, p) in enumerate(N):
    x, y = i % 2 * W, i // 2 * H; d.text((x + 16, y + 8), t, (30, 30, 40), f(30)); d.text((x + 400, y + 14), f"vorne {p[0]} %   hinten {p[1]} %   Seite {p[2]} %", (90, 60, 20), f(24))
    a = Image.open(f"{n}/Renders/vergleich.png").convert("RGB"); a.thumbnail((830, 440)); o.paste(a, (x + 10, y + 52)); h = Image.open(f"{n}/Renders/hero.png").convert("RGB"); h.thumbnail((380, 440)); o.paste(h, (x + 850, y + 52))
o.save("ruinen_uebersicht.png")
