"""Einzelblaetter (FRONT | SIDE | BACK | 3/4 oben, TOP VIEW im letzten Kasten) -> BubbleSafari/Pets/_scan/<tier>.npz (Zeile 0) mit sauberen Masken.
Flutet vom Rand durch alles, was Hintergrund oder Bodenschatten ist (hell und nicht waermer als blau); der Rest ist Figur.
python pet_scan_vulkan.py [tier ...]"""
import sys, os, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); KON = os.path.join(HERE, "..", "..", "BubbleSafari", "Konzepte"); AUS = os.path.join(HERE, "..", "BubbleSafari", "Pets", "_scan"); SC = .7
B = {  # Spaltengrenzen front/side/back/q34 (Originalpixel), Boden (Zeile unter den Fuessen), TOP-Kasten
 "lavasalamander": ((5, 340, 886, 1204, 1668), 402, (1181, 540, 1432, 854)), "magmakaefer": ((0, 340, 830, 1200, 1668), 402, (1155, 532, 1425, 852)),
 "flammenschlange": ((10, 380, 830, 1230, 1660), 438, (1170, 540, 1427, 856)), "feuerwolf": ((0, 315, 892, 1206, 1670), 438, (1192, 538, 1426, 858)),
 "magmaraptor": ((40, 310, 900, 1160, 1670), 434, (1202, 536, 1422, 858)), "obsidiannashorn": ((5, 307, 906, 1196, 1668), 418, (1184, 536, 1422, 858)),
 "phoenix": ((0, 385, 798, 1202, 1670), 438, (1163, 536, 1426, 858)),
 # Gruselwald (Welt 8)
 "kuerbisfledermaus": ((0, 457, 771, 1223, 1672), 418, (1166, 540, 1430, 856)), "laternenratte": ((0, 322, 865, 1187, 1668), 444, (1188, 538, 1426, 858)),
 "geistereule": ((0, 422, 790, 1212, 1668), 436, (1163, 538, 1427, 858)), "schattenwolf": ((0, 320, 897, 1180, 1672), 436, (1193, 536, 1422, 859)),
 "fluchbaumbaer": ((0, 424, 774, 1228, 1668), 455, (1194, 540, 1433, 859)), "geisterpferd": ((0, 308, 882, 1168, 1672), 434, (1187, 538, 1427, 857)),
 "skeletthirsch": ((0, 362, 803, 1190, 1668), 472, (1218, 563, 1428, 857)),
 # Gewitterberge (Welt 9); Paare (x0, x1) je Ansicht, wenn sich Fluegelspitzen ueberschneiden
 "sturmfalke": ((0, 411, 807, 1248, 1668), 436, (1148, 536, 1425, 857)), "blitzigel": ((0, 365, 848, 1208, 1668), 424, (1172, 536, 1425, 856)),
 "donnerwidder": ((0, 386, 830, 1220, 1668), 428, (1182, 538, 1424, 853)), "blitzpanther": ((0, 314, 869, 1182, 1670), 436, (1195, 538, 1425, 857)),
 "sturmstier": ((0, 333, 848, 1167, 1670), 431, (1195, 539, 1428, 857)), "donnerdrache": (((0, 432), (413, 829), (814, 1219), (1216, 1668)), 443, (1192, 531, 1431, 855)),
 "wolkengreif": (((0, 423), (423, 852), (828, 1230), (1221, 1668)), 428, (1198, 531, 1440, 838)),
 # Tiefsee-Graben (Welt 10)
 "stachelkugelfisch": ((0, 425, 835, 1250, 1670), 416, (1170, 541, 1427, 857)), "leuchtkrabbe": ((0, 404, 806, 1215, 1670), 404, (1155, 540, 1425, 855)),
 "korallenschildkroete": ((0, 358, 840, 1204, 1670), 416, (1151, 537, 1426, 849)), "panzerhai": ((0, 318, 868, 1190, 1670), 430, (1165, 541, 1427, 857)),
 "riesenaal": (((0, 297), (293, 896), (896, 1200), (1200, 1670)), 434, (1168, 541, 1427, 857)), "seedrache": ((0, 380, 790, 1200, 1670), 446, (1197, 541, 1427, 857)),
 "krake": ((0, 404, 800, 1216, 1670), 444, (1178, 541, 1440, 858))}
