"""Bubble Safari: gemalte Seiten der Welten 7-12 (Vulkan, Gruselwald, Gewitter, Tiefsee, Ruinen, Void), Welt-z 6660..12660, hier z = Welt-z - 6660.
Werkzeuge + Bildaufbau aus welten_seiten.py. Der Anfang spiegelt die letzten 60 Einheiten der Kristallhoehle und blendet darueber.
Ausgabe neue_welten/{l,r}_NN.png (je 200 lang), tropfen.txt, seiten_*.png (Uebersicht), ende.png"""
import os, sys
import numpy as np
from PIL import Image
ORT = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(ORT, "neue_welten")
src = open(os.path.join(ORT, "welten_seiten.py"), encoding="utf8").read().replace("LEN, HOCH = 6660, 81", "LEN, HOCH = 6000, 81")
exec(compile(src.split('if __name__ == "__main__":')[0].replace('"welten_seiten")', '"neue_welten")'), "welten_seiten", "exec"))
def fall(s, z, k, br, aura, farben):                                         # Fall ueber eine Stufe: Rand, Mitte, Streifen, Gischt
    p = pal(farben); w, a, b, n = s.fen(z, 27 * k + 13.5, br + 7, 13.6); a = a + n * .6
    m = np.abs(a) < br + 2.4; w[m] = w[m] * .5 + c(aura) * .5; w[np.abs(a) < br] = p[0]; w[np.abs(a) < br - 1.2] = p[1]
    w[(np.abs(a) < br - .6) & (np.floor(a * 1.6 + 50) % 3 == 0) & (np.sin(b * .8 + np.floor(a * 1.6) * 2.1) > .1)] = p[2]
    u = b + 13.5 - (3 if k else 0); w[(np.abs(a) < br + 2.4 - u * .6) & (u < 3)] = p[3]
def risse(s, a, b, gr, seed, breit, glut, kern, wo=-.2, verz=5):             # leuchtende Risse in Flecken
    e, w, l = s.zellen(a, b, gr, seed, verz, 1.3); q = s.q; g = s.g30[q] + s.g12[q] * .3 > wo
    s.male((e < breit * 2.2) & g, glut, .45); s.male((e < breit) & g, glut); s.male((e < breit * .45) & g, kern)
def fenster(s, z, y, br, h, rand, licht):                                    # Spitzbogenfenster mit Kreuz
    w, a, b, _ = s.fen(z, y + h / 2, br + 2, h / 2 + 2); b = b + h / 2; f = np.minimum(br, (h - b) * .9)
    w[(np.abs(a) < f + 1) & (b > -1) & (b < h + 1)] = c(rand); m = (np.abs(a) < f) & (b > 0); w[m] = c(licht); w[m & (b < h * .35)] = c(licht) * .8
    w[m & ((np.abs(a) < .4) | (np.abs(b - h * .5) < .4))] = c(rand)
def gesicht(s, z, y, g, licht, kern):                                        # boeses Kuerbis-/Baumgesicht
    for q in (-1, 1):
        w, a, b, _ = s.fen(z + q * g * .5, y + g * .45, g * .5, g * .5); a = a * q; m = (np.abs(a) < g * .3) & (b < a * .7 + g * .12) & (b > -g * .16); w[m] = c(licht); w[m & (b < -g * .02)] = c(kern)
    w, a, b, _ = s.fen(z, y - g * .3, g, g * .5); u = b - np.abs(a) * .35 + g * .1; m = (np.abs(a) < g * .8) & (np.abs(u) < g * .2 + np.where(np.floor(a / g * 5 + 50) % 2 == 0, .0, g * .1)); w[m] = c(licht); w[m & (np.abs(u) < g * .1)] = c(kern)
def banner(s, z, y, stoff, rand, bild_, farbe):
    for i in range(16):
        e = 4 if i < 13 else 4 - (i - 12) * 1.2
        s.rechteck(z - e - .5, z + e + .5, y - i - 1, y - i, rand); s.rechteck(z - e + .3, z + e - .3, y - i - 1, y - i, stoff)
    s.rechteck(z - 5.5, z + 5.5, y, y + 1, rand); s.bitmap(z - 3, y - 11.5, bild_, {"x": farbe}, 1)
