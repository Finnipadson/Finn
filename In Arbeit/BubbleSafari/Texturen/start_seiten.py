"""Bubble Safari: gemalte Waende rund um den Startplatz, gleicher Stil wie die Blumenwiese (Werkzeuge aus welten_seiten.py).
Je Stufe k ein durchgehender Streifen u = 0..880+96k, von innen gesehen links -> rechts: vorn (x<0) 100, Seite 190+32k, hinten 300+32k, Seite 190+32k, vorn (x>0) 100.
Ausgabe start_seiten/s_0..5.png (Aufbau wie welten_seiten: 200 Laenge + 2 Rand, 204 x 168), tropfen.txt, uebersicht.png"""
import os
import numpy as np
from PIL import Image
import welten_seiten as W
from welten_seiten import Seite, pal, c, FUSS, GRUEN, BLUETEN
AUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "start_seiten")
ENDE = 1110
def ecken(k): d = 32 * k; return 100, 290 + d, 590 + 2 * d, 780 + 3 * d, 880 + 3 * d    # u der Ecken je Stufe
def frei(k, u, r=9): return all(abs(u - e) > r for e in ecken(k)) and u < ecken(k)[4] and not (k == 0 and abs(u - 118) < 12)   # nicht in Ecken / am Wasserfall
def pfote(s, u, y, r):                                                       # Stein mit Pfotenabdruck
    s.stein(u, y, r * 1.12, r, "4a3626 9a9184 b8afa0 d6cfc2"); w, a, b, _ = s.fen(u, y, r + 1, r + 1); a, b = a / r, b / r
    m = np.hypot(a / .4, (b + .28) / .3) < 1
    for x, h in ((-.5, .1), (-.18, .42), (.18, .42), (.5, .1)): m |= np.hypot((a - x) / .15, (b - h) / .2) < 1
    w[m] = c("5d4a3a"); w[m & np.roll(~m, 1, 0)] = c("443427")
def start(s, S):
    s.schichten(0, ENDE, "8f5a33 74452a 9b6a3e 7d4b2b a87547", 6.6, 6, "5e371d", S)
    q = s.sek(300, 620); s.male(s.g30[q] > .1, s.bild[q] * [1.06, 1.0, .88])
    for k, u in s.orte(6, ENDE - 10, 26): 
        if frei(k, u, 5): s.stein(u, s.boden(k) + s.R.uniform(4, 20), *(s.R.uniform(1.4, 3.4) * np.array([1.25, .9])), "4a3626 8b8276 a89f92 cfc8bb")
    for k, u in s.orte(10, ENDE - 10, 46):
        if frei(k, u, 5): s.wurzel(u, 27 * k + 27, s.R.uniform(7, 15), .7, "c08a54", "4f2f1a")
    for k, u in s.orte(4, ENDE - 6, 13):
        for d in range(s.R.integers(1, 4)): s.ranke(u + d * 1.7, 27 * k + 27, s.R.uniform(4, 15), GRUEN, BLUETEN)
    for k, u in s.orte(30, ENDE, 150, 20):
        if frei(k, u) and k < 2: s.hoehle(u, s.boden(k), 4.2, 5, "3b2213 2a170c", "c79460", augen="ffffff")
    for k, u in s.orte(60, ENDE, 190, 30):
        if frei(k, u): s.ammonit(u, s.boden(k) + 11, 3.6, "5a3b22 d9bb8a f1dcb2")
    for k, u, r in ((0, 440, 7), (1, 400, 5), (1, 576, 5), (2, 536, 6), (0, 170, 5), (0, 735, 5), (1, 230, 5), (1, 760, 5)): pfote(s, u, s.boden(k) + 12.5, r)
    blau, rot = "4a2c18 2f7fc0 4a9be0", "4a2c18 c9462f e2603f"
    for k, u, f in ((0, 225, blau), (0, 360, rot), (0, 520, blau), (0, 660, rot), (0, 830, blau), (0, 60, rot)): s.tuer(u, s.boden(k), 4.6, f)
    s.sek(0, ENDE); FUSS(s, s.ton(pal("2f8a34 3fae3c 4fbf42")), 1.6)
if __name__ == "__main__":
    os.makedirs(AUS, exist_ok=True); s = Seite(7); start(s, 7001)
    for k in range(3):                                                       # Decken: nur die Wiesenfarbe
        h = s.k3[k] * .8 + s.k5[k] * .6 + s.kk[k] * .14; r = s.kk[k]; o = s.oben[k]; p = pal(W.DECKE[0][1])
        o[:] = p[np.clip(np.floor((h + .9) / 1.8 * len(p)), 0, len(p) - 1).astype(int)]
        o[r > .975] = np.clip(p[-1] * 1.12, 0, 255); o[r < -.975] = p.min(0) * .78
    f = np.array([s.oben[k][28:36, :ENDE * 2].reshape(8, ENDE // 10, 20, 3).mean((0, 2)) for k in range(3)])
    zeilen = []
    for k in (2, 1, 0):
        o = s.oben[k]; o[:4] *= .86; o[34:36] = np.clip(o[34:36] * 1.06 + 6, 0, 255); o[39:41] *= .9; o[41] *= .78
        for t in (o, s.bild[(2 - k) * 54:(2 - k) * 54 + 54]): zeilen += [np.repeat(t[:1], 4, 0), t, np.repeat(t[-1:], 4, 0)]
    A = np.clip(np.concatenate(zeilen), 0, 255); pad = np.concatenate([np.repeat(A[:, :1], 4, 1), A], 1)
    for i in range(6):
        im = Image.fromarray(pad[:, i * 400:i * 400 + 408].astype(np.uint8)); im.resize((816, 672), 0).save(f"{AUS}/s_{i}.png")
    Image.fromarray(np.concatenate([np.pad(A[:, a * 2:a * 2 + 740], ((0, 10), (0, 0), (0, 0))) for a in (0, 370, 740)]).astype(np.uint8)).resize((1480, 1038), 0).save(f"{AUS}/uebersicht.png")
    open(f"{AUS}/tropfen.txt", "w").write("|".join(",".join("%02x%02x%02x" % tuple(int(v) for v in x) for x in f[k]) for k in range(3)))
