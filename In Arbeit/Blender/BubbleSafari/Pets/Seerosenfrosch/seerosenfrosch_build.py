"""Seerosenfrosch - Bubble-Safari-Pet nach Konzepte/ansichten-sumpf.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(gr="#6FBE3A", gr_l="#8AD24C", gr_d="#4F9A34", dk="#2E7A42", dk_l="#3C8E48", dk_d="#246238", cream="#F0DEB2", cream2="#DCC692", zeh="#A6E06A", mund="#5E4A2A", nas="#24421E", rimm="#1E4A28", yel="#FFD21E", yel_h="#FFB400", eye="#140C08", shine="#FFFFFF", pad="#6CB43A", pad_l="#82CA48", pad_d="#4C9230", ro="#F583B8", ro_l="#FFAFD2", ro_d="#DC5C98", gelb="#FFC62A", gelb_l="#FFE06A")
FUR = ("gr", "gr_l", "gr_d", "dk", "dk_l", "dk_d", "cream", "cream2"); fur = pk.ton(("gr", 5), ("gr_l", 3), ("gr_d", 2)); dk = pk.ton(("dk", 3), ("dk_l", 2), ("dk_d", 1), ("gr_d", 2)); mix = pk.ton(("gr", 3), ("gr_l", 1), ("dk_l", 3), ("dk", 1), ("gr_d", 3)); cr = pk.ton(("cream", 3), ("cream2", 1))
BT = pk.dicht(((-74, 14, 84, 40), (-60, 12, 100, 52), (-40, 12, 116, 60), (-16, 14, 128, 66), (20, 14, 126, 66), (54, 18, 104, 60), (80, 26, 74, 44)))
def _body():
    q, d = part("Body", (0, 0, 60)); pk.ybody(q, BT, lambda i, j: cr(i, j) if i < 5 and abs(math.cos(math.radians(pk.ang(j, 26)))) < .8 and math.sin(math.radians(pk.ang(j, 26))) < .7 else mix(i, j), n=26, ex=.7, front="cream", back="dk")
    for s in (1, -1):
        bein(s, True, pk.dicht(((12, -52, 56, 14, 15), (30, -46, 56, 17, 17), (50, -34, 60, 20, 18), (66, -24, 62, 17, 14))), lambda i, j: mix(i, j) if i > 1 else dk(i, j), (4, 12, 22, 17, ("gr", "zeh", "gr_l")), top="gr_l", kissen="gr_d")
        bein(s, False, pk.dicht(((10, 48, 76, 34, 24), (26, 50, 78, 38, 24), (48, 50, 80, 38, 22), (70, 46, 76, 28, 18), (80, 44, 70, 16, 12))), mix, (4, 12, 20, 18, ("gr", "zeh", "gr_l")), top="gr", kissen="gr_d", piv=(s * 62, 44, 56))
        for y, z, w, h in ((-20, 96, 22, 16), (6, 110, 24, 14), (24, 92, 26, 20), (46, 84, 18, 16), (4, 84, 18, 18)): pk.fleck(q, "left" if s > 0 else "right", y, z, w, h, ("gr", "gr_l", "dk_l", "gr", "dk")[int(w) % 5], 6)
HT = pk.dicht(((-98, 76, 116, 36), (-90, 74, 124, 52), (-72, 74, 130, 60), (-46, 76, 130, 60), (-26, 80, 126, 52)))
def _head():
    q, d = part("Head", (0, -34, 86), "Body"); pk.ybody(q, HT, lambda i, j: fur(i, j) if (i + j) % 5 or i < 3 else dk(i, j), n=24, ex=.55, front="gr", back="dk")
    pk.quader(q, -28, 28, -108, -84, 84, 114, "gr"); 
    for x, z, w, h, k in ((-14, 108, 26, 13, "gr_l"), (14, 108, 26, 13, "gr"), (0, 93, 24, 14, "gr_l"), (-22, 92, 16, 14, "gr"), (22, 92, 16, 14, "gr")): pk.quader(q, x - w / 2, x + w / 2, -111, -100, z - h / 2, z + h / 2, k)
    for s in (1, -1):
        pk.quader(q, s * 11, s * 18, -113, -108, 98, 105, "nas"); pk.quader(q, s * 32, s * 64, -92, -40, 124, 138, "gr"); pk.quader(q, s * 36, s * 60, -98, -60, 128, 142, "gr_l"); pk.quader(q, s * 28, s * 66, -96, -56, 72, 92, "gr_d"); pk.quader(q, s * 54, s * 69, -84, -44, 84, 98, "gr")
        with grp(q):                                                                                             # kantige gelbe Augen, um die Ecke gebaut
            pk.quader(q, s * 27, s * 67, -95, -52, 94, 124, "rimm"); pk.quader(q, s * 46, s * 68, -97, -56, 95.5, 122.5, "yel"); pk.quader(q, s * 66, s * 69, -78, -58, 95.5, 122.5, "eye"); pk.quader(q, s * 29, s * 47, -98, -70, 95.5, 122.5, "eye"); pk.quader(q, s * 42, s * 46, -99.5, -95, 114, 119, "shine"); pk.quader(q, s * 54, s * 67, -97.6, -94, 96, 104, "yel_h")
        pk.quader(q, s * 26, s * 70, -100, -52, 121, 130, "dk_l", n=(s * .15, -1, 0)); pk.quader(q, s * 28, s * 33, -104, -98, 77, 84, "shine")
    pk.quader(q, -50, 50, -96, -92, 80, 82.5, "mund")
    for x, z, w, h, k in ((0, 130, 34, 16, "dk"), (-14, 124, 18, 12, "dk_l"), (12, 125, 20, 12, "dk")): pk.fleck(q, "front", x, z, w, h, k, 5)
    j, dj = part("Jaw", (0, -36, 80), "Head"); pk.ybody(j, pk.dicht(((-99, 72, 80, 38), (-93, 60, 81, 50), (-74, 50, 81, 52), (-44, 50, 80, 48))), cr, n=22, ex=.55, front="cream", back="cream2")
def _pad():
    q, d = part("Pad", (0, 4, 128), "Body"); pk.limb(q, [(0, 6, 116, 30, 34), (0, 6, 140, 34, 36)], lambda j: M["dk"]); C = V((0, 6, 146)); rnd = random.Random(2); n = 18
    for i in range(n):
        a0, a1 = [2 * math.pi * (i + e) / n + .1 for e in (.03, .97)]; R = 70 * (1 + .05 * (i % 2)); z = rnd.uniform(-1, 1.5)
        for r0, r1, k, dz in ((6, 30, "pad_d", 5), (30, 54, ("pad", "pad_l")[i % 2], 3), (54, R, ("pad_l", "pad")[i % 2], 0)):
            Q = lambda r, a, h: p3(C.x + math.cos(a) * r, C.y + math.sin(a) * r * .95, C.z + h + z + dz); pk.bp.hexa(q, [Q(r0, a0, -5), Q(r0, a1, -5), Q(r1, a1, -7), Q(r1, a0, -7)], [Q(r0, a0, 5), Q(r0, a1, 5), Q(r1, a1, 3), Q(r1, a0, 3)], M[k])
        am = (a0 + a1) / 2; pk._limb0(q, [(math.cos(am) * 12, 6 + math.sin(am) * 12, 155, 1.6), (math.cos(am) * 66, 6 + math.sin(am) * 63, 150.5, 1.2)], M["pad_d"], .1)
    B = V((-4, 16, 154))
    with grp(q):
        for ri, (m, L, w, e, k) in enumerate(((9, 38, 19, .38, ("ro", "ro_d")), (8, 32, 16, .85, ("ro_l", "ro")), (6, 23, 12, 1.7, ("ro_l", "ro_l")))):
            for i in range(m): a = 2 * math.pi * (i + ri * .5) / m; dr = V((math.cos(a), math.sin(a), e)).normalized(); pk.leaf(q, p3(*(B + V((math.cos(a), math.sin(a), 0)) * 5)), p3(*(B + dr * L)), V((-math.cos(a) * e, -math.sin(a) * e, 1)), w, k, 4.5, 2.5, .5, .7, .15)
        for k in range(7): a = k * 6.28 / 6; r = 5 if k < 6 else 0; pk._limb0(q, [(B.x + math.cos(a) * r, B.y + math.sin(a) * r, B.z + 2, 3.6), (B.x + math.cos(a) * r, B.y + math.sin(a) * r, B.z + 14 + (k % 2) * 2, 3.4)], M[("gelb", "gelb_l")[k % 2]], .15)
STEPS = [("body", _body), ("head", _head), ("pad", _pad)]
pk.main("Seerosenfrosch", "sumpf", 0, COL, FUR, STEPS, HERE, side_az=70, passform=dict(runden=2, far=24, keep=[("Head", .6), ("Pad", .5)]), shots=[((0, -70, 100), 10, 6, 240), ((0, 0, 150), 20, 25, 230)])
