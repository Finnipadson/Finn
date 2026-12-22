"""Wiesenhase - Bubble-Safari-Pet nach Konzepte/ansichten-wiese.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(brown="#D98A4B", brown_l="#E8A263", brown_d="#C17438", brown_h="#EDB077", cream="#FBE3D0", cream2="#F2D0B8", tail="#FFFFFF", tail2="#F7E6DF", brow="#6E3A20", nose="#6B2F1E", pink_="#F48A9C", pink_d="#E2708A", pink_h="#FFAFBC",
           wim="#2A120A", eyew="#FFF6EC", eye="#24100A", iris="#6A3418", pink="#F58BB5", pink2="#FFB6D0", weiss="#FFFFFF", weiss2="#F1ECE8")
FUR = ("brown", "brown_l", "brown_d", "brown_h", "cream", "cream2", "tail", "tail2"); fur = pk.ton(("brown", 5), ("brown_l", 3), ("brown_d", 2), ("brown_h", 1)); cr = pk.ton(("cream", 3), ("cream2", 2))
BT = pk.dicht(((6, -38, 40, 32), (20, -44, 46, 38), (42, -46, 44, 38), (60, -42, 34, 33), (76, -34, 22, 26), (90, -26, 12, 20)))
def _body():
    q, d = part("Body", (0, 12, 44))
    pk.zbody(q, BT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.55 and abs(math.cos(math.radians(pk.ang(j, 24)))) < .62 else fur(i, j), n=24, ex=.7, seed=3, top="brown", bottom="brown_d")
    saum(q, "front", [(x, z) for z in (60, 48, 36) for x in (-15, -5, 5, 15)], 11, ("cream", "cream2"), 15)
    for s in (1, -1):
        bein(s, True, pk.dicht(((10, -46, 27, 10, 12), (30, -42, 25, 12, 12), (52, -32, 24, 14, 13), (66, -26, 22, 12, 11))), fur, (3, 9.5, 20, 16, ("brown_l", "brown_h")), top="brown_l")
        L, _ = bein(s, False, pk.dicht(((6, 22, 40, 26, 13), (24, 24, 41, 30, 15), (44, 24, 40, 26, 14), (58, 24, 37, 16, 10))), fur, (3, 9.5, 24, 17, ("brown_l", "brown_h")), top="brown_l", piv=(s * 38, 34, 32))
    blume(q, (51, 26, 40), (1, -.1, .2), 8, "pink", 1)
    R = ring(0, -6, 66, 37, 36, 0, 360, 20, lambda a: 12 * math.sin(math.radians(a)), .25); ranke(q, R, ((.70, "weiss", 11), (.80, "weiss", 11), (.60, "pink", 11), (.90, "pink", 11), (.02, "weiss", 12), (.48, "weiss", 12), (.25, "pink", 10)), 5, (11, 15), (8, 11), 8, 8)
def _tail():
    q, d = part("Tail", (0, 62, 50), "Body"); pk.zbody(q, pk.dicht(((26, 58, 84, 12), (38, 50, 94, 22), (56, 48, 98, 26), (74, 54, 94, 22), (86, 62, 86, 12))), pk.ton(("tail", 3), ("tail2", 1)), n=18, ex=.85, seed=6, top="tail", bottom="tail2")
    for v in ("left", "right"): wolle(q, v, range(54, 98, 11), range(32, 86, 11), (6, 8), ("tail", "tail", "tail2"), 3)
    wolle(q, "back", range(-20, 21, 10), range(32, 86, 11), (6, 8), ("tail", "tail", "tail2"), 4); pk.laub(q, [((0, 76, 27), (0, .4, -1), (.4, 1, -.4)), ((-6, 74, 28), (0, .4, -1), (-1, .4, -.3))], (12, 15), (8, 10), 2)
HT = pk.dicht(((74, -46, 20, 34), (84, -56, 32, 48), (98, -60, 38, 54), (114, -60, 40, 51), (130, -58, 38, 48), (142, -52, 32, 43), (150, -40, 22, 32)))
def _head():
    q, d = part("Head", (0, -8, 86), "Body")
    def mat(i, j): a = math.radians(pk.ang(j, 24)); z = HT[min(i, len(HT) - 1)][0]; return cr(i, j) if z < 96 and math.sin(a) < -.1 and abs(math.cos(a)) < .97 else fur(i, j)
    pk.zbody(q, HT, mat, n=24, ex=.62, seed=8, top="brown_l", bottom="cream2")
    for x, z, w, h, k in ((0, 134, 17, 14, "brown_h"), (0, 121, 12, 14, "brown_l"), (0, 110, 13, 10, "brown_h")): pk.fleck(q, "front", x, z, w, h, k, 4)
    with grp(q):
        pk._pillow0(q, (0, -64, 90), (21, 14, 12), M["cream"], ch=.35); pk._pillow0(q, (0, -60, 77), (12, 10, 5), M["cream2"], ch=.35)
        for s in (1, -1): pk._pillow0(q, (s * 10, -72, 88), (10, 9, 8), M["cream"], ch=.35); pk._limb0(q, [(s * 1, -82, 84, 1.3), (s * 6, -82, 80.5, 1.3), (s * 13, -79, 82, 1.3), (s * 17, -75, 86, 1)], M["nose"], .2)
        pk._pillow0(q, (0, -80, 98), (8.5, 5, 5), M["nose"], ch=.4); pk._limb0(q, [(0, -82, 95, 1.3), (0, -82, 84, 1.3)], M["nose"], .2)
    for s in (1, -1):
        kulleraugen(q, s, 29, 107, 11, 14.5, .32); pk.quader(q, s * 17, s * 41, -68, -54, 125, 133, "brow", n=(s * .3, -1, 0))
        backen(q, s, [(47, -40, 98), (50, -28, 92), (50, -14, 96), (46, -44, 86), (49, -30, 82), (50, -10, 84)], ("brown_l", "cream", "brown", "cream2"), 19, 12)
        blume(q, (s * 51, -8, 128), (s, -.45, .1), 13, "pink", s + 2, 3)
    ranke(q, ring(0, -10, 150, 49, 40, 180, 360, 14, lambda a: -26 + 30 * abs(math.sin(math.radians(a))) ** .7, .6), (), 9, (10, 14), (8, 10), 8, 7); ranke(q, ring(0, -10, 146, 46, 40, 10, 170, 12, lambda a: -10, .6), ((.5, "weiss", 10),), 4, (10, 13), (8, 10), 9, 6)
    blume(q, (14, -46, 156), (.1, -1, .35), 15, "weiss", 4, 3)
def _ears():
    for s in (1, -1): q, d = part(f"Ear{LR(s)}", (s * 20, -4, 146), "Head"); ohr(q, (s * 21, -8, 140), (s * 41, 16, 228), (s * .6, -1, .1), 40, 12, ("brown", "brown_l"), ("pink_d", "pink_", "pink_h"), rows=11, seed=3 + s)
STEPS = [("body", _body), ("tail", _tail), ("head", _head), ("ears", _ears)]
pk.main("Wiesenhase", "wiese", 0, COL, FUR, STEPS, HERE, side_az=70, passform=dict(keep=[("Head", .6)]), shots=[((0, -10, 178), 0, 15, 190), ((0, 45, 36), 180, 8, 175)])
