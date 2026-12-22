"""Edelsteinschildkroete - Bubble-Safari-Pet nach Konzepte/ansichten-kristall.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(li="#6E60A0", li_l="#8678B8", li_d="#584A86", li_dd="#403468", pz="#54427E", pz_l="#66548F", pz_d="#413264", ra="#8A48D0", ra_l="#B27AEC", ra_d="#6A34AC", we="#E4DEF0", we_d="#C8C0DC", bau="#7A6A98", glow="#2CE8F4", hell="#D4FFFF", rimm="#0E0A20", brow="#4A3C74", nas="#241A40", cy="#3CC8F0", cy_l="#9CF2FF", cy_d="#1E8CD8", pu="#9A54EE", pu_l="#C896FF", pu_d="#6E34C8", pi="#E46AF2", pi_l="#F8B4FF", pi_d="#B040D8", bl="#4C7CF0", bl_l="#8CB4FF", bl_d="#3450C8")
FUR = ("li", "li_l", "li_d", "li_dd", "pz", "pz_l", "pz_d", "ra", "ra_l", "ra_d", "we", "we_d", "bau"); fur = pk.ton(("li", 4), ("li_l", 3), ("li_d", 2)); pz = pk.ton(("pz", 3), ("pz_l", 2), ("pz_d", 2))
def _body():
    q, d = part("Body", (0, 0, 60)); pk.ybody(q, pk.dicht(((-68, 46, 78, 38), (-50, 40, 84, 50), (10, 40, 86, 58), (70, 40, 86, 56), (104, 38, 92, 46))), lambda i, j: M["bau" if (i + j) % 2 else "li"] if math.sin(math.radians(pk.ang(j, 24))) < -.4 else fur(i, j), n=24, ex=.7, front="li_d", back="li_d")
    pk._pillow0(q, (0, 96, 60), (54, 16, 22), M["li_d"], (0, 1, 0), ch=.3)
    n0 = len(q.bm.verts); SH = pk.dicht(((64, -60, 116, 86), (80, -62, 118, 88), (100, -54, 106, 78), (122, -40, 88, 62), (142, -22, 68, 44), (156, -6, 50, 26)), 13)
    pk.zbody(q, SH, pz, n=22, ex=.8, seed=4, top="pz_l", bottom="pz_d", wide=(1, 1, 2))
    for v_ in itertools.islice(q.bm.verts, n0, None): v_.co.z += max(0, 34 - v_.co.y * 100) * .006
    for k in range(20):                                                                             # Panzerrand: grosse violette Balken, vorne hoch
        a0, a1 = [2 * math.pi * (k + e) / 20 for e in (.03, .97)]; O = lambda a, r, z: (math.cos(a) * (88 + r), 28 + math.sin(a) * (90 + r), z + 70 + 52 * max(0, -math.sin(a)) ** 1.3 - 6 * abs(math.cos(a)) + 6 * max(0, math.sin(a)))
        key = ("ra", "ra_l", "ra_d", "ra")[(k * 3) % 4]; pk.bp.loft(q, [[p3(*O(a0, r0, z)), p3(*O(a1, r0, z)), p3(*O(a1, r1, z1)), p3(*O(a0, r1, z1))] for r0, z, r1, z1 in ((-12, -12, -16, 14),)] + [[p3(*O(a0, 6, -11)), p3(*O(a1, 6, -11)), p3(*O(a1, 0, 13)), p3(*O(a0, 0, 13))], [p3(*O(a0, 13, -7)), p3(*O(a1, 13, -7)), p3(*O(a1, 8, 7)), p3(*O(a0, 8, 7))]], M[key])
    kr = lambda x, y, z, dr, h, r, k: kri(q, haft(q, (x, y, z), dr, 40) - V(dr).normalized() * 5, dr, h, r, k, .4)
    kr(0, 34, 156, (0, .15, 1), 56, 25, CY); kr(0, -14, 142, (0, -.35, 1), 38, 18, PU); kr(0, 72, 138, (0, .6, 1), 48, 22, PI)
    for s in (1, -1):
        kr(s * 34, -16, 134, (s * .4, -.25, 1), 40, 18, PI if s > 0 else PU); kr(s * 66, 16, 112, (s * 1, -.1, .55), 44, 25, CY); kr(s * 40, 66, 136, (s * .5, .5, 1), 50, 23, PI); kr(s * 74, 60, 94, (s * 1, .3, .3), 32, 17, CY); kr(s * 52, 100, 104, (s * .6, .8, .6), 38, 19, CY); kr(s * 28, 20, 146, (s * .5, -.1, 1), 24, 11, ("bl_l", "bl", "bl_d", "bl")); kr(s * 26, 96, 118, (s * .3, 1, .7), 24, 12, CY)
        for vv, y, x in ((True, -30, 72), (False, 90, 70)):
            l, _ = bein(s, vv, pk.dicht(((12, y - 3, x + 4, 24, 23), (30, y, x, 24, 22), (52, y + 4, x - 4, 23, 21), (70, y + 7, x - 10, 18, 16))), fur, (4, 11.5, 12, 19, ("li", "li_l"), "cy", 11), top="li_l", kissen="li_d"); v = "left" if s > 0 else "right"; ht = lambda p, dr, h, r, k: kri(l, haft(l, p, dr, 40) - V(dr).normalized() * 4, dr, h, r, k, .42)
            ht((s * (x + 6), y - 20, 42), (s * .45, -.6, .75), 32, 13, CY); ht((s * (x + 18), y + 6, 38), (s * 1, .1, .5), 22, 10, CY); ht((s * (x + 16), y + 18, 28), (s * 1, .2, .6), 16, 7, ("bl_l", "bl", "bl_d", "bl"))
HT = pk.dicht(((-138, 62, 92, 24), (-130, 56, 104, 32), (-112, 50, 112, 36), (-86, 50, 113, 37), (-62, 54, 106, 33)))
def _head():
    q, d = part("Head", (0, -62, 78), "Body"); pk.ybody(q, HT, fur, n=22, ex=.55, front="li_l", back="li_d"); pk.limb(q, [(0, -70, 76, 29, 27), (0, -44, 74, 32, 28)], lambda j: M["li_d"], .3, (0, 0, 1))
    for x, y, w, h, k in ((0, -112, 22, 22, "li_l"), (0, -90, 22, 22, "li"), (-19, -100, 16, 24, "li_d"), (19, -100, 16, 24, "li")): pk.fleck(q, "top", x, y, w, h, k, 5)
    with grp(q):
        pk.quader(q, -18, 18, -144, -118, 70, 94, "li_l"); pk.quader(q, -14, 14, -146, -120, 60, 72, "li"); pk.quader(q, -22, 22, -142, -106, 48, 60, "we"); pk.quader(q, -15, 15, -145, -118, 49, 58, "we"); [pk.bp.hexa(q, [p3(s * 6, -140, 82), p3(s * 12, -140, 86), p3(s * 12, -140, 90), p3(s * 6, -140, 85)], [p3(s * 6, -145.5, 82), p3(s * 12, -145.5, 86), p3(s * 12, -145.5, 90), p3(s * 6, -145.5, 85)], M["nas"]) for s in (1, -1)]
        for s in (1, -1): pk.quader(q, s * 20, s * 36, -128, -90, 52, 66, "li_l"); pk.quader(q, s * 20, s * 35, -124, -84, 46, 53, "we_d")
    for s in (1, -1):
        with grp(q):
            pk.quader(q, s * 24, s * 38, -127, -84, 71, 99, "rimm"); pk.quader(q, s * 24, s * 39.5, -128.5, -88, 73, 95, "glow"); pk.quader(q, s * 26, s * 33, -129.5, -122, 82, 91, "hell"); pk.quader(q, s * 37, s * 40.4, -116, -106, 82, 91, "hell"); pk.bp.hexa(q, [p3(s * 18, -128, 92), p3(s * 41, -128, 98), p3(s * 41, -80, 98), p3(s * 18, -80, 94)], [p3(s * 18, -130, 101), p3(s * 41, -130, 107), p3(s * 41, -80, 107), p3(s * 18, -80, 103)], M["brow"])
STEPS = [("body", _body), ("head", _head)]
pk.main("Edelsteinschildkroete", "kristall", 2, COL, FUR, STEPS, HERE, side_az=72, light=1.2, glow={"cy": .5, "cy_l": .4, "cy_d": .4, "pu": .4, "pu_l": .4, "pu_d": .3, "pi": .35, "pi_l": .35, "glow": 1.8, "hell": 1.5}, passform=dict(runden=2, far=24, keep=[("Head", .6)]), shots=[((0, -110, 85), 15, 8, 230), ((0, 30, 110), 60, 25, 340)])
