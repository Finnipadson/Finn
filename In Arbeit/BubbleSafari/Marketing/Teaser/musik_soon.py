"""Eigener Sound fuer den 12-s-Teaser (selbst erzeugt, keine fremden Samples). 120 BPM: 0 Auftakt, 1.5 Spawn, 5.5 Tor (Aufbau), 6.5 Drop (Welten), 10.5 Void (Schluss).
Aufruf: python musik_soon.py froh|dunkel <ziel.wav>"""
import sys, wave
import numpy as np
ART, ZIEL = sys.argv[1:3]
SR, L = 44100, 12.0
N = int(SR * L); rng = np.random.default_rng(11)
trocken, pump, hall = (np.zeros((N + SR * 3, 2)) for _ in range(3))  # pump = weicht dem Kick aus, hall = bekommt Raum
ton = lambda m: 440 * 2 ** ((m - 69) / 12)
zeit = lambda d: np.arange(int(d * SR)) / SR
def dazu(spur, t, s, pan=0.0, raum=0.0):
    i = int(round(t * SR)); st = np.stack([s * np.sqrt(.5 - pan / 2), s * np.sqrt(.5 + pan / 2)], 1) * 1.414
    spur[i:i + len(s)] += st
    if raum: hall[i:i + len(s)] += st * raum
def filt(s, lo=0, hi=22050):
    S = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1 / SR); S *= 1 / np.sqrt(1 + (f / hi) ** 8)
    if lo: S *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 8)
    return np.fft.irfft(S, len(s))
ende = lambda s, d=.01: s * np.minimum(1, np.arange(len(s))[::-1] / (d * SR))
def saege(f, t, hell):
    k = np.arange(1, max(2, int(min(hell, 15000) / f)) + 1); ph = rng.uniform(0, 6.28)
    return sum(np.sin(2 * np.pi * f * j * t + ph * j) / j for j in k) * .55
kick = lambda: (lambda t: np.tanh(2.2 * np.sin(2 * np.pi * (47 * t + 7.5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 8)) + filt(rng.standard_normal(len(t)), 2500) * np.exp(-t * 300) * .3)(zeit(.35))
def klatsch():
    t = zeit(.3); r = filt(rng.standard_normal(len(t)), 900, 7500); h = sum(np.exp(-np.maximum(t - d, 0) * 130) * (t >= d) for d in (0, .011, .022)) * .5 + np.exp(-t * 17) * .55
    return r * h * .55
hihat = lambda ab: (lambda t: filt(rng.standard_normal(len(t)), 7000) * np.exp(-t * ab) * .3)(zeit(.18))
def glocke(m, d=.5):  # heller Zupfton
    t = zeit(d); f = ton(m); return ende(np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 16) * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * 6.5) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 11)) * np.minimum(t / .002, 1)
def kuhglocke(m, d=.34):  # typischer Phonk-Klang, selbst gerechnet
    t = zeit(d); f = ton(m); s = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.504 * t)); return ende(np.tanh(filt(s, 350, 5200) * 1.3) * np.exp(-t * 8.5)) * .6
def flaeche(ms, d, hell):
    t = zeit(d); s = sum(saege(ton(m) * v, t, hell) for m in ms for v in (.994, 1.0, 1.006)); return ende(filt(s, 180, hell), .03) * np.minimum(t / .008, 1) / len(ms) / 1.6
def bass(m, d, dreck):
    t = zeit(d); f = ton(m); s = np.sin(2 * np.pi * f * t) + .35 * saege(f, t, 900); return ende(np.tanh(s * dreck) / np.tanh(dreck), .015) * np.minimum(t / .004, 1)
def blase(f):
    t = zeit(.14); return np.sin(2 * np.pi * (f * t + f * 4.2 * t * t)) * np.exp(-t * 22)
froh = ART == "froh"
# je 1 s ein Akkord (2 Schlaege); Grundton Bass, Akkord
AKK = [(41, (65, 69, 72, 76)), (43, (67, 71, 74)), (45, (69, 72, 76)), (48, (67, 72, 76))] if froh else [(41, (65, 68, 72)), (37, (65, 68, 73)), (39, (63, 67, 70)), (36, (64, 67, 72))]
# Melodie: (Schlag im 4-s-Bogen, Ton, Laenge in Schlaegen) - eigener Haken
MEL = [(0, 84), (.75, 81), (1.5, 79), (2, 83), (2.75, 79), (3.5, 74), (4, 81), (4.5, 84), (5, 88), (5.75, 86), (6.5, 84), (7, 79), (7.5, 81)] if froh else \
      [(0, 77), (.5, 77), (.75, 80), (1.5, 77), (2, 73), (2.75, 77), (3.25, 80), (4, 75), (4.5, 75), (4.75, 79), (5.5, 82), (6, 84), (6.75, 79), (7.25, 76), (7.5, 72)]