BLITZ = ["..xxx.", ".xxx..", ".xxxx.", "xxxxx.", "..xxx.", "..xx..", ".xx...", ".x...."]
SONNE = ["x..x.x", ".xxxx.", "xx..xx", "xx..xx", ".xxxx.", "x.x..x"]
AUGE = ["..xxxxx...", ".xx...xx..", "xx..xx.xxx", ".xx.xx.xx.", "..xxxxx...", "...x..x...", "..xx...xx.", "..x.....xx"]
ANKH = ["..xx..", ".x..x.", ".x..x.", "..xx..", "xxxxxx", "..xx..", "..xx..", "..xx.."]
KAEFER = ["x...xx...x", "xx.xxxx.xx", ".xxxxxxxx.", "xxx.xx.xxx", ".xxxxxxxx.", "x.xxxxxx.x", "x..xxxx..x"]
SCHAEDEL = [".xxxxxx.", "xxxxxxxx", "x..xx..x", "x..xx..x", "xxx..xxx", ".xxxxxx.", ".x.xx.x."]
KNOCHEN = ["xx......xx", "xxxxxxxxxx", "xx......xx"]
ANKER = ["...xx...", "..x..x..", "...xx...", ".xxxxxx.", "...xx...", "x..xx..x", "xx.xx.xx", ".xxxxxx."]

# ================= 7 VULKAN =================
def vulkan1(s, S):                                                           # Basalt mit glimmenden Rissen
    e, w, l = s.zellen(-40, 560, 8, S + 1, 3, .8); q = s.q
    s.male(s.m, s.ton(pal("2a242c 362e38 433944 51454f"), w * 1.5 - .8)); s.male(l > 1.8, np.clip(s.bild[q] * 1.18, 0, 255)); s.male(l < -2, s.bild[q] * .8); s.male(e < .8, "17131a")
    risse(s, -40, 560, 21, S + 2, 1.1, "ff5a14", "ffd24a", .02)
    for k, z in s.orte(20, 520, 60): s.kristall(z, s.boden(k), s.R.uniform(5, 10), 3, .15, "2a0a12 c81e2e ff5050 ffd0c0"); s.kristall(z + 3, s.boden(k), 4.5, 2.4, .4, "2a0a12 c81e2e ff5050 ffd0c0")
    for k, z in s.orte(40, 520, 95): s.bitmap(z, s.boden(k) + s.R.uniform(9, 14), SCHAEDEL if k % 2 else KNOCHEN, {"x": "d8c4a4"}, 1)
    KOPF(s, "1d181f", 2); FUSS(s, s.ton(pal("ff7a1c ffa62a c8360e")), 1.2)
def vulkan2(s, S):                                                           # Lavafestung: Mauer, Lavafaelle, gluehende Tore
    s.bloecke(380, 1010, "332b35 3e3440 2a232c 4a3e4a", 6.75, 11, "120e14", S + 3); q = s.q; fy = hl[q]
    s.male((np.abs(fy - 20.2) < 1.2), "1a1318"); s.male((np.abs(fy - 20.2) < .7) & (s.g12[q] > -.55), "ff7a1c"); s.male((np.abs(fy - 20.2) < .3) & (s.g12[q] > -.2), "ffe27a")
    risse(s, 380, 1010, 26, S + 4, .9, "ff5a14", "ffd24a", .25)
    for z in ((505, 640, 775, 905) if s.n else (450, 575, 710, 845)):
        for k in range(3): fall(s, z + (k - 1) * 3, k, 6.4 - k * .9, "ff4a10", "ff5a10 ff9418 ffe060 fff2a0")
    for k, z in s.orte(470, 960, 80):
        s.hoehle(z, s.boden(k), 5, 7, "a82a0c ff6a14 ffb02c ffe27a", "120e14")
        for d in (-2.5, 0, 2.5): s.rechteck(z + d - .35, z + d + .35, s.boden(k), s.boden(k) + 7, "120e14")
    s.sek(380, 1010); KOPF(s, "1d181f", 1.6); FUSS(s, s.ton(pal("ff7a1c ffa62a c8360e")), 1.8)
