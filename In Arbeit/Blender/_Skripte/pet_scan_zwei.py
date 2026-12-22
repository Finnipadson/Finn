# Blaetter mit nur FRONT | SIDE (Pets der letzten Runde) -> _scan/<pet>.npz (Zeile 0, ohne back/top) + _scan/zwei_debug.png
# python pet_scan_zwei.py [pet ...]
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voxel_pets_scan as vs
H_ = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(H_, "..", "..", "BubbleSafari", "Konzepte"); D = os.path.join(H_, "..", "BubbleSafari", "Pets", "_scan")
P, S, N = "ansichten-pilzwald-selten", "ansichten-sumpf-selten", "ansichten-schnee-selten"
# pet: (Blatt, Skala, front-Kasten, side-Kasten, Luecken bis z px (front, side))
T = {"glimmereule": (P, 1, (500, 76, 975, 362), (992, 76, 1520, 362), (1, 1)), "pilzkoenigbaer": (P, 1, (500, 372, 975, 658), (992, 372, 1520, 658), (30, 30)),
     "wurzelgeistelch": (P, 1, (500, 667, 975, 1010), (992, 667, 1520, 1010), (100, 110)),
     "seerosenkrokodil": (S, 1, (404, 70, 955, 322), (972, 70, 1655, 322), (40, 60)), "irrlichtreiher": (S, 1, (404, 337, 955, 618), (972, 337, 1655, 618), (80, 90)),
     "nebelschlange": (S, 1, (404, 632, 955, 928), (972, 632, 1655, 928), (0, 0)),
     "schneeleopard": (N, 1, (336, 121, 872, 360), (888, 121, 1520, 360), (60, 70)), "eisrentier": (N, 1, (336, 370, 872, 668), (888, 370, 1520, 668), (100, 110)),
     "yeti": (N, 1, (336, 676, 872, 1010), (888, 676, 1520, 1010), (90, 0)),
     "fruehlingseinhorn": ("ansichten-fruehlingseinhorn", 0.4, (190, 62, 625, 850), (770, 62, 1520, 850), (80, 85))}
ADD = {('yeti', 'front'): [[(134, 96), (172, 96), (200, 120), (192, 180), (92, 190), (97, 150)], [(372, 96), (412, 96), (448, 150), (454, 190), (357, 180), (347, 120)]], ('schneeleopard', 'front'): [[(139, 190), (161, 160), (211, 160), (211, 205), (139, 205)], [(343, 160), (391, 160), (413, 190), (413, 205), (343, 205)]]}      # weisses Fell in Hintergrundfarbe: von Hand ergaenzt (Pixel im Kasten)
FOOT = {"glimmereule": ((10, (58, 105), (113, 160)), (8, (28, 114))), "pilzkoenigbaer": ((14, (50, 105), (160, 218)), (12, (48, 136), (170, 236))),
        "wurzelgeistelch": ((12, (103, 163), (204, 264)), (12, (58, 138), (170, 293))), "seerosenkrokodil": ((22, (0, 96), (254, 340)), (25, (100, 277), (373, 462))),
        "irrlichtreiher": ((10, (18, 108)), (10, (70, 150))), "nebelschlange": ((14, (14, 306)), (14, (14, 350))), "schneeleopard": ((30, (0, 116), (169, 284)), (20, (73, 180), (250, 366))),
        "eisrentier": ((12, (67, 112), (152, 198)), (12, (47, 111), (179, 244))), "yeti": ((14, (101, 194), (212, 302)), (10, (58, 156), (209, 328))),
        "fruehlingseinhorn": ((8, (34, 75), (86, 128)), (8, (43, 98), (136, 207)))}   # Fuesse von Hand: unter z px gilt nur, was in diesen x-Bereichen liegt (Rest = Schatten)
