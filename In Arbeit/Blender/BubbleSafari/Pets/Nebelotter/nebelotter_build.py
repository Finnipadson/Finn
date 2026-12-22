"""Nebelotter - Bubble-Safari-Pet nach Konzepte/ansichten-sumpf.webp Zeile 4 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(br="#8A6458", br_l="#A07868", br_d="#725046", dk="#5C4038", dk_l="#6C4E44", dk_d="#4A322C", cream="#F0D2B8", cream2="#DDBBA0", cream_h="#FFE6D0", nose="#1E1818", kl="#FFF0E0", fuss="#604238", mo="#7EB030", mo_l="#96C83E", mo_d="#5E8E26", brow="#3E2A26", rimm="#1E1410", yel="#FFD21E", yel_h="#FFB000", eye="#120C08", shine="#FFFFFF", mund="#5A3A30", zahn="#FFFFFF", blau="#9FA8B8")
FUR = ("br", "br_l", "br_d", "dk", "dk_l", "dk_d", "cream", "cream2", "cream_h"); fur = pk.ton(("br", 4), ("br_l", 2), ("br_d", 3)); dk = pk.ton(("dk", 2), ("dk_l", 2), ("br_d", 1)); cr = pk.ton(("cream", 3), ("cream2", 1), ("cream_h", 1))
BT = pk.dicht(((-94, 62, 124, 28), (-82, 44, 128, 36), (-56, 34, 130, 42), (-16, 34, 126, 44), (24, 32, 118, 48), (56, 34, 100, 46), (80, 38, 80, 34)))
def _body():
    q, d = part("Body", (0, 0, 80)); pk.ybody(q, BT, lambda i, j: cr(i, j) if i < 4 and abs(math.cos(math.radians(pk.ang(j, 24)))) < .8 and math.sin(math.radians(pk.ang(j, 24))) < .8 else fur(i, j), n=24, ex=.74, front="cream", back="br")
    pk.zbody(q, pk.dicht(((52, -92, -48, 32), (80, -104, -44, 34), (110, -112, -42, 34), (140, -118, -44, 36), (158, -120, -44, 40))), lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 22))) < .05 else fur(i, j), n=22, ex=.66, seed=6, top="br")
    for s in (1, -1):
        P2 = pk.dicht(((12, -92 if s < 0 else -66, 42, 16, 17), (32, -86 if s < 0 else -60, 42, 15, 16), (56, -76 if s < 0 else -52, 40, 18, 17), (84, -60 if s < 0 else -44, 36, 22, 17), (104, -52 if s < 0 else -38, 32, 18, 12))); l, _ = bein(s, True, P2, lambda i, j: dk(i, j) if i < 4 else fur(i, j), (4, 11, 14, 19, ("fuss", "dk_l"), "kl", 6), top="br", kissen="dk"); pk.fleck(l, "front", s * 42, 34, 11, 10, "blau", 3)
        bein(s, False, pk.dicht(((12, 40, 46, 20, 17), (30, 42, 46, 26, 20), (56, 40, 46, 36, 22), (82, 36, 42, 30, 17), (98, 34, 36, 18, 10))), lambda i, j: dk(i, j) if i < 2 else fur(i, j), (4, 11, 16, 18, ("fuss", "dk_l"), "kl", 6), top="br", kissen="dk")
    M_ = [(v, u, z, w, h, 7) for v in ("left", "right") for u, z, w, h in ((-74, 104, 18, 22), (-66, 88, 20, 22), (-72, 72, 14, 18), (-54, 110, 20, 18), (-40, 100, 16, 20), (-22, 116, 26, 14), (-4, 104, 18, 26), (2, 86, 13, 16), (18, 112, 24, 16), (34, 104, 18, 20), (-62, 60, 12, 12))]; moos(q, M_, 2)
    moos(q, [("top", x, y, w, h, 7) for x, y, w, h in ((0, -26, 40, 18), (-22, -10, 24, 22), (20, -12, 26, 22), (0, 8, 36, 20), (-18, 28, 26, 16), (18, 30, 24, 20), (0, 44, 20, 14))], 3)
    for x, z in ((-34, 104), (-38, 90), (-34, 76), (34, 104), (39, 92), (38, 78), (34, 66), (-30, 64)): pk.fleck(q, "front", x, z, 15, 16, ("mo", "mo_l", "mo_d")[z % 3], 7)
    spross(q, 26, 22, 118, 18, 12); spross(q, 14, 36, 112, 14, 10); spross(q, -20, 18, 118, 12, 9)
HT = pk.dicht(((144, -136, -44, 36), (156, -138, -28, 48), (172, -134, -24, 52), (190, -130, -22, 52), (204, -122, -26, 46), (212, -108, -40, 32)))
def _head():
    q, d = part("Head", (0, -80, 150), "Body")
    def mat(i, j): z = HT[min(i, len(HT) - 1)][0]; a = math.radians(pk.ang(j, 24)); return cr(i, j) if z < 176 and math.sin(a) < -.05 else fur(i, j)
    pk.zbody(q, HT, mat, n=24, ex=.62, seed=8, top="br_l", bottom="cream2")
    for x, z, w, h, k in ((0, 204, 20, 12, "br_l"), (0, 192, 16, 14, "br"), (0, 180, 14, 12, "br_l")): pk.fleck(q, "front", x, z, w, h, k, 4)
    with grp(q):
        pk.quader(q, -24, 24, -158, -128, 150, 172, "cream"); pk.quader(q, -16, 16, -156, -126, 166, 178, "cream_h"); pk.quader(q, -12, 12, -166, -148, 164, 176, "nose"); pk.quader(q, -8, 8, -166, -150, 160, 166, "nose")
        for s in (1, -1):
            pk.quader(q, s * 1, s * 24, -163, -132, 151, 162, "cream_h"); pk.quader(q, s * 22, s * 40, -150, -122, 152, 166, "cream"); pk._limb0(q, [(0, -164, 156, 1.6), (0, -164, 151, 1.6), (s * 14, -164, 149, 1.6), (s * 26, -156, 150, 1.6), (s * 36, -146, 153, 1.4)], M["mund"], .2); pk.quader(q, s * 17, s * 24, -161, -152, 143, 151, "zahn")
            for z0, x1, z1 in ((158, 88, 162), (154, 84, 146)): pk._limb0(q, [(s * 34, -148, z0, 2), (s * x1, -136, z1, 1.6)], M["cream_h"], .1)
        pk.quader(q, -22, 22, -154, -126, 141, 150, "cream2")
    for s in (1, -1):
        blick(q, s, 32, 180, 12, 10, 5, .5, ("rimm", "yel", "eye", "shine"), "brow", 7, 8, (-.9, -.2), rand=2, yel2="yel_h"); backen(q, s, [(48, -92, 162), (50, -84, 152), (50, -72, 168)], ("cream", "cream2", "br"), 20, 13, d=(.3, .9, 0))
        e, _ = part(f"Ear{LR(s)}", (s * 50, -56, 192), "Head"); pk.quader(e, s * 46, s * 60, -66, -50, 184, 202, "br_d"); pk.quader(e, s * 48, s * 61, -69, -58, 187, 199, "dk_d")
    moos(q, [("top", x, y, w, h, 7) for x, y, w, h in ((-10, -84, 26, 16), (10, -76, 30, 18), (-4, -64, 22, 14))], 2); spross(q, 0, -74, 206, 8, 14); spross(q, 22, -66, 204, 8, 12)
def _tail():
    q, d = part("Tail", (0, 70, 62), "Body"); pk.tube(q, [(0, 58, 66, 34, 34), (6, 82, 58, 28, 30), (14, 106, 50, 24, 23), (24, 128, 48, 20, 17), (36, 148, 54, 15, 13), (46, 162, 64, 9, 8)], fur, 16, seed=3, cap1="br_l", ex=.7)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Nebelotter", "sumpf", 3, COL, FUR, STEPS, HERE, side_az=70, front_az=25, passform=dict(runden=3, far=26, keep=[("Head", .6)]), shots=[((0, -100, 180), 10, 4, 230), ((0, 20, 90), 80, 10, 330)])
