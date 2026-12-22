"""Kristallmaus - Bubble-Safari-Pet nach Konzepte/ansichten-kristall.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(li="#6A5A9C", li_l="#8272B4", li_d="#54467E", li_dd="#3E3262", we="#E8E4F4", we_l="#F8F6FF", we_d="#CBC4DE", ohr_="#EC58E4", ohr_d="#C038C4", ohr_h="#FF9CF6", kl="#F07CE8", kl_l="#FFB4F8", nose="#F462D8", glow="#FF3CE0", hell="#FFD8FF", rimm="#140C28", brow="#4A3C74", mund="#3A2C5A", cy="#3CC8F0", cy_l="#9CF2FF", cy_d="#1E8CD8", pu="#9A54EE", pu_l="#C896FF", pu_d="#6E34C8", pi="#E46AF2", pi_l="#F8B4FF", pi_d="#B040D8", bl="#4C7CF0", bl_l="#8CB4FF", bl_d="#3450C8")
FUR = ("li", "li_l", "li_d", "li_dd", "we", "we_l", "we_d"); fur = pk.ton(("li", 4), ("li_l", 2), ("li_d", 3)); dd = pk.ton(("li_d", 2), ("li_dd", 2)); we = pk.ton(("we", 3), ("we_l", 1), ("we_d", 2))
BT = pk.dicht(((-62, 44, 86, 22), (-50, 26, 92, 36), (-24, 24, 96, 44), (14, 26, 92, 44), (40, 28, 78, 40), (58, 36, 62, 26)))
def _body():
    q, d = part("Body", (0, 0, 55)); pk.ybody(q, BT, lambda i, j: we(i, j) if i < 5 and abs(math.cos(math.radians(pk.ang(j, 22)))) < .72 and math.sin(math.radians(pk.ang(j, 22))) < .5 else fur(i, j), n=22, ex=.76, front="we", back="li")
    for s in (1, -1):
        bein(s, True, pk.dicht(((10, -36, 30, 13, 15), (28, -34, 30, 14, 15), (50, -28, 32, 17, 17), (66, -22, 32, 15, 13))), fur, (4, 9, 14, 17, ("li_d", "li"), "kl", 8), top="li_l", kissen="li_d"); bein(s, False, pk.dicht(((10, 26, 36, 14, 17), (24, 30, 40, 22, 20), (44, 30, 42, 27, 22), (62, 30, 40, 20, 16), (72, 30, 36, 10, 9))), fur, (4, 9, 14, 16, ("li_d", "li"), "kl", 8), top="li_l", kissen="li_d")
        kri(q, (s * 38, 0, 66), (s * .75, -.05, .6), 46, 15, CY); kri(q, (s * 38, 26, 78), (s * .6, .35, .55), 36, 12, PU); kri(q, (s * 34, -14, 70), (s * .9, -.3, .1), 26, 9, CY); kri(q, (s * 32, 46, 66), (s * .7, .6, .35), 26, 10, ("bl_l", "bl", "bl_d", "bl")); kri(q, (s * 20, 14, 88), (s * .3, .3, 1), 38, 13, CY if s > 0 else PU); kri(q, (s * 44, 36, 62), (s * 1, .1, .5), 14, 8, CY)
    kri(q, (0, 6, 88), (0, .3, 1), 50, 17, CY); kri(q, (2, 28, 84), (.1, .7, 1), 44, 14, PU); kri(q, (-3, 46, 72), (0, 1, .7), 34, 12, CY); kri(q, (6, -10, 92), (.1, .1, 1), 26, 10, ("bl_l", "bl", "bl_d", "bl"))
HT = pk.dicht(((-104, 82, 108, 22), (-96, 74, 118, 33), (-80, 70, 128, 44), (-58, 70, 134, 48), (-40, 74, 132, 44), (-28, 82, 122, 34)))
def _head():
    q, d = part("Head", (0, -36, 84), "Body"); pk.ybody(q, HT, lambda i, j: we(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.72 else fur(i, j), n=24, ex=.62, front="li", back="li_d")
    for x, y, w, h, k in ((0, -78, 18, 20, "li_l"), (0, -58, 16, 18, "li"), (-18, -70, 16, 22, "li_d"), (18, -70, 16, 22, "li")): pk.fleck(q, "top", x, y, w, h, k, 5)
    pk.quader(q, -9, 9, -64, -36, 130, 141, "li_l"); pk.quader(q, -6, 6, -58, -42, 139, 146, "li")
    with grp(q):
        pk._limb0(q, [(0, -94, 92, 21, 14), (0, -108, 90, 15, 11), (0, -118, 89, 10, 8)], M["li_l"], .3, (0, 0, 1)); pk._pillow0(q, (0, -122, 93), (9, 6, 7), M["nose"], ch=.35); pk._pillow0(q, (0, -124, 86), (4, 3, 4), M["nose"], ch=.3)
        for s in (1, -1):
            pk._pillow0(q, (s * 10, -112, 81), (11, 12, 7), M["we_l"], (s * .2, -1, 0), ch=.3); pk._pillow0(q, (s * 24, -98, 80), (12, 12, 8), M["we"], (s * .5, -1, 0), ch=.3)
            for z0, x1, z1 in ((87, 72, 92), (84, 66, 76), (81, 58, 66)): pk._limb0(q, [(s * 16, -116, z0, 2), (s * x1, -104, z1, 1.4)], M["we_l"], .1)
        pk._pillow0(q, (0, -112, 73), (9, 8, 4), M["we_d"], ch=.3)
    for s in (1, -1):
        blick(q, s, 23, 104, 7, 9, 3, .55, ("rimm", "glow", "hell", "hell"), "brow", 7, 8, (-.45, 0), glanz=False, hoch=1, rand=5); pk.quader(q, s * 36, s * 50, -84, -62, 78, 92, "li_d")
        rundohr(s, (s * 52, -26, 146), (s * .55, -1, .05), 34, 47, 16, ("li", "li_l", "li_d"), ("ohr_d", "ohr_", "ohr_h"), (s * .16, .05, 1), .22, CY, piv=(s * 36, -28, 116), m=18, verlauf=True); e = pk.P[f"Ear{LR(s)}"]
        for dx, h, r in ((0, 26, 13), (-13, 18, 10), (14, 18, 10)): kri(e, (s * (57 + dx), -22, 186 - abs(dx) * .4), (s * dx * .02, .1, 1), h, r, CY)
def _tail():
    q, d = part("Tail", (0, 50, 38), "Body"); C = [(0, 46, 34, 13, 13), (10, 66, 22, 11, 11), (24, 88, 18, 10, 10), (40, 108, 24, 9, 9), (52, 118, 40, 8.5, 8.5), (54, 114, 58, 8, 8), (46, 102, 68, 7, 7), (36, 92, 62, 6, 6)]
    pk.tube(q, C, lambda i, j: M["cy" if (i + j) % 2 else "cy_l"] if i >= 11 else M["pu" if (i + j) % 3 else "bl"] if i in (8, 10) else dd(i, j), 12, seed=3, cap1="cy", sub=2, ex=.75)
    for p, dr, k in (((22, 84, 27), (0, .2, 1), CY), ((36, 102, 32), (-.2, 0, 1), PU), ((56, 122, 46), (.6, .8, .2), PI), ((14, 72, 32), (0, 0, 1), PI), ((44, 100, 76), (-.2, -.3, 1), CY), ((32, 90, 56), (-.5, -.4, -.8), CY)): kri(q, p, dr, 17, 6, k)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Kristallmaus", "kristall", 0, COL, FUR, STEPS, HERE, side_az=70, front_az=18, glow={"cy": .5, "cy_l": .4, "cy_d": .4, "pu": .5, "pu_l": .5, "pu_d": .4, "glow": .9, "hell": .8}, passform=dict(runden=2, far=24, keep=[("Head", .6), ("Tail", .4)]), shots=[((0, -60, 120), 15, 6, 240), ((30, 20, 70), 80, 15, 280)])
