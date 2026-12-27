"""Ketten-Steinloewe (Boss) - Bubble-Safari-Pet (Verwuestete Ruinen, mythisch) nach Konzepte/ansichten-kettensteinloewe.webp. KEINE Plattform. x aus FRONT, y aus SIDE."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _ruinen import *
los()
COL = dict(FARBEN, **GOLD); COL.update(st="#7D7264", st_l="#978B7B", st_d="#5F564B", st_n="#4A433C", du="#58504D", du_l="#6F6663", du_d="#413B39", ma="#E2A62A", ma_l="#F8CC50", ma_d="#B37A18", tk="#2CB0BC", tk_l="#7FE4E4", tk_d="#1D7E88", kl="#D9C7A4", kl_l="#EFE2C6", kl_d="#A8946E", mo="#5E7A22", mo_l="#7A9630", mo_d="#43591A", nase="#3E3836", tooth="#F2ECE0", zahn_d="#C2B8A8")
COL.update(gl="#FFE23C", gl_l="#FFF6B4", gl_d="#FFC21A"); FUR = ("st", "st_l", "st_d", "du"); AZ = 90; st = pk.ton(("st", 5), ("st_l", 3), ("st_d", 2)); du = pk.ton(("du", 5), ("du_l", 1), ("du_d", 3)); ma = pk.ton(("ma", 5), ("ma_l", 3), ("ma_d", 1)); DU = ("du", "du_l", "du_d"); KR = (("kl", "kl_d"), ("kl_l", "kl"), ("kl_l", "kl")); G = ("go_l", "go", "go_d"); BL = (("mo", "mo_l"), ("mo_l", "mo"), ("mo_d", "mo"))
BT = pk.dicht(((-104, 90, 124, 34), (-88, 82, 150, 52), (-60, 82, 192, 68), (-30, 84, 203, 74), (0, 86, 200, 74), (30, 94, 190, 68), (58, 100, 180, 62), (82, 104, 170, 54), (100, 116, 154, 34)), 20)
def _body():
    leuchten3(); q, d = part("Body", (0, 5, 130)); pk._limb0(q, [(0, -70, 118, 40, 24), (0, -66, 160, 44, 28), (0, -60, 190, 40, 26)], M["st_d"], .24, (0, 1, 0)); pk.ybody(q, BT, st, n=16, ex=.74, front="st_d", back="st_d")
    kissen(q, (0, -104, 128), (22, 7, 16), "st", (0, -1, .2)); platten(q, "front", [(0, 99, 15, 9, "st")], 5); platten(q, "back", [(0, 158, 17, 12, "st_l"), (0, 134, 14, 10, "st"), (28, 146, 11, 14, "st"), (-28, 146, 11, 14, "st")], 5)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; platten(q, v, [(18, 112, 17, 13, "st_l"), (-14, 114, 14, 14, "st"), (20, 142, 16, 13, "st"), (-12, 146, 14, 14, "st_l"), (50, 134, 13, 14, "st_l"), (56, 160, 13, 9, "st"), (22, 170, 15, 11, "st_l"), (76, 146, 11, 14, "st")], 5)
        mooszug(q, [(s * 70, 24, 128), (s * 66, 30, 146), (s * 62, 40, 158)], (s, 0, .4), 9, (6, 9), 3 + s); mooszug(q, [(s * 48, 94, 140), (s * 56, 84, 146)], (s * .6, .8, .4), 9, (6, 9), 8 + s)
        K_ = [(30, -129, 108), (44, -128, 119), (59, -122, 136), (74, -98, 156), (89, -70, 184), (87, -42, 201), (83, -14, 198), (82, 8, 180)]; goldkette(q, [(s * x, y, z) for x, y, z in K_], [(s * a, b, c) for a, b, c in ((.1, -1, .3), (.2, -1, .4), (.4, -.8, .5), (.7, -.5, .5), (.8, -.1, .6), (.8, 0, .6), (1, 0, .3))], 21, 14.5, 5, ("go_l", "go", "go_d"))
    efeufeld(q, "top", (-44, -22, 0, 22, 44), (2, 24, 46, 68), 4, 13, (0, .6, -.3), mats=BL, jit=5)
    for s in (1, -1): efeufeld(q, "left" if s > 0 else "right", (10, 34, 58), (168, 184), 6 + s, 12, (0, .3, -1), mats=BL, jit=5)
    efeufeld(q, "back", (-30, 0, 30), (150, 168), 9, 12, (0, .2, -1), mats=BL, jit=4)
    N = (0, -1, .12); kissen(q, (0, -128, 90), (28, 10, 28), "go_d", N, (0, 0, 1), .08, .97); rune(q, (0, -138, 90), N, (0, 0, 1), 26, 26, "ring", 7, 1, .26, "go_d", G); rune(q, (0, -141, 90), N, (0, 0, 1), 13, 13, "spirale", 6, 1, .28, "go_n", ("gl_l", "go_l", "go"), tief=2, auf=False)
def _bein(nm, s, A, px, py, hw, tief, h, dv, D):
    A = [(a[0], a[1] + dv * w, *a[2:]) for a, w in zip(A, D)]; q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 14), "Body"); blockbein(q, A, s, ("st", "st_l", "st", "st_d"), "st_l", "st"); pfote(q, s, px, py + dv, hw, tief, h, 4, DU, KR, 15, 7.4); return q
def _legs():
    for s in (1, -1):
        dv = 0 if s > 0 else -4; q = _bein("F", s, ((68, -52, 168, 32, 40), (74, -60, 138, 34, 40), (72, -70, 108, 33, 38), (71, -84, 74, 36, 39), (70, -92, 40, 35, 38)), 66, -134, 42, 84, 36, dv, (0, .2, .5, 1, 1))
        pk._pillow0(q, (s * 88, -72, 146), (25, 14, 25), M["go_d"], (s * .72, -.68, .12), (0, 0, 1), .1, .96); rune(q, (s * 99, -83, 147), (s * .72, -.68, .12), (0, 0, 1), 23, 23, "spirale", 7, s, .28, "go_n", G, tief=6)
        rune(q, (s * 95, -112 + dv, 62), (s * .66, -.74, .1), (0, .1, 1), 20.5, 19, "spirale" if s > 0 else "ring", 7, s, .28, "go_n", G, tief=14); mooszug(q, [(s * 92, -104, 100), (s * 106, -84, 102), (s * 108, -64, 100)], (s * .7, -.5, .6), 9, (6, 9), 5 + s); mooszug(q, [(s * 100, -40, 128), (s * 100, -26, 136)], (s, .2, .4), 9, (6, 9), 2)
        _bein("B", s, ((50, 48, 154, 34, 44), (60, 50, 122, 35, 42), (64, 68, 92, 29, 30), (64, 84, 60, 26, 26), (64, 88, 34, 28, 29)), 64, 54, 37, 66, 34, 0 if s > 0 else -72, (.05, .4, .75, 1, 1))
MT = pk.dicht(((-168, 190, 212, 19), (-160, 180, 217, 27), (-146, 178, 222, 33), (-130, 180, 238, 43), (-116, 184, 254, 46), (-100, 188, 264, 46), (-88, 194, 264, 44)), 12)
def _head():
    q, d = part("Head", (0, -56, 186), "Body"); pk.ybody(q, ((-104, 164, 250, 46), (-90, 146, 268, 60), (-66, 144, 274, 62), (-36, 166, 262, 46)), du, n=16, ex=.8, front="du_d", back="du_d"); m = 16; C = V((0, 0, 207))
    for lage in (1, 0):                                                             # Maehne: Steinplatten rundum, hinten eine zweite Lage
        for i in range(m):
            a = math.radians(90 + (i + lage * .5) * 360 / m); c, s_ = math.cos(a), math.sin(a); up = max(0, s_); dn = max(0, -s_); R = 91 + 3 * up - 2 * dn - lage * 7; r0 = 40; y0 = -92 - 10 * dn + lage * 22; y1 = -80 + 48 * up - 48 * dn + 14 * abs(c) + lage * (22 + 26 * up)
            P0 = C + V((c * r0, y0, s_ * r0)); P1 = C + V((c * R, y1, s_ * R)); balken(q, tuple(P0), tuple(P1), (c * .35, -1, s_ * .35 + .1), 17, 20, ("du", "du_l", "du", "du_d")[(i * 3 + lage) % 4] if lage == 0 else "du_d", 35 - lage * 3, 24)
    for i in range(m):                                                              # Rueckseite der Maehne geschlossen
        a = math.radians(90 + (i + .5) * 360 / m); c, s_ = math.cos(a), math.sin(a); up = max(0, s_); dn = max(0, -s_)
        if dn < .75: balken(q, tuple(C + V((c * 14, -30 + 8 * up, 10 + s_ * 14))), tuple(C + V((c * 82, -46 + 60 * up + 14 * abs(c), s_ * 84))), (c * .3, 1, .25), 16, 16, ("du", "du_d", "du_l")[i % 3], 33, 18)
    pk.ybody(q, MT, ma, n=14, ex=.74, front="ma_l", back="ma_d"); H = Haut(q)
    for x, k in ((0, "tk"), (11.5, "tk_l"), (-11.5, "tk_l"), (22, "tk"), (-22, "tk"), (31, "tk_d"), (-31, "tk_d")):
        P_ = [H("top", x * (.72 + .28 * i / 4), y) for i, y in enumerate((-137, -130, -121, -112, -103))]; eckband(q, [r[0] + r[1] * (3.5 if x == 0 else .8) for r in P_ if r], [tuple(r[1]) for r in P_ if r], 9.6, 4.4, (k, k, "tk_d"))
    klotz(q, [(-11, 214), (11, 214), (13, 206), (5, 198), (-5, 198), (-13, 206)], -177, -160, "nase", .86); platte_y(q, [(-168, 9, 212), (-152, 10, 219), (-136, 13, 230)], "ma_l", .8, 2)
    for s in (1, -1):
        kissen(q, (s * 14, -167, 192), (13, 8, 10), "ma_l", (s * .3, -1, 0)); kissen(q, (s * 31, -148, 192), (11, 6, 11), "ma", (s * .9, -.6, 0)); kissen(q, (s * 44, -122, 204), (12, 5, 13), "ma", (s, -.3, 0))
        balken(q, (s * 6, -155, 230), (s * 49, -127, 249), (s * .4, -.85, .45), 16, 13, "du_l", 19)
        mandel(q, s, 27, -157, 216, 15, 9.5, .4, (.5, -1, .05), ("rimm", "gl", "gl_l"), 1.45, .62)
        reisszahn(q, (s * 21, -160, 186), (s * 22, -164, 153), 8, ("tooth", "zahn_d"))
        e, _ = part(f"Ear{LR(s)}", (s * 46, -98, 244), "Head"); ohrmuschel(e, (s * 47, -116, 248), (s * .92, .4, 0), (s * .4, -.92, 0), [(-12, 252), (-2, 264), (12, 266), (22, 256), (22, 242), (12, 232), (-4, 232), (-12, 240)], 8, 8, ("kl", "kl_l", "kl_d", "du_d"))
    j, _ = part("Jaw", (0, -118, 184), "Head"); keil(j, [(-160, 16, 164, 178), (-150, 19, 161, 180), (-130, 22, 162, 184), (-112, 22, 166, 186)], "st_l"); kissen(j, (0, -158, 170), (12, 4, 6), "st", (0, -1, 0))
def _tail():
    q, d = part("Tail", (0, 90, 160), "Body"); P_ = glatt([(0, 86, 166, 15, 14), (0, 102, 150, 13.5, 13), (0, 113, 126, 12.5, 12), (0, 118, 104, 11.5, 11), (0, 126, 80, 11, 10)], 2); rohr(q, P_, ("st", "st_l"), (1, 0, 0), .64, 10, .88); moosig(q, [((8, 98, 160), (.5, .4, 1)), ((-6, 104, 156), (-.4, .5, 1))], (6, 8), 4)
    klinge(q, [(0, 122, 90, 11), (0, 134, 72, 22), (0, 146, 48, 21), (0, 160, 16, 6)], .95, (1, 0, 0), (("du_d", "du_d"), ("du_l", "du"), ("du", "du_d")))
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("head", _head)]
haupt("Kettensteinloewe", "kettensteinloewe", COL, FUR, STEPS, HERE, AZ, [("Head", .35), ("Jaw", .35), ("Ear", .35), ("Leg", .5), ("Tail", .4)], [((0, -130, 205), 0, 5, 240), ((0, -100, 205), 70, 5, 290), ((60, -110, 110), 30, 8, 250), ((0, 60, 170), 140, 30, 320)], TL, runden=4)
