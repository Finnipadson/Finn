# Toene der Szene "Meteoriteneinschlag": WAVs in szenen/meteor/, dann szenenton.py -> szenen/meteor.ogg. Aufruf im Ordner UI: python szene_meteor_ton.py
import os, subprocess, sys, wave
src = open("spezialton.py", encoding="utf8").read(); exec(src[src.index("import numpy"):src.index("def sichern")])
Z = "szenen/meteor/"; os.makedirs(Z, exist_ok=True); E = np.exp
def raus(name, s, l, r=None, aus=.15):
    x = np.array([l, l if r is None else r]); x = x / np.abs(x).max() * .9 * np.clip((s.D - s.t) / aus, 0, 1)
    with wave.open(Z + name + ".wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((x.T * 32767).astype("<i2").tobytes())
def knall(s, t0, hoch=1): a = s.ab(t0); an = s.t >= t0; return an * (s.rau(700, 7000) * E(-a * 26) * .8 + s.rau(80, 800) * E(-a * 7) * 1.4 * hoch + s.rau(28, 130) * E(-a * 2.6) * 1.2)
def lfo(s, f, t=.4): return 1 - t + t * np.sin(P2 * f * s.t + 2 * np.sin(P2 * f * .23 * s.t))
# Feder spannt sich: Gummi knarzt tiefer, Zittern steigt, bricht kurz vor dem Start ab
s = Spur(1.25, 3); k = s.st(0, 1.12); f = 210 - 120 * k + 14 * np.sin(P2 * (9 + 14 * k) * s.t); x = np.tanh(2 * s.ton(f)) * (.35 + .5 * k) * (.6 + .4 * np.sin(P2 * 27 * s.t * (1 + k))) + s.rau(300, 1500) * lfo(s, 22, .7) * k * .5 + .3 * s.ton(500 + 900 * k ** 2) * k ** 2
raus("feder", s, x * (1 - s.we(1.1, 1.13)), aus=.02)
# Start: Knall, Wind reisst hoch und ist weg (hart: im All ist es still)
s = Spur(1.25, 5); k = s.st(0, 1.2); x = knall(s, 0) * 1.1 + s.bumm(0, 55, 1.2, 5) + (s.rau(300, 2500) * (1 - k) + s.rau(1500, 11000) * k) * s.fen(.01, .2, 1.2, 1.25) * 1.1 + .25 * s.ton(180 + 1300 * k ** 1.6) * s.fen(.03, .3, 1.15, 1.24)
raus("start", s, x, aus=.012)
s = Spur(.6, 6); raus("wolke", s, s.rau(200, 3000) * s.fen(0, .09, .12, .55) + s.rau(50, 250) * s.fen(0, .05, .1, .5) * .8)
# Stille: ein einzelner, einsamer hoher Ton mit Hall
s = Spur(3.4, 7); x = s.glas(.12, 1318.5, .5, 1.1) + s.glas(1.0, 987.8, .3, 1.2) + s.glas(1.05, 1975.5, .1, 2); y = s.hall(x, .9); raus("stille", s, x * .5 + y, x * .5 + np.roll(y, 700), aus=1)
# Der Riese schiebt sich davor: Druck unter der Hoerschwelle, Stein reibt an Stein, tiefer Chorton
s = Spur(3.6, 9); x = s.rau(22, 85) * lfo(s, 1.7) * s.fen(0, 1.5, 2.7, 3.6) * 1.5 + s.rau(60, 340) * lfo(s, 7, .7) * s.fen(.3, 1.6, 2.3, 3.4) * .5 + .8 * s.flaeche((49, 73.4, 98, 103.8)) * s.fen(.2, 2, 2.8, 3.6); raus("riese", s, x + .3 * s.hall(x, .9), aus=.6)
s = Spur(1.1, 11); x = s.rau(900, 6000) * E(-s.t * 30) + sum(s.rau(400, 4000) * (s.t >= z) * E(-s.ab(z) * 45) * v for z, v in ((.05, .6), (.11, .5), (.2, .3))) + s.bumm(0, 60, .9, 10) + s.rau(100, 700) * s.fen(.02, .1, .2, .8) * .5; raus("riss", s, x + .4 * s.hall(x, .5))
# Augen auf: Schlag plus unheimlicher Zweiklang
s = Spur(2.6, 13); a = s.t; bl = sum(np.sin(n * P2 * f * s.t + n) / n ** 1.2 for f in (55, 55.4, 77.8, 110, 155.6) for n in range(1, 9)) * (1 - E(-a * 60)) * E(-a * 1.7); x = bl / abs(bl).max() + s.bumm(0, 41, 1.4, 3) + s.rau(2500, 9000) * E(-a * 9) * .25; raus("auge", s, x + .5 * s.hall(x, .9), aus=.7)
s = Spur(.9, 15); raus("herz", s, s.bumm(0, 46, 1, 11) + s.bumm(.13, 40, .7, 11))
# Sog und Zuendung
s = Spur(.62, 17); k = s.st(0, .58); raus("sog", s, (s.rau(300, 5000) * k ** 2.5 + .6 * s.ton(90 + 700 * k ** 3) * k ** 2) * (1 - s.we(.58, .6)), aus=.01)
s = Spur(1.6, 19); x = knall(s, 0) * 1.2 + s.rau(60, 900) * lfo(s, 19, .5) * s.fen(0, .08, .4, 1.5) * 1.3 + s.rau(1500, 9000) * s.fen(0, .05, .15, 1) * .6 + s.bumm(0, 38, 1.4, 3); raus("zuendung", s, x, aus=.5)
# Ritt: Feuer bruellt und steigt an, reisst am Ende hart ab
s = Spur(2.55, 21); k = s.st(0, 2.5); L = s.rau(50, 700); x = L * lfo(s, 23, .45) * (.7 + .5 * k) + s.rau(700, 5000) * lfo(s, 11, .4) * (.25 + .5 * k) + np.tanh(2.5 * s.ton(62 + 58 * k ** 1.5)) * (.2 + .35 * k) + .3 * s.ton(300 + 1500 * k ** 2) * k ** 2; y = x + s.rau(400, 3000) * .3; raus("ritt", s, x * s.fen(0, .06, 2.5, 2.54), y * s.fen(0, .06, 2.5, 2.54), aus=.012)
# Letzter Moment: alles leise, hohes Pfeifen kommt naeher
s = Spur(.66, 23); k = s.st(0, .64); raus("pfeifen", s, s.ton(2300 - 1500 * k ** 1.5) * (.1 + .5 * k ** 2) + s.rau(30, 160) * k * .8 + s.rau(500, 4000) * k ** 3 * .5, aus=.01)
# Einschlag
s = Spur(4.6, 25); a = s.t; bass = np.tanh(3.2 * np.sin(P2 * (27 * a + 130 * (1 - E(-a * 11)) / 11))) * E(-a * 1.5); br = sum(knall(s, z) * v * .3 for z, v in ((.16, .8), (.3, .7), (.47, .6), (.7, .45), (1, .35), (1.4, .2))); w = s.rau(150, 2200) * s.fen(.02, .2, .5, 2.4) * .7
raus("einschlag", s, bass * 1.4 + knall(s, 0) * 1.6 + br + w + .5 * s.hall(knall(s, 0) + br, .9), bass * 1.4 + knall(s, 0) * 1.6 + np.roll(br, 900) + w + .5 * s.hall(knall(s, 0) + br, .9), aus=1.2)
# Schlag von innen gegen die Schale, Ausbruch, Glut
s = Spur(1.4, 27); x = s.bumm(0, 42, 1.5, 5) + s.rau(60, 420) * E(-a[:s.N] * 9) * 1.3 + s.rau(900, 5200) * E(-a[:s.N] * 30) * .9 + sum(s.rau(1200, 6000) * (s.t >= z) * E(-s.ab(z) * 60) * v for z, v in ((.06, .5), (.13, .4), (.24, .25))); raus("knack", s, x + .5 * s.hall(x, .7), aus=.3)
s = Spur(3, 29); x = knall(s, 0) * 1.5 + s.bumm(0, 40, 1.5, 2.6) + s.rau(45, 700) * lfo(s, 15) * s.fen(.02, .1, .5, 1.6) + s.rau(1500, 11000) * s.fen(0, .05, .15, 1.2) * .5 + sum(s.rau(100, 900) * (s.t >= z) * E(-s.ab(z) * 16) * v for z, v in ((.35, .6), (.52, .5), (.7, .5), (.95, .3)))
bl = sum(np.sin(n * P2 * f * s.t + n) / n for f in (65.4, 98, 130.8, 196, 261.6) for n in range(1, 11)) * (1 - E(-s.t * 40)) * E(-s.t * 1.5); x = x + bl / abs(bl).max() * .7; raus("ausbruch", s, x + .4 * s.hall(x, .8), aus=.7)
s = Spur(3, 31); raus("glut", s, (s.knistern(35 * np.ones(s.N)) * .8 + s.rau(80, 500) * lfo(s, 5) * .5) * s.fen(.0, .4, 1.8, 2.9), aus=.4)
s = Spur(1.2, 33); x = s.bumm(0, 40, 1.4, 6) + s.rau(50, 300) * E(-s.t * 8) * 1.2 + s.rau(500, 2500) * E(-s.t * 26) * .3; raus("stampf", s, x + .3 * s.hall(x, .4), aus=.3)
N = "feder start wolke stille riese riss auge herz sog zuendung ritt pfeifen einschlag knack ausbruch glut stampf".split()
subprocess.run([sys.executable, "szenenton.py", Z[:-1], "szenen/meteor.ogg"] + N, check=True)
