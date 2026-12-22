"""Moosdachs - Bubble-Safari-Pet nach Konzepte/ansichten-pilzwald.webp Zeile 4 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(gr="#6E605A", gr_l="#86766E", gr_d="#584B46", dk="#463A36", dk_l="#564844", dk_d="#342A28", cream="#F4E2D2", cream2="#E0CABA", weiss_="#FFF4E8", nose="#1C1618", kl="#8A7A78", kl_l="#A29290", red="#EE4A34", red_d="#D23424", dot="#FFF6EC", stem="#F0E0D2", stem_l="#FFF4E8", erd="#A07A50", rimm="#1A1214", yel="#FFB81E", yel_h="#E8820E", eye="#140C0A", shine="#FFFFFF", leaf="#709E28", leaf2="#50781A", leafl="#8FB63A")
FUR = ("gr", "gr_l", "gr_d", "dk", "dk_l", "dk_d", "cream", "cream2", "weiss_"); fur = pk.ton(("gr", 3), ("gr_l", 2), ("gr_d", 3), ("dk_l", 1)); dk = pk.ton(("dk", 3), ("dk_l", 2), ("dk_d", 1)); cr = pk.ton(("cream", 3), ("cream2", 1), ("weiss_", 2))
BT = pk.dicht(((-66, 50, 150, 40), (-50, 38, 172, 60), (-16, 34, 182, 72), (30, 34, 172, 76), (72, 36, 146, 72), (100, 44, 112, 58), (118, 58, 84, 34)))
def _body():
    q, d = part("Body", (0, 0, 90)); pk.ybody(q, BT, lambda i, j: dk(i, j) if math.sin(math.radians(pk.ang(j, 28))) < -.6 else fur(i, j), n=28, ex=.8, front="dk", back="gr")
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        l, _ = bein(s, True, pk.dicht(((12, -30, 55, 18, 19), (32, -26, 56, 20, 20), (56, -18, 58, 24, 22), (78, -12, 58, 20, 18))), fur, (4, 11, 15, 20, ("kl", "kl_l")), top="gr_l", kissen="gr"); efeufeld(l, v, range(-36, 8, 12), (72, 62, 54), 3, 14); efeufeld(l, "front", [s * x for x in range(40, 80, 11)], (70, 60, 52), 4, 13)
        bein(s, False, pk.dicht(((12, 88, 54, 19, 19), (32, 86, 56, 24, 21), (58, 76, 58, 32, 24), (90, 68, 58, 32, 22), (112, 66, 50, 20, 14))), fur, (4, 11, 15, 20, ("kl", "kl_l")), top="gr_l", kissen="gr")
        efeufeld(q, v, range(-46, 110, 12), (168, 156, 144, 132, 120, 108, 96, 84, 70), 6, 14, (0, .4, -1), lambda u, z: z < 146 - .5 * max(u, 0) - (24 if -30 < u < 20 else 0)); efeufeld(q, v, (96, 106, 114), (76, 66, 56, 46), 6, 13)
    efeufeld(q, "top", range(-62, 63, 12), range(-50, 112, 12), 7, 14, (0, .6, 0)); efeufeld(q, "back", range(-60, 61, 13), (130, 116, 102, 88, 74, 60), 8, 14, skip=lambda u, z: z < 70 and abs(u) < 30)
    efeufeld(q, "front", [x for x in range(-66, 67, 12) if abs(x) > 44], (160, 148, 136, 124, 112, 100), 9, 13)
    for x in (-26, 26): pk.fleck(q, "front", x, 52, 15, 15, "erd", 5)
    for p, n, h, r in (((-20, -40, 172), (-.15, -.1, 1), 28, 23), ((4, -20, 180), (0, 0, 1), 9, 11), ((36, 12, 170), (.25, .1, 1), 20, 17), ((-64, -20, 128), (-.7, -.1, 1), 17, 15), ((58, 32, 138), (.5, 0, 1), 24, 23), ((-72, -30, 62), (-.4, -.3, 1), 20, 16), ((70, -22, 60), (.4, -.3, 1), 24, 19), ((62, 92, 90), (.6, .4, 1), 15, 15), ((-56, 60, 122), (-.6, .2, 1), 20, 19), ((-20, 80, 136), (-.2, .3, 1), 15, 14)): pilz(q, p, n, h, r, int(r), 8)
    efeu(q, [((6, -4, 184), (0, -1, .2), (.1, 0, 1)), ((12, -4, 192), (0, -1, .2), (.7, 0, 1)), ((2, -4, 194), (0, -1, .2), (-.7, 0, 1)), ((7, -4, 200), (0, -1, .2), (0, 0, 1))], 13, 3)
HT = pk.dicht(((-134, 78, 96, 14), (-124, 74, 106, 22), (-106, 74, 130, 36), (-86, 76, 154, 52), (-66, 80, 170, 58), (-46, 86, 172, 56), (-34, 96, 160, 44)))
def _head():
    q, d = part("Head", (0, -50, 110), "Body")
    def mat(i, j):
        a = math.radians(pk.ang(j, 44)); c, sn = abs(math.cos(a)), math.sin(a)
        if sn > 0 and c < .3: return cr(i, j)                                                 # weisser Mittelstreifen
        if sn > -.05 and c < .93: return dk(i, j)                                             # dunkle Streifen ueber den Augen
        return cr(i, j) if sn > -.92 else dk(i, j)
    pk.ybody(q, HT, mat, n=44, ex=.72, wide=(1,), front="cream", back="dk")
    with grp(q):
        pk._pillow0(q, (0, -136, 88), (12, 9, 8), M["nose"], ch=.35); pk._pillow0(q, (0, -140, 91), (8, 6, 4), M["dk_l"], ch=.35)
        for s in (1, -1): pk._limb0(q, [(0, -138, 80, 1.3), (s * 8, -134, 76, 1.3), (s * 15, -124, 77, 1.3)], M["nose"], .2)
    for s in (1, -1):
        blick(q, s, 25, 112, 8, 9, 6, .55, ("rimm", "yel", "eye", "shine"), "dk_d", 6, 6, (-.72, .1), rand=1.8, yel2="yel_h")
        backen(q, s, [(44, -86, 104), (50, -72, 98), (54, -56, 104), (55, -44, 114), (55, -60, 120), (54, -46, 128), (38, -92, 92), (46, -76, 86), (50, -58, 90)], ("cream", "weiss_", "cream2"), 28, 15, d=(.35, .85, .05)); backen(q, s, [(54, -58, 136), (54, -44, 146)], ("dk", "dk_l"), 22, 14)
        e, _ = part(f"Ear{LR(s)}", (s * 46, -48, 150), "Head"); ohr(e, (s * 44, -50, 142), (s * 52, -46, 178), (s * .35, -1, .1), 32, 13, ("cream", "cream2"), ("dk", "dk_d", "dk_d"), rows=6, seed=3)
STEPS = [("body", _body), ("head", _head)]
pk.main("Moosdachs", "pilzwald", 3, COL, FUR, STEPS, HERE, side_az=70, gaps=.18, passform=dict(keep=[("Head", .6)]), shots=[((0, -90, 120), 10, 6, 250), ((60, 20, 120), 80, 10, 300)])
