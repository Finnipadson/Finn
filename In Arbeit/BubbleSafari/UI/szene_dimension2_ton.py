# Toene der neuen Szene "Dimensionsbruch": WAVs in szenen/dimension/, dann szenenton.py -> szenen/dimension.ogg. Aufruf im Ordner UI: python szene_dimension2_ton.py
import os, subprocess, sys, wave
src = open("spezialton.py", encoding="utf8").read(); exec(src[src.index("import numpy"):src.index("def sichern")])
Z = "szenen/dimension/"; os.makedirs(Z, exist_ok=True); E = np.exp
def raus(name, s, l, r=None, aus=.15):
    x = np.array([l, l if r is None else r]); x = x / np.abs(x).max() * .9 * np.clip((s.D - s.t) / aus, 0, 1)
    with wave.open(Z + name + ".wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((x.T * 32767).astype("<i2").tobytes())
def bruchglas(s, t0, v, n, breit=.3): # viele kleine Scherben
    q = s.R; return sum(s.glas(t0 + abs(q.normal(0, breit)), q.uniform(1500, 6200), v * q.uniform(.2, 1), q.uniform(7, 16)) for _ in range(n))
def krach(s, t0, v): a = s.ab(t0); an = s.t >= t0; return an * v * (s.rau(1400, 12000) * E(-a * 60) * 1.4 + s.rau(200, 1800) * E(-a * 22)) + s.bumm(t0, 60, v, 10)
def beben(s, t0, v=1): a = s.ab(t0); return v * (s.bumm(t0, 32, 1.6, 3) + (s.t >= t0) * s.rau(30, 380) * E(-a * 4) * 1.3)
# Die Wirklichkeit flackert: Stoerton, kurze Aussetzer
s = Spur(1.0, 3); an = (np.sin(P2 * 13 * s.t) > -.2) * (np.sin(P2 * 31 * s.t) > -.6); x = (np.tanh(3 * s.ton(92 + 40 * np.sign(np.sin(P2 * 17 * s.t)))) * .5 + s.rau(1800, 7000) * .5) * an * s.fen(0, .05, .5, .95) + s.glas(.1, 3100, .25, 6); raus("flirr", s, x + .2 * s.hall(x, .3))
for i, (la, v) in enumerate(((.9, .7), (1.1, .9), (1.6, 1.2))):
    s = Spur(la, 5 + i); x = krach(s, 0, v) + sum(krach(s, z, v * .5) for z in (.05, .11, .19)[:i + 1]) + bruchglas(s, .02, .16, 5 + 7 * i, .12) + (beben(s, .02, .8) if i == 2 else 0); raus("knack%d" % (i + 1), s, x + .35 * s.hall(x, .4 + .25 * i))
# Der Himmel reisst auf: langes Reissen, dann ein tiefer Atem aus dem Spalt
s = Spur(2.0, 11); k = s.st(0, .7); x = (s.rau(300, 5000) * (.4 + .6 * np.sign(np.sin(P2 * np.cumsum(30 + 60 * k) / S))) * s.fen(0, .06, .5, .8) + s.knistern(300 * (1 - s.we(.6, 1.1)) + 1) * .9 + beben(s, 0, 1) + beben(s, .55, .8) + s.flaeche((36.7, 55, 58.3, 77.8)) * s.fen(.3, .9, 1.5, 2) * .9); raus("aufriss", s, x + .4 * s.hall(x, .9, 40, 3500), aus=.4)
# Das Auge: feuchtes Aufklappen, dann ein Knurren, das man im Bauch spuert
s = Spur(2.0, 13); f = 36 + 7 * np.sin(P2 * .8 * s.t); g = np.tanh(3.4 * s.ton(f) + 1.6 * s.ton(f * 2.03)) * (.5 + .5 * np.sin(P2 * 19 * s.t)) * s.fen(.25, .5, 1.3, 1.95); x = s.rau(250, 1400) * E(-((s.t - .06) / .05) ** 2) * .9 + s.plopp(.05, 190, .7, .09) + s.bumm(.1, 41, 1.5, 4) + s.filt(g, 22, 900) * 1.1 + .5 * s.flaeche((55, 58.3, 82.4, 87.3)) * s.fen(.1, .3, 1.2, 2); raus("auge", s, x + .4 * s.hall(x, .9, 40, 1800), aus=.4)
# Sog: alles wird hineingerissen, wird immer lauter und bricht ab
s = Spur(.85, 17); k = s.st(0, .8); x = s.rau(200, 6000) * k ** 2 * 1.4 + s.ton(90 + 700 * k ** 2) * k * .35 + s.rau(25, 160) * k * 1.2 + s.knistern(40 + 260 * k) * k * .6; raus("sog", s, x, aus=.02)
# Flug durch die Scherben: Scherben huschen vorbei, jede klingt kurz nach ihrer Welt
s = Spur(1.7, 19); l = r = 0; q = s.R
for i, z in enumerate(np.linspace(.08, 1.45, 11)): w = s.rau(300 + 260 * (i % 4), 2600 + 900 * (i % 5)) * E(-((s.t - z) / .07) ** 2); g_ = s.glas(z, (1175, 1397, 1760, 2093, 2349)[i % 5], .16, 5); p = .5 + .45 * np.sin(i * 2.4); l = l + (w + g_) * p; r = r + (w + g_) * (1 - p)
b = s.rau(40, 500) * s.fen(0, .1, 1.3, 1.7) * .8 + s.flaeche((73.4, 110, 146.8, 174.6)) * s.we(0, 1.5) * .7; h = .3 * s.hall(l + r, .5); raus("tunnel", s, l + b + h, r + b + np.roll(h, 700), aus=.08)
# Vor dem schwarzen Loch: dunkler Chor, der langsam waechst
s = Spur(3.0, 23); fs = (55, 82.4, 110, 116.5, 164.8, 233); ch = s.flaeche(fs, 0, .3) + .5 * s.filt(s.flaeche([f * 2 for f in fs], 1, .5) * (1 + .25 * np.sin(P2 * 5.2 * s.t)), 200, 1400); x = ch * (.35 + .65 * s.we(0, 2.6)) * s.fen(0, .25, 2.7, 3) + s.rau(20, 90) * .5 * s.we(0, 1); raus("loch", s, x + .5 * s.hall(x, 1, 60, 2600), aus=.3)
# Schritt auf Glas: schwer, die Platte singt
s = Spur(.95, 29); x = beben(s, 0, 1.1) + sum(s.glas(.01, f, v, 4) for f, v in ((587, .3), (880, .22), (1319, .14))) + krach(s, .015, .22); raus("schritt", s, x + .3 * s.hall(x, .5), aus=.3)
# Hieb gegen die Scheibe
s = Spur(.8, 31); x = s.bumm(0, 48, 1.7, 6) + krach(s, .005, .8) + bruchglas(s, .02, .14, 9, .1) + s.glas(0, 311, .4, 5); raus("hieb", s, x + .3 * s.hall(x, .4), aus=.2)
# Die Scheibe bricht: Riesenknall und eine Welle aus Scherben, dazu der Sprung
s = Spur(2.2, 37); a = s.t; x = s.bumm(0, 36, 1.9, 3) + s.rau(900, 12000) * E(-a * 11) * 1.5 + s.rau(60, 900) * E(-a * 4) * 1.4 + bruchglas(s, .02, .3, 46, .42) + s.rau(300, 3000) * s.fen(.15, .35, .45, .75) * .5; y = .4 * s.hall(x, .8); raus("bruch", s, x + y, x + np.roll(y, 800), aus=.6)
# Landung
s = Spur(3.0, 41); a = s.t; bl = sum(np.sin(n * P2 * f * s.t + n) / n for f in (55, 82.4, 110, 116.5, 164.8, 220) for n in range(1, 9)) * (1 - E(-a * 50)) * E(-a * 1.6); x = s.bumm(0, 31, 2, 2.2) + s.rau(1200, 11000) * E(-a * 18) * 1.3 + s.rau(40, 700) * E(-a * 2.6) * 1.8 + s.knistern(220 * E(-a * 1.5) + .1) * .6 + bruchglas(s, .15, .12, 18, .5) + .7 * bl / abs(bl).max(); y = .45 * s.hall(x, 1); raus("einschlag", s, x + y, x + np.roll(y, 900), aus=.9)
# Der Riss zieht sich zu: rueckwaerts gesaugt, dann ein satter Schlag
s = Spur(1.5, 43); k = s.st(0, .32); vor = s.t < .33; x = (s.rau(300, 7000) * k ** 2.4 * 1.2 + s.ton(1300 - 1000 * k) * k * .3) * vor + beben(s, .33, 1.2) + s.glas(.33, 1175, .35, 3) + s.glas(.34, 1760, .25, 3); raus("zu", s, x + .4 * s.hall(x, .7), aus=.4)
N = "flirr knack1 knack2 knack3 aufriss auge sog tunnel loch schritt hieb bruch einschlag zu".split()
subprocess.run([sys.executable, "szenenton.py", Z[:-1], "szenen/dimension.ogg"] + N, check=True)
