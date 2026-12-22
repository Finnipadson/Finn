"""Baut BubbleSafari/Pets/uebersicht_alle_pets.png aus den hero.png aller 42 Pets."""
import os
from PIL import Image, ImageDraw, ImageFont
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets")
W = [("Wiese", "Wiesenhase Bluetenlamm Blumenigel Loewenzahnfuchs"), ("Pilzwald", "Moosmaus Pilzkroete Pilzhutwaschbaer Moosdachs"),
     ("Sumpf", "Seerosenfrosch Schilfente Moosschildkroete Nebelotter"), ("Wueste", "Fennek Kamel Chamaeleon Wuestenschildkroete"),
     ("Schnee", "Pinguin Schneeeule Polarfuchs Seehund"), ("Kristall", "Kristallmaus Gluehfledermaus Edelsteinschildkroete Kristallechse"),
     ("Wiese +", "Fruehlingseinhorn Bluetenhirsch Rosenpfau"), ("Pilzwald +", "Glimmereule Pilzkoenigbaer Wurzelgeistelch"), ("Sumpf +", "Seerosenkrokodil Irrlichtreiher Nebelschlange"),
     ("Wueste +", "Karakal Panzerskorpion Sphinxkatze"), ("Schnee +", "Schneeleopard Eisrentier Yeti"), ("Kristall +", "Kristallmotte Kristalldrache Kristallwolf")]
S, L = 320, 26
try: F = ImageFont.truetype("arial.ttf", 18); FB = ImageFont.truetype("arialbd.ttf", 22)
except OSError: F = FB = ImageFont.load_default()
out = Image.new("RGB", (110 + 4 * S, len(W) * (S + L)), "white"); d = ImageDraw.Draw(out)
for r, (welt, names) in enumerate(W):
    y = r * (S + L); d.text((8, y + S // 2), welt, fill="black", font=FB)
    for c, n in enumerate(names.split()):
        im = Image.open(os.path.join(P, n, "Renders", "hero.png")).convert("RGB"); im.thumbnail((S, S))
        x = 110 + c * S; out.paste(im, (x + (S - im.width) // 2, y + L + (S - im.height) // 2))
        d.text((x + 8, y + 4), n, fill="black", font=F)
out.save(os.path.join(P, "uebersicht_alle_pets.png")); print(out.size)
