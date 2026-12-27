"""Verfluchtes Frost-Mammut - Bubble-Safari-Pet (Winterkugel, 4 %) nach Konzepte/ansichten-frostmammut.webp. KEINE Plattform. x aus FRONT (Mitte = Ruessel), y aus SIDE; rechte Beine im Schritt weiter vorn.
Beide Stosszaehne ganz (Wunsch Finn, weicht von der Vorlage ab). Teile: Body, Leg*, Tail, Head (Maske, Stosszaehne), Ruessel, Ruessel2, Ear*."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _winter import *
start()
COL = dict(FARBEN, **GOLDF); COL.update(fe="#40466A", fe_l="#525A84", fe_d="#2F3452", fe_h="#646D9A", fe_n="#1C2038", ma="#A8938C", ma_l="#C2AEA6", ma_d="#806E68", ma_n="#4C3F3E", ru="#5E526A", ru_l="#746782", ru_d="#463D52", ei="#86D2F2", ei_l="#B6EAFC", ei_d="#4FA8DC", ei_h="#E4FAFF", na="#CDBEB5", na_l="#E4D8D0", na_d="#9C8C84", gl="#2FE0FF", gl_l="#C8FBFF", rimm="#14121C", eye="#14121C")
FUR = ("fe", "fe_l", "fe_d", "ma", "ru"); AZ = 90; fe = pk.ton(("fe_d", 5), ("fe_n", 2))
F1 = (("fe_d", "fe_n"), ("fe", "fe_d"), ("fe_l", "fe"), ("fe_l", "fe")); F2 = (("fe_n", "fe_n"), ("fe_d", "fe_n"), ("fe", "fe_d"), ("fe", "fe_d")); F3 = (("fe", "fe_d"), ("fe_l", "fe"), ("fe_h", "fe_l"), ("fe_h", "fe_l"))
EIS = (("ei_d", "ei"), ("ei", "ei_l"), ("ei_l", "ei_h"), ("ei_h", "ei_l")); BLATT = ((0, .6), (.28, .95), (.52, 1), (.8, .62), (1, .05))
BT = pk.dicht(((-66, 118, 226, 50), (-44, 92, 246, 66), (-12, 84, 253, 75), (25, 82, 240, 79), (60, 82, 212, 78), (95, 82, 182, 73), (125, 84, 156, 64), (150, 92, 132, 44)), 20)
def eis(q, a, b, w, d=None, ref=(1, 0, 0)): flamme(q, a, b, w, d or w, ref=ref, waist=.42, voll=.66, keys=EIS)
def _body():
    leuchten(); q, d = part("Body", (0, 40, 130)); pk.ybody(q, BT, fe, n=18, ex=.74, front="fe_n", back="fe_d")
    for s in (1, -1):
        for a0, a1, ys, w, k in ((-34, -100, (-40, -6, 28, 62, 96, 124), 19, (F2, F1)), (-6, -58, (-54, -22, 12, 46, 80, 112, 134), 20, (F1, F2)), (18, -30, (-42, -8, 26, 60, 94, 124), 20, (F1, F3)), (40, -4, (-52, -22, 12, 46, 80, 112, 134), 20, (F3, F1)), (62, 22, (-40, -8, 26, 60, 94, 124), 20, (F1, F3)), (84, 48, (-34, 2, 36, 70, 104), 18, (F1, F1))):
            for i, y in enumerate(ys): rumpfschuppe(q, BT, y, a0, a1, w, 9, k[i % 2], s, 24, -1, 9, .74, BLATT)
        for a, b, w, k in (((52, -56, 128), (62, -58, 62), 18, F2), ((66, -40, 150), (82, -46, 88), 18, F1), ((30, -66, 126), (36, -70, 60), 17, F2), ((60, -52, 186), (84, -50, 128), 18, F3), ((54, -58, 206), (78, -52, 160), 17, F1), ((12, -66, 124), (14, -72, 56), 16, F1), ((20, 146, 128), (30, 172, 86), 17, F1), ((44, 138, 134), (56, 160, 82), 17, F2), ((24, 144, 100), (30, 160, 50), 17, F2)): f(q, a, b, w, 10, k, (.8, -.4, .1) if a[0] > 40 else (1, .1, 0), s, voll=.62)
        for y, z, w, h, t in ((24, 186, 13, 18, 12), (102, 124, 16, 27, -4)):
            r = pk.auf(q, "left" if s > 0 else "right", y, z)
            if r: splitter(q, (r[0][0] + s * 1, r[0][1], r[0][2]), (s, r[1][1] * .4, r[1][2] * .5), w, h, keys=("ei_l", "ei", "ei_d", "ei_h"), th=11, turn=t * s)
    for x in (0, 19, 38, 57):
        for s in ((1, -1) if x else (1,)): f(q, (x, 138 - x * .25, 162 - x * .1), (x * 1.12, 164 - x * .5, 112), 17, 9, F3 if x in (0, 38) else F1, (1, .3, 0), s, voll=.62); f(q, (x + 8, 142 - x * .3, 134), (x * 1.1 + 9, 164 - x * .5, 82), 16, 8, F1 if x in (0, 38) else F2, (1, .3, 0), s, voll=.62)
    for y0, z0, y1, z1, w in ((-34, 240, 6, 264, 19), (-6, 250, 40, 254, 19), (44, 222, 88, 208, 19), (80, 196, 124, 176, 19), (112, 172, 152, 142, 18)): f(q, (0, y0, z0), (0, y1, z1), w, 10, F1, voll=.62)
    for a, b, w, d_ in (((0, 34, 214), (0, 64, 270), 17, 17), ((0, 72, 200), (0, 108, 232), 14, 15), ((9, 66, 206), (12, 92, 238), 8, 8), ((0, 108, 178), (0, 138, 200), 11, 11), ((0, 130, 160), (0, 152, 178), 8, 8)): eis(q, a, b, w, d_)
def _legs():
    for s in (1, -1):
        dv, dh = (0, 0) if s > 0 else (-17, -14)
        for nm, y, o, ry in (("F", -10, dv, 38), ("B", 114, dh, 36)):
            A = [(52, y - 2, 122, 30, 34), (58, y + o * .5, 88, 32, 37), (60, y + o, 54, 32, 36), (60, y + o, 24, 33, 36)]; q, d = part(f"Leg{nm}{LR(s)}", (s * 52, y, 108), "Body"); beinkette(q, [(s * a[0], *a[1:]) for a in A], ("fe_d", "fe_d", "fe_d")); yy = y + o
            pk._limb0(q, [(s * 60, yy, 0, 38, ry + 3), (s * 60, yy, 14, 37, ry + 2), (s * 60, yy, 28, 32, ry - 3)], M["ru"], .26, (0, 1, 0))
            for x, dy, n in ((38, -ry - 3, (-.15, -1, .12)), (60, -ry - 4, (0, -1, .12)), (82, -ry - 2, (.25, -1, .12))): kissen(q, (s * x, yy + dy, 13), (9.6, 4, 12.5), "na_l" if x == 60 else "na", (s * n[0], n[1], n[2]), ch=.26)
            for t in (-.42, .22): kissen(q, (s * 98, yy + t * ry, 13), (9.6, 4, 12.5), "na_l" if t < 0 else "na", (s, 0, .12), ch=.26)
            for zt, zb, rr, n, off in ((112, 58, 1.0, 11, 0), (88, 38, 1.04, 11, 16), (62, 25, 1.04, 12, 0)):
                oy = yy if zt < 100 else y + o * .5
                for i in range(n):
                    w = math.radians(off + 360 * i / n); c, e = math.cos(w), math.sin(w); c, e = [math.copysign(abs(v) ** .8, v) for v in (c, e)]; f(q, (s * 59 + c * 29 * rr, oy + e * 32 * rr, zt), (s * 60 + c * 38 * rr, oy + e * 42 * rr + 2, zb + (i * 5) % 9), 14, 7, (F1, F2, F3)[(i + zt) % 3], (-e, c, 0), 1, voll=.62)
            if nm == "F":
                for dy, z, w, h, t in ((2, 69, 10, 13, 24), (24, 70, 12, 22, -20)): splitter(q, (s * 96, y + dy, z), (s, 0, .1), w, h, keys=("ei_l", "ei", "ei_d", "ei_h"), th=12, turn=t * s)
def _tail():
    q, d = part("Tail", (0, 146, 126), "Body"); pk._limb0(q, [(0, 140, 128, 10, 10), (0, 154, 116, 11, 11), (0, 164, 98, 9, 9)], M["fe_d"], .3, (1, 0, 0))
    f(q, (0, 152, 118), (0, 176, 48), 15, 10, F3, voll=.7)
    for s in (1, -1): f(q, (8, 150, 118), (20, 168, 66), 12, 9, F1, (1, .3, 0), s, voll=.66); f(q, (4, 156, 124), (10, 180, 92), 11, 8, F1, (.4, 1, 0), s, voll=.66)
HT = pk.dicht(((-104, 146, 214, 34), (-88, 138, 232, 48), (-66, 140, 240, 52), (-44, 150, 238, 48)), 16)
def _head():
    q, d = part("Head", (0, -44, 190), "Body"); pk.ybody(q, HT, pk.ton(("ma_n", 1)), n=14, ex=.7, front="ma_d", back="fe_d")
    K = lambda c, r, n, key, up=(0, 0, 1), ch=.52: kissen(q, c, r, key, n, up, ch, .74)
    pk._limb0(q, [(0, -102, 192, 15, 16), (0, -108, 180, 19, 18), (0, -113, 160, 22, 18), (0, -114, 146, 23, 17)], M["ma"], .3, (0, 1, 0)); K((0, -108, 208), (24, 9, 17), (0, -1, .5), "ma"); K((0, -96, 224), (20, 10, 14), (0, -1, .8), "ma_d"); K((0, -127, 178), (13, 4, 11), (0, -1, .3), "ma_l"); K((-10, -131, 157), (10, 3.6, 10), (-.1, -1, .1), "ma_l"); K((11, -131, 157), (10, 3.6, 10), (.1, -1, .1), "ma")
    for s in (1, -1):
        g = "ma_l" if s > 0 else "ma"
        with grp(q): blick(q, s, 29, 184, 11, 6.6, 5, .75, ("rimm", "gl", "eye", "dot"), None, pup=None, glanz=False, rand=7, vor=5); blick(q, s, 28, 183.5, 7, 4.2, 3.4, .75, ("gl", "gl_l", "eye", "dot"), None, pup=None, glanz=False, rand=0, vor=7.6)
        K((s * 23, -94, 232), (19, 14, 15), (s * .25, -1, .55), "ma"); K((s * 12, -84, 243), (12, 9, 9), (s * .1, -.6, 1), "ma_l"); K((s * 34, -80, 240), (12, 10, 9), (s * .5, -.4, 1), "ma"); K((s * 42, -72, 224), (17, 12, 14), (s * 1, -.35, .4), "ma_l"); K((s * 30, -103, 219), (14, 9, 8), (s * .3, -1, .3), "ma_d")
        balken(q, (s * 2, -122, 193), (s * 54, -80, 213), (s * .5, -.86, .35), 23, 17, "ma_l", 22); K((s * 55, -66, 204), (15, 9, 13), (s, -.2, .3), "ma"); K((s * 59, -56, 186), (15, 9, 15), (s, -.15, 0), "ma_l"); K((s * 50, -84, 186), (8, 7, 13), (s * .9, -.6, 0), "ma")
        K((s * 34, -106, 171), (15, 8, 7), (s * .4, -1, .1), "ma_l"); K((s * 52, -78, 169), (15, 9, 10), (s * .9, -.6, 0), "ma")
        f(q, (58, -62, 178), (62, -48, 144), 14, 11, (("ma_d", "ma_n"), ("ma", "ma_d"), ("ma_l", "ma"), ("ma", "ma_d")), (.2, 1, 0), s, voll=.7)
        pk._limb0(q, [(s * 35, -97, 170, 12, 13), (s * 38, -94, 154, 12, 14), (s * 41, -88, 137, 15, 15)], M["ma"], .3, (0, 1, 0)); K((s * 37, -108, 155), (9, 3, 11), (s * .1, -1, 0), "ma_l"); K((s * 50, -90, 152), (10, 3, 13), (s, 0, 0), "ma_l")
        f(q, (46, -76, 146), (48, -68, 124), 8, 7, (("ma_d", "ma_n"), ("ma", "ma_d"), ("ma", "ma_d"), ("ma", "ma_d")), (0, 1, 0), s, voll=.7)
        # Schopf und Kragen um die Maske
        for a, b, w, k in (((12, -66, 238), (26, -52, 266), 13, F1), ((26, -62, 236), (46, -48, 258), 13, F3), ((38, -56, 230), (58, -42, 244), 13, F1), ((10, -50, 246), (12, -14, 270), 16, F3), ((30, -46, 242), (36, -6, 258), 16, F1), ((46, -46, 226), (66, -14, 226), 17, F3), ((52, -44, 206), (76, -18, 184), 17, F1)): f(q, a, b, w, 9, k, (.8, .3, -.5), s, voll=.64)
        e, _ = part(f"Ear{LR(s)}", (s * 52, -44, 210), "Head"); pk._limb0(e, [(s * 48, -54, 210, 9, 14), (s * 62, -56, 209, 10, 17), (s * 78, -54, 204, 9, 16)], M["ru"], .3, (0, 0, 1)); kissen(e, (s * 65, -66, 209), (11, 3, 13), "ru_l", (s * .1, -1, .1)); kissen(e, (s * 65, -55, 226), (12, 9, 3), "ru_l", (0, 0, 1), (0, 1, 0))
    f(q, (0, -74, 236), (0, -58, 274), 14, 9, F3, voll=.7); f(q, (0, -52, 246), (0, -20, 276), 17, 10, F1, voll=.62)
    # Stosszaehne: beide ganz (Wunsch Finn, die Vorlage hat rechts einen Bruchzahn)
    q, _ = part("Zahn", (0, -86, 150), "Head")
    I = (("ei_l", "ei"), ("ei", "ei_d"), ("ei_h", "ei"), ("ei_l", "ei_d")); Z = lambda P_, sp=None: rohr(q, P_, lambda i, j: I[(i + j // 2) % 4][j % 2], up=(1, 0, 0), ex=1, n=8, fuge=.985)
    for s in (1, -1): Z([(s * x, *r) for x, *r in ((38, -84, 144, 11, 11), (43, -87, 118, 12.5, 12.5), (52, -98, 98, 14, 14), (68, -118, 78, 17, 16.5), (88, -138, 75, 19, 18), (102, -153, 93, 19.5, 18), (107, -160, 118, 17.5, 16.5), (101, -157, 144, 13.5, 13), (89, -147, 164, 8.5, 8.5), (76, -134, 182, 1, 1))])
RP = glatt(((0, -110, 154, 19), (0, -112, 128, 19.5), (0, -116, 98, 18.5), (2, -120, 70, 17), (6, -117, 48, 15.5), (15, -106, 37, 13.5), (26, -94, 39, 12), (31, -86, 51, 10.5), (30, -84, 63, 8)), 2)
def _ruessel():
    q, d = part("Ruessel", (0, -108, 152), "Head"); T = [(x, y, z, r, r) for x, y, z, r in RP]; k = lambda i, j: "ru_l" if j in (7, 8, 9) else ("ru", "ru_d")[i % 2] if j > 5 else "ru_d"
    rohr(q, T[:8], k, up=(1, 0, 0), ex=.66, n=12, fuge=.88); e, _ = part("Ruessel2", T[7][:3], "Ruessel"); rohr(e, T[7:], k, up=(1, 0, 0), ex=.7, n=12, fuge=.88)
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("head", _head), ("ruessel", _ruessel)]
haupt("Frostmammut", "frostmammut", COL, FUR, STEPS, HERE, AZ, [("Zahn", float(os.environ.get("KZ", .13))), ("Head", float(os.environ.get("KH", .5))), ("Ruessel", float(os.environ.get("KH", .5))), ("Ear", .5), ("Leg", .5)], [((0, -120, 180), 0, 5, 220), ((0, -100, 160), 60, 5, 280), ((0, 0, 130), 80, 12, 330), ((0, 90, 150), 150, 18, 380)], dict(LEU, gl=1.2, gl_l=1.9), .5, runden=4, sym=False)
