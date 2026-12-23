"""Differenzbilder gross: python pet_diff.py <Ordner> -> %TEMP%/diff.png (vorne | hinten | Seite: Vorlage, Modell, Unterschied; rot fehlt, blau zu viel)"""
import sys, os
from PIL import Image
R = os.path.join(sys.argv[1], "Renders"); a, b = [Image.open(os.path.join(R, n)).convert("RGB") for n in ("score.png", "score_side.png")]; k = 3; I = [a.resize((a.width * k, a.height * k)), b.resize((b.width * k, b.height * k))]
o = Image.new("RGB", (max(i.width for i in I), sum(i.height for i in I)), "white"); o.paste(I[0], (0, 0)); o.paste(I[1], (0, I[0].height)); o.save(os.path.join(os.environ["TEMP"], "diff.png"))