# ================= 8 GRUSELWALD =================
def grusel1(s, S):                                                           # Friedhofsmauer mit Fenstern
    s.bloecke(900, 1510, "3a3448 453e54 312b3e 4e475e", 5.4, 10, "1a1624", S + 1); q = s.q
    s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .3, s.ton(pal("3d4a2a 4a5a30 5a6e38")))
    for k, z in s.orte(950, 1480, 34): s.wurzel(z, 27 * k + 27, s.R.uniform(10, 24), 1.2, "4a3426", "17100e", zweige=3)
    for k, z in s.orte(960, 1480, 62):
        if s.R.random() < .6: fenster(s, z, s.boden(k) + 7, 2.8, 9, "17121e", "8cff5a")
        else: s.bitmap(z, s.boden(k) + 9, SCHAEDEL, {"x": "c8c0b0"}, .9)
    for k, z in s.orte(980, 1470, 110): s.hoehle(z, s.boden(k), 4.6, 7, "15101c 0c0812", "5e566e", augen="8cff5a")
    s.sek(900, 1510); KOPF(s, s.ton(pal("3d4a2a 4a5a30")), 2.4); FUSS(s, "2a2233", 1.6)
def grusel2(s, S):                                                           # Geisterholz: Rinde, Gesichter, Leuchtpilze
    q = s.sek(1330, 2010); u = zz[q] + s.g30[q] * 7 + s.g12[q] * 2.5; k_ = np.floor(u / 4.2); f = u / 4.2 - k_; t = np.modf(np.abs(np.sin(k_ * 91.7) * 4375.5))[0]
    s.male(s.m, pal("3a2a34 46323c 302230 523c44")[(t * 3.99).astype(int)]); s.male(f < .16, "160e18"); s.male((f > .16) & (f < .34), np.clip(s.bild[q] * 1.25, 0, 255)); s.male(np.sin(yy[q] * .9 + t * 30 + s.g5[q] * 2) > .93, "1e1420", .8)
    s.male(s.g30[q] * .8 + s.g5[q] * .5 > .5, s.ton(pal("37482c 44592f 567038")))
    for k, z in s.orte(1420, 1960, 74): gesicht(s, z, s.boden(k) + 13, 7.5, "6ef03c", "e6ffb0")
    for k, z in s.orte(1370, 1980, 22):
        for d in range(s.R.integers(1, 4)): s.konsole(z + (d % 2) * 4, s.boden(k) + s.R.uniform(3, 7) + d * 4, s.R.uniform(1.8, 3.4), "14301a 3fd048 a0ff7a")
    for k, z in s.orte(1380, 1980, 48): s.ranke(z, 27 * k + 27, s.R.uniform(8, 20), "2a3820 44592f 567038")
    s.sek(1330, 2010); KOPF(s, "231722", 1.8); FUSS(s, s.ton(pal("37482c 44592f")), 1.8)
# ================= 9 GEWITTERBERGE =================
BLAU = "14204a 2a7cff 7cc4ff ffffff"
def gewitter1(s, S):                                                         # nasser Fels, Wasserfaelle, Kristalle
    s.schichten(1900, 2530, "3a4668 46547a 303a58 52628a 3e4c72", 6.2, 8, "1c2440", S + 1, neig=.12); q = s.q
    s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .55, s.ton(pal("3c5a4a 4a6e54")))
    for k, z in s.orte(1970, 2480, 44):
        for d in (-1, 0, 1): s.kristall(z + d * 2.8, s.boden(k) + s.R.uniform(0, 3) * abs(d), s.R.uniform(6, 13) - abs(d) * 3, 3, d * .25, BLAU)
    for z in ((2080, 2260, 2430) if s.n else (2010, 2170, 2350)):
        for k in range(3): fall(s, z + (k - 1) * 4, k, 5 - k * .7, "5a8ae0", "5a9cf0 8cc4ff e0f2ff ffffff")
    for k, z in s.orte(2000, 2480, 120): s.wurzel(z, 27 * k + 27, 18, .55, "fff2a0", "e0a010", zweige=2, unruh=1.7)
    s.sek(1900, 2530); KOPF(s, "6a7ca8", 1.2); FUSS(s, "26304e", 1.6)
