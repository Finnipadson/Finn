"""Uebersicht der Tiefsee-Pets: Vorlage oben, Modell unten, Prozent je Ansicht. Aufruf im Ordner Pets."""
from PIL import Image, ImageDraw, ImageFont
N = [("Leuchtkrabbe", "Leucht-Krabbe", (92, 89, 93)), ("Stachelkugelfisch", "Stachel-Kugelfisch", (96, 96, 96)), ("Korallenschildkroete", "Korallen-Schildkröte", (93, 92, 93)), ("Riesenaal", "Riesenaal", (93, 91, 91)), ("Seedrache", "Stachel-Seedrache", (92, 94, 95)), ("Panzerhai", "Panzerhai", (96, 94, 96)), ("Krake", "Krake (Boss)", (91, 90, 92))]
f = lambda s: ImageFont.truetype("arialbd.ttf", s); W, H = 1240, 500; o = Image.new("RGB", (W * 2, H * 4), (250, 250, 252)); d = ImageDraw.Draw(o)
for i, (n, t, p) in enumerate(N):
    x, y = i % 2 * W, i // 2 * H; d.text((x + 16, y + 8), t, (30, 30, 40), f(30)); d.text((x + 400, y + 14), f"vorne {p[0]} %   hinten {p[1]} %   Seite {p[2]} %", (90, 60, 20), f(24))
    a = Image.open(f"{n}/Renders/vergleich.png").convert("RGB"); a.thumbnail((830, 440)); o.paste(a, (x + 10, y + 52)); h = Image.open(f"{n}/Renders/hero.png").convert("RGB"); h.thumbnail((380, 440)); o.paste(h, (x + 850, y + 52))
o.save("tiefsee_uebersicht.png")
