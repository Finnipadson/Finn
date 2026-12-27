"""Riss-Rochen - Bubble-Safari-Pet (Void, gewoehnlich) nach Konzepte/ansichten-rissrochen.webp. KEINE Plattform, schwebt. Schwanz gerade nach hinten (SIDE + TOP), im FRONT-Umriss weggelassen."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _void import *
los()
COL = dict(FARBEN, **VOID); COL.update(ex="#BFA8EE", ex_l="#D6C6FA", ex_d="#9A82CE", ak="#A83CF0", ak_l="#DC70FF", ak_d="#6C24C0"); FUR = ("vi", "vi_l", "vi_d", "ex"); AZ = 90; vi = vt(5, 1, 4)
BT = pk.dicht(((-108, 26, 66, 38), (-86, 26, 82, 47), (-55, 28, 91, 52), (-15, 32, 89, 49), (20, 36, 77, 37), (46, 38, 62, 24), (66, 40, 53, 13)), 14)
RIM = catmull([(26, -142, 20), (44, -118, 19), (65, -90, 26), (87, -56, 37), (106, -20, 48), (119, 14, 64), (125, 42, 84), (115, 58, 110)], 3)
TRA = catmull([(16, 62, 48), (28, 54, 54), (42, 44, 62), (60, 34, 71), (80, 30, 77), (98, 34, 83), (110, 45, 95), (113, 58, 110)], 3)
def _body():
    leuchten3(); q, _ = part("Body", (0, -20, 55)); pk.ybody(q, BT, vi, n=18, ex=.74, front="vi_d", back="vi_d")
    panzerung(q, BT, (-88, -62, -36, -10, 16, 40, 60), (8, 34, 62, 90), 6, ex=.74, seed=3)
    BB = pk.dicht(((-128, 9, 32, 40), (-100, 2, 34, 46), (-70, 0, 36, 45), (-36, 9, 40, 44), (-4, 18, 42, 38), (28, 28, 44, 26), (50, 36, 46, 14)), 16); pk.ybody(q, BB, pk.ton(("ex", 5), ("ex_l", 2), ("ex_d", 3)), n=14, ex=.86, front="ex_d", back="ex_d"); panzerung(q, BB, (-122, -96, -70, -42, -14, 12), (-90, -40, -8), 4, ("ex", "ex_l", "ex", "ex_d"), ex=.86, versatz=0, seed=5)
    glut(q, "top", [(0, 32), (6, 24), (-9, 8), (9, -10), (-10, -28), (9, -46), (-6, -62), (2, -78)], 6.4)
def _wings():
    n = len(RIM); m = 8
    for s in (1, -1):
        q, _ = part(f"Wing{LR(s)}", (s * 34, -20, 48), "Body")
        def F(i, v, e):                                                            # Flaeche: i laengs der Spannweite, v Vorder- -> Hinterkante, e nach oben
            i0 = max(0, min(n - 2, int(i))); t = i - i0; L, Tr = [V(P_[i0]).lerp(V(P_[i0 + 1]), t) for P_ in (RIM, TRA)]; p = L.lerp(Tr, v); k = i / (n - 1); dk = (1 - k) ** .8
            b = math.sin(math.pi * v) ** .8 * (5 + 15 * dk); N = V((-.55 * k ** 2, -.1, 1)).normalized(); p = p + N * (b * (.8 if e >= 0 else -.42) + e); return (s * p.x, p.y, p.z)
        VV = [j / m for j in range(m + 1)]; R = []
        for i in range(n): R.append([p3(*F(i, v, 0)) for v in VV] + [p3(*F(i, v, -.01)) for v in VV[::-1][1:-1]])
        rnd = random.Random(7); schal_haut(q, R, lambda i, j: ("vi", "vi_d", "vi_n")[rnd.randrange(3)] if j < m else "vi_d")
        for r, (v0, v1) in enumerate(((.05, .38), (.36, .7), (.68, .98))):          # drei Plattenreihen, versetzt
            for a in range(0, n - 4, 4):
                a0 = a + 2 * (r % 2); a1 = min(n - 1.6, a0 + 3.7); w = lambda u: 1
                if a1 - a0 < 1.6: continue
                tafel(q, [(a0, v0 + .06), (a0 + .8, v0), (a1 - .3, v0 + .02), (a1, v0 + .14), (a1 - .4, v1), (a0 + .4, v1)], F, -3, 5 - a * .12, ("vi_l", "vi", "vi", "vi_l", "vi_d")[(a // 4 * 2 + r * 3) % 5], .86)
        W = lambda i: 10.5 if i < 4 else 10.5 - 7.6 * ((i - 4) / (n - 5)) ** 1.6; P_ = [(s * RIM[i][0], RIM[i][1], RIM[i][2], W(i), W(i) * .85) for i in range(0, n, 2)]; P_[-1] = P_[-1] if (n - 1) % 2 == 0 else (s * RIM[-1][0], RIM[-1][1], RIM[-1][2], 3, 2.6)
        if (n - 1) % 2: P_.append((s * RIM[-1][0], RIM[-1][1], RIM[-1][2], 3, 2.6))
        rohr(q, P_, ("ex", "ex_l", "ex"), (0, 0, 1), .66, 10, .93)
def _head():
    q, _ = part("Head", (0, -104, 48), "Body"); HT = pk.dicht(((-157, 28, 42, 17), (-149, 26, 52, 32), (-134, 25, 68, 43), (-114, 25, 81, 47), (-98, 26, 88, 48), (-84, 30, 88, 44)), 12); pk.ybody(q, HT, vi, n=16, ex=.72, front="vi_d", back="vi_d")
    panzerung(q, HT, (-142, -118, -88), (22, 54, 90), 5, ex=.72, seed=2); platte_y(q, ((-159, 8, 40), (-150, 12, 52), (-134, 15, 65), (-112, 17, 76)), "vi_l", .8, 6); rohr(q, [(s_ * x, y, z, 6.5, 9) for s_, x, y, z in ((1, 46, -120, 19), (1, 34, -141, 19), (1, 14, -152, 19), (-1, 14, -152, 19), (-1, 34, -141, 19), (-1, 46, -120, 19))], ("ex", "ex_l", "ex", "ex_l", "ex"), (0, 0, 1), .7, 10, .94)
    kissen(q, (0, -150, 24), (30, 8, 3.4), "mund_d", (0, -1, 0))
    for s in (1, -1):
        zorn(q, s, (28, -147, 37), (.6, -1, .12), 17, 13, (-.02, .5), rand=1.2)
        balken(q, (s * 6, -158, 46), (s * 55, -120, 66), (s * .4, -.7, .6), 14, 16, "vi_l", 17); kissen(q, (s * 32, -114, 80), (13, 5, 13), "vi", (s * .4, -.2, 1), (0, 1, 0))
        reisszahn(q, (s * 23, -155, 23), (s * 23, -155, 12), 4, ("tooth", "zahn_d"))
        h, _ = part(f"Horn{LR(s)}", (s * 40, -128, 64), "Head"); klinge(h, glatt([(s * 36, -139, 54, 11), (s * 38, -133, 66, 13.5), (s * 41, -122, 82, 10.5), (s * 45, -108, 97, 6), (s * 44, -93, 112, .8)], 2), .8, (1, 0, 0), (("ak_d", "ak_d"), ("ak_d", "ak_d"), ("ak", "ak_d"), ("ak", "ak_d"), ("ak_l", "ak"), ("ak_l", "ak"), ("ak_l", "ak")))
def _tail():
    q, _ = part("Tail", (0, 58, 47), "Body"); rohr(q, [(0, 54, 47, 11, 11), (0, 66, 46, 9.5, 9.5), (0, 78, 45, 7.6, 7.6), (0, 92, 45, 6.6, 6.6), (0, 102, 45, 6, 6)], ("vi", "vi_l"), (1, 0, 0), .7, 8, .84)
    q, _ = part("Tail2", (0, 98, 45), "Tail"); rohr(q, [(0, 95, 45, 6, 6), (0, 112, 45, 5.6, 5.6)], ("vi",), (1, 0, 0), .7, 8, .84); flamme(q, (0, 108, 45), (0, 160, 48), 15, 15, ref=(1, 0, 0), waist=.36, voll=.55, keys=KRI)
STEPS = [("body", _body), ("wings", _wings), ("head", _head), ("tail", _tail)]
haupt("Rissrochen", "rissrochen", COL, FUR, STEPS, HERE, AZ, [("Head", .5), ("Horn", .5), ("Tail", .4), ("Wing", .7)], [((0, -140, 45), 0, 8, 190), ((0, -120, 45), 70, 5, 230), ((0, 20, 70), 180, 40, 300), ((90, 10, 60), 60, 20, 230)], TV, runden=4)
