"""Schilfente - Bubble-Safari-Pet nach Konzepte/ansichten-sumpf.webp Zeile 2 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(gr="#3E8E4E", gr_l="#5CAE48", gr_d="#2E6E48", gr_dd="#24563C", hals="#FFF0E2", br="#7E4630", br_l="#96583C", br_d="#653626", ta="#D8BEA8", ta_l="#EBD6C4", ta_d="#BCA08C", ol="#7C8A60", ol_d="#5C6A48", grau="#4A5A58", tq="#2EA8B4", sn="#FFA41E", sn_l="#FFBC46", sn_d="#E8820E", nas="#8A4A10", fu="#FF961E", fu_d="#E87A0E",
           ro="#A86E30", ro_l="#C08440", ro_d="#8A5624", st="#5C9A3A", st_l="#78B44A", rimm="#143020", yel="#FFD21E", yel_h="#FFB000", eye="#120C08", shine="#FFFFFF")
FUR = ("gr", "gr_l", "gr_d", "gr_dd", "hals", "br", "br_l", "br_d", "ta", "ta_l", "ta_d", "ol", "ol_d", "grau", "tq"); ta = pk.ton(("ta", 3), ("ta_l", 3), ("ta_d", 2)); br = pk.ton(("br", 3), ("br_l", 2), ("br_d", 1)); gr = pk.ton(("gr", 3), ("gr_l", 2), ("gr_d", 2)); gd = pk.ton(("gr_d", 2), ("gr_dd", 1), ("gr", 1)); ol = pk.ton(("ol", 2), ("ol_d", 1), ("grau", 1), ("ta", 1))
BT = pk.dicht(((-60, 58, 88, 30), (-50, 42, 106, 46), (-24, 32, 114, 56), (12, 30, 116, 58), (44, 36, 110, 52), (68, 48, 100, 38), (82, 62, 88, 20)))
def _body():
    q, d = part("Body", (0, 6, 70))
    def mat(i, j): a = math.radians(pk.ang(j, 26)); z = math.sin(a); return br(i, j) if i < 4 and z > -.45 else ta(i, j) if z < .35 else pk.ton(("br", 2), ("ta", 2), ("ta_l", 1), ("br_l", 1))(i, j)
    pk.ybody(q, BT, mat, n=26, ex=.72, front="br", back="ta_d")
    for x, z, w, h, k in ((0, 88, 30, 38, "br"), (-24, 80, 18, 34, "br_l"), (24, 80, 18, 34, "br_l"), (0, 60, 26, 14, "br_d"), (-22, 52, 26, 14, "ta_l"), (6, 48, 26, 12, "ta"), (26, 53, 20, 14, "ta_l")): pk.fleck(q, "front", x, z, w, h, k, 4)
    for s in (1, -1):
        w_, _ = part(f"Wing{LR(s)}", (s * 48, -18, 96), "Body")                                             # Fluegel aus gestuften Bloecken
        for r, (z, y0, y1, ks) in enumerate(((100, -22, 58, ("ta_l", "ta", "ol", "ta_d", "br_l")), (88, -30, 74, ("ta_l", "ol", "ol_d", "br", "ta")), (76, -32, 82, ("ta", "ta_l", "ol", "br_d", "br")), (64, -28, 74, ("ta_l", "ta", "grau", "grau", "ol")), (52, -18, 66, ("ta", "ta_l", "ol", "ta_d", "ta")), (41, -2, 46, ("ta_d", "ol_d", "ta")))):
            m = len(ks)
            for k in range(m): a, b = y0 + (y1 - y0) * k / m, y0 + (y1 - y0) * (k + 1) / m; x = 64 - abs(r - 2) * 1.8 - (k / m) ** 2 * 8 + (k * 7 + r * 3) % 3; pk.quader(w_, s * (x - 12), s * x, a, b + 1.5, z - 6.5, z + 6.5, ks[k], n=(s, 0, 0) if 0 else (0, -1, 0))
        pk.quader(w_, s * 50, s * 65.5, 34, 45, 58, 70, "tq")
        l, _ = part(f"Leg{'L' if s > 0 else 'R'}", (s * 27, 6, 34), "Body"); pk.limb(l, [(s * 27, 8, 38, 9, 10), (s * 27, 8, 14, 9, 10)], M["fu"], .15); pk.quader(l, s * 16, s * 38, -4, 22, 0, 14, "fu_d")
        with grp(l): pk.zehen(l, s * 28, 2, 7, 3, 13, 34, 13, ("fu", "sn_l"), None, 8, .28)
    t, _ = part("Tail", (0, 62, 84), "Body")
    for x, z, y1, k in ((-16, 92, 92, "ta_l"), (0, 98, 100, "ta"), (16, 92, 92, "ta_l"), (-10, 80, 88, "br"), (10, 80, 88, "br_l"), (0, 68, 86, "ta_d")): pk.quader(t, x - 9, x + 9, 58, y1, z - 6, z + 6, k)
    for (x, y, z), (x1, y1, z1), r in (((19, 34, 112), (29, 38, 232), 9), ((31, 46, 108), (52, 66, 207), 8), ((24, 38, 108), (30, 44, 162), 5.5)):                 # Rohrkolben
        a, b = V((x, y, z)), V((x1, y1, z1)); L = lambda t: a.lerp(b, t); pk._limb0(q, [(*L(0), 2.8), (*L(.66), 2.4)], M["st"], .1)
        with grp(q): pk._limb0(q, [(*L(.62), r), (*L(.92), r)], lambda j: M[("ro", "ro_l", "ro_d")[j % 3]], .16); pk._limb0(q, [(*L(.92), 3.4), (*L(1), 3.4)], M["ro_d"], .1)
    for P_ in (((36, 48, 106), (48, 58, 122), (58, 70, 136), (70, 84, 140)), ((16, 22, 108), (18, 24, 134), (14, 18, 150), (8, 10, 158)), ((28, 58, 104), (34, 66, 122), (44, 78, 134), (50, 88, 136))): pk._limb0(q, [(*p, 6 - k * 1.2, 3) for k, p in enumerate(P_)], lambda j: M[("st", "st_l")[j % 2]], .12, (0, 0, 1))
HT = pk.dicht(((122, -46, 0, 26), (134, -52, 6, 32), (150, -58, 12, 35), (170, -60, 14, 36), (186, -58, 12, 34), (198, -46, 4, 26)))
def _head():
    q, d = part("Head", (0, -20, 112), "Body"); pk.zbody(q, ((106, -48, 2, 26), (112, -48, 2, 25), (124, -46, 0, 24)), lambda i, j: M["hals"], n=16, ex=.6, seed=2, top="hals"); 
    def mat(i, j): z = HT[min(i, len(HT) - 1)][0]; return gd(i, j) if z < 156 else gr(i, j)
    pk.zbody(q, HT, mat, n=20, ex=.55, seed=5, top="gr_l", bottom="gr_d")
    for x, z, w, h, k in ((0, 184, 22, 14, "gr_d"), (0, 172, 18, 12, "gr"), (-20, 186, 18, 12, "gr_l"), (20, 186, 18, 12, "gr_l")): pk.fleck(q, "front", x, z, w, h, k, 4)
    with grp(q):
        pk.quader(q, -16, 16, -84, -52, 148, 166, "sn"); pk.quader(q, -17, 17, -98, -58, 142, 154, "sn_l"); pk.quader(q, -18, 18, -108, -66, 138, 146, "sn"); pk.quader(q, -15, 15, -102, -60, 133, 139.5, "sn_d"); [pk.quader(q, s * 6, s * 11, -86, -70, 158, 166.5, "nas") for s in (1, -1)]
    for s in (1, -1):
        with grp(q): pk.quader(q, s * 17, s * 37, -64, -26, 152, 174, "rimm"); pk.quader(q, s * 19, s * 38.5, -65.5, -28, 153.5, 173, "yel"); pk.quader(q, s * 19, s * 26, -66.5, -50, 155, 173, "eye"); pk.quader(q, s * 36, s * 39.6, -52, -44, 155, 173, "eye"); pk.quader(q, s * 22, s * 25, -68, -62, 166, 170, "shine"); pk.quader(q, s * 27, s * 38.8, -66, -30, 153.6, 159, "yel_h")
        n = (s * .4, -1, 0); pk.bp.hexa(q, [p3(s * 12, -52, 165), p3(s * 42, -40, 176), p3(s * 42, -40, 184), p3(s * 12, -52, 175)], [p3(s * 12, -70, 165), p3(s * 42, -62, 176), p3(s * 42, -62, 184), p3(s * 12, -70, 175)], M["gr_d"]); pk.bp.hexa(q, [p3(s * 34, -62, 176), p3(s * 34, -14, 178), p3(s * 34, -14, 186), p3(s * 34, -62, 184)], [p3(s * 42, -62, 176), p3(s * 41, -14, 178), p3(s * 41, -14, 186), p3(s * 42, -62, 184)], M["gr_d"])
    pk.quader(q, -14, 14, -56, 6, 196, 205, "gr_dd"); pk.quader(q, -22, 22, -42, 0, 192, 200, "gr_d")
STEPS = [("body", _body), ("head", _head)]
pk.main("Schilfente", "sumpf", 1, COL, FUR, STEPS, HERE, side_az=75, front_az=18, passform=dict(runden=2, far=24, keep=[("Head", .6)]), shots=[((0, -50, 160), 20, 4, 200), ((50, 20, 80), 80, 10, 240)])