WEISS = {"donnerwidder", "wolkengreif"}                                             # weisses Fell: nur ganz reiner Hintergrund gilt als Luecke
WEG = {"riesenaal": (("side", 293, 260, 298, 434),), "wolkengreif": (("back", 820, 230, 852, 340), ("back", 1215, 290, 1232, 428), ("side", 829, 60, 852, 210))}   # Stuecke der Nachbaransicht
def label(m):
    """4er-Nachbarschaft ueber Zeilenlaeufe (schnell, ohne scipy)."""
    el = [0]; L = np.zeros(m.shape, np.int32); alt = []
    def f(i):
        while el[i] != i: el[i] = el[el[i]]; i = el[i]
        return i
    for z in range(m.shape[0]):
        d = np.diff(np.concatenate([[0], m[z].astype(np.int8), [0]])); A, E = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; neu = []; k = 0
        for a, e in zip(A, E):
            el.append(len(el)); i = len(el) - 1; L[z, a:e] = i; neu.append((a, e, i))
            for a2, e2, i2 in alt:
                if a2 >= e: break
                if e2 > a: x, y = f(i), f(i2); el[max(x, y)] = min(x, y)
        alt = neu
    w = np.array([f(i) for i in range(len(el))]); return np.unique(w[L], return_inverse=True)[1].reshape(m.shape)
klein = lambda c, w, h: np.asarray(Image.fromarray(c).resize((w, h), Image.BOX))
def maske(c, loch):
    c = c.astype(int); mx = c.max(2); warm = c[..., 0] - c[..., 2]
    frei = ((mx > 165) & (warm < 6) & (mx - c.min(2) < 60)).astype(np.uint8)          # Hintergrund, Schatten
    b = int(c.shape[0] * .93); frei[b:] |= ((mx > 105) & (warm < 2) & (mx - c.min(2) < 60)).astype(np.uint8)[b:]   # Schatten am Boden
    L = label(frei); n = L.max() + 1; rand = set(L[0]) | set(L[:, 0]) | set(L[:, -1]) | set(L[-1]); rand.discard(int(L.flat[np.argmin(frei)]))
    m = ~np.isin(L, list(rand)); area = np.bincount(L.ravel()); H = c.shape[0]
    for i in range(n):
        if i in rand or area[i] < loch or i == L.flat[np.argmin(frei)]: continue
        q = L == i; bg = np.median(np.abs(c[q] - np.array([245, 246, 251])).max(1))
        if bg < (15 if GRUSEL else 7): m[q] = False                                                       # echte Luecke (Tageslicht), keine Zaehne
    L = label(m); g = np.bincount(L.ravel()); return m & np.isin(L, np.nonzero(g > 1500)[0])
for t in sys.argv[1:] or B:
    GRUSEL = list(B).index(t) > 6 and t not in WEISS
    sp, bod, top = B[t]; a = np.asarray(Image.open(os.path.join(KON, f"ansichten-{t}.webp")).convert("RGB")); D, dbg = {"bg": np.array([245, 246, 251]) / 255}, []
    for v, (x0, y0, x1, y1) in zip(("front", "side", "back", "q34", "top"), [(sp[i], 0, sp[i + 1], bod) if len(sp) == 5 else (sp[i][0], 0, sp[i][1], bod) for i in range(4)] + [top]):
        c = a[y0:y1, x0:x1].copy()
        for w_, i0, j0, i1, j1 in WEG.get(t, ()):
            if w_ == v: c[j0:j1, max(0, i0 - x0):max(0, i1 - x0)] = (245, 246, 251)
        m = maske(c, 90); ys, xs = np.nonzero(m); Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rand = [k for k, z in (("links", X0 == 0), ("rechts", X1 == x1 - x0), ("oben", Y0 == 0)) if z]
        w, h = round((X1 - X0) * SC), round((Y1 - Y0) * SC); r = klein(c[Y0:Y1, X0:X1], w, h); k = klein((m[Y0:Y1, X0:X1] * 255).astype(np.uint8), w, h) > 127
        bx = [round((x0 + X0) * SC), round((y0 + Y0) * SC)]; D[f"0_{v}_rgb"] = r.astype(np.float32) / 255; D[f"0_{v}_m"] = k; D[f"0_{v}_box"] = np.array(bx + [bx[0] + w, bx[1] + h]); print(t, v, w, "x", h, "RAND" if rand else "", *rand)
        g = r.copy(); g[~k] = (g[~k] * .3 + np.array([255, 0, 255]) * .7).astype(np.uint8); dbg.append(np.pad(g, ((max(0, 330 - h), 0), (4, 4), (0, 0)), constant_values=255))
    np.savez_compressed(os.path.join(AUS, f"{t}.npz"), **D); Image.fromarray(np.concatenate(dbg, 1)).save(os.path.join(AUS, f"{t}_debug.png"))