def gewitter2(s, S):                                                         # Sturmfestung: Blitzadern und Banner
    s.bloecke(2330, 3010, "3c4562 48526f 323a54 545f7e", 6.75, 13, "171c30", S + 3); q = s.q; fy = hl[q]
    s.male((fy > 19) & (fy < 24), "222a4a"); s.male((np.abs(fy - 18.8) < .5) | (np.abs(fy - 24.2) < .5), "ffc828")
    s.male((np.abs(fy - 21.5 - (np.abs((zz[q] / 5) % 2 - 1) * 3 - 1.5)) < .6), "ffe45a")
    for k, z in s.orte(2440, 2960, 52): s.wurzel(z, s.boden(k) + 15, 13, .6, "fff2a0", "f0a818", zweige=2, unruh=1.8)
    for k, z in s.orte(2440, 2960, 88): banner(s, z, s.boden(k) + 18, "24327a", "ffc828", BLITZ, "ffe45a")
    for k, z in s.orte(2460, 2960, 70): s.kristall(z, s.boden(k), s.R.uniform(6, 10), 3.4, .1, BLAU)
    s.sek(2330, 3010); FUSS(s, "26304e", 1.2)
# ================= 10 TIEFSEE =================
def koralle(s, z, y, g, p):
    for d in (-1, 0, 1): s.wurzel(z + d * 1.4, y, g * (1 - abs(d) * .25), 1.0, p.split()[1], p.split()[0], zweige=3, richt=1, unruh=1.1)
KOR = ["5a1040 ff4fa0", "0a4a5a 2ee6e0", "3a1470 a85cff", "6a1c14 ff7a4a"]
def tiefsee1(s, S):                                                          # Riff
    e, w, l = s.zellen(2900, 3520, 10, S + 1, 4, 1.2); q = s.q
    s.male(s.m, s.ton(pal("123a68 184a7e 1f5c92 2a70a6"), w * 1.5 - .8 - (27 - hl[q]) * .01)); s.male(l > 2.4, np.clip(s.bild[q] * 1.2, 0, 255)); s.male(e < .9, "0a2244")
    s.male(np.abs(np.sin(zz[q] * .22 + s.g30[q] * 6) + np.sin(yy[q] * .35 + s.g12[q] * 4)) < .1, "4aa4d0", .4)
    for k, z in s.orte(2950, 3490, 14): s.wurzel(z, s.boden(k), s.R.uniform(8, 20), .8, "2f9c4e", "0c3a30", zweige=0, richt=1, unruh=.7)
    for k, z in s.orte(2950, 3490, 17): koralle(s, z, s.boden(k), s.R.uniform(6, 11), KOR[s.R.integers(4)])
    for k, z in s.orte(2960, 3480, 40): s.konsole(z, s.boden(k) + s.R.uniform(9, 19), s.R.uniform(2.4, 4), "0a4a5a 1fc4c8 b0fff6")
    for k, z in s.orte(2980, 3470, 105): s.hoehle(z, s.boden(k) + 4, 5.5, 6, "071a36 04102a", "2f7cb0", augen="ffd84a")
    s.sek(2900, 3520); FUSS(s, s.ton(pal("8a8a72 a0a084")), 1.4)
