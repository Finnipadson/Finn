"""Bubble Safari: kuerzt die gemalten Boeden und Seiten von Wueste, Schnee und Kristallhoehle auf je 1000 Einheiten.
Nimmt die fertigen Bilder aus welten_boden/ und welten_seiten/, schneidet Stuecke heraus und sucht an jeder Schnittstelle die Naht mit dem kleinsten
Farbunterschied (Pixel bleiben scharf, nichts wird ueberblendet). Ausgabe: kurz/. Nur geaenderte Bilder werden neu gespeichert, die uebrigen in plan.json auf das alte Bild verwiesen.
Aufruf (in Texturen/): python welten_kuerzen.py"""
import json, os, numpy as np
from PIL import Image
AUS = "kurz"; os.makedirs(AUS, exist_ok=True)
A0, BIS_B, BIS_S = 2400, 6620, 6660                 # ab hier wird gearbeitet; 1 Pixel = 0.5 Einheiten
lade = lambda p, w, h: np.asarray(Image.open(p).convert("RGB").resize((w, h), 0)).copy()
# Boden: Bild 600 x (6 px je Einheit) -> Zeilen = z, Spalten = x (Orientierung wie gespeichert)
def b_roh(z):
    l = min(100, BIS_B - z); return lade(f"welten_boden/b_{z // 100:02d}.png", 200, l * 2)
def b_teile(): return [b_roh(z) for z in range(A0, BIS_B, 100)]
def s_roh(name, i):
    t = lade(f"welten_seiten/{name}_{i:02d}.png", 408, 336); return t[:, ::-1] if name == "l" else t
def seite(name):                                    # Zeilen = Hoehe, Spalten = z; zuletzt auf Zeilen = z drehen
    t = [s_roh(name, i)[:, 4:404] for i in range(A0 // 200, 34)]
    return np.concatenate(t, 1)[:, :(BIS_S - A0) * 2].transpose(1, 0, 2)
# Richtung der Bodenbilder pruefen: Nahtfehler zwischen Nachbarn vorwaerts/rueckwaerts
B = b_teile(); d = lambda a, b: np.abs(a.astype(int) - b).mean()
vor = np.mean([d(B[i][-1], B[i + 1][0]) for i in range(20)]); rueck = np.mean([d(B[i][0], B[i + 1][-1]) for i in range(20)])
DREH = rueck < vor
print("Boden: vor %.1f rueck %.1f" % (vor, rueck))
if DREH: B = [b[::-1] for b in B]
boden = np.concatenate(B); L, R = seite("l"), seite("r")
print(boden.shape, L.shape)
W = 14                                              # Naht darf +-14 Einheiten wandern
def naht(M, a, l):
    """beste Trennlinie zwischen M[z] und M[z+l] um z=a; gibt Kosten und z-Pixel je Spalte"""
    i = (a - A0) * 2; p, q = M[i - 2 * W:i + 2 * W].astype(float), M[i + 2 * l - 2 * W:i + 2 * l + 2 * W].astype(float)
    e = np.abs(p - q).sum(2); e = e + np.vstack([e[1:], e[-1:]]); K = e.copy()   # Pfad quer: Spalten = Schritte
    for c in range(1, K.shape[1]):
        v = K[:, c - 1]; K[:, c] += np.minimum(np.minimum(np.r_[1e9, v[:-1]], np.r_[v[1:], 1e9]) + 6, v)
    n = np.empty(K.shape[1], int); n[-1] = K[:, -1].argmin()
    for c in range(K.shape[1] - 2, -1, -1):
        o = np.arange(max(0, n[c + 1] - 1), min(K.shape[0], n[c + 1] + 2)); n[c] = o[(K[o, c] + 6 * (o != n[c + 1])).argmin()]
    return K[:, -1].min() / K.shape[1], n + i - 2 * W
SUCHE = [("Wueste", 200, [(2480, 2700), (3040, 3340)]), ("Schnee", 200, [(3650, 3658)]), ("Schnee", 200, [(4370, 4740)]), ("Kristall", 400, [(5070, 5340)]), ("Kristall", 200, [(6030, 6340)])]
schnitte = []
for welt, l, bereiche in SUCHE:
    k = []
    for a, b in bereiche:
        for z in range(a, b + 1, 2): k.append((naht(boden, z, l)[0] * 1.5 + naht(L, z, l)[0] + naht(R, z, l)[0], z))
    k.sort(); print(welt, l, [(round(x), z) for x, z in k[:6]], "Mittel", round(np.mean([x for x, _ in k])))
    schnitte.append((k[0][1], l))
def kuerze(M):
    M = M.copy()
    for a, l in reversed(schnitte):
        n = naht(M, a, l)[1]; i = (a - A0) * 2; neu = np.concatenate([M[:i], M[i + 2 * l:]])
        for z in range(i - 2 * W, i + 2 * W): neu[z] = np.where((z <= n)[:, None], M[z], M[z + 2 * l])
        M = neu
    return M
bo, li, re = kuerze(boden), kuerze(L), kuerze(R)
plan = {"schnitte": schnitte, "boden": [], "l": [], "r": []}
def ablage(art, i, bild, alte, gr):
    for name, a in alte:
        if a.shape == bild.shape and (a == bild).all(): plan[art].append("alt:" + name); return
    n = f"{'b' if art == 'boden' else art}_{i:02d}"; Image.fromarray(bild).resize(gr, 0).save(f"{AUS}/{n}.png", optimize=True); plan[art].append("neu:" + n)
for f in os.listdir(AUS):
    if f.endswith(".png"): os.remove(f"{AUS}/{f}")
altb = [(f"b_{z // 100:02d}", b_roh(z)) for z in range(A0, BIS_B, 100)]
for i in range(int(np.ceil(len(bo) / 200))):
    t = bo[i * 200:i * 200 + 200]; ablage("boden", i, t[::-1] if DREH else t, altb, (600, len(t) * 3))
for name, M in (("l", li), ("r", re)):
    alt = [(f"{name}_{i:02d}", lade(f"welten_seiten/{name}_{i:02d}.png", 408, 336)) for i in range(12, 34)]
    vorn = s_roh(name, 11)[:, 400:404] ; vorn = L[:4].transpose(1, 0, 2) * 0 + vorn          # 2 Einheiten Rand von der Welt davor
    A = M.transpose(1, 0, 2); pad = np.concatenate([vorn, A, np.repeat(A[:, -1:], 404, 1)], 1)
    for i in range(int(np.ceil(A.shape[1] / 400))):
        t = pad[:, i * 400:i * 400 + 408]; ablage(name, i, t[:, ::-1] if name == "l" else t, alt, (816, 672))
json.dump(plan, open(f"{AUS}/plan.json", "w"), indent=1)
print("neu:", sum(x.startswith("neu") for k in ("boden", "l", "r") for x in plan[k]), "alt:", sum(x.startswith("alt") for k in ("boden", "l", "r") for x in plan[k])); print(plan)
# Kontrollbild der Nahtstellen (Mitte = Naht), liegend: links = vorher
z = 0; reihen = []
for a, l in schnitte:
    p = (a - A0 - z) * 2; z += l
    reihen.append(np.concatenate([M[max(0, p - 160):p + 160].transpose(1, 0, 2) for M in (li[:, :], bo, re)]))
    print("Naht neu bei z", A0 + p // 2)
Image.fromarray(np.concatenate([np.pad(r, ((0, 0), (0, 8), (0, 0))) for r in reihen], 1)).save(f"{AUS}/naehte.png")
