"""Seehund - Bubble-Safari-Pet nach Konzepte/ansichten-schnee.webp Zeile 4 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(gr="#98A0C4", gr_l="#B0B6D6", gr_d="#8088B0", bl="#6472A0", bl_d="#4E5C8A", bl_l="#7C8AB6", fl="#5E80B4", fl_l="#76A0CC", fl_d="#46659A", cream="#E6E1E2", cream2="#D2CEDA", spot="#3E466C", nose="#20222E", rimm="#141624", yel="#FFCC1E", yel_h="#FF9E0E", eye="#120C10", shine="#FFFFFF", brow="#38406A", mund="#5A2030", zunge="#F0687E", zunge2="#D84C66", tooth="#FFFDF4", ice="#74C8F8", ice_l="#BEECFF", ice_d="#4498EE")
FUR = ("gr", "gr_l", "gr_d", "bl", "bl_d", "bl_l", "cream", "cream2"); fur = pk.ton(("gr", 3), ("gr_l", 2), ("gr_d", 2)); bl = pk.ton(("bl", 2), ("bl_l", 2), ("gr_d", 2)); cr = pk.ton(("cream", 3), ("cream2", 1))
BT = pk.dicht(((-106, 50, 82, 12), (-101, 38, 96, 25), (-92, 26, 110, 36), (-78, 12, 136, 48), (-50, 8, 152, 56), (-14, 8, 140, 58), (22, 10, 112, 54), (56, 12, 80, 42), (86, 14, 54, 28), (106, 16, 40, 18)))
def _body():
    q, d = part("Body", (0, 0, 60)); pk.ybody(q, BT, lambda i, j: cr(i, j) if (BT[min(i, len(BT) - 1)][0] < -36 and math.sin(math.radians(pk.ang(j, 26))) < .55 and abs(math.cos(math.radians(pk.ang(j, 26)))) < .92) or math.sin(math.radians(pk.ang(j, 26))) < -.5 else (bl if math.sin(math.radians(pk.ang(j, 26))) > .75 else fur)(i, j), n=26, ex=.78, front="cream", back="bl")
    for r, z in enumerate((36, 49, 62, 75, 88, 101)):                                                 # Brust: versetzte flache Bloecke statt Strahlenmuster
        saum(q, "front", [((k - 2.5 + (r % 2) * .5) * 14, z) for k in range(6 - r % 2)], 15, ("cream", "cream2", "cream"), 17, (0, 0, -1), 6, .75)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; saum(q, v, [(y, z) for y, zs in ((-54, (132, 116)), (-36, (134, 118, 102)), (-16, (126, 110, 94)), (4, (114, 98, 82)), (24, (100, 84, 68)), (44, (84, 70, 54)), (64, (68, 54, 40)), (84, (52, 38, 28))) for z in zs], 19, ("gr", "gr_d", "bl_l", "gr_l", "bl"), 21, (0, 1, -.45), 5, .45)
        for k, (y, z, w) in enumerate(((-10, 118, 9), (2, 108, 11), (14, 100, 9), (-14, 98, 11), (20, 88, 11), (32, 86, 8), (6, 88, 8), (36, 74, 10), (28, 64, 11), (48, 66, 8), (46, 54, 9), (60, 52, 9), (12, 70, 12), (-2, 76, 8), (72, 42, 8), (-24, 124, 8), (18, 52, 9))): pk.fleck(q, v, y, z, w * 1.15, w, "spot", 7)
        l, _ = part(f"Leg{'L' if s > 0 else 'R'}", (s * 50, -26, 62), "Body"); pk.tube(l, [(s * 48, -26, 70, 17, 22), (s * 58, -22, 48, 15, 20), (s * 66, -18, 26, 13, 18), (s * 72, -16, 13, 11, 17)], lambda i, j: M[("fl", "fl_d", "fl_l")[(i + j) % 3]] if i > 2 else fur(i, j), 14, seed=4, cap1="fl", ex=.75); pk.fleck(l, v, -20, 58, 13, 11, "spot", 4)
        with grp(l):
            for k, (a, L) in enumerate(((-52, 44), (-28, 50), (-4, 50), (20, 44), (44, 36))): t = math.radians(a); dr = V((s * math.cos(t), math.sin(t), 0)); b = V((s * 66, -18, 8)) + V((-dr.y * s, dr.x * s, 0)) * 0; pk._limb0(l, [(*(b + V((0, (k - 2) * 6, 2))), 8, 7), (*(b + dr * L * .65 + V((0, 0, 0))), 7.5, 6), (*(b + dr * L), 5, 4)], M[("fl", "fl_l", "fl_d", "fl_l", "fl")[k]], .2, (0, 0, 1))
    for y, h, r, x in ((-48, 40, 15, 0), (-20, 58, 20, 0), (-6, 26, 10, 12), (-10, 24, 10, -14), (12, 32, 13, 2), (28, 24, 10, -4), (46, 26, 11, 2), (68, 20, 9, 0), (-34, 24, 9, 13), (-36, 24, 9, -13)): z = pk.auf(q, "top", x, y)[0][2]; kri(q, (x, y, z - 6), (x * .02, .55, 1), h, r, EIS)
def _tail():
    q, d = part("Tail", (0, 96, 26), "Body"); pk.tube(q, [(0, 88, 34, 22, 18), (0, 108, 26, 17, 12), (0, 122, 22, 13, 9)], lambda i, j: bl(i, j), 14, seed=3, cap1="bl", ex=.75); kri(q, (0, 104, 34), (0, .5, 1), 28, 10, EIS); kri(q, (6, 112, 28), (.3, .9, 1), 16, 7, EIS)
    with grp(q):
        for s in (1, -1):
            for k, (a, L) in enumerate(((78, 44), (58, 50), (38, 44))): t = math.radians(a); dr = V((s * math.cos(t), math.sin(t), -.08)); b = V((s * 6, 118, 20)); pk._limb0(q, [(*b, 8, 6), (*(b + dr * L * .65), 8, 5), (*(b + dr * L), 5, 3.5)], M[("fl", "fl_l", "fl_d")[k]], .2, (0, 0, 1))
HT = pk.dicht(((-122, 108, 146, 28), (-112, 98, 160, 40), (-94, 94, 172, 48), (-70, 94, 176, 49), (-48, 100, 168, 44)))
def _head():
    q, d = part("Head", (0, -60, 120), "Body"); pk.ybody(q, HT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.2 else (bl if math.sin(math.radians(pk.ang(j, 24))) > .8 else fur)(i, j), n=24, ex=.72, front="gr_l", back="bl")
    for x, y, w, h, k in ((0, -104, 20, 18, "bl"), (0, -84, 20, 20, "bl_l"), (0, -64, 20, 20, "bl"), (-20, -88, 18, 20, "gr_d"), (20, -88, 18, 20, "gr_d"), (-18, -66, 18, 20, "bl"), (18, -66, 18, 20, "bl_l")): pk.fleck(q, "top", x, y, w, h, k, 5)
    with grp(q):
        pk._pillow0(q, (0, -124, 134), (15, 14, 9), M["gr_l"], ch=.3); pk._pillow0(q, (0, -138, 133), (12, 8, 6), M["nose"], ch=.35); pk._pillow0(q, (0, -136, 126), (5, 6, 5), M["nose"], ch=.35)
        for s in (1, -1):
            pk._pillow0(q, (s * 13, -128, 124), (15, 13, 7), M["cream"], (s * .2, -1, 0), ch=.3); pk._pillow0(q, (s * 28, -114, 121), (13, 13, 8), M["cream2"], (s * .6, -1, 0), ch=.3)
            for x, z in ((14, 124), (19, 121), (12, 118)): pk._pillow0(q, (s * x, -141.5 + x * .2, z), (1.2, 1, 1.2), M["nose"])
            for z0, x1, z1 in ((124, 66, 130), (121, 68, 118), (118, 58, 107)): pk._limb0(q, [(s * 24, -134, z0, 1.5), (s * x1, -132, z1, .9)], M["cream"], .1)
        pk._pillow0(q, (0, -112, 104), (22, 20, 13), M["mund"], ch=.2)
        for s in (1, -1): pk.zahn(q, (s * 13, -133, 114), (s * 13, -132, 100), 4.2); pk.zahn(q, (s * 21, -124, 113), (s * 21, -124, 104), 3.4); [pk.zahn(q, (s * x, -137, 115), (s * x, -136, 108), 2.4) for x in (3, 8)]
    for s in (1, -1): blick(q, s, 25, 145, 9.5, 9, 4, .6, ("rimm", "yel", "eye", "shine"), "brow", 8, 8, (-.7, .2), hoch=1, rand=2.2, yel2="yel_h", y=-116 if 0 else None); backen(q, s, [(42, -86, 112), (46, -72, 118), (44, -70, 104), (46, -60, 130)], ("cream", "cream2", "gr_l", "gr"), 20, 15, d=(.3, .9, -.3))
    j, dj = part("Jaw", (0, -98, 98), "Head")
    with grp(j):
        pk._limb0(j, [(0, -94, 88, 27, 11), (0, -116, 81, 23, 8), (0, -132, 80, 16, 7)], M["cream2"], .3, (0, 0, 1)); pk._limb0(j, [(0, -100, 92, 20, 4), (0, -128, 86, 13, 3.5)], M["mund"], .2, (0, 0, 1)); pk._limb0(j, [(0, -102, 96, 13, 4), (0, -118, 92, 12, 4), (0, -127, 89, 8, 3)], M["zunge"], .35, (0, 0, 1))
        for s in (1, -1): pk.zahn(j, (s * 12, -130, 85), (s * 12, -132, 97), 3.8); pk.zahn(j, (s * 18, -120, 86), (s * 18, -121, 95), 3); [pk.zahn(j, (s * x, -135, 85), (s * x, -136, 91), 2.2) for x in (3, 7.5)]
STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Seehund", "schnee", 3, COL, FUR, STEPS, HERE, side_az=68, front_az=35, light=1.05, passform=dict(runden=3, far=26, keep=[("Head", .5), ("Jaw", .5)]), shots=[((0, -100, 130), 20, 6, 240), ((40, 20, 60), 80, 15, 320)])