def tiefsee2(s, S):                                                          # versunkene Stadt mit Bullaugen und Ankern
    s.bloecke(3330, 4010, "1d4468 255478 163654 2f6488", 6.75, 13, "081c38", S + 3); q = s.q; fy = hl[q]
    s.male((fy > 18.4) & (fy < 23.6), "0e2c4e"); s.male((np.abs(fy - 18.2) < .5) | (np.abs(fy - 23.8) < .5), "2ee6e0"); s.male((np.abs(fy - 21 - np.sin(zz[q] * .5) * 1.5) < .5), "7cf6ff")
    s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .4, s.ton(pal("1c6a52 24805e 34986c")))
    for k, z in s.orte(3440, 3960, 60):
        y = s.boden(k) + 9
        if s.R.random() < .55: s.scheibe(z, y, 5, ((1.1, "081c38"), (1, "c8922c"), (.8, "6a4a14"), (.72, "1fa0c8"), (.5, "6ce8f4"), (.25, "e0ffff")))
        else: s.bitmap(z, s.boden(k) + 4, ANKER, {"x": "a8b4bc"}, 1.3)
    for k, z in s.orte(3400, 3970, 24): koralle(s, z, s.boden(k), s.R.uniform(5, 9), KOR[s.R.integers(4)])
    for k, z in s.orte(3400, 3970, 21): s.ranke(z, 27 * k + 27, s.R.uniform(6, 18), "14503c 24805e 34a06c")
    s.sek(3330, 4010); FUSS(s, s.ton(pal("8a8a72 a0a084")), 1.6)
# ================= 11 RUINEN =================
def ruinen1(s, S):                                                           # Sandsteinmauer mit goldenen Zeichen
    s.bloecke(3900, 4530, "a8602c b86c34 985426 c67a3e", 6.75, 13, "4e2410", S + 1); q = s.q; fy = hl[q]
    s.male((fy > 18.4) & (fy < 24), "7a3c18"); s.male((np.abs(fy - 18.2) < .5) | (np.abs(fy - 24.2) < .5), "ffb52a")
    for k in range(3):
        for z in np.arange(3965, 4500, 8): s.rune(z, 27 * k + 19.1, .85, "ffc83c")
    for k, z in s.orte(3980, 4500, 58): s.bitmap(z - 5, s.boden(k) + 5, [AUGE, ANKH, KAEFER][s.R.integers(3)], {"x": "ffd24a"}, 1.1)
    for k, z in s.orte(3980, 4500, 76): s.wurzel(z, 27 * k + 27, s.R.uniform(9, 20), .8, "5a2a12", "4e2410", zweige=2, unruh=1.5)
    s.sek(3900, 4530); FUSS(s, s.ton(pal("d8924a e4a45c")), 3)
def ruinen2(s, S):                                                           # verwuestete Tempelwand: Tore mit Feuer, Banner, Durchbrueche
    s.bloecke(4330, 5010, "8c4a26 9c562c 7c3f20 ac6434", 6.75, 11, "3a180c", S + 3); q = s.q
    d = s.g30[q] * .8 + s.g12[q] * .5; s.male(d > .52, s.ton(pal("5e2c18 6e361e 7e4226"))); s.male((d > .47) & (d < .52), "2e1208")
    for k in range(3):                                                       # Tor, Banner, Zeichen im Wechsel, damit nichts uebereinander liegt
        for i, z in enumerate(np.arange(4410 + k * 13, 4975, 34)):
            z = z + s.R.uniform(-4, 4); y = s.boden(k); art = (i + k) % 4
            if art == 0:
                s.rechteck(z - 7, z + 7, y, y + 18, "3a180c"); s.rechteck(z - 6, z + 6, y, y + 17, "c67a3e"); s.rechteck(z - 4, z + 4, y, y + 14, "2a0e08"); s.hoehle(z, y + 2, 3.6, 8, "8a2408 e85a10 ffa828 ffe682", "2a0e08"); s.rechteck(z - 6, z + 6, y + 15, y + 16, "ffb52a")
            elif art == 2: banner(s, z, y + 20, "28243e", "c8862a", SONNE, "ffc83c")
            else: s.bitmap(z - 6, y + 7, KAEFER if art == 1 else AUGE, {"x": "ffc23a"}, 1.3)
    s.sek(4330, 5010); FUSS(s, s.ton(pal("c87c3c d8924a")), 3.4); KOPF(s, "6e361e", 1.4)
