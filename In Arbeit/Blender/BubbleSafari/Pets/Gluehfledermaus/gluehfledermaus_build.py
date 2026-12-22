"""Gluehfledermaus - Bubble-Safari-Pet nach Konzepte/ansichten-kristall.webp Zeile 2 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(li="#5C4C90", li_l="#7464AA", li_d="#463874", li_dd="#32265A", ohr_="#E85AE8", ohr_d="#B83CD0", ohr_h="#FFA4FA", tooth="#F4F0FF", glow="#FF3CE0", hell="#FFD8FF", rimm="#120A24", brow="#3C2E64", mund="#241A3E", nose="#2E2250", m1="#6E30C4", m2="#8C44E4", m3="#5A5CE8", m4="#3C98F0", m5="#48D0F4", m6="#D85CEC", cy="#3CC8F0", cy_l="#9CF2FF", cy_d="#1E8CD8", pu="#9A54EE", pu_l="#C896FF", pu_d="#6E34C8", pi="#E46AF2", pi_l="#F8B4FF", pi_d="#B040D8", bl="#4C7CF0", bl_l="#8CB4FF", bl_d="#3450C8")
FUR = ("li", "li_l", "li_d", "li_dd"); fur = pk.ton(("li", 3), ("li_l", 2), ("li_d", 3)); dd = pk.ton(("li_d", 2), ("li_dd", 1), ("li", 1))
def _body():
    q, d = part("Body", (0, 0, 80)); pk.tube(q, [(0, -46, 96, 22, 20), (0, -30, 84, 26, 25), (0, -12, 68, 25, 24), (0, 4, 52, 18, 17), (0, 12, 38, 10, 10)], lambda i, j: M["li_l"] if 235 < pk.ang(j, 20) < 305 else fur(i, j), 20, seed=3, cap0="li", cap1="li_d", ex=.75)
    for r, (y, z) in enumerate(((-44, 84), (-36, 72), (-26, 60))): pk._pillow0(q, (0, y - 10, z), (14 - r * 2, 5, 6), M[("li_l", "li", "li_l")[r]], (0, -1, -.6), ch=.25)
    pk.tube(q, [(0, 10, 40, 8, 8), (0, 14, 28, 7, 7), (0, 14, 16, 6, 6)], dd, 10, seed=4, cap1="li_d"); kri(q, (0, 14, 20), (0, .1, -1), 24, 9, PU); kri(q, (2, 20, 32), (.3, .8, .2), 14, 6, PI)
    for x, y, z, h, k in ((0, -22, 104, 24, CY), (8, -10, 96, 18, ("bl_l", "bl", "bl_d", "bl")), (-8, -10, 96, 18, CY), (0, 4, 82, 18, PU)): kri(q, (x, y, z), (x * .02, .6, 1), h, 7, k)
    for s in (1, -1):
        f, _ = part(f"Foot{LR(s)}", (s * 16, -26, 74), "Body")
        for (x, y, z), (x1, y1, z1) in (((17, -36, 76), (22, -50, 56)), ((14, -8, 58), (19, -14, 40))): 
            pk.limb(f, [(s * x, y, z, 11, 11), (s * x1, y1 + 3, z1 + 6, 9, 9)], lambda j: M["li_d" if j % 2 else "li"], .25); pk._pillow0(f, (s * x1, y1, z1), (10, 9, 7), M["li"], ch=.25)
            for k in (-1, 0, 1): pk._limb0(f, [(s * x1 + k * 6, y1 - 6, z1 - 1, 3.2), (s * x1 + k * 6.5, y1 - 11, z1 - 6, 3), (s * x1 + k * 6.5, y1 - 10, z1 - 12, 1.6)], M["li_dd"], .2)
HT = pk.dicht(((-122, 88, 110, 18), (-112, 84, 120, 26), (-96, 82, 130, 32), (-76, 84, 134, 33), (-58, 92, 126, 26)))
def _head():
    q, d = part("Head", (0, -52, 100), "Body"); pk.ybody(q, HT, fur, n=20, ex=.62, front="li", back="li_d")
    pk.quader(q, -7, 7, -100, -74, 130, 140, "li_l"); pk.quader(q, -5, 5, -92, -70, 138, 147, "li"); pk.quader(q, -14, 14, -106, -80, 124, 134, "li")
    with grp(q):
        pk._pillow0(q, (0, -124, 98), (14, 12, 8), M["li_l"], ch=.3); pk._pillow0(q, (0, -135, 102), (7, 5, 5), M["nose"], ch=.35); pk._pillow0(q, (0, -120, 88), (16, 12, 4), M["mund"], ch=.2); pk._pillow0(q, (0, -118, 82), (13, 11, 4), M["li_d"], ch=.3)
        for s in (1, -1): pk._pillow0(q, (s * 10, -124, 94), (9, 10, 6), M["li"], (s * .3, -1, 0), ch=.3); pk.zahn(q, (s * 6, -132, 91), (s * 6, -132, 81), 3); pk.zahn(q, (s * 13, -124, 90), (s * 13, -124, 84), 2.4); pk.zahn(q, (s * 10, -128, 84), (s * 10, -129, 90), 2.2)
    for s in (1, -1):
        blick(q, s, 17, 109, 8, 6.5, 5, .6, ("rimm", "glow", "hell", "hell"), "brow", 6, 7, (-.45, 0), glanz=False, hoch=.5, rand=2.4); pk.quader(q, s * 24, s * 35, -100, -78, 92, 106, "li_l")
        rundohr(s, (s * 38, -66, 154), (s * .5, -1, 0), 25, 45, 13, ("li", "li_l", "li_d"), ("ohr_d", "ohr_", "ohr_h"), (s * .3, .1, 1), .24, piv=(s * 22, -68, 126), m=16, verlauf=True); e = pk.P[f"Ear{LR(s)}"]
        kri(e, (s * 48, -62, 186), (s * .25, .1, 1), 22, 9, CY); kri(e, (s * 56, -60, 176), (s * .7, .1, .8), 16, 7, CY)
def _wing():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 20, -14, 100), "Body"); Pt = lambda x, y, z: V((s * x, y, z))
        SH, EL, WR = Pt(18, -14, 104), Pt(56, -8, 112), Pt(88, 14, 158); T_ = [Pt(136, 78, 142), Pt(141, 104, 68), Pt(91, 70, 44), Pt(50, 34, 74), Pt(20, 6, 72)]
        for a, b, r0, r1 in ((SH, EL, 8, 7), (EL, WR, 8, 7), (WR, WR.lerp(T_[0], .45) + V((0, 0, 8)), 7, 6), (WR.lerp(T_[0], .45) + V((0, 0, 8)), T_[0], 6, 5)):
            m = max(2, round((b - a).length / 15))
            for k in range(m): p, r = a.lerp(b, k / m), r0 + (r1 - r0) * k / m; pk._limb0(q, [(*p, r), (*a.lerp(b, (k + .94) / m), r * .94)], M[("li", "li_l", "li_d")[k % 3]], .22, (0, 1, .1))
        for k, t in enumerate(T_[1:4]):                                                          # Finger
            for i in range(6): a, b = WR.lerp(t, i / 6), WR.lerp(t, (i + .95) / 6); w = V((0, -2 * math.sin(i / 6 * 3.1), 0)); r = 5 - i * .35; pk._limb0(q, [(*(a + w), r), (*(b + w), r * .92)], M["pi" if k == 0 and i in (1, 3) else ("li_d", "li")[i % 2] if i < 5 else "bl"], .2, (0, 1, .1))
        def feld(A, B0, B1, tief, reihen, spalten, farben):                                       # Flughaut: Platten zwischen zwei Strahlen, unten gebogen
            for i in range(reihen):
                for j in range(spalten):
                    def F(u, v): e = B0.lerp(B1, v); e = e.lerp(A, tief * math.sin(math.pi * v)); return A.lerp(e, .06 + .94 * u) + V((0, 3 * math.sin(math.pi * v), 0))
                    u0, u1, v0, v1 = i / reihen, (i + .97) / reihen, (j + .015) / spalten, (j + .985) / spalten; c = [F(u0, v0), F(u0, v1), F(u1, v1), F(u1, v0)]; n = (c[2] - c[0]).cross(c[3] - c[1]); n = n.normalized() * (1.6 + ((i * 3 + j * 5) % 3) * .7); pk.bp.hexa(q, [p3(*(p - n)) for p in c], [p3(*(p + n)) for p in c], M[farben[min(len(farben) - 1, max(0, i + (j * 7 + i * 3) % 3 - 1))]])
        L = ("m1", "m2", "m2", "m3", "m4", "m4", "m5", "m5"); feld(WR, T_[0], T_[1], .16, 8, 4, ("m2", "m6", "m2", "m3", "m3", "m4", "m5", "m5")); feld(WR, T_[1], T_[2], .2, 8, 5, L); feld(WR, T_[2], T_[3], .22, 8, 4, ("m1", "m1", "m2", "m3", "m3", "m4", "m5", "m4")); feld(WR, T_[3], T_[4], .1, 7, 4, ("m1", "m1", "m2", "m2", "m2", "m6", "m2", "m6"))
        feld(EL, WR.lerp(EL, .1), T_[3], 0, 4, 2, ("m1", "m1", "m2")); feld(EL, T_[4], SH, 0, 4, 2, ("m1", "m1", "li_d"))
        for p, dr, h, r, k in ((WR, (s * .1, .1, 1), 24, 12, CY), (T_[0] - V((s * 4, 2, 0)), (s * 1, .4, .1), 28, 9, CY), (T_[1] + V((0, 0, 10)), (s * .05, .2, -1), 30, 8, CY), (T_[2] + V((0, 0, 10)), (0, .15, -1), 28, 8, CY), (T_[3] + V((0, 0, 8)), (-s * .1, 0, -1), 20, 7, PI)): kri(q, p, dr, h, r, k)
STEPS = [("body", _body), ("head", _head), ("wing", _wing)]
pk.main("Gluehfledermaus", "kristall", 1, COL, FUR, STEPS, HERE, side_az=72, light=1.2, glow={"cy": .6, "cy_l": .5, "cy_d": .4, "pu": .5, "pu_l": .5, "pu_d": .4, "glow": .9, "hell": .8, "m4": .25, "m5": .35, "m6": .25}, passform=dict(runden=2, far=22, keep=[("Head", .6), ("Wing", .7)]), shots=[((0, -80, 120), 15, 6, 240), ((70, 20, 110), 30, 10, 300)])
