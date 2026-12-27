"""Simuliert gut gespielte Runden (pusten, trainieren, einkaufen, Rebirth) und zeigt die Zeit je Rebirth. Aufruf: python rebirth_simulation.py [alt|neu]
Werte wie in Daten.lua; bei Aenderungen dort hier mit aendern."""
import math, random, sys, statistics as st
ALT = [(0, 600, 1, 2, 1), (600, 1400, 2, 4, 6), (1400, 2400, 4, 7, 40), (2400, 3400, 7, 11, 250), (3400, 4400, 11, 16, 1600), (4400, 5400, 16, 22, 1e4)]
NEU = ALT + [(5400, 6420, 22, 29, 6e4), (6420, 7420, 29, 37, 4e5), (7420, 8420, 37, 46, 2.5e6)]
NEU10 = NEU + [(8420, 9420, 46, 56, 1.6e7)]  # Tiefsee
NEU11 = NEU10 + [(9420, 10420, 56, 67, 1e8)]  # Ruinen
NEU12 = NEU11 + [(10420, 11420, 67, 79, 6.2e8)]  # Void
SEIFEN = [(0, 1, 0), (500, 1.3, 0), (15e3, 1.7, .1), (150e3, 1.9, .15), (1e6, 2.1, .2), (5e6, 2.3, .25), (25e6, 2.5, .3), (100e6, 2.7, .4), (400e6, 2.9, .5), (1.5e9, 3.1, .6), (5e9, 3.3, .75), (15e9, 3.5, .9), (40e9, 3.7, 1.1), (100e9, 3.9, 1.3), (300e9, 4, 1.6)]
GERAET = [(0, 2), (2500, 8), (6e4, 20), (5e5, 35), (5e6, 55), (4e7, 80), (2.5e8, 110), (1.5e9, 150), (1e10, 200), (7.5e10, 260)]
AUSBAU = [(1e3, 8), (25e3, 10), (5e5, 12), (1e7, 14), (2e8, 16), (4e9, 18), (8e10, 20)]
INDEX = [2500, 25e3, 25e4, 2.5e6, 25e6, 25e7, 2.5e9, 25e9, 25e10, 25e11, 25e12, 25e13]
SELTEN = [(30, 1, 0), (30, 1, 0), (25, 2, .5), (10, 5, 1), (4, 12, 1), (.9, 30, 1), (.1, 100, 1)]
MUT = [(2, 1 / 8), (3, 1 / 25), (4, 1 / 60), (5, 1 / 150), (7, 1 / 400), (10, 1 / 1000)]
P_ALT = [150e6, 10e9, 100e9, 400e9, 2e12, 6e12, 20e12, 50e12, 150e12, 400e12]
P_NEU = [500e6, 2.5e12, 20e12, 120e12, 500e12, 1.5e15, 4.5e15, 12e15, 35e15, 100e15]  # Welten 1-9
P_10 = [500e6, 12e12, 120e12, 750e12, 3e15, 9e15, 28e15, 75e15, 220e15, 650e15]  # Welten 1-10 
P_11 = [500e6, 62e12, 680e12, 4.5e15, 18e15, 55e15, 170e15, 460e15, 1.4e18, 4e18]  # Welten 1-11
P_12 = [500e6, 420e12, 4.5e15, 28e15, 110e15, 340e15, 1e18, 2.7e18, 8.5e18, 22e18]  # Welten 1-12 (jetzt im Spiel)
def lauf(B, P, rng, training=.5):
    t = geld = 0; stufe, xp, seife, ger, pl, reb, tiere, idx, bel, zeiten, kum = 1, 0, 0, 0, 6, 0, [], set(), set(), [], []
    ende = B[-1][1]; erst = {}
    while reb < len(P) and t < 60 * 3600:
        s = stufe - 1; w = max(40, min((10 + 2 * s + .05 * s * s) * 10 * SEIFEN[seife][1], ende - 30))
        bi = next(i for i, b in enumerate(B) if w < b[1]); b = B[bi]; erst.setdefault(bi, t)
        g = (b[2] + (b[3] - b[2]) * (w - b[0]) / (b[1] - b[0])) * (1 + SEIFEN[seife][2] + .15) * rng.choice((1, 2, 2, 3, 3, 3, 5))
        gew = [a * g ** e for a, _, e in SELTEN]; art = rng.choices(range(7), gew)[0]; f = math.sqrt(max(g, 1)); r = rng.random()
        gr = 9 if r < min(.015 * f, .05) else 4 if r < min(.015 * f, .05) + min(.085 * f, .25) else 1; r = rng.random(); m = 1; q = min(g ** .25, 2)
        for mu, c in reversed(MUT):
            if r < c * q: m = mu; break
            r -= c * q
        tiere.append(b[4] * SELTEN[art][1] * gr * m); tiere.sort(reverse=True)
        while len(tiere) > pl: geld += 30 * tiere.pop()
        idx.add((bi, art))
        if bi not in bel and sum((bi, a) in idx for a in range(7)) == 7: bel.add(bi); geld += INDEX[bi]
        dt = 3 + 7 * math.sqrt(w / 10400) + 12; tr = dt * training / (1 - training); geld += sum(tiere) * 2 ** reb * (dt + tr); t += dt + tr
        xp += GERAET[ger][1] * tr / .8 * 1.1
        while xp >= stufe * stufe + 5 * stufe: xp -= stufe * stufe + 5 * stufe; stufe += 1
        if geld >= P[reb]: reb += 1; zeiten.append(t); geld = 0; stufe, xp = 1, 0; continue
        while True:   # kaufen, was hoechstens 1/4 des naechsten Rebirths kostet oder sich schnell rechnet
            k = [x for x in ((GERAET[ger + 1][0], "g") if ger < 9 else None, (SEIFEN[seife + 1][0], "s") if seife < 14 else None, next(((p, "p") for p, n in AUSBAU if n > pl), None)) if x and x[0] <= geld and x[0] <= P[reb] * .5]
            if not k: break
            p, a = min(k); geld -= p
            if a == "g": ger += 1
            elif a == "s": seife += 1
            else: pl = next(n for q_, n in AUSBAU if n > pl)
    return zeiten, erst
def zeige(name, B, P, n=40):
    L = [lauf(B, P, random.Random(i)) for i in range(n)]; Z = [z for z, _ in L if len(z) == len(P)]
    print(name, "fertig", len(Z), "/", n)
    if Z: M = [st.median(z[i] for z in Z) / 60 for i in range(len(P))]; print("  Rebirth nach min:", [round(x) for x in M], " Abstand:", [round(b - a) for a, b in zip([0] + M, M)])
    print("  Welt zuerst erreicht (min):", [round(st.median(e.get(i, 1e9) for _, e in L) / 60) for i in range(len(B))])
if __name__ == "__main__":
    zeige("alte Welten, alte Preise", ALT, P_ALT); zeige("neue Welten, alte Preise", NEU, P_ALT); zeige("9 Welten", NEU, P_NEU); zeige("10 Welten", NEU10, P_10); zeige("11 Welten", NEU11, P_11); zeige("12 Welten", NEU12, P_12)
