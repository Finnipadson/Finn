# Toene der Szene "Eingefrorene Zeit": WAVs in szenen/zeit/, dann szenenton.py -> szenen/zeit.ogg. Aufruf im Ordner UI: python szene_zeit_ton.py
import os, subprocess, sys, wave
src = open("spezialton.py", encoding="utf8").read(); exec(src[src.index("import numpy"):src.index("def sichern")])
Z = "szenen/zeit/"; os.makedirs(Z, exist_ok=True); E = np.exp
def raus(name, s, l, r=None, aus=.15):
    x = np.array([l, l if r is None else r]); x = x / np.abs(x).max() * .9 * np.clip((s.D - s.t) / aus, 0, 1)
    with wave.open(Z + name + ".wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((x.T * 32767).astype("<i2").tobytes())
def lfo(s, f, t=.4): return 1 - t + t * np.sin(P2 * f * s.t + 2 * np.sin(P2 * f * .23 * s.t))
def tropfen(s, n, a, b, lo, hi, v=.3): # viele kleine Wassertropfen
    return sum(s.plopp(s.R.uniform(a, b), s.R.uniform(lo, hi), v * s.R.uniform(.3, 1), s.R.uniform(.02, .05)) for _ in range(n))
def schwall(s, t0, ab): a = s.ab(t0); return (s.t >= t0) * (s.rau(300, 5000) * E(-a * ab) + s.rau(60, 420) * E(-a * ab * .7) * 1.3)
# Blase wabert: Gummi und Wasser, immer schneller, reisst ab
s = Spur(1.1, 3); k = s.st(0, 1.05); x = np.tanh(2 * s.ton(150 + 170 * k + 40 * np.sin(P2 * (6 + 13 * k) * s.t))) * (.3 + .6 * k) * (.55 + .45 * np.sin(P2 * (8 + 14 * k) * s.t)) + s.rau(200, 1600) * lfo(s, 13, .7) * k * .6 + .25 * s.ton(400 + 1300 * k ** 2) * k ** 2; raus("wabern", s, x, aus=.02)
# Platzen: Knall und Schwall, nach 0,3 s wie mit dem Messer abgeschnitten
s = Spur(.36, 5); x = schwall(s, 0, 7) * 1.2 + s.bumm(0, 62, 1.2, 8) + s.rau(2000, 12000) * E(-s.t * 30) + tropfen(s, 14, .03, .3, 500, 1700, .5); raus("platzen", s, x, aus=.012)
# TOCK: Holz und Glas, tief, mit langem Hall, dann nichts mehr
s = Spur(2.4, 7); x = s.bumm(0, 52, 1.5, 9) + s.rau(700, 2600) * E(-s.t * 90) * 1.1 + .5 * np.sin(P2 * 196 * s.t) * E(-s.t * 14) + s.glas(0, 1560, .16, 5); raus("tock", s, x + .55 * s.hall(x, .8), aus=.6)
# Stille: ein hoher Glaston, der langsam schwebt
s = Spur(3.4, 9); x = (np.sin(P2 * 2093 * s.t) + .7 * np.sin(P2 * 2097.5 * s.t) + .4 * np.sin(P2 * 3136 * s.t) * lfo(s, .7)) * s.fen(.1, 1, 2.6, 3.3) * .3 + s.glas(.9, 1568, .25, 1.3) + s.glas(2, 1174.7, .25, 1.2); y = s.hall(x, 1); raus("stille", s, x * .5 + y, x * .5 + np.roll(y, 800), aus=.7)
s = Spur(1.1, 11); x = s.rau(900, 9000) * s.fen(0, .25, .3, .7) ** 2 * .7 + s.ton(300 + 500 * s.st(0, .5)) * s.fen(0, .2, .3, .6) * .25; raus("vorbei", s, x + .4 * s.hall(x, .4), aus=.3) # grosser Tropfen an der Linse
# Augen: dunkler Schlag, unheimlicher Zweiklang, gedaempft wie unter Wasser
s = Spur(2.4, 13); a = s.t; bl = sum(np.sin(n * P2 * f * s.t + n) / n ** 1.4 for f in (49, 49.5, 73.4, 98, 138.6) for n in range(1, 7)) * (1 - E(-a * 45)) * E(-a * 1.8); x = bl / abs(bl).max() + s.bumm(0, 40, 1.4, 3); x = s.filt(x, 20, 1500); raus("auge", s, x + .6 * s.hall(x, .9, 80, 1600), aus=.7)
# Eintauchen: Sog, Klatschen, dann wird alles dumpf
s = Spur(2.2, 15); k = s.st(0, .5); x = s.rau(300, 6000) * k ** 2.5 * (1 - s.we(.5, .52)) + schwall(s, .5, 5) * 1.3 + s.bumm(.5, 48, 1.4, 4); d = s.we(.6, .85); x = x * (1 - d) + s.filt(x, 20, 500) * d * 1.5 + sum(s.plopp(z, f, .5, .09) for z, f in ((.8, 190), (.93, 240), (1.1, 170), (1.22, 290), (1.45, 210))); raus("eintauchen", s, x + .3 * s.hall(x, .6, 60, 900), aus=.5)
# Unterwasser: Druck, dumpfes Rauschen, ferner Gesang
s = Spur(3.6, 17); g = s.ton(110 + 45 * np.sin(P2 * .33 * s.t) + 60 * s.st(1, 2.6)) * s.fen(.5, 1.3, 2.2, 3.3); x = s.rau(24, 160) * lfo(s, .8) * 1.2 + s.rau(160, 420) * lfo(s, 2.3, .6) * .3 + .7 * s.flaeche((36.7, 55, 73.4, 77.8)) * s.fen(0, .8, 3, 3.6) + .45 * g; x = x * s.fen(0, .25, 3, 3.6); raus("unterwasser", s, x + .6 * s.hall(x, 1, 50, 900), x + .6 * np.roll(s.hall(x, 1, 50, 900), 1100), aus=.5)
s = Spur(.9, 19); raus("herz", s, s.bumm(0, 44, 1, 11) + s.bumm(.14, 38, .7, 11))
# Tick: trocken und gross, wie eine Uhr in einer Kathedrale
s = Spur(1, 21); x = s.rau(1800, 7000) * E(-s.t * 130) * 1.2 + np.sin(P2 * 820 * s.t) * E(-s.t * 55) * .8 + s.bumm(0, 70, .9, 16) + s.glas(0, 2350, .12, 9); raus("tick", s, x + .4 * s.hall(x, .45), aus=.3)
# Schlund: das Tier reisst unter Wasser das Maul auf
s = Spur(.7, 23); k = s.st(0, .55); f = 60 + 90 * k; x = np.tanh(3 * s.ton(f + 9 * np.sin(P2 * 31 * s.t))) * k ** .6 + s.rau(60, 900) * k ** 1.5 * lfo(s, 27, .5); x = s.filt(x, 20, 1300); raus("schlund", s, x, aus=.03)
# Zeit rueckwaerts: Schwall verkehrt herum, steigt an, Tropfen verkehrt herum, reisst ab
s = Spur(1.75, 25); r = Spur(1.75, 26); w = schwall(r, 0, 2.1) + tropfen(r, 60, 0, 1.4, 500, 2200, .5) + .5 * r.hall(schwall(r, 0, 5), .8); k = s.st(0, 1.7); x = w[::-1] + .35 * s.ton(120 + 700 * k ** 2.2) * k ** 1.6 + s.rau(1500, 11000) * k ** 3 * .6; raus("rueckwaerts", s, x, w[::-1] + .35 * s.ton(121 + 702 * k ** 2.2) * k ** 1.6 + s.rau(1500, 11000) * k ** 3 * .6, aus=.012)
s = Spur(1.3, 27); x = sum(s.glas(.06 * i, f, .22, 3) for i, f in enumerate((880, 1174.7, 1318.5, 1760, 2349, 2637))) + s.rau(4000, 12000) * s.fen(0, .3, .4, .8) * .15; raus("glanz", s, x + .7 * s.hall(x, .7), aus=.4)
# Riesenwelle: Knall, Brandung rollt nach aussen, Blechblaeser
s = Spur(4.2, 29); a = s.t; bl = sum(np.sin(n * P2 * f * s.t + n) / n for f in (73.4, 110, 146.8, 220, 293.7) for n in range(1, 10)) * (1 - E(-a * 40)) * E(-a * 1.4)
x = s.bumm(0, 38, 1.7, 2.6) + schwall(s, 0, 2.4) * 1.5 + s.rau(60, 900) * lfo(s, 9) * s.fen(.05, .3, .8, 2.6) + s.rau(1500, 9000) * s.fen(0, .1, .4, 2.8) * .7 + tropfen(s, 50, .3, 2.4, 400, 1800, .22) + .75 * bl / abs(bl).max(); y = .4 * s.hall(x, .9); raus("welle", s, x + y, x + np.roll(y, 900), aus=1.2)
s = Spur(3.4, 31); x = s.rau(1200, 9000) * .35 + s.knistern(260 * np.ones(s.N)) * .8 + tropfen(s, 70, 0, 3.2, 700, 2600, .25); raus("regen", s, x * s.fen(0, .5, 2, 3.3), np.roll(x, 3000) * s.fen(0, .5, 2, 3.3), aus=.4)
s = Spur(1.2, 33); x = s.bumm(0, 40, 1.4, 6) + s.rau(50, 300) * E(-s.t * 8) * 1.1 + schwall(s, .01, 9) * .5 + tropfen(s, 8, .04, .4, 500, 1500, .2); raus("stampf", s, x + .3 * s.hall(x, .4), aus=.3)
N = "wabern platzen tock stille vorbei auge eintauchen unterwasser herz tick schlund rueckwaerts glanz welle regen stampf".split()
subprocess.run([sys.executable, "szenenton.py", Z[:-1], "szenen/zeit.ogg"] + N, check=True)
