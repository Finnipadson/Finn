"""Donner-Widder - Bubble-Safari-Pet (Gewitterberge, Ungewoehnlich) nach Konzepte/ansichten-donnerwidder.webp. KEINE Plattform. x aus FRONT, y aus SIDE."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _gewitter import *
start()
COL = dict(FARBEN, **GOLDF); COL.update(wo="#B4B4CE", wo_l="#DADAEA", wo_d="#8A8AAC", wo_n="#66678C", sl="#464E70", sl_l="#5C6588", sl_d="#2F3552", bl="#2B49B4", bl_l="#3F66D6", bl_d="#1E3288", bl_h="#5C92F0", bl_n="#16235E", nase="#33384E", gl="#4FDCFF", gl_l="#8CF2FF", gl_d="#1E90C8", la_l="#FFA81E", lv_l="#FFE95C", rimm="#1A2038", eye="#0E3A5A")
FUR = ("wo", "wo_l", "wo_d"); AZ = 89; wo = pk.ton(("wo", 4), ("wo_d", 5))
W1 = (("wo_d", "wo_n"), ("wo", "wo_d"), ("wo_l", "wo"), ("wo_l", "wo")); W2 = (("wo_n", "wo_n"), ("wo_d", "wo_n"), ("wo", "wo_d"), ("wo", "wo_d")); W3 = (("wo", "wo_d"), ("wo_l", "wo"), ("wo_l", "wo"), ("wo_l", "wo_l"))
BT = pk.dicht(((-70, 88, 158, 36), (-46, 78, 170, 50), (-10, 74, 170, 57), (30, 74, 166, 58), (68, 78, 158, 55), (96, 86, 146, 42), (106, 98, 136, 26)), 18)
def _body():
    leuchten(); gluehen(("la_l", "lv_l")); q, d = part("Body", (0, 10, 110)); pk.ybody(q, BT, wo, n=18, ex=.68, front="wo_d", back="wo_d"); pk._limb0(q, [(0, -44, 128, 34, 34), (0, -62, 150, 32, 30), (0, -72, 172, 28, 26)], M["wo_d"], .3, (1, 0, 0))
    for s in (1, -1):
        for a0, a1, ys, w, k in ((-6, -44, (-6, 22, 50, 78), 15, (W2, W1)), (18, -26, (-20, 6, 33, 60, 86), 16, (W1, W2)), (44, -2, (-8, 19, 46, 74, 94), 16, (W1, W3)), (68, 24, (-20, 5, 32, 60, 86), 16, (W3, W1)), (90, 50, (-10, 18, 46, 72, 92), 16, (W1, W3))):
            for i, y in enumerate(ys): rumpfschuppe(q, BT, y, a0, a1, w, 8, k[i % 2], s)
        for x, z0, z1, k in ((12, 138, 96, W1), (32, 134, 98, W2)): f(q, (x, 100, z0), (x * 1.1, 108, z1), 15, 7, k, (1, 0, 0), s, voll=.92)
    for y in (4, 30, 54, 78): f(q, (0, y - 14, 172 - max(0, y - 20) * .22), (0, y + 18, 171 - max(0, y - 10) * .24), 17, 7, W3 if y in (4, 54) else W1, voll=.92)
    f(q, (0, 98, 146), (0, 112, 102), 16, 8, W1, voll=.92)
    # Halswolle
    for a, b, w, k in (((58, -34, 146), (68, -28, 108), 14, W2), ((52, -48, 140), (64, -46, 86), 14, W2), ((50, -52, 150), (58, -54, 126), 13, W1), ((38, -62, 162), (46, -72, 124), 13, W1), ((26, -70, 150), (28, -86, 110), 14, W1), ((30, -72, 172), (38, -82, 138), 11, W3), ((40, -54, 176), (52, -46, 142), 13, W1), ((14, -78, 158), (15, -92, 118), 12, W2)):
        for s in (1, -1): f(q, a, b, w, 9, k, (.8, .5, 0) if a[0] > 34 else (1, .2, 0), s, voll=.9)
    f(q, (0, -78, 150), (0, -94, 92), 16, 9, W3, voll=.92)
    # Goldener Brustpanzer
    G = ((73, -6, 130, 26), (68, -44, 116, 27), (44, -76, 104, 27), (16, -88, 91, 25))
    for s in (1, -1):
        for i, (a, b) in enumerate(zip(G, G[1:])): balken(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), (s * (1, .8, .4)[i], (-.4, -.8, -1)[i], .1), a[3], 11, ("go", "go_l", "go")[i], b[3])
    with grp(q): schal(q, [[p3(x * k, y, 88 + (z - 88) * k) for x, z in ((0, 106), (19, 100), (19, 82), (0, 64), (-19, 82), (-19, 100))] for k, y in ((1, -74), (1, -90), (.05, -99))], lambda i, j: ("go_l", "go", "go_d", "go_d", "go_l", "go_h")[j])
def _legs():
    for s in (1, -1):
        dv, dh = (0, 0) if s > 0 else (-8, -19); GK = ("go_l", "go", "go_d", "go_h")
        for nm, A, D in (("F", ((38, -34, 106, 21, 24), (43, -36, 82, 20, 21), (45, -38, 60, 16, 17), (46, -39, 42, 17.5, 18.5), (49, -41, 25, 22, 22)), (0, .2, .6, .9, 1)), ("B", ((36, 74, 112, 22, 28), (40, 80, 84, 20, 23), (42, 86, 60, 16, 17), (43, 87, 42, 17.5, 18.5), (45, 84, 25, 21, 23)), (0, .3, .8, 1, 1))):
            o = dv if nm == "F" else dh; A = [(a[0], a[1] + o * w, *a[2:]) for a, w in zip(A, D)]; q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 10), "Body"); beinkette(q, [(s * a[0], *a[1:]) for a in A], ("wo_d", "wo", "wo", "wo_l")); beinplatten(q, A[:2], s, ("wo", "wo_d")); beinplatten(q, A[3:], s, ("wo_l", "wo"))
            x, y = A[2][0], A[2][1] + 1; ry = 19; hx, hy = A[4][0] + 1, A[4][1]; huf(q, s, hx, hy, 23, 25, 28, ("sl", "sl_l", "sl_d"))
            with grp(q):
                R = lambda z, k: [p3(s * x + a * 21 * k, y + b * 22 * k, z) for a, b in ((-.5, -1), (.5, -1), (1, -.5), (1, .5), (.5, 1), (-.5, 1), (-1, .5), (-1, -.5))]; schal(q, [R(56, .86), R(62, 1), R(74, 1), R(80, .84)], lambda i, j: ("bl", "bl_l", "bl", "bl_l", "bl_d", "bl", "bl_d", "bl")[j])
                P5 = ((0, 88), (12, 76), (11, 62), (0, 50), (-11, 62), (-12, 76)); klotz(q, [(s * x + a, z) for a, z in P5], y - 27, y - 10, "bl", .8); facette(q, [(y + a, z) for a, z in P5], x + 8, x + 25, ("bl_d", "bl_l", "bl"), .82, s=s)
                splitter(q, (s * x, y - 28, 69), (0, -1, 0), 7, 13, keys=GK, th=5); splitter(q, (s * (x + 25.5), y, 69), (s, 0, 0), 7, 13, keys=GK, th=5)
                for a, b, n in ((-9, -18, (0, -1, 0)), (9, -18, (0, -1, 0))): kissen(q, (s * x + a * 1.3, y + b, 50), (4.6, 4, 6.4), "go_l" if a * s > 0 else "go", n)
                for b in (-13, 13): kissen(q, (s * (x + 17), y + b, 50), (6, 4, 6.4), "go_l", (s, 0, 0))
HT = pk.dicht(((-116, 160, 194, 22), (-104, 150, 205, 30), (-86, 146, 212, 33), (-66, 150, 214, 32), (-50, 158, 206, 26)), 16)
def _head():
    q, d = part("Head", (0, -68, 172), "Body"); pk.ybody(q, HT, pk.ton(("sl", 4), ("sl_l", 2), ("sl_d", 2)), n=14, ex=.64, front="sl", back="wo_d")
    keil(q, ((-137, 12, 142, 163), (-126, 19, 137, 172), (-106, 22, 140, 182)), "wo_l"); klotz(q, [(-11, 159), (11, 159), (11, 154), (4, 146), (-4, 146), (-11, 154)], -142, -130, "nase", .86); kissen(q, (0, -137, 145), (1.4, 2.5, 5), "nase", (0, -1, 0)); kissen(q, (0, -137, 167), (10, 6, 7), "wo_l", (0, -.8, .6), (0, .6, .8))
    platte_y(q, ((-122, 7, 176), (-114, 8, 194), (-102, 9, 208), (-84, 9, 213)), "sl_d")
    with grp(q): klinge(q, [(0, -122, 200, 1), (0, -118, 208, 7), (0, -108, 219, 8), (0, -98, 228, 5)], .7, (1, 0, 0), (("go_d", "go"), ("go_l", "go"), ("go_h", "go_l")))
    for s in (1, -1):
        kissen(q, (s * 16, -127, 146), (11, 4, 7), "wo", (s * .7, -1, -.1)); kissen(q, (s * 24, -106, 158), (12, 4, 11), "sl_l", (s, -.4, 0)); kissen(q, (s * 32, -84, 164), (13, 3.6, 12), "sl", (s, -.1, 0))
        with grp(q): blick(q, s, 21, 180, 8.6, 5.8, 3.4, .75, ("rimm", "gl", "eye", "dot"), None, pup=None, glanz=False, rand=2.2, vor=2.5, yel2="gl_l")
        balken(q, (s * 8, -121, 190), (s * 32, -96, 204), (s * .5, -.8, .5), 15, 11, "wo_l", 15); balken(q, (s * 10, -112, 203), (s * 28, -90, 212), (s * .3, -.6, .8), 14, 10, "wo", 14)
        for a, b, w, k in (((14, -72, 214), (18, -30, 200), 13, W1), ((27, -66, 206), (36, -28, 186), 13, W2), ((32, -70, 192), (40, -36, 172), 12, W1), ((33, -82, 182), (38, -60, 150), 10, W2)): f(q, a, b, w, 9, k, (.8, 0, -.4), s, voll=.9)
        e, _ = part(f"Ear{LR(s)}", (s * 32, -76, 194), "Head"); katzenohr(e, (s * 30, -78, 193), (s * 63, -32, 208), (s * .4, -1, -.5), 24, 9, ("wo_d", "wo", "wo_l", "wo_l"), ("wo_d", "wo_n"), form=((0, .5), (.35, 1), (.7, .8), (1, .1)), rand=.24)
    f(q, (0, -84, 216), (0, -44, 214), 15, 9, W3, voll=.92); f(q, (0, -58, 212), (0, -24, 180), 16, 9, W1, voll=.92)
HP = ((22, -86, 198, 18), (26, -86, 222, 21.5), (38, -72, 241, 25), (57, -42, 246, 28), (79, -13, 232, 26.5), (92, 7, 206, 23.5), (89, 1, 178, 20), (75, -18, 160, 16.5), (58, -40, 157, 14.5), (48, -51, 170, 11), (52, -42, 188, 4))
def _hoerner():
    for s in (1, -1):
        q, d = part(f"Horn{LR(s)}", (s * 20, -84, 200), "Head"); N = (s * .79, -.61, 0); C = [V(p) .to_4d() for p in ()]; Q = []
        for i in range(len(HP) - 1):
            a, b = HP[max(i - 1, 0)], HP[i]; c, e = HP[i + 1], HP[min(i + 2, len(HP) - 1)]
            for t in (0, .5): Q.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in range(4)))
        Q.append(HP[-1]); R = []; n = 10
        for i, p in enumerate(Q):
            t = (V(Q[min(i + 1, len(Q) - 1)][:3]) - V(Q[max(i - 1, 0)][:3])).normalized(); t = V((s * t.x, t.y, t.z)); u = V(N); u = (u - t * u.dot(t)).normalized(); r = t.cross(u); c = V((s * p[0], p[1], p[2]))
            R.append([p3(*(c + r * (math.copysign(abs(math.cos(a)) ** .75, math.cos(a)) * p[3]) + u * (math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) * p[3] * .86))) for a in [2 * math.pi * (k + .5) / n for k in range(n)]])
        for i in range(len(R) - 1):                                               # einzelne Hornringe mit kleinem Absatz
            m = lambda k: [sum(R[i + k], V()) / n + (x - sum(R[i + k], V()) / n) * (1.0 if k == 0 else .965) for x in R[i + k]]
            with grp(q): schal(q, [m(0), m(1)], lambda _, j, i=i: (("bl", "bl_l"), ("bl_l", "bl_h"), ("bl_d", "bl"))[i % 3][1 if j in (0, 1, 8, 9) else 0])
        H = Haut(q); v, w = ("left", "right") if s > 0 else ("right", "left")
        L = (((-62, 214), (-52, 230), (-34, 231), (-12, 226), (3, 210), (1, 188), (-4, 176), (-20, 163), (-38, 163), (-46, 178)), ((-34, 231), (-28, 246), (-32, 258), (-25, 270)), ((3, 210), (18, 219), (29, 225)), ((1, 188), (12, 181)))
        for P_ in L: naht(q, H, v, P_, 5.4, N); naht(q, H, w, P_, 5.4, (-N[0], -N[1], 0))
def _tail():
    q, d = part("Tail", (0, 92, 150), "Body"); beinkette(q, [(0, 82, 156, 14, 10), (0, 104, 157, 17, 12), (0, 120, 142, 18, 14), (0, 128, 120, 16, 13), (0, 130, 103, 8, 7)], ("wo_l", "wo", "wo_l", "wo"), (0, 1, 0)); f(q, (0, 116, 156), (0, 136, 104), 15, 7, W3, voll=.94)
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("head", _head), ("hoerner", _hoerner)]
haupt("Donnerwidder", "donnerwidder", COL, FUR, STEPS, HERE, AZ, [("Head", .7), ("Ear", .6), ("Leg", .5), ("Horn", .7)], [((0, -120, 180), 0, 5, 170), ((0, -80, 190), 70, 5, 260), ((0, -60, 90), 25, 8, 230), ((0, 60, 140), 150, 15, 330)], dict(LEU, gl=1.2, gl_l=1.8, la_l=.9, lv_l=1.6), runden=4)
