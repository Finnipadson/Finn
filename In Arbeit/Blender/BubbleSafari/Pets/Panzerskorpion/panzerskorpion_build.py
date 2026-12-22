"""Panzerskorpion - Bubble-Safari-Pet nach Konzepte/ansichten-panzerskorpion.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(glow="#28D8E0", hell="#C8FFFF", ta="#E8B97E", ta_l="#F8D29C", ta_d="#CE9A62", ta_dd="#B07E4C", br="#7A4A34", br_l="#94604A", br_d="#5C3626", br_dd="#40261C", gold="#F2A81E", gold2="#FFC63C", gold3="#CC8414", rahm="#3A2214", or_="#FF9A1E", or_l="#FFC844", or_d="#E8741A", tk="#18C2B4", tk_l="#7EF2E2", tk_d="#0E8E8C", te="#146C6C", te_l="#1E8C88", te_d="#0E5054", dunk="#2E2028", dunk_l="#44323A", ohr_="#F0B49C", ohr_d="#D8927C", ohr_h="#FFD0BC", nase="#3A2226", rimm="#2A1812", shine="#FFFFFF")
FUR = ("ta", "ta_l", "ta_d", "br", "br_l", "br_d"); ta = pk.ton(("ta", 3), ("ta_l", 2), ("ta_d", 2)); br = pk.ton(("br", 3), ("br_l", 2), ("br_d", 2)); OR = ("or_l", "or_", "or_d", "or_"); TK = ("tk_l", "tk", "tk_d", "tk"); TA = ("ta", "ta_l", "ta_d")
BT = pk.dicht(((-44, 56, 112, 42), (-14, 54, 118, 47), (24, 58, 122, 44), (62, 64, 122, 37), (94, 74, 118, 28), (114, 82, 114, 22)))
def _body():
    q, d = part("Body", (0, 10, 85)); pk.ybody(q, BT, br, n=22, ex=.8, front="br_d", back="br_d")
    for k, (y, r, h, key) in enumerate(((-14, 50, 126, "br_l"), (8, 50, 128, "ta"), (30, 47, 130, "br_l"), (50, 43, 130, "ta_l"), (70, 37, 129, "br_l"), (88, 31, 125, "ta"))):      # Rueckenpanzer: Winkelplatten uebereinander
        for s in (1, -1):
            for j, (a0, a1) in enumerate(((90, 62), (62, 32), (32, 6))):
                O = lambda a, e: (s * math.cos(math.radians(a)) * (r + e), 84 + math.sin(math.radians(a)) * (h - 84 + e)); (x0, z0), (x1, z1) = O(a0, 0), O(a1, 0); (X0, Z0), (X1, Z1) = O(a0, 7), O(a1, 7); v0, v1 = [16 * (1 - abs(a - 90) / 90) for a in (a0, a1)]
                pk.bp.hexa(q, [p3(x0, y - 14 - v0 * .2, z0 - 2), p3(x1, y - 14 - v1 * .2, z1 - 2), p3(X1 * .98, y - 14 - v1 * .2, Z1 - 3), p3(X0, y - 14 - v0 * .2, Z0 - 3)], [p3(x0, y + 4 + v0, z0), p3(x1, y + 4 + v1, z1), p3(X1, y + 4 + v1, Z1), p3(X0, y + 4 + v0, Z0)], pk.nuance(M[key], (k * 3 + j) % 4 / 4))
        if k in (2, 3, 4): kri(q, (0, y + 6, h + 2), (0, .8, 1), 18, 7, ("ta_l", "ta", "br_l", "ta"))
    for s in (1, -1): strahl(q, [(s * 2, 106, 130), (s * 24, 98, 118), (s * 34, 92, 96), (s * 32, 88, 78)], 5, 4, ("gold", "gold2"), 12)
    for s in (1, -1):
        for k, (R, K, F) in enumerate((((32, -16, 74), (78, -18, 98), (114, -28, 6)), ((34, 18, 74), (82, 26, 102), (121, 28, 4)), ((32, 52, 76), (80, 66, 108), (121, 90, 5)), ((26, 84, 82), (72, 100, 112), (114, 144, 12)))):
            l, _ = part(f"Leg{k + 1}{LR(s)}", (s * R[0], R[1], R[2]), "Body"); P = lambda p: V((s * p[0], p[1], p[2])); R_, K_, F_ = P(R), P(K), P(F); Mi = K_.lerp(F_, .42) + V((s * 9, 0, 4)); up = (0, 1, 0)
            pk._limb0(l, [(*R_, 11), (*R_.lerp(K_, .5), 9.5), (*K_, 10)], M["br"], .3, up); pk._limb0(l, [(*R_.lerp(K_, .28), 11.5), (*R_.lerp(K_, .4), 11.5)], M["br_d"], .3, up); pk._pillow0(l, tuple(K_), (12, 11, 11), M["br_l"], (s, 0, .6), ch=.3)
            pk._limb0(l, [(*K_, 10.5), (*K_.lerp(Mi, .5), 12), (*Mi, 9.5)], M["ta"], .3, up); kt(l, K_ + V((-s * 8, 0, 2)), K_ + V((s * 4, 0, 26)), 9, ("gold2", "gold", "gold3", "gold"), .3)
            u = (F_ - K_).normalized(); n = V((s, 0, .5)); pk.feder(l, K_ + V((s * 5, 0, 4)), Mi + V((s * 7, 0, -6)), tuple(n), 21, ("ta_l", "ta"), 7, .05); pk.feder(l, Mi - u * 14 + V((s * 4, 0, 0)), Mi + u * 12 + V((s * 4, 0, 0)), tuple(n), 19, ("gold", "gold2"), 9, .05); pk.bp.loft(l, [[p3(*(c + V((a * r * .7, b * r, 0)))) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))] for c, r in ((Mi, 9), (Mi.lerp(F_, .35) + V((s * 4, 0, 0)), 9.5), (F_, .8))], lambda i: M[("gold2", "gold", "gold3", "gold")[i % 4]])
HT = pk.dicht(((-80, 70, 92, 20), (-72, 62, 104, 34), (-56, 56, 118, 44), (-34, 54, 122, 48), (-18, 58, 118, 44)))
def _head():
    q, d = part("Head", (0, -28, 88), "Body"); pk.ybody(q, HT, lambda i, j: br(i, j) if math.sin(math.radians(pk.ang(j, 22))) < -.3 else ta(i, j), n=22, ex=.75, front="br", back="br")
    for x, y, z, L, w, c, dx in ((0, -46, 124, 34, 34, "br_l", 0), (20, -50, 118, 34, 30, "ta", .2), (-20, -50, 118, 34, 30, "ta", -.2), (36, -44, 106, 34, 28, "br_l", .3), (-36, -44, 106, 34, 28, "br_l", -.3)): pk.feder(q, (x, y, z), (x + dx * L, y + L, z + 6 - abs(dx) * 16), (dx * 1.5, -.1, 1), w, (c, c), 10, .05)
    for s in (1, -1):
        with grp(q):
            for a, b, c_, e, key in (((2, -86, 84), (22, -80, 98), 13, 7, "ta_l"), ((20, -80, 98), (46, -58, 104), 12, 7, "ta"), ((6, -86, 72), (18, -84, 78), 12, 6, "ta_d")): pk.bp.hexa(q, [p3(s * a[0], a[1] + 12, a[2]), p3(s * b[0], b[1] + 12, b[2]), p3(s * b[0], b[1] + 14, b[2] + c_), p3(s * a[0], a[1] + 14, a[2] + c_)], [p3(s * a[0], a[1] - e * .3, a[2]), p3(s * b[0], b[1] - e * .3, b[2]), p3(s * b[0], b[1] + 1, b[2] + c_), p3(s * a[0], a[1] + 1, a[2] + c_)], M[key])
        for x, y, z, rx, rz, dr in ((29, -80, 90, 10, 4.6, .6), (34, -76, 79, 6, 3.6, .55), (21, -84, 80, 6, 3.6, .55)): mandel(q, s, x, y, z, rx, rz, dr, (.45, -1, .1), kern=.35)
        strahl(q, [(s * 2, -84, 104), (s * 20, -74, 112), (s * 40, -56, 112), (s * 52, -30, 108), (s * 50, -6, 92)], 5.5, 5, ("gold", "gold2", "gold"), 13); strahl(q, [(s * 0, -36, 132), (s * 20, -36, 128), (s * 38, -34, 118)], 5, 4, ("gold2", "gold"), 12)
        for P_ in ([(19, -76, 74, 8), (22, -86, 64, 8.5), (19, -93, 50, 6), (12, -95, 37, 1)], [(9, -80, 70, 5), (10, -86, 62, 5), (8, -89, 54, 1)]): pk._limb0(q, [(s * x, y, z, r) for x, y, z, r in P_], M["gold" if P_[0][3] > 6 else "gold2"], .28)
        pk._limb0(q, [(s * 32, -62, 66, 8), (s * 34, -74, 58, 6)], M["br_d"], .3)
        a, _ = part(f"Arm{LR(s)}", (s * 38, -46, 74), "Body"); Q = lambda P_: [(s * x, y, z, r) for x, y, z, r in P_]
        pk._limb0(a, Q([(36, -40, 72, 11), (54, -44, 78, 12)]), M["br"], .3); pk._limb0(a, Q([(52, -42, 78, 13), (72, -44, 78, 14)]), M["ta"], .3); pk._limb0(a, Q([(70, -42, 77, 12), (84, -46, 70, 13)]), M["br_d"], .3)
        for Pz, ks, kr in (([(94, -48, 54, 20), (104, -66, 38, 21), (102, -92, 22, 19), (86, -118, 16, 15.5), (66, -140, 10, 11.5), (42, -160, 7, 7), (18, -176, 4, 1.2)], ("br_l", "ta", "br_l", "ta_d"), 3), ([(94, -52, 70, 14), (90, -74, 74, 14), (78, -95, 70, 12.5), (62, -114, 60, 10), (47, -129, 46, 7), (37, -139, 27, 1.2)], ("ta", "br_l", "ta_l", "br"), 3)):
            for k, (p, e) in enumerate(zip(Pz, Pz[1:])): A_, B_ = V((s * p[0], p[1], p[2])), V((s * e[0], e[1], e[2])); pk._limb0(a, [(*A_, p[3]), (*A_.lerp(B_, .98), max(1, e[3]))], M[ks[k % 4] if k < kr else ("or_", "or_l", "or_d")[k % 3]], .34)
        for x, y, z, dx, dy, dz, h, r in ((82, -108, 28, -.6, 0, 1, 19, 8), (68, -128, 18, -.5, 0, 1, 17, 7), (54, -143, 13, -.4, -.1, 1, 13, 5), (74, -98, 60, .5, -.1, -1, 14, 6.5), (60, -114, 51, .5, -.1, -1, 12, 5.5)): kri(a, (s * x, y, z), (s * dx, dy, dz), h, r, OR)
        strahl(a, [(s * 88, -36, 82), (s * 108, -50, 72), (s * 116, -66, 54), (s * 110, -78, 30)], 5.5, 5, ("gold", "gold2"), 12); raute(a, (s * 119, -62, 56), (s, -.15, .25), 17, 19, TK, haften=False)
    raute(q, (0, -76, 117), (0, -1, .7), 18, 24, TK, haften=False, rand=.36, th=5)
def _tail():
    q, d = part("Tail", (0, 106, 100), "Body"); C = [(0, 104, 100), (0, 126, 112), (0, 146, 134), (0, 155, 162), (0, 155, 190), (0, 146, 218), (0, 128, 242), (0, 104, 258), (0, 78, 262), (0, 58, 256)]; R = (18, 20, 22, 23, 23, 23, 23, 22, 19, 16)
    for k, (a, b) in enumerate(zip(C, C[1:])):
        A, B = V(a), V(b); u = (B - A).normalized(); aus = V((0, u.z, -u.y)); r = R[k]; pk._limb0(q, [(*(A - u * 1), r * .84), (*A.lerp(B, .55), r * 1.06), (*(B - u * 1.5), r * .9)], M[("br", "br_l", "br_d")[k % 3]], .32, (1, 0, 0))
        if k % 2 == 1:
            Mi = A.lerp(B, .5); f = lambda t: tuple(Mi + V((math.cos(math.radians(t)) * (r + 3), 0, 0)) + aus * math.sin(math.radians(t)) * (r + 3)); reif(q, f, tuple(u), 10, ((0, 4.5, 4, ("gold", "gold2")),))
            raute(q, tuple(Mi + aus * (r + 6)), tuple(aus), 13, 17, TK, up=tuple(u), haften=False, rand=.34); [raute(q, tuple(Mi + V((s * (r + 5), 0, 0))), (s, 0, 0), 15, 18, TK, up=tuple(u), haften=False, rand=.36) for s in (1, -1)]
    pk._limb0(q, [(0, 62, 257, 17), (0, 50, 250, 21), (0, 42, 243, 19)], M["gold"], .3, (1, 0, 0)); kt(q, (0, 44, 256), (0, 36, 286), 11, ("gold2", "gold", "gold3", "gold"))
    pk.bp.loft(q, [[p3(c[0] + a * rx, c[1] + b * ry * ny, c[2] + b * ry * nz) for a, b in ((1, 0), (.55, .8), (-.55, .8), (-1, 0), (-.55, -.8), (.55, -.8))] for c, rx, ry, ny, nz in (((0, 46, 246), 18, 20, -.4, .9), ((0, 24, 238), 23, 23, -.45, .9), ((0, 6, 216), 19, 19, -.8, .6), ((0, -2, 194), 11, 11, -1, .1), ((0, -3, 170), .8, .8, -1, 0))], lambda i: M[("or_l", "or_", "or_d", "or_d", "or_", "or_l")[i % 6]])
    for y, z, h in ((26, 218, 16), (18, 204, 13), (36, 228, 12)): kri(q, (0, y - 6, z + 6), (0, .7, -.8), h, 7, OR)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Panzerskorpion", "panzerskorpion", 0, COL, FUR, STEPS, HERE, side_az=75, light=1.1, glow={"glow": .7, "hell": .7, "or_": .25, "or_l": .25, "tk": .25, "tk_l": .25}, passform=dict(runden=2, far=20, keep=[("Head", .6), ("Arm", .6), ("Leg", .5), ("Tail", .6)]), shots=[((0, 40, 262), 5, 5, 200), ((60, -80, 50), 40, 20, 300)])
