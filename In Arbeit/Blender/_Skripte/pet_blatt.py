"""Pruefblatt: hero, sheet, score vorne/hinten, score Seite auf einem Bild. python pet_blatt.py <Ordner> -> %TEMP%/blatt.png"""
import sys, os
from PIL import Image
R = os.path.join(sys.argv[1], "Renders"); o = Image.new("RGB", (1500, 1500), "white"); L = lambda n: Image.open(os.path.join(R, n)).convert("RGB")
def put(im, x, y, w, h): im.thumbnail((w, h)); o.paste(im, (x, y))

h = L("hero.png"); W, H = h.size; put(h.crop((W // 8, H // 8, W * 7 // 8, H * 7 // 8)), 0, 0, 720, 720); f = L("face.png"); W, H = f.size; put(f.crop((W // 6, H // 6, W * 5 // 6, H * 5 // 6)).resize((390, 390)), 725, 0, 390, 390)
[put(L(f"det{c}.png"), x, y, 380, 390) for c, x, y in (("B", 1118, 0), ("C", 725, 392), ("D", 1118, 392))]
S = L("score.png"); put(S.resize((900, 900 * S.height // S.width)), 0, 785, 900, 900); S = L("score_side.png"); put(S.resize((590, 590 * S.height // S.width)), 905, 785, 590, 600); S = L("sheet.png"); put(S.resize((590, 590 * S.height // S.width)), 905, 1200, 590, 200); put(L(f"{sys.argv[1]}_top.png"), 905, 1320, 180, 180); o.save(os.path.join(os.environ["TEMP"], "blatt.png"))