def gaps(c, m, bg, z):
    """Hintergrund und Bodenschatten sind GLATT (kaum Helligkeitswechsel im 5x5-Fenster), Fell hat Blockkanten."""
    g = c.mean(-1); p = np.pad(g, 2, mode="edge"); w = np.lib.stride_tricks.sliding_window_view(p, (5, 5)); rg = w.max((-1, -2)) - w.min((-1, -2))
    dist = np.sqrt(((c - bg) ** 2).sum(-1)); H = c.shape[0]; gr = np.nonzero(m.any(1))[0].max(); rows = np.arange(H)[:, None]
    cand = (rg < 0.035) & (dist < 0.075) & (rows > gr - z)                      # Tageslicht zwischen den Beinen
    cand |= (rg < 0.05) & (dist < 0.42) & (c.min(-1) > 0.42) & (rows > gr - 30)  # Schatten am Boden
    lab, k = vs.components(cand); sz = np.bincount(lab.ravel()); cut = np.isin(lab, [i for i in range(1, k + 1) if sz[i] >= 70])
    q = np.pad(cut, 2); grow = np.lib.stride_tricks.sliding_window_view(q, (5, 5)).any((-1, -2))      # Rand der Luecke (Antialiasing)
    out = m & ~(grow & ((dist < 0.2) | (rows > gr - 12) & (c.min(-1) > 0.55)))
    lab, k = vs.components(out); sz = np.bincount(lab.ravel()); return out & np.isin(lab, [i for i in range(1, k + 1) if sz[i] >= 60])
want = sys.argv[1:] or list(T); tiles = []
for p in want:
    f, sc, fb, sb, gz = T[p]; im = Image.open(os.path.join(K, f + ".webp")).convert("RGB")
    out = {}; row = []
    for v, b, z in (("front", fb, gz[0]), ("side", sb, gz[1])):
        c = im.crop(b); c = c.resize((round(c.width * sc), round(c.height * sc)), Image.LANCZOS); c = np.asarray(c).astype(np.float32) / 255
        bg = np.median(np.concatenate([c[:6].reshape(-1, 3), c[:, :6].reshape(-1, 3), c[:, -6:].reshape(-1, 3)]), 0); r = vs.cell_mask(c, bg); m = gaps(c, r[0] if isinstance(r, tuple) else r, bg, z)
        if (p, v) in ADD:
            t = Image.new("L", m.shape[::-1]); [ImageDraw.Draw(t).polygon(q, fill=1) for q in ADD[p, v]]; m = m | np.asarray(t).astype(bool)
        g = np.nonzero(m.any(1))[0].max()                                       # duenne Schattenstreifen am Boden: senkrechte Oeffnung
        b0 = m[g - 26:g + 1]; op = np.zeros_like(b0); k = 8
        for i in range(b0.shape[0] - k + 1): op[i:i + k] |= b0[i:i + k].all(0)
        m = m.copy(); m[g - 26 + k:g + 1] = op[k:]
        zf, *iv = FOOT[p][v == "side"]; x0 = np.nonzero(m.any(0))[0].min(); ok = np.zeros(m.shape[1], bool)
        for a_, b_ in iv: ok[x0 + a_:x0 + b_] = True
        m[g + 1 - zf:] &= ok
        lab, nn = vs.components(m); sz = np.bincount(lab.ravel()); m &= np.isin(lab, [i for i in range(1, nn + 1) if sz[i] >= 60])
        ys, xs = np.nonzero(m); s = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        out[f"0_{v}_rgb"], out[f"0_{v}_m"] = c[s], m[s]; out[f"0_{v}_box"] = np.array([xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]); print(p, v, m[s].shape[::-1])
        d = c.copy(); d[~m] = d[~m] * 0.35 + np.array([1, .1, .3]) * 0.65; row.append(d[s])
    np.savez_compressed(os.path.join(D, p + ".npz"), bg=bg, **out)
    tiles.append(row)
W, Hh = 420, 330; o = np.ones((Hh * ((len(tiles) + 1) // 2), W * 4, 3), np.float32)
for i, r in enumerate(tiles):
    for j, t in enumerate(r): h, w = min(Hh, t.shape[0]), min(W, t.shape[1]); y, x = (i // 2) * Hh, (i % 2) * 2 * W + j * W; o[y:y + h, x:x + w] = t[:h, :w]
Image.fromarray((o * 255).astype(np.uint8)).save(os.path.join(D, "zwei_debug.png"))
