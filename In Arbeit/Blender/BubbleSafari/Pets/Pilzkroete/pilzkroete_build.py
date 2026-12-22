"""Pilzkroete - Bubble-Safari-Pet nach Konzepte/ansichten-pilzwald.webp Zeile 2 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(ora="#E8702A", ora_l="#F88A3C", ora_d="#CC5620", ora_h="#FFA452", dk="#8A4426", dk_d="#6E341E", cream="#F2DCC6", cream2="#DEC4AE", red="#E83A2C", red_l="#F6503C", red_d="#C62A22", dot="#FFF8F0", stem="#F0E0D2", stem_l="#FFF4E8", zeh="#FFB070", zeh_l="#FFC690", brow="#B84A1E",
           rimm="#2A1610", yel="#FFCC1E", yel_h="#FFE45A", eye="#140C08", shine="#FFFFFF", nas="#5A2614", leaf="#639628", leaf2="#44701A", leafl="#7EAC38")
FUR = ("ora", "ora_l", "ora_d", "ora_h", "dk", "dk_d", "cream", "cream2", "red", "red_l", "red_d"); fur = pk.ton(("ora", 4), ("ora_l", 3), ("ora_d", 3)); dk = pk.ton(("dk", 2), ("dk_d", 1)); cr = pk.ton(("cream", 3), ("cream2", 1)); rt = pk.ton(("red", 3), ("red_l", 2), ("red_d", 1))
BT = pk.dicht(((-90, 38, 80, 22), (-82, 24, 98, 38), (-68, 18, 130, 50), (-40, 16, 158, 62), (0, 16, 160, 70), (40, 18, 146, 72), (74, 24, 116, 62), (96, 40, 84, 38)))
def kreuz(q, v, u, z, r, seed=1):
    """Roter Hutfleck mit weissem Kreuz (Fliegenpilz-Muster)."""
    for k, (a, b, w, h) in enumerate(((0, 0, 1.3, 1.3), (-1, .1, .9, 1), (1, .1, .9, 1), (0, 1, 1.1, .8), (0, -1, 1.1, .8), (-.75, .8, .7, .6), (.75, .8, .7, .6), (.75, -.75, .7, .6), (-.75, -.75, .7, .6))): pk.fleck(q, v, u + a * r * .62, z + b * r * .62, w * r * .66, h * r * .66, ("red", "red_l", "red_d")[(k + seed) % 3], 5)
    for a, b, w, h in ((0, 0, .5, 1.05), (.36, 0, .4, .5), (-.36, 0, .4, .5)): pk.fleck(q, v, u + a * r, z + b * r, w * r, h * r, "dot", 8)
def _body():
    q, d = part("Body", (0, 0, 60)); pk.ybody(q, BT, lambda i, j: (cr(i, j) if BT[min(i, len(BT) - 1)][0] < -36 and abs(math.cos(math.radians(pk.ang(j, 26)))) < .97 else dk(i, j)) if math.sin(math.radians(pk.ang(j, 26))) < (.8 if BT[min(i, len(BT) - 1)][0] < -36 else -.1) else rt(i, j) if (i * 5 + j * 3) % 7 < 2 else dk(i, j), n=26, ex=.8, front="cream", back="dk")
    for s in (1, -1):
        v = "left" if s > 0 else "right"; l, _ = bein(s, True, pk.dicht(((10, -30, 48, 15, 18), (26, -26, 50, 16, 19), (46, -20, 54, 19, 21), (64, -16, 56, 17, 16))), fur, (4, 10.5, 20, 17, ("zeh", "zeh_l")), top="ora", kissen="ora_l"); efeufeld(l, v, range(-34, 6, 10), (64, 54, 46), 3, 12); efeufeld(l, "front", [s * x for x in (38, 48, 58, 68)], (64, 54, 46), 4, 12)
        l, _ = bein(s, False, pk.dicht(((10, 60, 58, 24, 20), (26, 60, 62, 34, 26), (48, 60, 62, 36, 27), (70, 60, 58, 28, 22), (84, 60, 52, 16, 12))), fur, (4, 10, 20, 17, ("zeh", "zeh_l")), top="ora", kissen="ora_l"); efeufeld(l, v, range(30, 98, 10), (84, 76, 66, 57), 5, 13, skip=lambda u, z: z < 58 and int(u) % 3 == 0); efeufeld(l, "top", [s * x for x in (40, 50, 60, 70, 80)], range(34, 92, 11), 6, 12, (s, 0, -.2)); efeufeld(l, "back", [s * x for x in range(36, 82, 10)], (80, 68, 58), 6, 12)
        efeufeld(q, v, range(-50, 30, 11), (104, 92, 80, 68, 56), 7, 12, skip=lambda u, z: u > -24 and z > 96); kreuz(q, v, -4, 137, 21, 2); kreuz(q, v, 38, 116, 26, 3); kreuz(q, v, 78, 104, 17, 1)
    efeufeld(q, "top", range(-54, 55, 12), range(-44, 88, 12), 8, 12, (0, .5, 0), lambda u, z: (u * 7 + z * 3) % 5 < 1.4); efeufeld(q, "back", range(-52, 53, 12), (110, 98, 86, 74, 60), 9, 12); kreuz(q, "back", 0, 88, 20)
    for p, n, h, r in (((4, 4, 158), (0, 0, 1), 20, 20), ((-24, 34, 148), (-.2, .1, 1), 15, 14), ((34, 38, 144), (.25, .1, 1), 22, 18), ((66, 84, 78), (.6, .3, 1), 17, 17), ((-66, 84, 78), (-.6, .3, 1), 15, 16), ((74, -16, 56), (.35, -.1, 1), 25, 20), ((-74, -16, 58), (-.35, -.1, 1), 23, 19), ((-46, -34, 146), (-.4, 0, 1), 13, 15), ((46, -36, 146), (.4, 0, 1), 13, 15)): pilz(q, p, n, h, r, int(r) + int(p[0]), 7)
HT = pk.dicht(((-110, 94, 122, 30), (-102, 88, 132, 50), (-84, 86, 148, 62), (-60, 86, 160, 66), (-36, 88, 162, 62), (-22, 96, 156, 48)))
def _head():
    q, d = part("Head", (0, -34, 100), "Body"); pk.ybody(q, HT, fur, n=26, ex=.62, front="ora_l", back="dk")
    lip = [(s * x, y, z) for s, L in ((-1, ((66, -34, 100), (66, -64, 98), (62, -90, 97), (46, -106, 98), (22, -113, 104))), (1, ((22, -113, 104), (46, -106, 98), (62, -90, 97), (66, -64, 98), (66, -34, 100)))) for x, y, z in L]; pk.kette(q, lip, 7.5, ("ora_l", "ora_h", "ora_l"), 3, 1, 12)
    for s in (1, -1):
        pk.pillow(q, (s * 38, -80, 132), (24, 26, 24), M["ora"], (s * .3, -1, 0)); blick(q, s, 37, 129, 15.5, 14, 4, .42, ("rimm", "yel", "eye", "shine"), "brow", 10, 11, (-.82, .1), hoch=1, rand=2.4, yel2="yel_h"); pk._pillow0(q, (s * 60, -94, 108), (2.5, 2, 3), M["nas"], (s * .7, -1, 0))
        for k in range(3): pk.quader(q, s * (22 + k * 14), s * (35 + k * 14), -90 + k * 7, -58, 151 + k * 1.5, 160 + k * 2, ("ora_d", "brow", "ora_d")[k])
    for x, z, w, h in ((-8, 122, 14, 16), (8, 122, 14, 16), (0, 138, 16, 14)): pk.fleck(q, "front", x, z, w, h, "ora_l" if x else "ora", 4)
    kreuz(q, "front", 0, 158, 22, 1); kreuz(q, "top", 0, -72, 26, 2)
    for x in (-34, -20, 20, 34): pk.fleck(q, "top", x, -62, 15, 20, "red" if abs(x) > 30 else "red_l", 5); pk.fleck(q, "top", x, -40, 15, 20, "red_d", 5)
    efeufeld(q, "top", range(-54, 55, 11), (-40, -30), 4, 12, (0, .5, 0)); [efeufeld(q, v, (-44, -34, -26), (150, 138, 124), 4, 12) for v in ("left", "right")]
    j, dj = part("Jaw", (0, -40, 92), "Head"); pk.ybody(j, pk.dicht(((-106, 82, 94, 30), (-98, 76, 95, 48), (-78, 70, 95, 58), (-54, 68, 94, 58), (-36, 70, 92, 50))), cr, n=22, ex=.68, front="cream", back="cream2")
STEPS = [("body", _body), ("head", _head)]
pk.main("Pilzkroete", "pilzwald", 1, COL, FUR, STEPS, HERE, side_az=70, passform=dict(runden=2, far=24, keep=[("Head", .6)]), shots=[((0, -80, 125), 10, 8, 240), ((60, 30, 90), 80, 10, 260)])
