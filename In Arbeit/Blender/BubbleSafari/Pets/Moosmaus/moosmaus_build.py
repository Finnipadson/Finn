"""Moosmaus - Bubble-Safari-Pet nach Konzepte/ansichten-pilzwald.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(br="#A07E68", br_l="#B6947C", br_d="#866652", br_dd="#6B5042", cream="#F5E0CE", cream2="#E5CBB8", ohr_="#FF9C96", ohr_d="#E87E7C", ohr_h="#FFB4AA", nose="#4A3028", pfo="#F8C49E", pfo_l="#FFD8B8", ri="#5C443C", ri2="#F2A27C", red="#EE4A34", red_d="#D23424", dot="#FFF6EC", stem="#F0E0D2", stem_l="#FFF4E8",
           rimm="#4A342C", weissa="#FFF4E8", eye="#1C100C", shine="#FFFFFF", brow="#6B4C3E", rot="#F07838", weiss="#FFFFFF", weiss2="#F1ECE8", leaf="#67992A", leaf2="#4A761A", leafl="#82B038")
FUR = ("br", "br_l", "br_d", "br_dd", "cream", "cream2", "ri", "ri2"); fur = pk.ton(("br", 5), ("br_l", 3), ("br_d", 3)); cr = pk.ton(("cream", 3), ("cream2", 1))
BT = pk.dicht(((-58, 34, 84, 24), (-46, 26, 88, 40), (-20, 22, 86, 46), (20, 22, 82, 50), (44, 26, 74, 46), (58, 38, 62, 28)))
def _body():
    q, d = part("Body", (0, 0, 55)); pk.ybody(q, BT, lambda i, j: cr(i, j) if i < 5 and abs(math.cos(math.radians(pk.ang(j, 22)))) < .75 and math.sin(math.radians(pk.ang(j, 22))) < .3 else fur(i, j), n=22, ex=.78, front="cream", back="br")
    for s in (1, -1):
        bein(s, True, pk.dicht(((10, -42, 27, 13, 14), (26, -40, 28, 14, 15), (46, -34, 30, 17, 17), (62, -28, 32, 16, 14))), fur, (3, 9.5, 15, 17, ("pfo", "pfo_l")), top="br_l", kissen="pfo"); bein(s, False, pk.dicht(((10, 38, 32, 13, 14), (24, 34, 33, 20, 17), (44, 28, 33, 24, 19), (62, 26, 30, 17, 13))), fur, (3, 9.5, 15, 17, ("pfo", "pfo_l")), top="br_l", kissen="pfo")
    efeufeld(q, "top", range(-42, 43, 10), range(-36, 50, 10), 3, 10, (0, .3, 0)); 
    for v in ("left", "right"): efeufeld(q, v, range(-46, 50, 11), (82, 72, 62, 53), 4, 10, (0, .2, -1), lambda u, z: z < 56 + 8 * math.sin(u * .2))
    efeufeld(q, "front", [x for x in range(-52, 53, 10) if abs(x) > 20], (82, 72, 62, 52), 5, 10); efeufeld(q, "back", range(-40, 41, 11), (74, 64), 5, 10)
    for p, n, h, r in (((8, 14, 82), (.15, 0, 1), 15, 15), ((24, 44, 70), (.3, .2, 1), 12, 11), ((-46, -26, 72), (-.6, -.1, 1), 13, 13), ((44, -30, 74), (.6, -.1, 1), 11, 10), ((-30, 30, 74), (-.4, .1, 1), 11, 11)): pilz(q, p, n, h, r, int(r))
    for x, y, z in ((48, -24, 66), (-50, -22, 66), (46, 40, 62)): n = V((x, -8, 6)).normalized(); pk._pillow0(q, tuple(haft(q, (x, y, z), n) + n * 5), (5, 2.5, 3.5), M["rot"], tuple(n))
HT = pk.dicht(((78, -66, -14, 28), (88, -80, -8, 46), (104, -86, 0, 52), (122, -84, 2, 51), (136, -76, 0, 46), (148, -60, -10, 34)))
def _head():
    q, d = part("Head", (0, -34, 80), "Body")
    def mat(i, j): a = math.radians(pk.ang(j, 24)); z = HT[min(i, len(HT) - 1)][0]; return cr(i, j) if z < 100 and math.sin(a) < .1 else fur(i, j)
    pk.zbody(q, HT, mat, n=24, ex=.64, seed=8, top="br_l", bottom="cream2")
    for x, z, w, h, k in ((0, 128, 15, 12, "br_l"), (0, 116, 12, 13, "br_l"), (0, 104, 12, 12, "br")): pk.fleck(q, "front", x, z, w, h, k, 4)
    with grp(q):
        pk._limb0(q, [(0, -80, 90, 24, 13), (0, -96, 90, 17, 11), (0, -106, 89, 12, 8)], M["cream"], .3, (0, 0, 1)); pk._limb0(q, [(0, -82, 101, 11, 5), (0, -104, 96, 7, 4)], M["br_l"], .3, (0, 0, 1)); pk._pillow0(q, (0, -110, 95), (8.5, 5.5, 5.5), M["nose"], ch=.4)
        for s in (1, -1): pk._limb0(q, [(0, -111, 88, 1.2), (s * 5, -110, 84, 1.2), (s * 12, -104, 83.5, 1.2), (s * 18, -95, 87, 1)], M["nose"], .2)
    for s in (1, -1):
        blick(q, s, 28, 109, 10.5, 12, 3, .4, ("rimm", "weissa", "eye", "shine"), "brow", 7, 6, (-.8, .62), hoch=1, rand=2)
        backen(q, s, [(44, -62, 96), (48, -46, 90), (48, -30, 98), (40, -66, 84), (46, -48, 80), (46, -30, 84)], ("cream", "cream2", "br_l"), 20, 13)
        rundohr(s, (s * 62, -22, 162), (s * .55, -1, .05), 31, 41, 15, ("br", "br_l", "br_d"), ("ohr_d", "ohr_", "ohr_h"), (s * .18, .05, 1), .22, piv=(s * 46, -26, 132), m=18)
    efeufeld(q, "top", range(-38, 39, 10), range(-70, 2, 10), 6, 11, (0, -.4, 0)); efeufeld(q, "front", range(-40, 41, 9), (146, 137), 7, 10, skip=lambda u, z: z < 142 - .16 * abs(u) and abs(u) < 34)
    for v in ("left", "right"): efeufeld(q, v, range(-24, 8, 9), (140, 128, 116), 8, 10)
    pilz(q, (-6, -76, 140), (-.05, -.35, 1), 17, 17, 1, 8); pilz(q, (6, -40, 150), (.1, 0, 1), 27, 12, 2); blume(q, (24, -48, 160), (.4, -.8, .7), 10, "weiss", 1, 2)
    for k, (x, z) in enumerate(((-18, 160), (-10, 172), (-20, 176), (-14, 186), (14, 160), (30, 152))): efeu(q, [((x, -46, z), (0, -1, .3), (math.sin(k * 2), -.1, 1))], 11, k)
def _tail():
    q, d = part("Tail", (0, 54, 44), "Body"); C = [(0, 48, 44, 11, 11), (18, 68, 42, 11, 11), (40, 88, 50, 11, 11), (60, 98, 68, 11, 11), (70, 98, 90, 11, 11), (70, 90, 108, 9, 9)]
    pk.tube(q, C, lambda i, j: M["ri" if (i // 2) % 2 else "ri2"], 12, seed=3, cap1="ri", sub=3); efeu(q, [((74, 84, 104), (.4, -1, .2), (.3, 0, -1)), ((64, 86, 102), (-.6, -.8, .2), (-.6, 0, -1))], 9, 4); pilz(q, (70, 88, 106), (0, -.12, 1), 18, 22, 5, 9)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Moosmaus", "pilzwald", 0, COL, FUR, STEPS, HERE, side_az=70, gaps=.2, passform=dict(keep=[("Head", .6)]), shots=[((0, -50, 120), 10, 8, 230), ((0, 20, 70), 80, 10, 240)])
