# Toene der Szene "Falsche Enthuellung": WAVs in szenen/kueken/, dann szenenton.py -> szenen/kueken.ogg. Aufruf im Ordner UI: python szene_kueken_ton.py
import os, subprocess, sys, wave
src = open("spezialton.py", encoding="utf8").read(); exec(src[src.index("import numpy"):src.index("def sichern")])
Z = "szenen/kueken/"; os.makedirs(Z, exist_ok=True); E = np.exp
def raus(name, s, l, r=None, aus=.15):
    x = np.array([l, l if r is None else r]); x = x / np.abs(x).max() * .9 * np.clip((s.D - s.t) / aus, 0, 1)
    with wave.open(Z + name + ".wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((x.T * 32767).astype("<i2").tobytes())
def piep(s, t0, f, la=.09, v=.6, biege=.35): # Kuekenpiep: kurzer heller Ton, der hoch und wieder herunter rutscht
    a = s.ab(t0); an = (s.t >= t0) * (a < la) * np.sin(np.pi * np.clip(a / la, 0, 1)) ** .6; fr = f * (1 + biege * np.sin(np.pi * np.clip(a / la, 0, 1)))
    ph = P2 * np.cumsum(fr * (s.t >= t0)) / S; return v * an * (np.sin(ph) + .3 * np.sin(2 * ph) + .08 * np.sin(3 * ph))
def blech(s, t0, f, la, v=1, rutsch=0): # kleine Spielzeugtroete
    a = s.ab(t0); an = (s.t >= t0) * (1 - E(-a * 60)) * np.clip((la - a) / .05, 0, 1); ph = P2 * np.cumsum(f * (1 + rutsch * np.clip(a / la, 0, 1) + .012 * np.sin(P2 * 7 * a)) * (s.t >= t0)) / S
    return v * an * np.tanh(1.6 * sum(np.sin(n * ph) / n ** .8 for n in range(1, 9)))
def schritt(s, t0, v=1): a = s.ab(t0); return v * (s.bumm(t0, 34, 1.5, 4) + (s.t >= t0) * s.rau(40, 420) * E(-a * 5) * 1.3)
# Blase wackelt froehlich: Gummi in einer kleinen Melodie
s = Spur(1.2, 3); x = sum(s.plopp(.06 + .2 * i, f, .6, .05) for i, f in enumerate((392, 494, 587, 494, 659))) + .2 * np.tanh(2 * s.ton(230 + 60 * np.sin(P2 * 5 * s.t))) * s.fen(0, .2, .8, 1.1); raus("wackeln", s, x + .2 * s.hall(x, .2), aus=.05)
s = Spur(.6, 5); x = s.plopp(0, 420, 1, .04) + s.rau(2500, 9000) * E(-s.t * 55) * .25 + sum(s.plopp(.06 + .05 * i, 900 + 260 * i, .16, .025) for i in range(5)); raus("plopp", s, x + .15 * s.hall(x, .15))
# Plumps auf den Po, quietscht wie ein Gummitier, dann drehen sich die Sterne
s = Spur(1.1, 7); a = s.ab(.03); q = np.sin(P2 * np.cumsum(900 + 700 * np.sin(np.pi * np.clip(a / .16, 0, 1))) / S) * (a > 0) * (a < .16) * .55; x = s.bumm(0, 95, 1, 20) + q + sum(s.glas(.28 + .13 * i, f, .12, 7) for i, f in enumerate((1568, 1760, 1976, 1760, 1568, 1760))); raus("plumps", s, x + .2 * s.hall(x, .25))
# TADAA mit Spielzeugtroete, Konfetti-Knall und winzigem Applaus
s = Spur(1.9, 9); x = blech(s, 0, 523.3, .13, .7) + blech(s, .16, 784, .95, .8) + .5 * blech(s, .16, 659.3, .95, .8) + .4 * blech(s, .16, 1046.5, .95, .7)
x = s.filt(x, 380, 5200) + (s.rau(1200, 9000) * E(-s.ab(.16) * 28) * 1.4 + s.bumm(.16, 130, .7, 22)) * (s.t >= .16) + sum(piep(s, z, 2600, .07, .5) for z in (.5, .62, .74)) + sum((s.t >= z) * s.rau(900, 4200) * E(-s.ab(z) * 90) * .28 for z in np.sort(s.R.uniform(.35, 1.6, 26))); raus("tadaa", s, x + .25 * s.hall(x, .3), aus=.2)
# Eine einzige Grille
s = Spur(1.7, 11); x = sum((np.sin(P2 * 4300 * s.t) + .4 * np.sin(P2 * 4460 * s.t)) * np.clip(np.sin(P2 * 26 * s.ab(z)), 0, 1) ** 1.5 * (s.t >= z) * (s.ab(z) < .27) for z in (.05, .75, 1.35)); raus("grille", s, x + .3 * s.hall(x, .5), aus=.05)
# Scheinwerfer geht aus: Schalter, Lampe summt herunter
s = Spur(.7, 13); x = s.rau(1500, 8000) * E(-s.t * 160) * 1.3 + s.bumm(0, 150, .8, 30) + .35 * np.tanh(3 * s.ton(200 * E(-s.t * 4) + 20)) * E(-s.t * 5) + s.rau(4000, 11000) * s.fen(.08, .16, .25, .6) * .12; raus("klack", s, x)
# Ein Berg steht auf: Troete leiert ab, Erde bricht, zwei Schritte, tiefer Chor
s = Spur(2.4, 15); k = s.st(0, 2.2); l = s.filt(blech(s, 0, 392, .8, .5, -.72), 100, 2600) * E(-s.t * 1.4); x = s.rau(22, 170) * k ** .7 * 1.3 + s.rau(150, 1400) * (.5 + .5 * np.sin(P2 * 11 * s.t + 3 * np.sin(P2 * 1.7 * s.t))) * k * .5 + s.knistern(20 + 160 * k) * .5 * k + schritt(s, .95, 1) + schritt(s, 1.75, 1.35) + .9 * s.flaeche((36.7, 55, 58.3, 73.4, 77.8)) * k ** 1.5 + .7 * l; raus("berg", s, x + .4 * s.hall(x, .9, 40, 2200), aus=.12)
# Donner: Riss direkt ueber uns
s = Spur(1.9, 17); x = s.rau(1500, 12000) * E(-s.t * 26) * 1.5 + sum(s.zapp(z, v, .06, 3200) for z, v in ((0, .9), (.05, .6), (.12, .5))) + s.bumm(0, 38, 1.5, 3) + s.rau(30, 380) * (E(-s.t * 2.2) + .7 * E(-((s.t - .45) / .16) ** 2)) * 1.4; raus("donner", s, x + .4 * s.hall(x, .9, 60, 3000), aus=.6)
# Das Tier knurrt und atmet, die Augen gehen auf
s = Spur(2.2, 19); f = 42 + 9 * np.sin(P2 * .9 * s.t); g = np.tanh(3.2 * s.ton(f) + 1.5 * s.ton(f * 2.02)) * (.55 + .45 * np.sin(P2 * 23 * s.t)) * s.fen(0, .2, 1.1, 2); x = s.filt(g, 25, 900) + s.rau(70, 800) * s.fen(.1, .5, 1, 2.1) * .7 + s.bumm(0, 40, 1.4, 4) + .5 * s.flaeche((55, 58.3, 82.4)) * s.fen(0, .1, .9, 2); raus("knurr", s, x + .4 * s.hall(x, .8, 40, 1500), aus=.5)
# Grosse Augen: Spannungston, Schlucken, kleines Herz rast
s = Spur(1.3, 21); x = .3 * (s.ton(1174) + s.ton(1244.5)) * s.fen(0, .7, 1.1, 1.3) * (1 + .3 * np.sin(P2 * 13 * s.t)) + sum(s.bumm(.05 + .17 * i, 92, .55 + .05 * i, 26, 1) for i in range(7)) + s.plopp(.72, 240, 1, .09); raus("schluck", s, x + .15 * s.hall(x, .3), aus=.05)
# Panik: schnelles Piepsen, Fuesse trappeln
s = Spur(1.15, 23); x = sum(piep(s, z, s.R.uniform(2500, 3500), .06, .7, .5) for z in np.arange(0, 1.05, .085)) + sum((s.t >= z) * s.rau(500, 3000) * E(-s.ab(z) * 100) * .5 for z in np.arange(0, 1.1, .045)); raus("panik", s, x + .12 * s.hall(x, .2), aus=.03)
# Absprung: Boden kracht, Luft reisst nach oben weg, dann fast nichts
s = Spur(1.5, 25); x = schritt(s, 0, 1.5) + s.rau(300, 7000) * E(-((s.t - .16) / .13) ** 2) * 1.3 + s.ton(120 + 900 * s.st(0, .6)) * s.fen(0, .1, .25, .6) * .25; raus("sprung", s, x + .35 * s.hall(x, .6, 60, 3000), aus=.5)
# Pfeifen wie eine fallende Bombe im Zeichentrick, dazu wird es dumpf
s = Spur(1.95, 27); k = s.st(0, 1.9); v = k ** .8; x = np.sin(P2 * np.cumsum(2300 * (1 - .68 * k ** 1.15) + 18 * np.sin(P2 * 7 * s.t)) / S) * (.2 + .8 * v) * s.we(0, .15) + s.rau(300, 3000) * k ** 3 * .6 + s.rau(25, 130) * k ** 2 * .9; raus("pfeifen", s, x + .15 * s.hall(x, .4), aus=.02)
s = Spur(.5, 29); x = s.rau(300, 2600) * E(-((s.t - .05) / .035) ** 2) + s.plopp(.07, 310, .9, .04) + s.rau(2000, 8000) * E(-s.ab(.07) * 70) * (s.t >= .07) * .5; raus("schirm", s, x + .12 * s.hall(x, .15))
# Einschlag: das Groesste, was die Szene hat
s = Spur(3.6, 31); a = s.t; bl = sum(np.sin(n * P2 * f * s.t + n) / n for f in (55, 73.4, 110, 116.5, 146.8, 220) for n in range(1, 10)) * (1 - E(-a * 50)) * E(-a * 1.5)
x = s.bumm(0, 32, 2, 2.1) + s.rau(1200, 11000) * E(-a * 18) * 1.5 + s.rau(40, 700) * E(-a * 2.4) * 1.9 + s.rau(200, 2600) * s.fen(.03, .12, .3, 1.6) * .6 + s.knistern(240 * E(-a * 1.3)) * .7 + schritt(s, .34, .6) + .8 * bl / abs(bl).max(); y = .45 * s.hall(x, 1); raus("einschlag", s, x + y, x + np.roll(y, 900), aus=1)
# Patsch an die Scheibe
s = Spur(.6, 33); x = s.rau(250, 3800) * E(-s.t * 34) * 1.4 + s.bumm(0, 120, 1, 22) + s.plopp(.02, 520, .5, .05) + piep(s, .05, 1900, .14, .5, -.4); raus("patsch", s, x)
# Rutscht quietschend herunter
s = Spur(1.5, 35); k = s.st(0, 1.4); f = 1500 - 850 * k + 120 * np.sin(P2 * 3.1 * s.t) + 50 * np.sin(P2 * 17 * s.t); ph = P2 * np.cumsum(f) / S; x = np.tanh(2.2 * np.sin(ph) + .8 * np.sin(2 * ph)) * (.55 + .45 * np.sin(P2 * 31 * s.t)) * s.fen(0, .12, 1.05, 1.4) + s.plopp(1.38, 330, .7, .05); raus("quietsch", s, s.filt(x, 300, 6500), aus=.03)
N = "wackeln plopp plumps tadaa grille klack berg donner knurr schluck panik sprung pfeifen schirm einschlag patsch quietsch".split()
subprocess.run([sys.executable, "szenenton.py", Z[:-1], "szenen/kueken.ogg"] + N, check=True)