# ================= 12 VOID =================
def void1(s, S):                                                             # schwarzer Stein mit violetten Adern
    s.bloecke(4900, 5530, "231a36 2d2244 1a1329 382a54", 9, 9, "0c0716", S + 1); q = s.q
    risse(s, 4900, 5530, 24, S + 2, 1.0, "a02cff", "f0c8ff", .08)
    for k, z in s.orte(4960, 5500, 44):
        for d in (-1, 0, 1): s.kristall(z + d * 2.8, s.boden(k), s.R.uniform(6, 13) - abs(d) * 3, 3, d * .24, "14082a 8a2cf0 c47cff ffffff")
    for k, z in s.orte(4980, 5490, 72):
        y = s.boden(k) + 9
        for r, f in ((5, "0c0716"), (4.4, "a02cff"), (3.6, "140c22"), (2.2, "a02cff"), (1.4, "f4dcff")): s.rechteck(z - r, z + r, y - r, y + r, f)
def void2(s, S):                                                             # Wand zerbricht: Bloecke vor Sternenraum
    q = s.sek(5330, 6000); n = s.g90[q] * .5 + s.g30[q] * .8 + s.g12[q] * .3
    s.male(s.m, s.ton(pal("0a0518 120828 1c0c3c 2c1258 44187c"), n)); s.male(n > .75, "7a28c8", .6); s.male(s.korn[q] > .985, "ffffff"); s.male(s.korn[q] < -.988, "d08aff")
    for k, z in s.orte(5430, 5960, 110): s.scheibe(z, s.boden(k) + 11, 9, ((1, "7a28c8"), (.86, "c060ff"), (.7, "f4c8ff"), (.58, "3a1070"), (.48, "05020c")), None)
    t = np.random.default_rng(S + 7).uniform(0, 1, (20, 900)); i, j = np.floor(yy[q] / 6.75).astype(int), np.floor((zz[q] - 5200) / 6.75).astype(int); w = t[i, j]
    fest = w > .08 + .5 * np.clip((zz[q] - 5400) / 420, 0, 1) - .22 * (hl[q] < 7); fz, fy = (zz[q] - 5200) % 6.75, yy[q] % 6.75
    s.male(fest, pal("2d2244 231a36 382a54 1f1730")[(w * 37 % 4).astype(int)]); s.male(fest & ((fz < .6) | (fy < .6)), "8a2cf0"); s.male(fest & (fy > 5.9), "54407c")
    for k, z in s.orte(5400, 5980, 40): s.kristall(z, s.boden(k), s.R.uniform(7, 13), 3.4, s.R.uniform(-.2, .2), "14082a 8a2cf0 c47cff ffffff")
DESIGNS = [(0, vulkan1, 0), (460, vulkan2, 110), (960, grusel1, 100), (1420, grusel2, 120), (1960, gewitter1, 100), (2420, gewitter2, 120), (2960, tiefsee1, 100), (3420, tiefsee2, 120), (3960, ruinen1, 100), (4420, ruinen2, 120), (4960, void1, 100), (5420, void2, 130)]
DECKE = [(0, "2c2530 3a313c 4a3e48"), (460, "2c2530 3a313c e0601c 463a44"), (960, "38442a 46542e 333a30"), (1420, "2f3a28 3e4e2c 4a5e34"), (1960, "3a4a5c 465a68 4a6a5c"), (2420, "3e4866 4a5676 343c56"), (2960, "2a7a86 1f6a7c 3a909a"), (3420, "1f5c74 2a7a7a 184a64"),
    (3960, "c8803e d8924a b8702f"), (4420, "a8622e b8703a 985426"), (4960, "2a2040 35284f 1f1730"), (5420, "2a2040 7a2cc8 35284f 1f1730")]
SCHLUSS = DECKE[-1][1]
_decken = decken
def ende():                                                                  # Schlucht-Ende: schwarzes Loch in gebrochenem Tor
    e = Seite(6); e.bloecke(0, 200, "231a36 2d2244 1a1329 382a54", 9, 9, "0c0716", 9); w, a, b, n = e.fen(50, 42, 54, 46); d = np.hypot(a, b * 1.15) + n * 1.2; t = np.arctan2(b, a)
    for r, f in ((38, "0c0716"), (36.5, "a02cff"), (35.4, "f0c8ff"), (34.6, "140828")): w[d < r] = c(f)
    sp = np.sin(t * 3 + d * .42); m = d < 34; w[m & (sp > .1)] = c("3a1070"); w[m & (sp > .5)] = c("7a28c8"); w[m & (sp > .8) & (d < 30)] = c("d070ff"); w[m & (e.korn[:w.shape[0], :w.shape[1]] > .97)] = c("ffffff")
    for r, f in ((16, "ff9ae8"), (14.6, "fff0ff"), (13.2, "7a28c8"), (12, "05020c")): w[d < r] = c(f)
    for z in (5, 95):
        for y in (8, 40, 62): e.kristall(z, y - 6, 12, 5, 0, "14082a 8a2cf0 c47cff ffffff")
    return e.bild[:, :200]
