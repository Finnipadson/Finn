"""Uebersicht der Gruselwald-Pets: Vorlage oben, Modell unten, Prozent je Ansicht. Aufruf im Ordner Pets."""
from PIL import Image, ImageDraw, ImageFont
N = [("Kuerbisfledermaus", "Kürbis-Fledermaus", (91, 92, 90)), ("Laternenratte", "Laternen-Ratte", (89, 88, 93)), ("Geistereule", "Geister-Eule", (90, 90, 90)), ("Schattenwolf", "Schattenwolf", (83, 86, 90)), ("Fluchbaumbaer", "Fluch-Baumbär", (92, 92, 93)), ("Geisterpferd", "Geisterpferd", (86, 89, 91)), ("Skeletthirsch", "Skelett-Hirsch (Boss)", (89, 89, 91))]
f = lambda s: ImageFont.truetype("arialbd.ttf", s); W, H = 1240, 500; o = Image.new("RGB", (W * 2, H * 4), (250, 250, 252)); d = ImageDraw.Draw(o)
for i, (n, t, p) in enumerate(N):
    x, y = i % 2 * W, i // 2 * H; d.text((x + 16, y + 8), t, (30, 30, 40), f(30)); d.text((x + 400, y + 14), f"vorne {p[0]} %   hinten {p[1]} %   Seite {p[2]} %", (90, 60, 20), f(24))
    a = Image.open(f"{n}/Renders/vergleich.png").convert("RGB"); a.thumbnail((830, 440)); o.paste(a, (x + 10, y + 52)); h = Image.open(f"{n}/Renders/hero.png").convert("RGB"); h.thumbnail((380, 440)); o.paste(h, (x + 850, y + 52))
o.save("gruselwald_uebersicht.png")
