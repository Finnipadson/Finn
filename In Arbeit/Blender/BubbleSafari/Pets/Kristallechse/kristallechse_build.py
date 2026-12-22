"""Kristallechse - Bubble-Safari-Pet nach Konzepte/ansichten-kristall.webp Zeile 4 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(li="#5E5092", li_l="#7668AC", li_d="#4A3E78", li_dd="#362C5C", we="#E8E2F2", we_l="#F6F2FF", we_d="#CCC4DE", kl="#F07CE8", kl_l="#FFB4F8", glow="#FF3CD8", hell="#FFC8FF", rimm="#120A24", brow="#42346C", nas="#1E1636", cy="#3CC8F0", cy_l="#9CF2FF", cy_d="#1E8CD8", pu="#9A54EE", pu_l="#C896FF", pu_d="#6E34C8", pi="#E46AF2", pi_l="#F8B4FF", pi_d="#B040D8", bl="#4C7CF0", bl_l="#8CB4FF", bl_d="#3450C8")
FUR = ("li", "li_l", "li_d", "li_dd", "we", "we_l", "we_d"); fur = pk.ton(("li", 3), ("li_l", 2), ("li_d", 3)); dd = pk.ton(("li_d", 2), ("li", 1), ("li_dd", 2)); we = pk.ton(("we", 3), ("we_l", 1), ("we_d", 2)); BL = ("bl_l", "bl", "bl_d", "bl")
BT = pk.dicht(((-66, 52, 104, 28), (-50, 36, 108, 42), (-20, 38, 108, 48), (20, 40, 102, 48), (56, 42, 92, 44), (82, 44, 80, 30)))
def _body():
    q, d = part("Body", (0, 0, 65)); pk.ybody(q, BT, lambda i, j: we(i, j) if BT[min(i, len(BT) - 1)][0] < -14 and math.sin(math.radians(pk.ang(j, 24))) < .3 and abs(math.cos(math.radians(pk.ang(j, 24)))) < .75 else fur(i, j), n=24, ex=.78, front="we", back="li_d")
    pk.tube(q, [(0, -78, 98, 32, 24), (0, -60, 78, 33, 28), (0, -46, 58, 32, 26)], lambda i, j: we(i, j) if 200 < pk.ang(j, 20) < 340 or pk.ang(j, 20) < 0 else fur(i, j), 20, seed=5, ex=.7)
    for s in (1, -1):
        for vv, y, x, P_ in ((True, -16, 54, ((12, -24, 60, 17, 17), (30, -20, 58, 16, 16), (52, -12, 54, 19, 18), (76, -6, 48, 22, 18), (92, -4, 42, 14, 11))), (False, 76, 58, ((12, 84, 62, 17, 17), (30, 80, 60, 17, 16), (54, 70, 58, 26, 21), (76, 64, 52, 26, 19), (92, 62, 44, 15, 11)))):
            l, _ = bein(s, vv, pk.dicht(P_), fur, (4, 10.5, 17, 16, ("li", "li_l"), "kl", 9), top="li_l", kissen="li_d"); ht = lambda p, dr, h, r, k: kri(l, haft(l, p, dr, 40) - V(dr).normalized() * 4, dr, h, r, k, .42)
            ht((s * (x + 12), y, 80), (s * 1, -.3, .6), 30, 13, CY); ht((s * (x + 14), y + 6, 52), (s * 1, .1, .3), 26, 12, CY if not vv else BL); ht((s * x, y - 16, 40), (s * .3, -1, .5), 20, 9, BL if vv else CY); ht((s * (x + 10), y + 20, 62), (s * .8, .7, .3), 18, 8, PU)
    for k, (y, h, r, c) in enumerate(((-36, 44, 14, PI), (-18, 34, 12, CY), (2, 34, 12, CY), (22, 36, 13, BL), (42, 26, 10, CY), (60, 26, 10, PI), (76, 24, 9, CY))): z = pk.auf(q, "top", 0, y)[0][2]; kri(q, (0, y, z - 6), (0, .5, 1), h, r, c); [kri(q, (s * 16, y + 6, z - 9), (s * .6, .5, 1), h * .6, r * .7, (CY, PU, BL)[(k + (s > 0)) % 3]) for s in (1, -1)]
HT = pk.dicht(((-150, 90, 124, 26), (-142, 84, 134, 38), (-122, 84, 144, 47), (-96, 86, 150, 50), (-70, 90, 146, 45), (-56, 98, 134, 34)))
def _head():
    q, d = part("Head", (0, -66, 108), "Body"); pk.ybody(q, HT, lambda i, j: we(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.6 else fur(i, j), n=24, ex=.6, front="li_l", back="li_d")
    with grp(q):
        pk.quader(q, -28, 28, -158, -128, 106, 126, "li"); pk.quader(q, -15, 15, -160, -124, 112, 132, "li_l"); pk.quader(q, -34, 34, -154, -120, 90, 103, "we_l"); pk.quader(q, -30, 30, -151, -118, 82, 91, "we_d"); pk.quader(q, -33, 33, -153, -120, 102, 107, "rimm")
        for s in (1, -1):
            pk.bp.hexa(q, [p3(s * 8, -154, 116), p3(s * 14, -154, 119), p3(s * 14, -154, 124), p3(s * 8, -154, 120)], [p3(s * 8, -161, 116), p3(s * 14, -161, 119), p3(s * 14, -161, 124), p3(s * 8, -161, 120)], M["nas"]); pk.quader(q, s * 32, s * 50, -136, -86, 90, 102, "we"); pk.quader(q, s * 30, s * 51, -138, -84, 103, 113, "li_l")
    for s in (1, -1):
        blick(q, s, 33, 126, 11, 8.5, 5, .62, ("rimm", "glow", "hell", "hell"), "brow", 8, 9, (-.45, 0), glanz=False, hoch=.5, rand=3)
        for x, y, z, dx, dy, dz, h, r, c in ((26, -86, 146, .3, .5, 1, 42, 14, PI), (40, -78, 138, .7, .6, .8, 36, 13, BL), (46, -72, 126, .9, .6, .45, 34, 12, CY), (46, -68, 112, .95, .7, .1, 30, 11, CY), (42, -64, 100, .9, .7, -.15, 24, 9, PU), (30, -108, 146, .3, .6, .8, 24, 9, BL), (38, -58, 132, .6, 1, .5, 34, 12, PU), (18, -68, 146, .2, .9, .8, 38, 12, PI)): kri(q, (s * x, y, z - 4), (s * dx, dy, dz), h, r, c)
    for y, z, h, r, c, dy in ((-128, 142, 18, 9, CY, .5), (-110, 146, 26, 10, BL, .6), (-90, 148, 58, 19, CY, .5), (-68, 144, 46, 15, CY, .8)): kri(q, (0, y, z - 5), (0, dy, 1), h, r, c)
def _tail():
    q, d = part("Tail", (0, 78, 66), "Body"); C = [(0, 72, 66, 24, 22), (0, 98, 68, 19, 18), (0, 122, 86, 16, 15), (0, 134, 112, 14, 13), (0, 132, 138, 12, 11), (0, 118, 158, 10, 10), (0, 98, 166, 8, 8)]
    pk.tube(q, C, dd, 14, seed=3, cap1="li", ex=.75)
    for y, z, dy, dz, h, r, c in ((92, 84, -.2, 1, 24, 9, PI), (108, 90, -.5, 1, 22, 8, CY), (118, 104, -.9, .7, 22, 8, PI), (136, 90, 1, -.2, 24, 9, PU), (147, 112, 1, 0, 24, 9, PU), (144, 134, 1, .4, 24, 9, PI), (134, 152, .7, 1, 30, 10, BL), (116, 164, .1, 1, 32, 11, CY), (100, 168, -.5, .9, 34, 11, CY), (92, 166, -1, .2, 40, 11, CY), (96, 158, -1, -.5, 28, 9, PI), (120, 80, .8, -.6, 20, 8, PU)): kri(q, (0, y, z), (0, dy, dz), h, r, c)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Kristallechse", "kristall", 3, COL, FUR, STEPS, HERE, side_az=72, front_az=6, light=1.2, glow={"cy": .5, "cy_l": .4, "cy_d": .4, "pu": .4, "pu_l": .4, "pu_d": .3, "pi": .35, "pi_l": .35, "glow": .9, "hell": .8}, passform=dict(runden=2, far=24, keep=[("Head", .6), ("Tail", .4)]), shots=[((0, -110, 125), 15, 8, 250), ((0, 30, 90), 80, 10, 330)])
