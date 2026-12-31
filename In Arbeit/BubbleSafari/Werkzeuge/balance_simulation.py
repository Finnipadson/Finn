"""Fortschritt ab neuem Spielstand fuer drei Spielertypen: Zeit bis zu jeder Welt, jedem Kauf, jedem Rebirth und die laengsten Durststrecken.
Werte kommen aus rebirth_simulation.py (gleich wie Daten.lua). Aufruf: python balance_simulation.py [Laeufe] [neu]   (neu = Werte im Spiel seit 31.12.2026, ohne = davor)"""
import math, random, statistics as st, sys
from rebirth_simulation import NEU12 as B, SEIFEN, GERAET, AUSBAU, INDEX, SELTEN, MUT, P_12 as P
NAMEN = "Wiese Pilzwald Sumpf Wueste Schnee Kristall Vulkan Grusel Gewitter Tiefsee Ruinen Void".split()
# Treffer schwach/gut/perfekt/max, Anteil Training, Extra-Sekunden je Wurf (Enthuellung, Laufen, Einsetzen), Anteil der Zeit mit x2-Training
TYPEN = {"Anfaenger": ((40, 42, 14, 4), .30, 20, 0), "Normal": ((20, 45, 27, 8), .40, 14, .1), "Gut": ((5, 30, 45, 20), .50, 10, .25)}
def bedarf(s): return (s * s + 5 * s) * max(1, s / XP_AB) ** XP_HOCH  # wie D.xpBedarf
XP_AB, XP_HOCH = 40, 0  # 0 = Kurve bis 30.12.2026
def lauf(typ, rng, S=SEIFEN, G=GERAET, A=AUSBAU, P=P, B=B, I=INDEX, stunden=40):
    treffer, training, extra, x2 = TYPEN[typ]
    t = geld = xp = seife = ger = serie = reb = 0; stufe, pl, tiere, idx, bel, log, faenge = 1, 6, [], set(), set(), {}, 0
    log["Welt 1"] = 0
    while reb < len(P) and t < stunden * 3600:
        s = stufe - 1; w = max(40, min((10 + 2 * s + .05 * s * s) * 10 * S[seife][1], B[-1][1] - 30))
        bi = next(i for i, b in enumerate(B) if w < b[1]); b = B[bi]
        for k in range(bi + 1): log.setdefault(f"Welt {k + 1}", t)
        z = rng.choices((1, 2, 3, 5), treffer)[0]; serie = min(serie + 1, 5) if z >= 3 else 0
        g = (b[2] + (b[3] - b[2]) * (w - b[0]) / (b[1] - b[0])) * (1 + S[seife][2] + serie * .1) * z
        art = rng.choices(range(7), [a * g ** e for a, _, e in SELTEN])[0] if faenge else 0
        f = math.sqrt(max(g, 1)); r = rng.random(); gr = 9 if r < min(.015 * f, .05) else 4 if r < min(.015 * f, .05) + min(.085 * f, .25) else 1
        r = rng.random(); m = 1; q = min(max(g, 1) ** .25, 2)
        for mu, c in reversed(MUT):
            if r < c * q: m = mu; break
            r -= c * q
        faenge += 1; tiere.append(b[4] * SELTEN[art][1] * gr * m); tiere.sort(reverse=True)
        while len(tiere) > pl: geld += 30 * tiere.pop()
        idx.add((bi, art))
        if bi not in bel and all((bi, a) in idx for a in range(7)): bel.add(bi); geld += I[bi]; log[f"Index {bi + 1}"] = t
        dt = 3 + 7 * math.sqrt(min(w, 10400) / 10400) + extra; tr = dt * training / (1 - training); t += dt + tr; geld += sum(tiere) * 2 ** reb * (dt + tr)
        xp += G[ger][1] * tr / .8 * (1 + x2)
        while xp >= bedarf(stufe): xp -= bedarf(stufe); stufe += 1
        if geld >= P[reb]:
            reb += 1; log[f"Rebirth {reb}"] = t; geld = xp = 0; stufe = 1; continue
        while True:
            k = [x for x in ((G[ger + 1][0], "Geraet", ger + 2) if ger < len(G) - 1 else None, (S[seife + 1][0], "Seife", seife + 2) if seife < len(S) - 1 else None,
                 next(((p, "Plaetze", n) for p, n in A if n > pl), None)) if x and x[0] <= geld and x[0] <= P[reb] * .5]
            if not k: break
            p, a, n = min(k); geld -= p; log[f"{a} {n}"] = t
            if a == "Geraet": ger += 1
            elif a == "Seife": seife += 1
            else: pl = n
    return log
def med(L, k): v = [l.get(k, 1e9) for l in L]; return st.median(v) / 60
def f(x): return "  -  " if x > 1e6 else f"{x:5.1f}" if x < 100 else f"{x:5.0f}"
def zeige(n=60, **kw):
    for typ in TYPEN:
        L = [lauf(typ, random.Random(i), **kw) for i in range(n)]
        print(f"\n== {typ} (Minuten, Mittelwert aus {n} Laeufen)")
        for name, ks in (("Welt", range(1, 13)), ("Geraet", range(2, 11)), ("Seife", range(2, 16)), ("Plaetze", range(8, 21, 2)), ("Rebirth", range(1, 11))): print(f"{name:8}", " ".join(f(med(L, f'{name} {k}')) for k in ks))
        alle = sorted({k for l in L for k in l if not k.startswith("Index")}, key=lambda k: med(L, k)); z = [(med(L, k), k) for k in alle if med(L, k) < 1e6]
        print("laengste Pausen:", "; ".join(f"{b - a:.0f} min vor {k}" for b, a, k in sorted(((y[0], x[0], y[1]) for x, y in zip(z, z[1:])), key=lambda v: v[1] - v[0])[:5]))
NEU = dict(S=SEIFEN[:5] + [(p, *x[1:]) for p, x in zip((8e6, 60e6, 600e6, 6e9, 60e9, 600e9, 6e12, 60e12, 500e12, 4e15), SEIFEN[5:])], G=GERAET[:4] + [(p, x[1]) for p, x in zip((8e6, 120e6, 2.5e9, 60e9, 1.5e12, 4e13), GERAET[4:])],
           A=AUSBAU[:3] + [(15e6, 14), (1e9, 16), (120e9, 18), (2e13, 20)], P=[500e6, 50e9, 2.5e12, 80e12, 1.5e15, 20e15, 150e15, 600e15, 2e18, 6e18])  # dazu XP_HOCH = 7 ab Level 30
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    if "neu" in sys.argv: XP_AB, XP_HOCH = 30, 7; zeige(n, stunden=90, **NEU)
    else: zeige(n)