stimme = glocke if froh else kuhglocke
kicks = []
def k(t, v=1.0): kicks.append(t); dazu(trocken, t, kick() * .8 * v)
# Auftakt
for h, m in ((0, 72), (.25, 76), (.5, 79), (.75, 84), (1.0, 79), (1.25, 88)): dazu(pump, h, stimme(m if froh else m - 7 - (m in (76, 88))), (-1) ** int(h * 4) * .3, .5) if froh else dazu(pump, h, kuhglocke((65, 68, 72, 77, 72, 80)[int(h * 4)]) * .8, 0, .5)
dazu(pump, 0, flaeche(AKK[0][1], 1.5, 900) * .35, 0, .3)
# Spawn 1.5-5.5
for i in range(8):
    t = 1.5 + i * .5; g, a = AKK[i // 2]
    k(t, .85); dazu(trocken, t + .25, hihat(38) * .8, .2)
    if i % 2: dazu(trocken, t, klatsch() * .75, 0, .18)
    for h in ((0, .25) if froh else (0, .375)): dazu(pump, t + h, bass(g, .22, 1.2) * .3)
    if froh: dazu(pump, t + .25, flaeche(a, .2, 2600) * .32, 0, .25)
for b, m in MEL: dazu(pump, 1.5 + b * .5, stimme(m) * .40, .25 * np.sin(b * 2), .3)
# Tor 5.5-6.5: Aufbau, kurz Luft holen, Drop
t = zeit(.92); r = rng.standard_normal(len(t)); dazu(pump, 5.5, filt(r, 1200) * (t / .92) ** 2.2 * .3, 0, .3)
dazu(pump, 5.5, np.sin(2 * np.pi * np.cumsum(220 * 2 ** (2.2 * t / .92)) / SR) * (t / .92) ** 1.5 * .16, 0, .2)
for h in (0, .25, .5, .625, .75, .8125, .875): dazu(trocken, 5.5 + h, klatsch() * (.35 + .5 * h), 0, .15)
k(5.5, .8); dazu(pump, 5.5, bass(AKK[3][0] if not froh else 43, .4, 1.2) * .3)
# Drop 6.5-10.5
cr = zeit(1.6); dazu(trocken, 6.5, filt(rng.standard_normal(len(cr)), 4000) * np.exp(-cr * 3) * .28, .1, .2)
for i in range(8):
    t = 6.5 + i * .5; g, a = AKK[i // 2]
    k(t); dazu(trocken, t + .25, hihat(22), -.15); dazu(trocken, t + .125, hihat(70) * .5, .35); dazu(trocken, t + .375, hihat(70) * .5, -.35)
    if i % 2: dazu(trocken, t, klatsch(), 0, .2)
    if froh:
        for h in (0, .25, .375): dazu(pump, t + h, bass(g + (12 if h == .375 else 0), .12 if h else .22, 1.6) * .4)
    elif i % 2 == 0: dazu(pump, t, bass(g - 0, .46, 3.2) * .44); dazu(pump, t + .625, bass(g + 0, .34, 3.2) * .40)
    dazu(pump, t, flaeche(a, .46 if froh else .3, 6500 if froh else 2200) * (.55 if froh else .4), 0, .25)
for b, m in MEL:
    dazu(pump, 6.5 + b * .5, stimme(m) * .5, 0, .3); dazu(pump, 6.5 + b * .5, (flaeche((m,), .2, 7000) * .33 if froh else kuhglocke(m + 12) * .22), 0, .25)
# Void 10.5: grosser Schluss
k(10.5, 1.15); cr = zeit(1.4); dazu(trocken, 10.5, filt(rng.standard_normal(len(cr)), 3000) * np.exp(-cr * 3.5) * .3, 0, .3)
sl = (60, 64, 67, 72, 76) if froh else (53, 60, 65, 68, 72)
dazu(pump, 10.5, flaeche(sl, 1.3, 5000) * np.exp(-zeit(1.3) * 2.2) * .8, 0, .4); dazu(pump, 10.5, bass(36 if froh else 29, 1.2, 1.8) * np.exp(-zeit(1.2) * 2) * .5)
for i, m in enumerate((84, 88, 91, 96) if froh else (77, 80, 84)): dazu(pump, 10.5 + i * .125, stimme(m) * .4, (i - 1.5) / 4, .5)
for i, s in enumerate((0, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5, 10.5)): dazu(trocken, s, blase(430 + 60 * (i % 4)) * .3, .3 * (-1) ** i, .3)  # Blasen-Plopp = Erkennungszeichen
# Mischen: Kick drueckt pump weg, Hall, Summe
tt = np.arange(len(pump)) / SR; duck = np.ones(len(pump))
for s in kicks: d = tt - s; duck *= np.where((d >= 0) & (d < .4), 1 - .72 * np.exp(-np.maximum(d, 0) * 9), 1)
he = zeit(1.3); n2 = 1 << 20; H = np.stack([np.fft.irfft(np.fft.rfft(hall[:, c], n2) * np.fft.rfft(filt(rng.standard_normal(len(he)), 350, 6000) * np.exp(-he * 5) * .035, n2), n2)[:len(hall)] for c in (0, 1)], 1)
m = (trocken + (pump + H) * duck[:, None])[:N]
m = np.tanh(m * 1.15); m[-int(.22 * SR):] *= np.linspace(1, 0, int(.22 * SR))[:, None] ** 1.5; m *= .89 / np.abs(m).max()
with wave.open(ZIEL, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes())
