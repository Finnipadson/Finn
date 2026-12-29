# Toene der Szene "Beschwoerung der Goetter": 10 WAVs in szenen/goetter/, dann szenenton.py -> szenen/goetter.ogg. Aufruf im Ordner UI: python szene_goetter_ton.py
import re, os, subprocess, sys, wave, numpy as np
src = open("spezialton.py", encoding="utf8").read(); exec(src[src.index("import numpy"):src.index("def sichern")])
Z = "szenen/goetter/"; os.makedirs(Z, exist_ok=True)
def raus(name, s, l, r=None, aus=.15):
    x = np.array([l, l if r is None else r]); x = x / np.abs(x).max() * .9 * np.clip((s.D - s.t) / aus, 0, 1)
    with wave.open(Z + name + ".wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((x.T * 32767).astype("<i2").tobytes())
E = np.exp
def knall(s, t0, hoch=1): a = s.ab(t0); an = s.t >= t0; return an * (s.rau(700, 7000) * E(-a * 26) * .8 + s.rau(80, 800) * E(-a * 7) * 1.4 * hoch + s.rau(28, 130) * E(-a * 2.6) * 1.2)
def stimme(s, f, saat, huell):       # gesungenes "Aah": Obertoene mit Formanten, mehrere leicht verstimmte Saenger
    R = np.random.default_rng(saat); y = np.zeros(s.N)
    for k in range(5):
        ff = f * (1 + R.uniform(-.006, .006)) * (1 + .006 * np.sin(P2 * R.uniform(4.6, 5.8) * s.t + R.uniform(0, 6)) * s.st(.2, .9)); ph = P2 * np.cumsum(ff) / S + R.uniform(0, 6)
        for n in range(1, int(4200 / f) + 1):
            h = n * f; g = sum(v * E(-((h - m) / b) ** 2) for m, b, v in ((650, 260, 1), (1080, 230, .7), (2700, 420, .22), (f, 140, .5))); 
            if g > .01: y += g / n ** .35 * np.sin(n * ph + R.uniform(0, 6))
    return y * huell
# Saeule bricht aus dem Boden
s = Spur(1.6, 3); g = s.rau(50, 420) * s.fen(0, .05, .1, .2) * .8; brocken = sum(s.rau(500, 3500) * v * (s.t >= z) * E(-s.ab(z) * 40) for z, v in ((.2, .3), (.27, .22), (.37, .2), (.5, .13), (.66, .08)))
raus("saeule", s, g + knall(s, .08) + s.bumm(.08, 46, 1.1, 6) + brocken)
# Zeichen leuchtet auf (C5, Tonhoehe macht die Szene)
s = Spur(1.8, 5); x = s.glas(0, 523.25, .7, 2.6) + s.glas(.01, 1046.5, .25, 4) + .12 * s.rau(3000, 11000) * E(-s.t * 14); raus("zeichen", s, x + .35 * s.hall(x, .5))
# Aufladen, reisst ab
s = Spur(1.0, 7); k = s.st(0, .97); f = 70 + 520 * k ** 2.4; x = np.tanh(1.6 * (np.sin(P2 * np.cumsum(f) / S) + .5 * np.sin(P2 * np.cumsum(f * 1.503) / S))) * k ** 1.4 * .5 + s.rau(600, 7000) * k ** 3 * .8 + s.knistern(20 + 160 * k ** 2) * k * .4
raus("laden", s, x * (1 - s.we(.965, .985)), aus=.01)
# Strahl schiesst nach oben, Flug
s = Spur(1.5, 9); k = s.st(0, .6); w = s.rau(400, 3000) * (1 - k) + s.rau(1800, 12000) * k; f = 160 + 1500 * k ** 1.5
x = knall(s, 0) * .9 + s.bumm(0, 52, 1, 5) + w * s.fen(.01, .2, .5, .66) * 1.1 + .22 * np.sin(P2 * np.cumsum(f) / S) * s.fen(.02, .25, .52, .62); raus("strahl", s, x + .3 * s.hall(x, .35))
# Chor: ab 0 leise C-Dur, 1.35 As-Dur, 1.9 strahlendes C-Dur mit hoher Stimme, bis 3.0
s = Spur(4.6, 11); auf = .28 + .5 * s.st(.2, 1.85); A1 = s.fen(0, .25, 1.25, 1.42) * auf; A2 = s.fen(1.3, 1.45, 1.8, 1.92) * auf; A3 = s.fen(1.86, 1.93, 2.95, 4.3)
teile = [(f, A1) for f in (130.8, 196, 261.6, 329.6, 392)] + [(f, A2) for f in (103.8, 207.7, 261.6, 311.1, 415.3)] + [(f, A3) for f in (130.8, 196, 261.6, 392, 523.3, 659.3, 784)]
L = sum(stimme(s, f, 20 + i, h) * (1 - .35 * (i % 2)) for i, (f, h) in enumerate(teile)); Rr = sum(stimme(s, f, 60 + i, h) * (.65 + .35 * (i % 2)) for i, (f, h) in enumerate(teile)); m = np.abs(L).max()
orgel = sum(np.sin(P2 * f * s.t) * v for f, v in ((65.4, .5), (130.8, .3))) * A3 * .5
L, Rr = L / m + orgel, Rr / m + orgel; raus("chor", s, L + .9 * s.hall(L, .8) * .7, Rr + .9 * s.hall(Rr, .8) * .7, 1.0)
# Tor: Stein mahlt, Riegel
s = Spur(1.7, 13); ruck = .6 + .4 * np.sin(P2 * 13 * s.t + 2 * np.sin(P2 * 3 * s.t)); x = s.rau(45, 520) * ruck * s.fen(.12, .35, 1.1, 1.6) + s.rau(900, 2600) * ruck * .12 * s.fen(.12, .3, 1, 1.5) + knall(s, .02) * .7 + s.bumm(.02, 60, .7, 9); raus("tor", s, x + .3 * s.hall(x, .5))
# Pauke und Blech: grosser Moment
s = Spur(2.6, 15); a = s.t; bl = 0
for i, f in enumerate((65.4, 130.8, 196, 261.6, 392, 523.3)):
    for d in (-.004, .003): ph = P2 * f * (1 + d) * s.t + i; bl = bl + sum(np.sin(n * ph) / n ** (1 + 1.1 * (1 - E(-a * 3)) ) for n in range(1, 11)) * (1 - E(-a * 45)) * E(-a * 1.5)
x = bl / np.abs(bl).max() * .75 + s.bumm(0, 65.4, 1, 3, 1.2) + s.rau(4000, 14000) * E(-a * 2.6) * .3 + knall(s, 0) * .5; raus("pauke", s, x + .4 * s.hall(x, .7), aus=.6)
# Fluegel gehen auf: Schwung, dann Glitzern
s = Spur(1.8, 17); x = s.rau(250, 1800) * s.fen(0, .16, .2, .42) + s.rau(2500, 9000) * s.fen(.08, .2, .24, .5) * .4 + sum(s.glas(.16 + .055 * i, f, .13, 4.5) for i, f in enumerate((1046.5, 1318.5, 1568, 2093, 2637, 3136, 4186))); raus("fluegel", s, x + .35 * s.hall(x, .5))
# Sturz zurueck in die Welt, weicher Lichtton beim Herabkommen
s = Spur(1.0, 19); k = s.st(0, .3); x = s.rau(500, 6000) * s.fen(0, .1, .16, .4) + .3 * np.sin(P2 * np.cumsum(1300 - 1000 * k) / S) * s.fen(0, .05, .2, .34) + .3 * s.flaeche((392, 523.3, 659.3)) * s.fen(.15, .35, .68, .75); raus("sturz", s, x, aus=.02)
# Landung
s = Spur(4.2, 23); a = s.t; bass = np.tanh(2.8 * np.sin(P2 * (31 * a + 110 * (1 - E(-a * 12)) / 12))) * E(-a * 2); br = sum(knall(s, z) * v * .3 for z, v in ((.2, .7), (.34, .6), (.5, .5), (.72, .35), (1, .25)))
gl = sum(s.glas(.35 + .09 * i, f, .07, 2.2) for i, f in enumerate((2093, 1568, 2637, 1318.5, 3136, 1046.5, 2093))); x = bass * 1.1 + knall(s, 0) * 1.3 + br + gl; raus("einschlag", s, x + .4 * s.hall(knall(s, 0) + br + gl, .7), aus=1)
# Gewittergrollen, Schlag von innen gegen das Tor, Tor fliegt auf, Herzschlag, Donnerschlag
s = Spur(3.2, 31); x = s.rau(24, 110) * (.6 + .4 * np.sin(P2 * 3.1 * s.t + 2 * np.sin(P2 * .7 * s.t))) * s.fen(0, .6, 1.6, 3.1) * 1.4 + s.rau(110, 500) * s.fen(.1, .8, 1.4, 2.6) * .25; raus("grollen", s, x, aus=.5)
s = Spur(1.4, 33); x = s.bumm(0, 44, 1.5, 5) + s.rau(60, 380) * E(-s.t * 9) * 1.3 + s.rau(900, 3800) * E(-s.t * 34) * .5 + sum(np.sin(P2 * f * s.t) * v for f, v in ((131, .25), (213, .18), (347, .1))) * E(-s.t * 5); raus("klopf", s, x + .6 * s.hall(x, .8), aus=.3)
s = Spur(2.6, 35); x = knall(s, 0) * 1.4 + s.bumm(0, 40, 1.5, 3) + s.rau(45, 600) * (.6 + .4 * np.sin(P2 * 15 * s.t)) * s.fen(.02, .1, .5, 1.2) * .9 + s.rau(1500, 11000) * s.fen(0, .06, .15, 1.3) * .5 + .5 * s.flaeche((261.6, 392, 523.3, 784)) * s.fen(0, .08, .6, 2.2); raus("aufbruch", s, x + .4 * s.hall(x, .7), aus=.6)
s = Spur(.9, 37); x = s.bumm(0, 48, 1, 11) + s.bumm(.13, 42, .7, 11); raus("herz", s, x)
s = Spur(2.4, 39); x = s.rau(1500, 13000) * E(-s.t * 30) + s.rau(300, 4000) * E(-s.t * 9) * .9 + s.knistern(90) * E(-s.t * 9) * .5 + s.rau(30, 220) * E(-s.t * 2.2) * 1.3; raus("donner", s, x + .4 * s.hall(x, .8), aus=.6)
N = "saeule zeichen laden strahl chor tor pauke fluegel sturz einschlag grollen klopf aufbruch herz donner".split()
subprocess.run([sys.executable, "szenenton.py", Z[:-1], "szenen/goetter.ogg"] + N, check=True)
