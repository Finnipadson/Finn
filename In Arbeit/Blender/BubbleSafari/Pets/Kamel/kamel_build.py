"""Kamel - Bubble-Safari-Pet nach Konzepte/ansichten-wueste.webp Zeile 2 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(sa="#E8A45C", sa_l="#F4B876", sa_d="#D08C46", sa_h="#FBCB92", cream="#F6D2A2", dk="#5E3A34", dk_l="#74504A", dk_d="#48291F", rot="#A83A34", rot_l="#C04A40", rot_d="#86282A", strei="#FFE0AE", strei_d="#F0C488", br="#8A6242", br_l="#A07850", br_d="#5A3C2C", gold="#FFC22A", gold_d="#E0921A", gold_l="#FFE07A", nas="#6A3E28", ohr_="#C88058", rimm="#1E120E", yel="#FFD21E", yel_h="#FFAE00", eye="#140C08", shine="#FFFFFF", brow="#6A4030")
FUR = ("sa", "sa_l", "sa_d", "sa_h", "cream", "dk", "dk_l", "br", "br_l", "br_d"); fur = pk.ton(("sa", 5), ("sa_l", 4), ("sa_d", 2)); dk = pk.ton(("dk", 3), ("dk_l", 1)); br = pk.ton(("br", 2), ("br_l", 1), ("br_d", 2))
BT = pk.dicht(((-80, 92, 124, 22), (-66, 80, 138, 34), (-36, 78, 146, 40), (10, 80, 148, 42), (56, 80, 148, 42), (92, 84, 142, 38), (110, 96, 130, 26)))
def _body():
    q, d = part("Body", (0, 10, 110)); pk.ybody(q, BT, lambda i, j: M["cream"] if i < 3 and math.sin(math.radians(pk.ang(j, 24))) < -.3 else fur(i, j), n=24, ex=.68, front="sa_l", back="sa")
    for s in (1, -1):
        for vv, P_ in ((True, ((14, -26, 30, 15, 16), (34, -22, 29, 12, 14), (58, -20, 29, 13, 14), (84, -20, 29, 16, 15), (116, -20, 30, 19, 13), (132, -20, 26, 14, 10))), (False, ((14, 84, 30, 15, 16), (34, 88, 29, 12, 14), (58, 86, 29, 13, 14), (84, 84, 30, 17, 15), (112, 80, 31, 22, 13), (132, 78, 26, 16, 10)))):
            P2 = pk.dicht(P_); l, _ = bein(s, vv, P2, lambda i, j: fur(i, j), (2, 15, 17, 22, ("dk", "dk_l")), top="sa_l", kissen="dk"); y = P_[2][1]
            for z, k in ((44, "sa_l"), (60, "sa_h"), (30, "sa_d")): pk.quader(l, s * 15, s * 43, y - 16, y + 13, z - 7, z + 7, k)
            for u, z in ((y - 4, 96), (y + 8, 108), (y - 8, 116)): pk.fleck(l, "left" if s > 0 else "right", u, z, 18, 16, ("sa_l", "sa_d", "sa_h")[(u + z) % 3], 4)
    pk.tube(q, [(0, -58, 112, 26, 28), (0, -70, 134, 21, 26), (0, -70, 156, 19, 24), (0, -74, 178, 18, 22)], lambda i, j: M["cream"] if pk.ang(j, 18) > 250 and pk.ang(j, 18) < 290 and i < 3 else fur(i, j), 18, seed=3, ex=.7)
    # Hoecker mit Decke und Gepaeck
    pk.zbody(q, pk.dicht(((132, 6, 104, 40), (150, 10, 100, 38), (168, 18, 92, 30), (186, 28, 82, 20))), fur, n=22, ex=.75, seed=5, top="sa_l")
    f = lambda e: lambda u, v: ((-1 + 2 * u) * 0 + math.sin((u - .5) * 2.5) * (47 + e) * 1.02, 14 + v * 84, 124 + e * .6 + 62 * math.cos((u - .5) * 2.5) ** .8 * (1 - .22 * abs(v * 2 - 1) ** 2))
    pk.schale(q, f(0), 14, 8, 6, lambda i, j: M[("strei" if j in (1, 6) else ("rot", "rot_l", "rot", "rot_d")[(i + j) % 4])], ref=(0, 56, 110))
    for s in (1, -1):
        for y0, y1, k in ((12, 26, "rot"), (26, 38, "strei"), (38, 76, "rot_l"), (76, 88, "strei"), (88, 102, "rot")): pk.quader(q, s * 44, s * 54, y0, y1 - .5, 126, 156, k)
        pk.quader(q, s * 45, s * 57, 12, 102, 150, 158, "rot_d"); pk.quader(q, s * 45, s * 57, 12, 102, 123, 131, "rot"); pk.quader(q, s * 53, s * 57, 32, 82, 134, 139, "strei"); [pk.quader(q, s * 53, s * 57.5, y - 3, y + 3, 134, 147, "strei") for y in (32, 57, 82)]
        for y in (20, 54, 88):
            with grp(q): pk.quader(q, s * 46, s * 54, y - 4, y + 4, 116, 124, "gold_d"); pk.quader(q, s * 43, s * 57, y - 7.5, y + 7.5, 100, 117, "gold"); pk.quader(q, s * 44, s * 58, y - 5, y + 2, 106, 114, "gold_l")
    for z0, z1, w, y0, y1, k in ((176, 186, 34, 22, 92, "rot"), (184, 194, 28, 30, 84, "rot_l"), (192, 200, 22, 36, 78, "strei_d"), (198, 208, 17, 40, 74, "br")): pk.quader(q, -w, w, y0, y1, z0, z1, k)
    for s in (1, -1): pk.quader(q, s * 24, s * 44, 40, 78, 164, 188, "br"); pk.quader(q, s * 26, s * 46, 42, 76, 178, 185, "br_l"); pk.quader(q, s * 27, s * 40, 4, 20, 140, 168, "br_d"); pk.quader(q, s * 22, s * 38, -4, 12, 150, 174, "br_d")
    pk.quader(q, -17, 17, 38, 76, 203, 211, "br_d")
    # Brustgurt mit Schnalle
    pk.kette(q, [(s * x, y, z) for s, L in ((-1, ((40, 2, 154), (40, -30, 142), (38, -62, 126), (24, -92, 114))), (1, ((0, -98, 111), (24, -92, 114), (38, -62, 126), (40, -30, 142), (40, 2, 154)))) for x, y, z in L], 7.5, ("rot", "rot_l", "rot_d"), 3, 1, 12)
    with grp(q): pk.quader(q, -10, 10, -106, -96, 102, 122, "gold"); pk.quader(q, -4.5, 4.5, -108, -100, 107, 117, "rot_d")
def _tail():
    q, d = part("Tail", (0, 108, 138), "Body"); pk.limb(q, [(0, 104, 140, 6, 6), (0, 118, 130, 6, 6), (0, 124, 112, 6, 6), (0, 125, 94, 6, 6)], lambda j: M["sa_l" if j % 2 else "sa"]); pk.quader(q, -9, 9, 116, 134, 74, 95, "dk"); pk.quader(q, -7, 7, 118, 132, 67, 78, "dk_l")
HT = pk.dicht(((-104, 176, 216, 22), (-90, 174, 226, 26), (-66, 176, 230, 27), (-44, 178, 226, 25), (-36, 184, 218, 20)))
def _head():
    q, d = part("Head", (0, -66, 180), "Body"); pk.ybody(q, HT, fur, n=20, ex=.62, front="sa", back="sa_d"); pk.quader(q, -12, 12, -82, -46, 226, 236, "sa_l"); pk.quader(q, -8, 8, -76, -54, 233, 240, "sa")
    pk.ybody(q, pk.dicht(((-138, 180, 204, 17), (-130, 174, 210, 21), (-112, 172, 212, 22), (-98, 174, 210, 21))), lambda i, j: M["sa_h"] if (i + j) % 4 else M["sa_l"], n=18, ex=.6, seed=5, front="sa_h")
    with grp(q):
        for s in (1, -1): pk._limb0(q, [(s * 8, -140, 200, 2), (s * 14, -138, 196, 2)], M["nas"], .2); pk._limb0(q, [(0, -140, 184, 1.4), (s * 12, -139, 182, 1.4), (s * 22, -124, 182, 1.4), (s * 23, -108, 186, 1.2)], M["nas"], .2)
    pk.kette(q, [(-24, -100, 178), (-26, -104, 206), (-14, -104, 219), (14, -104, 219), (26, -104, 206), (24, -100, 178)], 5.5, ("rot", "rot_l"), 3, 1, 10); 
    for s in (1, -1):
        pk.kette(q, [(s * 26, -100, 186), (s * 29, -76, 178), (s * 27, -46, 180)], 5, ("rot", "rot_l", "rot_d"), 3, 1, 11)
        with grp(q): pk.quader(q, s * 25, s * 33, -106, -94, 178, 192, "gold"); pk.quader(q, s * 30, s * 34, -103, -97, 182, 188, "rot_d")
        blick(q, s, 21, 204, 8.5, 8, 3, .85, ("rimm", "yel", "eye", "shine"), "brow", 6, 6, (-.75, .15), rand=1.6, yel2="yel_h", y=-88)
        e, _ = part(f"Ear{LR(s)}", (s * 22, -54, 222), "Head"); ohr(e, (s * 21, -56, 216), (s * 33, -48, 242), (s * .3, -1, .1), 22, 10, ("sa", "sa_l"), ("br_d", "ohr_", "ohr_"), rows=4, seed=3)
STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Kamel", "wueste", 1, COL, FUR, STEPS, HERE, side_az=72, front_az=11, gaps=.3, passform=dict(runden=3, far=26, keep=[("Head", .6)]), shots=[((0, -90, 200), 25, 4, 230), ((40, 50, 140), 80, 10, 300)])
