"""Lebkuchen-Affe - Bubble-Safari-Pet (Winterkugel, 40 %) nach Konzepte/ansichten-lebkuchenaffe.webp. KEINE Plattform. x aus FRONT, y aus SIDE; rechter Arm im Schritt weiter vorn."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _winter import *
start()
COL = dict(FARBEN, **GOLDF); COL.update(br="#7A3A22", br_l="#93492B", br_d="#5A281A", br_n="#3E1C12", he="#DE9A5E", he_l="#F0B47C", he_d="#B4713F", he_n="#8A4E2C", gu="#F9F3E8", gu_d="#D8CBBB", gu_n="#5A463C", gl="#FF9A14", gl_l="#FFE21E", rimm="#2A100A", eye="#2A100A", mund="#2A120C", tooth="#FFFBF2", riss="#3E1C12")
FUR = ("br", "br_l", "br_d", "br_n"); AZ = 90; br = pk.ton(("br", 6), ("br_l", 3), ("br_d", 2)); HE = ("he", "he_l", "he_d")
BT = pk.dicht(((-80, 66, 128, 28), (-60, 58, 144, 42), (-25, 63, 152, 48), (5, 74, 161, 49), (40, 75, 157, 48), (72, 84, 143, 44), (92, 98, 128, 30)), 17)
def _body():
    leuchten(); q, d = part("Body", (0, 5, 110)); pk.ybody(q, BT, br, n=18, ex=.68, front="br_n", back="br_d"); pk._limb0(q, [(0, -52, 118, 36, 34), (0, -78, 142, 36, 32)], M["br_n"], .3, (1, 0, 0)); H = Haut(q)
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        for a, b in (((26, 137), (49, 114)), ((50, 138), (22, 99)), ((16, 116), (35, 99))): stich(q, H, v, a, b)
    for y, z in ((-85, 89), (-85, 70)): knopf(q, (0, y, z), 9, (0, -1, -.12))
def _legs():
    for s in (1, -1):
        dv = 0 if s > 0 else -46
        for nm, A, D in (("F", ((38, -20, 140, 17, 22), (45, -23, 118, 21, 26), (53, -28, 92, 24, 29), (60, -36, 66, 26, 31), (61, -42, 36, 25, 29)), (0, .08, .4, .85, 1)), ("B", ((40, 76, 112, 20, 26), (44, 82, 86, 25, 36), (48, 96, 62, 27, 33), (50, 104, 36, 25, 29)), None)):
            A = [(a[0], a[1] + (dv * w if nm == "F" else 0), *a[2:]) for a, w in zip(A, D or (0,) * 9)]; q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 14), "Body"); beinkette(q, [(s * a[0], *a[1:]) for a in A], ("br", "br_l", "br", "br_d")); beinplatten(q, A, s, ("br_l", "br"))
            F = beinring([(s * a[0], a[1], a[2], a[3] + 7, a[4] + 7) for a in A]); zickring(q, F, 8, 60, 7.5, 8, 6)
            if nm == "F":
                hand(q, s, 62, -91 + dv, 37, 64, 32, 4, HE); H = Haut(q); v = "left" if s > 0 else "right"; o = dv * .1
                for a, b in (((-29 + o, 133), (-12 + o, 97)), ((-41 + o, 114), (-6 + o, 135)), ((-28 + o, 99), (1 + o, 108))): stich(q, H, v, a, b)
            else: hand(q, s, 50, 52, 34, 74, 32, 4, HE)
HT = pk.dicht(((100, -112, -72, 28), (116, -126, -50, 46), (138, -134, -33, 56), (154, -148, -28, 58), (164, -153, -25, 59), (185, -156, -21, 60), (206, -155, -25, 59), (224, -148, -38, 51), (238, -132, -58, 38), (250, -112, -72, 22), (261, -94, -82, 5)), 13)
MZ = pk.dicht(((95, -151, -92, 18), (104, -158, -76, 31), (118, -164, -44, 43), (132, -167, -24, 50), (143, -167, -40, 48), (151, -161, -110, 26)), 11)
def _head():
    q, d = part("Head", (0, -66, 130), "Body"); pk.zbody(q, HT, br, n=18, ex=.72, top="br", bottom="br_n")
    F = lambda a, z: pk.zsurf(HT, z, a, 1.5, .72); zickring(q, F, 12, 214, 8, 8.5, 7, 0, 360); zickring(q, F, 9, 243, 5, 8, 7, 10, 370)
    R = pk.zbody(q, MZ, pk.ton(("he", 5), ("he_l", 2)), n=22, ex=.88, top="he_l", bottom="he_d"); H = Haut(q, R, 1.04)
    up = lambda x: 126 + (x / 37) ** 2 * 11; lo = lambda x: 105 + abs(x / 37) ** 2.4 * 31; X = [-37 + 74 * i / 16 for i in range(17)]
    def flaeche(P_, h, key):                                                       # Vieleck auf der Schnauze
        R = [H("front", *p) for p in P_]
        if all(R): N = sum((r[1] for r in R), V()).normalized(); schal_haut(q, [[p3(*(r[0] - N * 2)) for r in R], [p3(*(r[0] + N * h)) for r in R]], lambda i, j: key)
    for a, b in zip(X, X[1:]): flaeche([(a, lo(a) - 1.4), (b, lo(b) - 1.4), (b, up(b) + 1.6), (a, up(a) + 1.6)], 1, "mund")
    K = [-36, -28, -19, -9.5, 0, 9.5, 19, 28, 36]
    for i, x in enumerate(K):
        l, r = (K[i - 1] if i else x), (K[i + 1] if i < 8 else x); g = lambda t: x + (t - x) * .86; t0, t1, tm = g(l), g(r), x
        if i % 2 == 0: flaeche([(t0, lo(t0) + .4), (tm, lo(tm) + .2), (t1, lo(t1) + .4), (tm + .6, up(tm) - 1.5), (tm - .6, up(tm) - 1.5)], 2.6, "tooth")
        else: flaeche([(t0, up(t0) - .4), (tm - .6, lo(tm) + 1.5), (tm + .6, lo(tm) + 1.5), (t1, up(t1) - .4), (tm, up(tm) - .2)], 2.6, "tooth")
    for s in (1, -1):
        kissen(q, (s * 6.5, -166.5, 144), (3.4, 1.6, 1.7), "br_n", (0, -1, .15), (s * .4, 0, 1))
        with grp(q): blick(q, s, 27, 157, 11.5, 8, 3.5, .7, ("rimm", "gl", "eye", "dot"), None, pup=None, glanz=False, rand=4.5, vor=2.2); blick(q, s, 27, 156, 8.6, 5.6, 3, .7, ("gl", "gl_l", "eye", "dot"), None, pup=None, glanz=False, rand=0, vor=4.4)
        balken(q, (s * 6, -161, 162), (s * 51, -134, 190), (s * .5, -.86, .2), 16, 13, "he", 16); balken(q, (s * 8, -166, 164), (s * 49, -140, 189), (s * .5, -.86, .2), 10, 11.5, "he_l", 10)
        e, _ = part(f"Ear{LR(s)}", (s * 54, -94, 166), "Head"); ohrmuschel(e, (s * 50, -100, 166), (s * .69, .72, 0), (s * .72, -.69, 0), [(-16, 194), (28, 201), (48, 197), (66, 182), (66, 153), (48, 137), (28, 133), (-16, 139)], 15, 9, ("he", "he_l", "he_d", "he_n"))
TP = ((80, 124, 17), (106, 124, 17), (132, 138, 18), (147, 164, 18), (149, 194, 18.5), (143, 222, 18.5), (126, 240, 18), (102, 248, 17.5), (76, 243, 17), (56, 229, 16), (50, 208, 14), (60, 191, 13), (80, 184, 12.5), (95, 192, 11.5), (95, 207, 10.5))
def _tail():
    q, d = part("Tail", (0, 84, 126), "Body"); rohr(q, [(0, y, z, 14, r) for y, z, r in TP], ("br", "br_l", "br", "br_d", "br")); L = []
    C = [V((0, y, z)) for y, z, r in TP]; k = 0
    for i in range(10):                                                           # Guss: Zickzack auf beiden Seiten und oben auf der Aussenkante
        for t in (0, .5):
            c = C[i].lerp(C[i + 1], t); u = (C[i + 1] - C[max(i - 1, 0)]).normalized() if t == 0 else (C[i + 1] - C[i]).normalized(); n = V((0, -u.z, u.y)); L.append((c, n, TP[i][2], u)); 
    for s in (1, -1): guss(q, fl([(c + n * (r * (.5 if j % 2 else -.42)) + V((s * 13.4, 0, 0)), (s, 0, 0)) for j, (c, n, r, u) in enumerate(L)]), 7.5, 2.6)
    guss(q, fl([(c - n * (r + 1) + V((5.5 * (1 if j % 2 else -1), 0, 0)), -n) for j, (c, n, r, u) in enumerate(L) if j > 3]), 6, 5)
def fl(P_): return [(a[0].lerp(b[0], t), V(a[1]).lerp(V(b[1]), t)) for a, b in zip(P_, P_[1:]) for t in (0, .5)] + [P_[-1]]
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("head", _head)]
haupt("Lebkuchenaffe", "lebkuchenaffe", COL, FUR, STEPS, HERE, AZ, [("Head", float(os.environ.get("KH", .3))), ("Ear", .3), ("Leg", .6), ("Tail", .7)], [((0, -150, 150), 0, 5, 200), ((0, -110, 160), 70, 5, 280), ((60, 0, 110), 80, 12, 330), ((0, 90, 160), 100, 10, 330)], dict(LEU, gl=1.0, gl_l=1.7), runden=4)