if __name__ == "__main__":
    os.makedirs(AUS, exist_ok=True); tropfen = []
    for n, name in enumerate("lr"):
        s = Seite(n); alles(s, 5000 + 3000 * n); f = np.zeros((3, L // 20, 3))
        for k in range(3):
            h = s.k3[k] * .8 + s.k5[k] * .6 + s.kk[k] * .14; r = s.kk[k]; o = s.oben[k]
            for von, p in DECKE:
                p = pal(p); t = p[np.clip(np.floor((h + .9) / 1.8 * len(p)), 0, len(p) - 1).astype(int)]; t[r > .975] = np.clip(p[-1] * 1.12, 0, 255); t[r < -.975] = p.min(0) * .78
                a = misch(Z[None] + s.k3[k] * 18 + s.k5[k] * 8, von, 130) if von else 1.; o[:] = o * (1 - a) + t * a
            f[k] = o[28:36, :L // 20 * 20].reshape(8, L // 20, 20, 3).mean((0, 2)); o[:4] *= .86; o[34:36] = np.clip(o[34:36] * 1.06 + 6, 0, 255); o[39:41] *= .9; o[41] *= .78
        tropfen.append(f); zeilen = []; s.bild = np.clip(s.bild, 0, 255); s.oben = np.clip(s.oben, 0, 255)
        for k in (2, 1, 0):
            for t in (s.oben[k], s.bild[(2 - k) * 54:(2 - k) * 54 + 54]): zeilen += [np.repeat(t[:1], 4, 0), t, np.repeat(t[-1:], 4, 0)]
        A = np.concatenate(zeilen)
        alt = np.asarray(Image.open(f"{ORT}/welten_seiten/{name}_33.png").convert("RGB")).astype(float)[::2, ::2]; alt = alt[:, ::-1] if name == "l" else alt
        alt = alt[:, 4:124][:, ::-1]; r = rausch(9, 6, 77 + n, A.shape[0])[:, :120] * 12 + rausch(3, 3, 79 + n, A.shape[0])[:, :120] * 6
        a = np.round(np.clip((Z[:120][None] + r - 30) / 26 + .5, 0, 1) * 7)[..., None] / 7; a[:, :6] = 0; a[:, -6:] = 1; A[:, :120] = alt * (1 - a) + A[:, :120] * a
        pad = np.concatenate([np.repeat(A[:, :1], 4, 1), A, np.repeat(A[:, -1:], 8, 1)], 1)
        for i in range(30):
            t = pad[:, i * 400:i * 400 + 408]; t = t[:, ::-1] if name == "l" else t; im = Image.fromarray(t.astype(np.uint8)); im.resize((im.width * 2, im.height * 2), 0).save(f"{AUS}/{name}_{i:02d}.png")
        if n == 0:
            t = [A[:, z * 2:z * 2 + 2000] for z in range(0, 6000, 1000)]
            for w in (0, 3): Image.fromarray(np.concatenate(t[w:w + 3]).astype(np.uint8)).save(f"{AUS}/seiten_{w // 3 + 1}.png")
    open(f"{AUS}/tropfen.txt", "w").write("|".join(",".join("%02x%02x%02x" % tuple(int(v) for v in q) for q in ((tropfen[0] + tropfen[1]) / 2)[k]) for k in range(3)))
    im = Image.fromarray(np.clip(ende(), 0, 255).astype(np.uint8)); im.resize((1000, 810), 0).save(f"{AUS}/ende.png")
