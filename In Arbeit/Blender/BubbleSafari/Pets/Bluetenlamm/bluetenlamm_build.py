"""Bluetenlamm - Bubble-Safari-Pet nach Konzepte/ansichten-wiese.webp Zeile 2 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(wool="#F6E4DC", wool_l="#FFF4EE", wool_d="#E4CCC6", face="#FBE2D4", face_l="#FFEFE4", face_d="#EFCFC0", ohr_="#F08A92", ohr_d="#DB6F7C", ohr_h="#FBA8AC", nose="#F0808E", mund="#8A4438", huf="#8A5232", huf_l="#A86A42", huf_d="#6C3C22", gold="#FFC52E", gold_d="#D8901A", gold_l="#FFE27A",
           wim="#2A120A", eyew="#FFFFFF", eye="#24100A", iris="#6A3418", pink="#F58BB5", pink2="#FFB6D0", weiss="#FFFFFF", weiss2="#F1ECE8", backe="#FBC4BC")
FUR = ("wool", "wool_l", "wool_d", "face", "face_l", "face_d"); wo = pk.ton(("wool", 3), ("wool_l", 3), ("wool_d", 1)); fa = pk.ton(("face", 3), ("face_l", 2), ("face_d", 1)); K = ("wool", "wool_l", "wool_l", "wool_d")
BT = pk.dicht(((-52, 42, 88, 38), (-40, 32, 98, 50), (-10, 28, 102, 54), (30, 28, 102, 54), (56, 34, 98, 48), (70, 44, 88, 36)))
def _body():
    q, d = part("Body", (0, 10, 64)); pk.ybody(q, BT, wo, n=22, ex=.8, front="wool", back="wool")
    for v in ("left", "right"): wolle(q, v, range(-48, 72, 13), range(34, 100, 13), (7, 9.5), K, 3)
    wolle(q, "front", range(-42, 43, 13), range(34, 90, 13), (7, 9.5), K, 5); wolle(q, "back", range(-42, 43, 13), range(36, 96, 13), (7, 9.5), K, 6); wolle(q, "top", range(-40, 41, 13), range(-40, 70, 13), (7, 9.5), K, 7)
    for s in (1, -1):
        for vv, y, L in ((True, -30, 0), (False, 46, 1)): 
            l, _ = bein(s, vv, pk.dicht(((10, y, 30, 15, 16), (22, y, 30, 15, 17), (38, y, 31, 17, 18), (54, y, 32, 18, 18))), wo, (3, 11, 13, 20, ("huf", "huf_l")), top="wool", kissen="huf_d"); wolle(l, "left" if s > 0 else "right", range(y - 12, y + 14, 11), range(26, 58, 11), (6, 8), K, 9); wolle(l, "front", range(s * 30 - 12, s * 30 + 14, 11), range(26, 50, 11), (6, 8), K, 8)
    R = ring(0, -30, 90, 46, 28, 0, 360, 18, lambda a: 14 * math.sin(math.radians(a)) + 2, .3); ranke(q, R, ((.60, "pink", 13), (.90, "pink", 13), (.99, "pink", 14), (.51, "pink", 14), (.68, "pink", 6), (.83, "pink", 6)), 5, (11, 15), (9, 12), 7, 9)
    ranke(q, [((x, y, 106 - abs(y - 20) * .06), (0, 0, 1)) for x, y in ((0, 0), (10, 22), (6, 44), (24, 60))], ((.4, "pink", 8), (.9, "pink", 8)), 8, (10, 14), (8, 10), 8, 7); ranke(q, [((-18, 4, 104), (-.3, 0, 1)), ((-26, 34, 102), (-.3, 0, 1))], ((.6, "pink", 8),), 6, (10, 13), (8, 10), 8, 6)
    with grp(q):
     g = lambda z, r, y0=-64: (0, y0, z, r, r); pk._limb0(q, [g(60, 15), g(65, 15.5), g(67, 13), g(78, 10.5), g(87, 7), g(91, 3)], M["gold"], .3); pk._limb0(q, [g(59, 13.5), g(63, 16.5), g(65, 16.5)], M["gold_l"], .3); pk._pillow0(q, (0, -64, 57), (4, 4, 4), M["gold_d"]); pk._limb0(q, [(-6, -64, 90, 2), (-4, -64, 97, 2), (4, -64, 97, 2), (6, -64, 90, 2)], M["gold_d"], .2)
def _tail():
    q, d = part("Tail", (0, 68, 84), "Body"); pk.zbody(q, pk.dicht(((54, 72, 90, 10), (68, 66, 98, 16), (88, 62, 100, 18), (106, 66, 94, 14), (114, 72, 86, 7))), wo, n=14, ex=.85, top="wool_l", bottom="wool_d")
    for v in ("left", "right", "back"): wolle(q, v, range(66, 100, 10) if v != "back" else (-10, 0, 10), range(60, 112, 10), (6, 8), K, 4)
    blume(q, (17, 82, 76), (1, .1, .1), 13, "pink", 2, 4); pk.laub(q, [((14, 76, 60), (1, 0, 0), (0, .4, -1)), ((0, 74, 113), (0, 0, 1), (.5, -1, .4)), ((0, 80, 113), (0, 0, 1), (-.8, .4, .4))], (13, 16), (9, 11), 4)
HT = pk.dicht(((98, -62, 10, 32), (106, -70, 24, 44), (122, -74, 32, 50), (142, -74, 34, 50), (158, -70, 34, 48), (168, -62, 30, 42)))
def _head():
    q, d = part("Head", (0, -22, 104), "Body"); pk.zbody(q, HT, lambda i, j: fa(i, j) if math.sin(math.radians(pk.ang(j, 24))) < .1 else wo(i, j), n=24, ex=.62, top="wool", bottom="face_d")
    for v in ("left", "right"): wolle(q, v, range(-22, 34, 12), range(104, 166, 12), (7, 9), K, 3)
    wolle(q, "back", range(-42, 43, 12), range(104, 166, 12), (7, 9), K, 4)
    pk.zbody(q, pk.dicht(((160, -70, 34, 50), (174, -74, 38, 54), (190, -66, 32, 48), (202, -50, 18, 34), (208, -36, 4, 18))), wo, n=22, ex=.8, seed=5, top="wool_l")
    for v, U in (("left", range(-66, 36, 12)), ("right", range(-66, 36, 12)), ("front", range(-48, 49, 12)), ("back", range(-48, 49, 12))): wolle(q, v, U, range(170, 206, 11), (7, 9.5), K, 6)
    wolle(q, "top", range(-36, 37, 12), range(-60, 26, 12), (7, 9), K, 8)
    for x, z, w, h, k in ((0, 150, 14, 12, "face_l"), (0, 138, 11, 13, "face_l"), (0, 127, 14, 9, "face_l")): pk.fleck(q, "front", x, z, w, h, k, 4)
    with grp(q):
        pk._pillow0(q, (0, -78, 114), (24, 13, 11), M["face_l"], ch=.35); pk._pillow0(q, (0, -74, 102), (12, 9, 5), M["face"], ch=.35); pk._pillow0(q, (0, -92, 121), (9, 4.5, 5), M["nose"], ch=.45); pk._pillow0(q, (0, -90, 116), (4, 4, 4), M["nose"], ch=.4)
        for s in (1, -1): pk._limb0(q, [(0, -92, 113, 1.2), (s * 3, -92, 108, 1.2), (s * 11, -91, 106, 1.2), (s * 19, -87, 109, 1.2), (s * 21, -86, 113, 1)], M["mund"], .2)
    for s in (1, -1):
        kulleraugen(q, s, 28, 136, 10.5, 15, .3); pk.fleck(q, "front", s * 40, 120, 12, 8, "backe", 2.5)
        e, _ = part(f"Ear{LR(s)}", (s * 46, -26, 148), "Head"); ohr(e, (s * 42, -30, 150), (s * 112, -18, 122), (s * .15, -1, -.25), 36, 13, ("wool", "wool_l"), ("ohr_d", "ohr_", "ohr_h"), rows=9, seed=4 + s)
    ranke(q, ring(0, -20, 168, 54, 56, 185, 355, 16, lambda a: 6 * abs(math.sin(math.radians(a))) - 4, .5), (), 9, (13, 18), (10, 13), 9, 8); ranke(q, ring(0, -20, 174, 56, 54, 0, 180, 12, None, .5), ((.3, "weiss", 11), (.7, "pink", 12)), 9, (12, 16), (10, 12), 10, 8)
    blume(q, (38, -72, 178), (.35, -1, .15), 20, "pink", 3, 5); blume(q, (-38, -72, 172), (-.3, -1, .2), 12, "weiss", 3, 3); blume(q, (-60, -48, 173), (-.8, -1, .2), 13, "pink", 2, 3); blume(q, (56, -28, 176), (1, -.1, .25), 13, "pink", 1, 3); pk.laub(q, [((48, -50, 192), (.4, -.8, .5), (.6, -.1, 1)), ((62, -38, 184), (.8, -.6, .4), (1, .2, .7)), ((58, -44, 164), (.7, -.7, 0), (.8, 0, -1))], (17, 20), (12, 14), 5)
STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Bluetenlamm", "wiese", 1, COL, FUR, STEPS, HERE, side_az=70, gaps=.3, passform=dict(runden=2, far=24, keep=[("Head", .6)]), shots=[((0, -60, 150), 10, 6, 190), ((0, -30, 70), 20, 6, 190)])
