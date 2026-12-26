"""Stachel-Seedrache - Bubble-Safari-Pet (Tiefsee, Episch) nach Konzepte/ansichten-seedrache.webp. KEINE Plattform, schwebt aufrecht. Schwanzkringel liegt schraeg (FRONT und SIDE zeigen ihn beide), linkes/rechtes Horn leicht versetzt."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _tiefsee import *
start(); pk.fein(outline=.009, dichte=24)
COL = dict(FARBEN, **LICHT); COL.update(pf="#8A2258", pf_l="#A83472", pf_d="#66184C", vi="#432680", vi_l="#5C3AA4", vi_d="#2E1A5A", og="#F28A28", og_l="#FFB04E", og_d="#C4621A", ps="#F2BFA0", ps_l="#FFDCC4", ps_d="#C88E74")
FUR = ("pf", "pf_l", "pf_d", "vi", "vi_l", "vi_d", "og", "og_l", "ps", "ps_l"); AZ = 90; pf = pk.ton(("pf", 5), ("pf_l", 2), ("pf_d", 1)); vi = pk.ton(("vi", 5), ("vi_l", 2), ("vi_d", 1))
OG = (("og_d", "og_d"), ("og", "og_d"), ("og_l", "og"), ("og_l", "og")); PF = (("pf_d", "pf_d"), ("pf", "pf_d"), ("pf_l", "pf"), ("pf_l", "pf"))
T = ((56, -4, 48, 27, 13), (68, -18, 50, 31, 10), (80, -32, 52, 34, 6), (92, -42, 57, 36, 3), (106, -47, 61, 39, 0), (122, -47, 66, 42, 0), (142, -40, 67, 41, 0), (160, -30, 66, 37, 0), (178, -12, 63, 35, 0), (196, -4, 62, 37, 0), (214, 0, 61, 38, 0), (230, 0, 53, 37, 0), (243, -4, 36, 32, 0), (251, -2, 20, 22, 0))
def _body():
    leuchten3(); q, _ = part("Body", (0, 12, 110)); R = pk.zbody(q, T, lambda i, j=0, lit=False: (vi if 2 <= j <= 6 else pf)(i, j), n=16, ex=.86, top="vi", bottom="pf_d"); H = Haut(q, R, 1.03)
    for k, (zo, zu, u, v) in enumerate(((180, 158, 40, 9), (161, 138, 44, 11), (141, 115, 44, 12), (118, 94, 43, 12), (97, 76, 42, 10), (78, 60, 40, 8))): brustplatte(q, T, zo + 3, zu, u, v * 1.5, ("ps_l", "ps", "ps_d"), 7, 13, ex=.86)
    for s in (1, -1):
        for y, z in ((-3, 148), (-12, 135), (-18, 121), (-20, 107)): punkt(q, H, "left" if s > 0 else "right", y, z, 5, "gl_l", 2)
    for z0, z1, e in ((232, 214, 4), (212, 193, 4), (190, 171, 4), (168, 149, 4), (146, 126, 4), (123, 104, 4), (101, 83, 4)):                         # violette Rueckenringe
        A = [28, 50, 72, 90, 108, 130, 152]
        with grp(q): schal(q, [[p3(*pk.zsurf(T, z, a, h, .86)[0]) for z, h in ((z0, -3), (z0, e * .4), (z1, e), (z1, -3))] for a in A], lambda i, j: ("vi_l", "vi", "vi", "vi_l", "vi", "vi")[i % 6] if j == 1 else "vi_d")
    for a, b, w, d in (((0, 14, 246), (0, 36, 262), 9, 9), ((0, 42, 232), (0, 78, 244), 13, 12), ((0, 54, 208), (0, 92, 202), 13, 14), ((0, 58, 176), (0, 98, 165), 14, 15), ((0, 60, 146), (0, 100, 121), 14, 15), ((0, 54, 112), (0, 85, 78), 13, 14), ((0, 42, 76), (0, 64, 47), 11, 12)): f(q, a, b, w, d, OG, waist=.3, voll=.74)
D = V((.68, .733, 0)); O = V((0, 0, 0))
KR = [(17, 66, 30, 32), (20, 50, 25, 27), (17, 34, 20, 21), (6, 20, 17, 17), (-8, 13, 14.5, 15), (-26, 14, 13.5, 14), (-40, 24, 13, 13), (-47, 40, 12, 12), (-43, 54, 11, 11), (-31, 63, 10, 10), (-17, 62, 9, 9), (-8, 53, 7.5, 7.5), (-8, 42, 6, 6), (-16, 36, 4.6, 4.6), (-23, 40, 3.4, 3.4)]
def _tail():
    q, _ = part("Tail", (10, 16, 66), "Body"); P_ = catmull([(t * .93, t, z, a, b) for t, z, a, b in KR], 3); inn = lambda i, c, t: V((-22 * .93, -22, 47)) - c
    def key(i, w, j): return ("pf_l", "pf")[i % 2] if w < 70 else ("pf", "pf_d")[i % 2] if w < 110 else ("vi", "vi_l")[i % 2]
    F = schlauch(q, P_, inn, key, n=12, stufe=3, wulst=.04, ende=.5)
    for i in (2, 5, 8):                                                             # helle Bauchplatten laufen in den Kringel
        c, t, d, s = F[i]; r = P_[i][3]; kissen(q, tuple(c + d * r * .94), (r * .62, 4, r * .5), ("ps", "ps_l")[i % 2], tuple(d), tuple(t), .2, .86)
    f(q, (18, 34, 44), (22, 48, 24), 8, 9, OG, waist=.35)
HT = pk.dicht(((-99, 180, 201, 13), (-86, 182, 205, 16), (-72, 186, 218, 22), (-54, 180, 236, 33), (-32, 176, 249, 39), (-8, 180, 252, 39), (10, 190, 246, 34)), 18)
def _head():
    q, _ = part("Head", (0, 10, 212), "Body"); pk.ybody(q, HT, pf, n=16, ex=.68, front="pf_l", back="pf_d")
    klotz(q, [(-15, 182), (15, 182), (17, 194), (12, 206), (-12, 206), (-17, 194)], -101, -84, "pf_l"); klotz(q, [(-14, 164), (14, 164), (18, 184), (-18, 184)], -58, -40, "mund_d")
    platte_y(q, ((-90, 7, 204), (-72, 9, 218), (-54, 12, 236), (-38, 13, 246)), "pf_l")
    for a, b, w, d, sy in (((0, -40, 226), (0, -4, 299), 15, 14, 0), ((14, -44, 236), (20, -40, 276), 10, 10, 1)):
        for s in (1, -1) if sy else (1,): f(q, a, b, w, d, OG, (1, 0, 0), s, waist=.55, voll=.86)
    for s in (1, -1):
        kissen(q, (s * 9, -101, 196), (4, 3, 3), "nase", (s * .3, -1, .2)); balken(q, (s * 8, -80, 214), (s * 38, -34, 240), (s * .5, -.8, .5), 13, 14, "pf_l", 17)
        zornauge(q, s, (s * 24.5, -65, 210), (s * .75, -1, .05), 13.5, 12, (.35, .6), None, ("rimm", "gl", "eye"), 1.3, 5, "gl_l"); kissen(q, (s * 33, -30, 196), (14, 7, 13), "pf", (s, -.25, -.1), ch=.3)
        o = 0 if s > 0 else 20; horn(q, [(s * 31, -30 + o * .3, 238, 15), (s * 42, -8 + o * .6, 253, 14), (s * 50, 14 + o, 268, 11.5), (s * 48, 27 + o * 1.3, 281, 8), (s * 40, 38 + o * 1.5, 296, 1.5)], (("vi_l", "vi"), ("vi", "vi_d"), ("vi_l", "vi"), ("vi_l", "vi")), 6)
        reisszahn(q, (s * 11, -92, 184), (s * 11, -86, 167), 5, ("tooth", "zahn_d")); reisszahn(q, (s * 8, -98, 184), (s * 8, -95, 174), 3.6, ("tooth", "zahn_d"))
        f(q, (s * 34, -20, 224), (s * 54, 14, 236), 9, 7, PF, (0, -.3, 1), waist=.3)
        e, _ = part(f"Ear{LR(s)}", (s * 36, -12, 204), "Head"); f(e, (s * 34, -18, 210), (s * 69, 8, 211), 11, 8, PF, (0, .1, 1), waist=.3); f(e, (s * 32, -14, 203), (s * 58, 30, 199), 12, 6, OG, (0, .1, 1), waist=.45, voll=.8); f(e, (s * 30, -14, 196), (s * 46, 14, 178), 11, 6, OG, (0, .5, 1), waist=.45, voll=.8)
    j = kiefer("Jaw", ((-78, 156, 163, 9), (-66, 154, 168, 14), (-50, 162, 176, 18), (-32, 172, 186, 23)), "pf", (0, -34, 182), ((-68, 168, 7), (-52, 176, 10)), ((9, -72, 165, 180, 4.6),))
def _wings():
    for s in (1, -1):
        q, _ = part(f"Wing{LR(s)}", (s * 38, 12, 138), "Body"); o = (s * 36, 6, 150); L = [[o, (s * 56, 32, 166), (s * 81, 66, 178)], [(s * 37, 8, 142), (s * 64, 38, 144), (s * 95, 74, 143)], [(s * 37, 8, 132), (s * 62, 36, 122), (s * 88, 66, 107)], [(s * 36, 4, 122), (s * 52, 24, 104), (s * 67, 42, 81)]]
        membran(q, [[V(p) for p in l] for l in L], (.26, .26, .26), 6, 4, 2.4, lambda i, j: "og_d" if i == 0 else "og_l" if (j % 4) in (1, 2) else "og")
        horn(q, [(*L[0][0], 11), (*L[0][1], 9), (*L[0][2], 2)], (("pf_l", "pf"), ("pf_l", "pf")), 6)
        for l in L[1:]: horn(q, [(*l[0], 7), (*l[1], 4.6), (*V(l[1]).lerp(V(l[2]), .8), 1.4)], (("pf", "pf_d"), ("pf_l", "pf")), 5)
        beinkette(q, [(s * 36, 14, 158, 7, 9), (s * 40, 12, 138, 8, 9), (s * 39, 12, 118, 7, 8)], ("pf", "pf_l"))
STEPS = [("body", _body), ("tail", _tail), ("head", _head), ("wings", _wings)]
haupt("Seedrache", "seedrache", COL, FUR, STEPS, HERE, AZ, [("Head", .7), ("Jaw", .7), ("Ear", .8), ("Wing", .8), ("Tail", .8)], [((0, -80, 215), 0, 5, 200), ((0, -40, 215), 70, 5, 260), ((0, 20, 130), 60, 10, 330), ((0, 60, 150), 150, 15, 380)], TL, runden=4, sym=False)
