"""Pilzkoenig-Baer - Bubble-Safari-Pet (Pilzwald, Legendaer) nach Konzepte/ansichten-pilzwald-selten.webp Zeile 2. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(fur="#84512C", fur_l="#9A6236", fur_d="#683C20", fur_h="#AE7644", cream="#E2BB92", cream2="#CFA27A", cream3="#F0D0AC", hem="#E8D3BA", hem2="#D6BDA2", hem3="#F4E4D0", red="#D42A20", red_l="#E43C2C", red_d="#B01C16",
           inn="#4A2628", dot="#FFF6EE", stem="#EFE0CC", stem_l="#DCC6AE", nose="#221C1E", ink2="#2A1610", yel="#FFD21E", yel_d="#E09A10", eye="#241008", shine="#FFFFFF", gold="#F2AE14", gold2="#FFD24A", gold3="#D48A0C",
           cr="#FFC82A", cr_l="#FFE488", cr_d="#EE9C12", oj="#E8701C", oj_l="#F89A3C", oj_d="#C04E10", rub="#E23818", ader="#FFCE1C", leaf="#6CA526", leaf2="#54891E", leafl="#8ABF36", paw="#7A4826", paw_l="#8E5830")
FUR = ("fur", "fur_l", "fur_d", "fur_h"); fur = pk.ton(("fur", 6), ("fur_l", 3), ("fur_d", 3), ("fur_h", 1)); cre = pk.ton(("cream", 5), ("cream2", 2), ("cream3", 2)); rot = pk.ton(("red", 5), ("red_l", 3), ("red_d", 2))
BT = pk.dicht(((24, -40, 84, 58), (45, -66, 86, 62), (75, -80, 84, 62), (105, -84, 74, 58), (130, -80, 56, 52), (150, -76, 40, 44)), 14)
def _body():
    q, d = part("Body", (0, 0, 80)); pk.zbody(q, BT, fur, n=22, ex=0.75, bottom="fur_d", top="fur")
    pk.schuppen(q, "front", [(58, -9, 9, 1), (68, -17, 17, 2), (79, -23, 23, 3), (90, -24, 24, 3), (100, -22, 22, 3)], ("cream", "cream2", "cream3"), 19, 17, 3, 6)
def _legs():
    for s in (1, -1):
        q, d = part(f"LegF{'L' if s > 0 else 'R'}", (s * 50, -46, 104), "Body")
        pk.zbody(q, pk.dicht(((14, -82, -18, 27, s * 53), (50, -80, -18, 26, s * 53), (84, -78, -16, 26, s * 52), (108, -72, -20, 22, s * 48)), 14), fur, n=14, ex=0.6, seed=3 + s, top="fur")
        pk.pillow(q, (s * 53, -48, 11), (28, 30, 11), M["paw"], ch=0.25); pk.zehen(q, s * 53, -76, 11, 4, 12.4, 28, 21, ("paw_l", "paw"), fan=0.06)
        Z = [(-29, 33), (-22, 33), (-19, 42), (-12, 42), (-9, 34), (9, 34), (12, 42), (19, 42), (22, 33), (29, 33)]
        pk.ader(q, "front", [(s * 53 + u, z) for u, z in Z], "ader", 4.5, 3); pk.ader(q, "left" if s > 0 else "right", [(-80, 36), (-66, 36), (-62, 42), (-54, 42), (-50, 35), (-38, 42), (-34, 34), (-20, 30)], "ader", 4.5, 3)
        pk.laub(q, [((s * 53 + u, -86 if abs(u) < 26 else -66, 25), (u * 0.02, -1, 0.5), (u * 0.01, -0.4, -1)) for u in (-29, -17, 0, 16, 29)] + [((s * 81, y, 26), (s, 0, 0.5), (0, 0, -1)) for y in (-66, -50, -32)], (12, 17), (9, 12), 6 + s)
        pk.laub(q, [((s * 52 + u, -80, 100 - abs(u) * 0.3), (0, -1, 0.1), (u * 0.03, 0, -1)) for u in (-20, -10, 0, 10, 20)] + [((s * 52, -82, 88), (0, -1, 0.1), (0, 0, -1)), ((s * 78, -58, 96), (s, 0, 0.1), (0, 0.3, -1)), ((s * 78, -66, 90), (s, 0, 0.1), (0, 0, -1))], (17, 24), (11, 14), 3)
        q, d = part(f"LegB{'L' if s > 0 else 'R'}", (s * 58, 50, 50), "Body")
        pk.pillow(q, (s * 58, 46, 40), (22, 34, 30), M["fur_d"], ch=0.35); pk.pillow(q, (s * 58, 56, 10), (25, 28, 10), M["paw"], ch=0.25); pk.zehen(q, s * 58, 30, 10, 4, 11.5, 22, 19, ("paw", "fur_d"), fan=0.05)
HT = pk.dicht(((136, -104, -36, 34), (150, -112, -32, 48), (172, -116, -30, 54), (194, -117, -32, 51), (210, -110, -38, 43), (222, -98, -48, 30)), 13)
def _head():
    q, d = part("Head", (0, -60, 165), "Body"); pk.zbody(q, HT, fur, n=22, ex=0.7, top="fur", bottom="fur_d")
    # Schnauze: Stufenkasten
    pk.pillow(q, (0, -120, 170), (20.5, 18, 20), M["cream"], ch=0.15, taper=0.96); pk.pillow(q, (0, -128, 167), (17, 16, 14), M["cream3"], ch=0.15, taper=0.95); pk.pillow(q, (0, -125, 154), (15, 14, 6), M["cream2"], ch=0.2)
    pk.pillow(q, (0, -144, 175), (12, 6, 7.5), M["nose"], ch=0.25); pk.pillow(q, (0, -145, 168), (6, 3, 3), M["nose"], ch=0.2)
    pk.line(d, [(0, -144.6, 168), (0, -144.6, 160)], 2.2, 1.6); pk.line(d, [(-13, -143, 157), (-10, -144.6, 159.5), (10, -144.6, 159.5), (13, -143, 157)], 2.4, 2)
    for s in (1, -1):
        n = (s * 0.42, -1, 0); y = pk.auf(q, "front", s * 27, 192)[0][1]
        pk.pillow(q, (s * 27, y + 1, 191), (15, 3, 9), M["ink2"], n, (0, 0, 1), 0.25); pk.pillow(q, (s * 27.5, y - 1.5, 190.5), (12.5, 2.5, 7), M["yel"], n, (0, 0, 1), 0.25)
        pk.pillow(q, (s * 22.5, y - 4.6, 191.5), (4.6, 1.8, 5.6), M["eye"], n, (0, 0, 1), 0.3); pk.pillow(q, (s * 22.5 - 1.2, y - 6.4, 193.6), (1.3, 0.8, 1.3), M["shine"], n)
        lo = [(s * 7, y - 9, 191), (s * 42, y + 8, 202), (s * 41, y + 8, 216), (s * 8, y - 9, 204)]; pk.bp.hexa(q, [p3(x, yy + 9, z) for x, yy, z in lo], [p3(x, yy - 3, z) for x, yy, z in lo], M["fur_h"])      # Braue
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 42, -70, 212), "Head")
        pk.disc(e, (s * 50, -84, 215), (s * 0.35, -1, 0.1), 15, 13, M["fur"], k=8); pk.disc(e, (s * 51, -91, 214), (s * 0.35, -1, 0.1), 8.5, 5, M["fur_d"], k=8)
    pk.schuppen(q, "back", [(150, -40, 40, 5), (168, -44, 44, 5), (186, -42, 42, 5), (204, -34, 34, 4)], ("fur", "fur_l", "fur_d"), 21, 18, 7)
    c, _ = part("Krone", (0, -78, 222), "Head"); R = 29
    for k in range(14):
        a = 2 * math.pi * k / 14; pk.pillow(c, (R * math.cos(a), -78 + R * math.sin(a), 226), (7, 4, 6), M["gold" if k % 2 else "gold2"], (math.cos(a), math.sin(a), 0), ch=0.15)
    G = ("cr_l", "cr", "cr_d", "cr"); O = ("oj_l", "oj", "oj_d")
    kr = lambda a, h, r, g, rr=R - 2, lean=0.12: pk.kristall(c, (rr * math.sin(a), -78 - rr * math.cos(a), 226), (math.sin(a) * lean, -math.cos(a) * lean, 1), r * 0.92, h, g)
    kr(0, 24, 8.5, G); pk.kristall(c, (0, -68, 226), (0, 0.02, 1), 11, 56, G); pk.pillow(c, (0, -78, 226), (24, 6, 24), M["gold3"], (0, 0, 1), (0, 1, 0), 0.3)
    for s in (1, -1): kr(s * 1.15, 46, 9.5, G, 29, 0.05); kr(s * 0.55, 28, 6.5, O); kr(s * 0.85, 20, 6, G, 30); kr(s * 1.6, 26, 7, G); kr(s * 2.2, 34, 8, G); kr(s * 1.9, 22, 6, O)
    kr(math.pi, 32, 8, G); pk.pillow(c, (0, -108, 226), (11, 4, 8), M["gold2"], ch=0.2)
    pk.bp.gem(c, p3(0, -111, 224), V((0, 0, 1)), 0.055, 0.17, (M["rub"], M["oj"], M["rub"]), waist=0.5)
    for s in (1, -1): pk.pillow(c, (s * 29, -84, 230), (3, 5, 6.5), M["oj"], (s, 0, 0), ch=0.4)
# Umhang: Form = Ellipsentabelle (z, y_vorn, y_hinten, x_halb); Winkel 0 = links, 90 = hinten, -90 = vorne
CT = ((12, -58, 154, 128), (40, -78, 144, 128), (70, -88, 128, 124), (100, -92, 110, 118), (130, -92, 92, 112), (150, -88, 74, 102), (168, -78, 58, 88), (184, -66, 44, 72), (198, -52, 34, 54))
def cpt(a, z, e=0): return pk.zsurf(CT, z, a, e, 0.86)[0]
AN = lambda v, a0: a0 + (180 - 2 * a0) * v
sy = lambda a: abs(a - 90)                                                      # 0 = hinten ... 90 = Seite ... 168 = vorne
hemU = lambda a: pk.lerp(((0, 14), (45, 24), (70, 42), (90, 62), (110, 80), (130, 95), (150, 106), (170, 112)), sy(a))[0]
hemO = lambda a: pk.lerp(((0, 124), (90, 138), (130, 134), (170, 122)), sy(a))[0]
topO = lambda a: pk.lerp(((0, 196), (90, 190), (112, 180), (130, 160), (150, 142), (170, 130)), sy(a))[0]
def _cape():
    q, d = part("Cape", (0, 0, 180), "Body"); a0 = -76
    unt = lambda u, v, e=0: cpt(AN(v, a0), 142 + (hemU(AN(v, a0)) - 142) * u, e); ob = lambda u, v, e=8: cpt(AN(v, a0), topO(AN(v, a0)) + (hemO(AN(v, a0)) - topO(AN(v, a0))) * u, e + 3 * u)
    pk.schale(q, unt, 8, 26, 7, rot, 2); pk.schale(q, lambda u, v: unt(u, v, -7), 5, 20, 3, lambda i, j: M["inn"], 3, 0.3); pk.schale(q, ob, 5, 24, 8, rot, 5)
    H = ("hem", "hem2", "hem3"); vs = [k / 40 for k in range(41)]
    pk.kette(q, [unt(1, v, 1) for v in vs], 9, H, 4, 1.0, 13); pk.kette(q, [ob(0, v, 9) for v in vs], 8.5, H, 6, 1.0, 13)
    for s in (1, -1):                                                           # weisse Punkte: 2 Groessen
        for f, u, v, r in ((ob, .5, .2, 8.5), (ob, .62, .08, 4.5), (ob, .45, .33, 8), (ob, .55, .44, 6.5), (ob, .4, .5, 7.5), (unt, .35, .12, 5.5), (unt, .4, .2, 10), (unt, .32, .29, 5.5), (unt, .6, .27, 5), (unt, .5, .36, 9), (unt, .72, .38, 7), (unt, .4, .45, 7), (unt, .78, .46, 10), (unt, .8, .24, 6), (unt, .6, .5, 8)):
            v = v if s > 0 else 1 - v; p, p2, p4 = V(f(u, v)), V(f(u + .02, v)), V(f(u, v + .01)); n = (p2 - p).cross(p4 - p).normalized(); n = n if n.dot(p - V((0, 0, 90))) > 0 else -n
            pk.disc(q, tuple(p + n * 6), tuple(n), r, 5, M["dot"], k=6)
        L = [((u, v if s > 0 else 1 - v), dx) for (u, v), dx in (((.7, .23), 0), ((.72, .25), 1), ((.68, .22), -1), ((.5, .3), 0), ((.45, .31), 1), ((.62, .1), 0), ((.66, .12), 1))]
        pk.laub(q, [(tuple(V(unt(*uv, 7))), (s * 1, 0.1, 0.4), (0, dx * 0.7, -1)) for uv, dx in L], (15, 21), (11, 14), 9)
        # Moos + Pilze auf den Schultern
        pk.laub(q, [((s * x, y, z), (s * 0.6, 0, 0.8), (s * 0.7, dy, -0.8)) for x, y, z, dy in ((50, -46, 214, -.5), (56, -40, 208, 0), (60, -30, 206, 0.3), (58, -22, 212, 0.5), (50, -28, 222, 0.3), (62, -48, 200, -.4), (66, -38, 196, 0), (68, -26, 196, .3), (66, -14, 200, .6), (72, -20, 190, .2), (60, -8, 204, .7), (50, -14, 214, .6), (40, -20, 224, 0), (74, -42, 188, -.2))], (17, 25), (12, 16), 11 + s)
        pk.pillow(q, (s * 46, -26, 204), (22, 14, 22), M["leaf2"], (0, 0, 1), (0, 1, 0), 0.4, 0.6)
        pk.toadstool(q, (s * 52, -32, 212), (s * 0.18, 0, 1), 24, 24, 3 + s, dots=7); pk.toadstool(q, (s * 72, 4, 190), (s * 0.2, 0, 1), 15, 17, 6 + s, dots=5)
    pk.laub(q, [((x, y, 200 + abs(x) * 0.1), (0, 0.4, 1), (x * 0.02, 1, -0.3)) for x in (-34, -20, -7, 7, 20, 34) for y in (-28, -14, 2)], (18, 24), (12, 15), 13); pk.pillow(q, (0, -14, 192), (40, 8, 30), M["leaf2"], (0, 0, 1), (0, 1, 0), 0.4, 0.7)
    m, _ = part("Medaillon", (0, -98, 122), "Cape")
    for s in (1, -1): pk.kette(m, [(s * 14, -96, 121), (s * 32, -90, 127)], 5, ("gold", "gold3"), 3, 1, 9)
    pk.pillow(m, (0, -99, 115), (19, 7, 20), M["gold"], ch=0.5, taper=0.86); pk.pillow(m, (0, -106, 115), (14, 4, 15), M["gold2"], ch=0.5, taper=0.7); pk.pillow(m, (0, -111, 115), (8, 4, 9), M["cr_l"], ch=0.5, taper=0.4)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("cape", _cape)]
pk.main("Pilzkoenigbaer", "pilzkoenigbaer", 0, COL, FUR, STEPS, HERE, light=1.0, glow={"ader": 0.7, "cr": 0.35}, passform=dict(keep=[("Head", .4), ("Ear", .4), ("Krone", .5)]), shots=[((0, -100, 200), 20, 8, 190), ((60, 0, 100), 75, 10, 260)])
