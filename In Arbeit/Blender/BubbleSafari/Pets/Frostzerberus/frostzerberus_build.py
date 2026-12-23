"""Frost-Zerberus (drei Koepfe) - Bubble-Safari-Pet (Winterkugel, 1 %) nach Konzepte/ansichten-frostzerberus.webp. KEINE Plattform. x aus FRONT, y aus SIDE; rechtes Hinterbein im Schritt weiter vorn.
Koepfe: Head (Mitte, Krone), HeadL, HeadR mit Jaw, JawL, JawR - ein Kopf wird einmal beschrieben und dreimal gebaut."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _winter import *
start()
COL = dict(FARBEN, **GOLDF); COL.update(sw="#3B3648", sw_l="#524B64", sw_d="#2A2632", sw_n="#17141D", vi="#8453DE", vi_l="#A679F2", vi_d="#5E36B4", vi_h="#CBAAFC", go="#E0A62A", go_l="#F9CA50", go_d="#AE7A18", go_n="#3A2608", ei="#7AD6EE", ei_l="#ACEBFA", ei_d="#48AEDA", ei_h="#E2FBFF", gl="#38E8FF", gl_l="#C4FAFF", gl_d="#22B8E0", rimm="#100E16", eye="#100E16", nase="#211D29", tooth="#D2F5FC", zahn_d="#7CCDE6", mund="#2A1838", mund_d="#17101F", zu="#8A5AB4")
FUR = ("sw", "sw_l", "sw_d", "vi"); AZ = 90; sw = pk.ton(("sw", 6), ("sw_l", 2), ("sw_d", 2)); KR = (("ei_d", "ei_d"), ("ei", "ei_d"), ("ei_l", "ei"))
V1 = (("vi_d", "vi_d"), ("vi", "vi_d"), ("vi_l", "vi"), ("vi_h", "vi_l")); V2 = (("vi_d", "vi_d"), ("vi_d", "vi_d"), ("vi", "vi_d"), ("vi_l", "vi")); EIS = (("ei_d", "ei_d"), ("ei", "ei_d"), ("ei_l", "ei"), ("ei_h", "ei_l")); D1 = (("sw_d", "sw_n"), ("sw", "sw_d"), ("sw_l", "sw"), ("sw_l", "sw"))
BT = pk.dicht(((-78, 74, 166, 36), (-60, 66, 176, 48), (-30, 68, 166, 51), (0, 72, 151, 48), (30, 80, 145, 44), (60, 82, 148, 44), (90, 92, 153, 44), (112, 108, 147, 34)), 17)
def kr(q, a, b, w, k, s=1, ref=(1, 0, 0), d=None): f(q, a, b, w, d or w * .62, k, ref, s, waist=.4, voll=.64)
def _body():
    leuchten(); q, d = part("Body", (0, 10, 115)); pk.ybody(q, BT, sw, n=18, ex=.7, front="sw_d", back="sw_d")
    pk._limb0(q, [(0, -36, 158, 34, 30), (0, -58, 184, 30, 28)], M["sw_d"], .3, (1, 0, 0))
    for s in (1, -1):                                                            # sichtbare Seitenhaelse aus Ringen, nach vorn aussen
        for a, b, r, k in (((22, -26, 142), (44, -48, 154), 31, "sw_d"), ((42, -46, 153), (58, -66, 163), 30, "sw"), ((56, -62, 161), (68, -74, 167), 28, "sw_l")): pk._limb0(q, [(s * a[0], a[1], a[2], r, r), (s * b[0], b[1], b[2], r - 1, r - 1)], M[k], .3, (0, 1, 0))
    # Maehne: violette Kristalle, dazwischen Eis
    for a, b, w, k in (((16, -50, 200), (32, -26, 249), 12, V1), ((26, -46, 194), (54, -12, 224), 13, V1), ((36, -40, 184), (76, 4, 206), 14, V1), ((42, -36, 172), (87, 12, 186), 14, V1), ((44, -32, 160), (84, 32, 162), 14, V1), ((42, -34, 148), (74, 50, 141), 13, V1), ((42, -38, 138), (72, 20, 129), 13, V2), ((38, -46, 130), (64, -14, 124), 13, V1), ((36, -58, 130), (56, -44, 104), 12, V1), ((28, -66, 124), (38, -64, 97), 11, V2),
                       ((16, -30, 184), (36, 16, 204), 14, V1), ((26, -18, 168), (52, 38, 176), 14, V1), ((30, -8, 156), (56, 54, 152), 13, V2), ((12, -8, 166), (22, 50, 184), 13, V1), ((14, 14, 154), (26, 66, 158), 12, V1),
                       ((32, -46, 194), (65, -20, 247), 13, EIS), ((44, -40, 186), (82, -16, 214), 9, EIS),
                       ((24, -80, 152), (31, -92, 110), 10, V1), ((34, -74, 168), (49, -82, 132), 11, V1), ((36, -66, 182), (56, -62, 160), 10, V2), ((40, -92, 196), (56, -88, 164), 10, V1), ((36, -90, 176), (50, -90, 140), 10, V1), ((40, -84, 206), (58, -78, 222), 10, V1), ((30, -64, 206), (47, -56, 246), 11, V1), ((40, -62, 190), (60, -56, 222), 11, V1), ((22, -78, 92), (29, -82, 57), 9, V1), ((13, -84, 84), (17, -86, 59), 7, V2)):
        for s in (1, -1): kr(q, a, b, w, k, s, (.4, .2, 1) if b[0] - a[0] > 22 else (1, .3, 0))
    for a, b, w in (((0, -34, 190), (0, 17, 241), 15), ((0, 6, 164), (0, 62, 203), 15), ((0, 42, 148), (0, 90, 183), 12), ((0, 24, 158), (0, 60, 176), 8)): kr(q, a, b, w, EIS, d=w)
    kr(q, (0, -48, 200), (0, -10, 236), 13, V1)
    # Brustpanzer mit Eiskristall
    klotz(q, [(-40, 116), (40, 116), (33, 82), (0, 40), (-33, 82)], -90, -58, "sw", .92); band(q, [(-42, -88, 115), (-20, -93, 95), (0, -94, 113), (20, -93, 95), (42, -88, 115)], (0, -1, 0), 9, 5, "go"); band(q, [(-20, -93, 95), (-17, -94, 82), (0, -94, 56), (17, -94, 82), (20, -93, 95)], (0, -1, 0), 5, 4, "go_l"); splitter(q, (0, -96, 84), (0, -1, 0), 15.5, 24, keys=("gl_l", "gl", "gl_d", "ei_l"), th=10)
def ring(q, s, x, y, z, rx, ry, h, neig=0):
    """Goldener Reif um ein Bein, vorne um neig hoeher."""
    E = [(math.cos(a), math.sin(a)) for a in [2 * math.pi * (k + .5) / 12 for k in range(12)]]; R = lambda dz, k: [p3(s * (x + a * rx * k), y + b * ry * k, z + dz - b * neig) for a, b in E]
    with grp(q): schal(q, [R(-h / 2, .9), R(-h * .4, 1), R(h * .4, 1), R(h / 2, .9)], lambda i, j: ("go_d", "go" if j % 3 else "go_l", "go_l")[i])
def _legs():
    GK = ("go_l", "go", "go_d", "go"); HK = (("go", "go_d"), ("go_l", "go"), ("go_l", "go"))
    for s in (1, -1):
        dv, dh = (0, 0) if s > 0 else (-6, -15)
        for nm, A, D in (("F", ((42, -26, 134, 22, 28), (54, -32, 108, 26, 31), (65, -38, 82, 27, 30), (72, -44, 52, 28, 30), (74, -46, 26, 27, 29)), (0, .2, .6, 1, 1)), ("B", ((42, 90, 138, 22, 32), (48, 88, 110, 27, 34), (53, 96, 84, 24, 28), (56, 109, 56, 22, 25), (56, 110, 26, 24, 26)), (0, .2, .6, 1, 1))):
            o = dv if nm == "F" else dh; A = [(a[0], a[1] + o * w, *a[2:]) for a, w in zip(A, D)]; q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 14), "Body"); beinkette(q, [(s * a[0], *a[1:]) for a in A], ("sw", "sw_l", "sw", "sw_d")); beinplatten(q, A[:4], s, ("sw_l", "sw"))
            if nm == "F":
                pfote(q, s, 74, -92 + dv, 36, 76, 38, 3, ("sw", "sw_l", "sw_d"), KR, 19, 9.5); x, y, r1, r2, z1, z0, n1 = 72, -43 + dv, 34, 35, 77, 45, 7
            else:
                pfote(q, s, 57, 62 + dh, 30, 76, 36, 3, ("sw", "sw_l", "sw_d"), KR, 17, 8.4); x, y, r1, r2, z1, z0, n1 = 56, 109 + dh, 28, 30, 64, 38, 3
                P_ = [(98, 158), (71, 142), (79, 107), (101, 122), (120, 112)]; H = Haut(q); N = V((s, 0, 0)); xs = max([abs(h[0][0]) for h in [H("left" if s > 0 else "right", a + dh * .1, b - 4) for a, b in P_] if h] + [66]); band(q, [(s * (xs + 1 - max(0, b - 140) * .8), a + dh * .1, b) for a, b in P_], (s, 0, .15), 9, 6, "go_l"); panzer(q, H, "left" if s > 0 else "right", [(76, 142), (97, 152), (114, 138), (114, 118), (101, 128), (82, 114)], 4, "sw_l")
            pk._limb0(q, [(s * x, y, z0, r1 - 4, r2 - 4), (s * x, y, z1, r1 - 4, r2 - 4)], M["sw"], .3, (0, 1, 0)); ring(q, s, x, y, z1, r1, r2, 9, n1); ring(q, s, x, y, z0, r1 + 2, r2 + 2, 9, n1 * .8); zm = (z0 + z1) / 2
            splitter(q, (s * x, y - r2 + 2, zm + 3), (0, -1, .05), 6, 12, keys=GK, th=6)
            horn(q, [(s * (x + r1 - 8), y, zm - 1, 10), (s * (x + r1 + 2), y, zm + 1, 8), (s * (x + r1 + 13), y, zm + 8, .8)], HK, 6); horn(q, [(s * x, y + r2 - 8, zm - 4, 10), (s * x, y + r2 + 2, zm - 3, 8), (s * x, y + r2 + 13, zm + 5, .8)], HK, 6)
P0 = V((0, -58, 188)); HT = pk.dicht(((-126, 176, 205, 25), (-112, 170, 215, 36), (-92, 166, 222, 42), (-70, 166, 221, 42), (-50, 172, 213, 34)), 14)
def kopf(suf, Pn, yaw, sk, krone=False, nick=0):
    Rm = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(nick), 3, "X"); neu = lambda p: V(Pn) + Rm @ ((V(p) - P0) * sk)
    def setze(q, p):                                                              # im Mittelkopf-Raum gebaut -> verkleinert und gedreht an die Halsstelle
        for v in q.bm.verts: v.co = Rm @ (v.co * sk)
        q.pivot = p3(*neu(p))
    def teil(name, p, eltern): q, _ = part(name, tuple(neu(p)), eltern); q.pivot = p3(*p); return q
    q = teil(f"Head{suf}", P0, "Body"); pk.ybody(q, HT, sw, n=14, ex=.66, front="sw", back="sw_d")
    keil(q, ((-163, 11, 173, 187), (-148, 16, 170, 192), (-128, 20, 168, 199), (-106, 24, 166, 206)), "sw"); platte_y(q, ((-160, 7, 186), (-144, 9, 191), (-126, 10, 199), (-108, 11, 207)), "sw_l", h=4)
    klotz(q, [(-8, 191), (8, 191), (9.5, 185), (4, 178), (-4, 178), (-9.5, 185)], -170, -158, "nase", .84); pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((-157, 12, 168, 174), (-138, 17, 163, 173), (-116, 22, 154, 172), (-98, 24, 150, 172))], M["mund"])
    for s in (1, -1):
        kissen(q, (s * 15, -151, 178), (11, 4, 7), "sw_l", (s, -.45, 0)); kissen(q, (s * 21, -130, 180), (12, 4, 9), "sw", (s, -.3, 0))
        with grp(q): blick(q, s, 20, 196, 9.5, 5.2, 4.4, .85, ("rimm", "gl", "eye", "dot"), None, pup=None, glanz=False, rand=2.6, vor=3.5, yel2="gl_l")
        balken(q, (s * 4, -139, 201), (s * 39, -104, 217), (s * .5, -.8, .5), 14, 11, "sw_l", 15)
        for x, y, z0, z1, r in ((3.6, -160, 173, 163, 2.6), (9, -157, 173, 162, 2.8), (15, -150, 172, 144, 5.4), (18, -137, 171, 156, 4), (20.5, -126, 170, 158, 3.8), (22.5, -115, 170, 160, 3.4)): reisszahn(q, (s * x, y, z0), (s * x, y, z1), r, ("tooth", "zahn_d"))
        for a, b, w in (((35, -106, 198), (43, -64, 190), 10), ((35, -104, 184), (42, -66, 170), 11), ((30, -106, 170), (37, -74, 152), 10), ((26, -96, 160), (32, -72, 140), 9), ((30, -84, 220), (36, -50, 226), 9)): f(q, a, b, w, 8, D1, (0, -.2, 1), s, voll=.66)
        e = teil(f"Ear{suf}{LR(s)}", (s * 30, -78, 210), f"Head{suf}"); katzenohr(e, (s * 30, -80, 208), (s * 43, -56, 240), (s * .45, -1, .1), 27, 13, ("sw_d", "sw", "sw_l", "sw_l"), ("sw_n", "sw_d"), form=((0, .85), (.35, 1), (.75, .62), (1, .06)), rand=.28); setze(e, (s * 30, -78, 210))
    if krone: _krone(q); kissen(q, (0, -82, 229), (20, 3, 19), "go_n", (0, 0, 1), (0, 1, 0))
    j = teil(f"Jaw{suf}", (0, -98, 166), f"Head{suf}")
    for K, k in ((((-144, 127, 139, 13), (-128, 129, 143, 17), (-112, 138, 155, 21), (-94, 152, 170, 23)), "sw"),): pk.bp.loft(j, [[p3(x * w, y, zz) for x, zz in ((-.75, z0), (.75, z0), (1, (z0 + z1) / 2), (1, z1), (-1, z1), (-1, (z0 + z1) / 2))] for y, z0, z1, w in K], M[k]); pk.bp.loft(j, [[p3(x * w * .82, y, z1 + e) for x, e in ((-1, -3), (1, -3), (1, 1.5), (-1, 1.5))] for y, z0, z1, w in K], M["mund_d"])
    pk.bp.loft(j, [[p3(x * w, y, zz + g) for x, g in ((-1, 0), (1, 0), (.8, 4), (-.8, 4))] for y, zz, w in ((-134, 141, 8), (-118, 149, 12), (-104, 160, 13))], M["zu"]); kissen(j, (0, -146, 133), (12, 3.6, 6), "sw_l", (0, -1, 0))
    for s in (1, -1):
        for x, y, z0, z1, r in ((3.6, -143, 138, 146, 2.4), (11, -140, 138, 153, 4.2), (15, -130, 141, 151, 3.2), (17, -120, 147, 157, 3)): reisszahn(j, (s * x, y, z0), (s * x, y, z1), r, ("tooth", "zahn_d"))
        kissen(j, (s * 19, -118, 142), (12, 3.4, 7), "sw_l", (s, 0, -.1), (0, .5, 1))
    setze(j, (0, -98, 166)); setze(q, P0)
def _krone(q):
    c = (0, -82); n = 12; E = [(math.cos(a), math.sin(a)) for a in [2 * math.pi * (k + .5) / n for k in range(n)]]; R = lambda r, z: [p3(c[0] + a * r * 1.02, c[1] + b * r * .95, z) for a, b in E]; H_ = [236, 243, 238, 234, 240, 236, 237, 243, 235, 241, 246, 238]
    with grp(q):
        schal(q, [R(25, 219), R(28, 221), R(28, 227), R(27, 228), [p3(c[0] + a * 28.5, c[1] + b * 27, h) for (a, b), h in zip(E, H_)], [p3(c[0] + a * 23, c[1] + b * 22, h) for (a, b), h in zip(E, H_)], R(22, 228)], lambda i, j: ("go_d", "go_l", "go", "go_l" if j % 2 else "go", "go_l", "go_d", "go_d")[min(i, 6)])
        for x, y in ((-26, -98), (26, -62)): klinge(q, [(x * .96, y, 228, 6), (x * 1.02, y, 238, 5), (x * 1.05, y, 245, 4.6), (x * 1.08, y, 246, 8.4), (x * 1.12, y, 252, 6), (x * 1.16, y, 264, .8)], .8, (1, .5, 0), (("go_d", "go"), ("go", "go_l"), ("go_l", "go"), ("go", "go_l"), ("go_l", "go")))
        band(q, [(6, -109.6, 243), (3, -109.8, 237), (8, -109.4, 232), (4, -109.8, 226), (7, -109.5, 220)], (0, -1, 0), 3, 1.5, "go_n")
def _heads(): kopf("", P0, 0, 1, True); kopf("L", (72, -74, 168), 36, .84, nick=4); kopf("R", (-72, -74, 168), -36, .84, nick=4)
SF = [((y - 64) / 101, (z - 232) / 101) for y, z in ((127, 198), (150, 197), (166, 186), (160, 212), (146, 230), (126, 259), (104, 257), (84, 249), (64, 235), (90, 233), (105, 224), (112, 207), (119, 214))]
def _tail():
    q, d = part("Tail", (0, 108, 138), "Body"); rohr(q, [(0, y, z, r, r) for y, z, r in glatt(((104, 138, 16), (124, 134, 14.5), (141, 146, 13.5), (147, 166, 12.5), (145, 186, 11.5), (138, 204, 11)), 2)], ("sw", "sw_l", "sw", "sw_d"), ex=.66, n=10, fuge=.93)
    blitz(q, (0, 64, 232), (0, 165, 232), (0, 0, 1), 15, 1, ("ei_d", "ei", "ei_l", "ei", "ei_l", "ei_h", "ei_l", "ei_h", "ei", "ei_d", "ei", "ei_d", "ei"), 1, SF, .22, "ei_l")
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("heads", _heads)]
haupt("Frostzerberus", "frostzerberus", COL, FUR, STEPS, HERE, AZ, [("Head", float(os.environ.get("KH", .8))), ("Jaw", float(os.environ.get("KH", .8))), ("Ear", float(os.environ.get("KH", .8))), ("Leg", .5), ("Tail", .7), *((k, 0) for k in ("HeadL", "HeadR", "JawL", "JawR", "EarLL", "EarLR", "EarRL", "EarRR"))], [((0, -130, 180), 0, 5, 270), ((40, -100, 170), 60, 5, 260), ((0, 0, 170), 160, 40, 300), ((0, 90, 150), 150, 18, 380)], dict(LEU, gl=1.2, gl_l=1.9, gl_d=.8), .5, runden=4)
