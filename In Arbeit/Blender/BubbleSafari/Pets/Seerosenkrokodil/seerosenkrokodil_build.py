"""Seerosen-Krokodil - Bubble-Safari-Pet (Sumpf, Episch) nach Konzepte/ansichten-sumpf-selten.webp Zeile 1. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(gr="#4A7038", gr_l="#5E8A3C", gr_d="#38583A", mo="#86B02C", mo_l="#A2C83A", mo_d="#6C9430", sl="#4A586A", sl_d="#3A4658", sl_l="#5C6A78", bei="#D9C088", bei_l="#E8D4A0", bei_d="#C0A470", br="#8E7A60", br_l="#A68C70", lil="#A08A9E", red="#C24A54", red_d="#8E2A38", mouth="#4A1420", tooth="#FFF3E2", tooth2="#F0D8C8",
           yel="#FFD410", eye="#14140E", claw="#F0D9C6", claw2="#DCC0B0", pad="#5A9A2C", pad_l="#6CB034", pad_d="#4A8226", lot="#F284AE", lot_l="#FBB4CE", lot_d="#D8608E", yolk="#FFD21E")
FUR = ("gr", "gr_l", "gr_d", "sl", "sl_d", "mo"); rue = pk.ton(("sl", 4), ("sl_d", 3), ("gr_d", 3), ("gr", 3), ("sl_l", 1), ("mo_d", 1)); gru = pk.ton(("gr", 4), ("gr_l", 3), ("gr_d", 3), ("mo_d", 1)); bei = pk.ton(("bei", 5), ("bei_l", 2), ("bei_d", 2)); brn = pk.ton(("br_l", 3), ("bei_d", 2), ("br", 3))
BT = pk.dicht(((-104, 62, 162, 70), (-88, 50, 172, 88), (-50, 42, 178, 104), (0, 44, 184, 112), (50, 46, 184, 110), (90, 56, 182, 96), (122, 84, 178, 70), (140, 96, 172, 54)), 17)
def moos(q, v, P_):
    for u, z, w, h in P_: pk.fleck(q, v, u, z, w, h, ("mo", "mo_l", "mo_d")[int(abs(u) + z) % 3], 4.5, ch=.1)
def _body():
    q, d = part("Body", (0, 0, 110))
    def mat(i, j): s = math.sin(math.radians(pk.ang(j, 24))); return (bei(i, j) if i < 4 else brn(i, j)) if s < -.6 else gru(i, j) if s < -.2 and i < 5 else rue(i, j)
    pk.ybody(q, BT, mat, n=24, ex=.7, front="gr_d", back="gr_d")
    M1 = [(-54, 146, 26, 24), (-30, 150, 26, 20), (-40, 128, 14, 14), (14, 146, 24, 22), (40, 152, 28, 22), (34, 132, 20, 14), (52, 136, 16, 20), (96, 152, 20, 22), (114, 150, 18, 20), (-66, 158, 18, 14), (70, 160, 20, 14), (6, 160, 18, 10)]
    for v in ("left", "right"):
        moos(q, v, M1); pk.fleck(q, v, 30, 118, 15, 11, "lil", 3); pk.fleck(q, v, 53, 119, 16, 11, "lil", 3); pk.fleck(q, v, -20, 126, 12, 12, "sl_l", 3)
    moos(q, "top", [(x, y, 22, 22) for x, y in ((-60, -60), (-40, -80), (30, -84), (64, -66), (0, -92), (74, 60), (60, 84), (30, 96), (-30, 92), (-64, 82), (-78, 54), (0, 84), (80, 0), (-82, -10))])
    for x, y, h in ((92, -40, 20), (-94, -36, 20), (98, 40, 14), (-98, 46, 14), (40, 76, 12), (-36, 80, 18)):       # Mooswuerfel
        z = pk.auf(q, "top", x, y)[0][2]; pk.quader(q, x - 9, x + 9, y - 9, y + 9, z - 4, z + h, "mo_l" if h > 15 else "mo")
def _tail():
    q, d = part("Tail", (0, 118, 140), "Body"); C = [(0, 112, 134, 74, 46), (0, 145, 134, 54, 42), (0, 178, 130, 40, 36), (0, 206, 118, 31, 31), (0, 232, 104, 24, 26), (0, 254, 92, 18, 22), (0, 274, 82, 12, 17)]
    pk.tube(q, C, lambda i, j: brn(i, j) if math.sin(math.radians(pk.ang(j, 18))) * SGN < -.35 and i < 9 else rue(i, j), 18, .62, 3, cap1="gr_d")
    for y, w, h, dx in ((108, 18, 20, 0), (124, 20, 12, 10), (122, 18, 12, -14), (140, 20, 12, 0), (160, 18, 22, 0), (172, 16, 10, -10), (182, 16, 12, 8), (196, 15, 18, 0), (212, 13, 10, 0), (224, 13, 16, 0), (238, 11, 9, 0), (250, 11, 13, 0), (262, 9, 8, 0)):
        r = pk.auf(q, "top", dx, y)
        if r: z = r[0][2]; pk.quader(q, dx - w / 2, dx + w / 2, y - w / 2, y + w / 2, z - 6, z + h, ("mo", "mo_l", "mo_d")[int(y) % 3])
    for v in ("left", "right"): moos(q, v, [(140, 158, 20, 18), (166, 150, 18, 18), (192, 142, 16, 16), (150, 132, 14, 14)])
SGN = 1
def _legs():
    for s in (1, -1):
        dy = 0 if s > 0 else -92; v = "left" if s > 0 else "right"
        q, d = part(f"LegF{'L' if s > 0 else 'R'}", (s * 92, 0 + dy * .4, 100), "Body")
        pk.limb(q, [(s * 88, -4 + dy * .4, 118, 26, 30), (s * 104, 2 + dy * .5, 96, 28, 32), (s * 110, 8 + dy * .7, 72, 27, 30), (s * 110, 4 + dy * .8, 54, 25, 27)], lambda j: gru(3, j), .2)
        pk.limb(q, [(s * 110, 8 + dy * .8, 62, 27, 28), (s * 110, -14 + dy, 40, 26, 24), (s * 111, -30 + dy, 22, 27, 21)], lambda j: gru(5, j), .2)
        pk.quader(q, s * 111 - 30, s * 111 + 30, -62 + dy, -2 + dy, 1, 26, "gr_d"); pk.quader(q, s * 111 - 27, s * 111 + 27, -58 + dy, -20 + dy, 20, 31, "gr"); pk.zehen(q, s * 111, -56 + dy, 11, 3, 18, 26, 23, ("claw", "claw2"), fan=.12)
        moos(q, v, [(-12 + dy * .5, 104, 24, 22), (10 + dy * .5, 92, 20, 18), (-26 + dy, 46, 20, 16), (0 + dy * .8, 62, 18, 20)]); moos(q, "front", [(s * 98, 100, 26, 20), (s * 122, 104, 20, 24), (s * 126, 82, 16, 18), (s * 102, 62, 20, 18), (s * 122, 40, 14, 12)])
        for (a, b, c, e, f, g), k in (((-22, 14, 104, 126, 100, 116), "mo"), ((-10, 22, 112, 134, 82, 100), "gr_l"), ((-6, 24, 128, 139, 62, 84), "gr")): pk.quader(q, s * c, s * e, a + dy * .55, b + dy * .55, f, g, k)
        q, d = part(f"LegB{'L' if s > 0 else 'R'}", (s * 100, 112, 100), "Body")
        pk.limb(q, [(s * 92, 108, 116, 28, 30), (s * 112, 116, 96, 30, 34), (s * 126, 130, 72, 28, 32), (s * 132, 146, 50, 26, 28), (s * 134, 150, 26, 25, 27)], lambda j: gru(7, j), .2)
        pk.quader(q, s * 136 - 30, s * 136 + 30, 112, 184, 1, 28, "gr_d"); pk.quader(q, s * 136 - 26, s * 136 + 26, 116, 160, 22, 34, "sl_d"); pk.zehen(q, s * 136, 122, 13, 3, 18, 24, 24, ("claw", "claw2"), fan=.12)
        moos(q, 'back', [(s * 104, 112, 24, 20), (s * 124, 96, 20, 20), (s * 140, 74, 20, 18), (s * 118, 70, 16, 18), (s * 134, 46, 22, 14)]); moos(q, v, [(106, 114, 24, 22), (128, 108, 20, 18), (100, 92, 20, 18), (152, 72, 18, 18), (138, 88, 16, 14)]); moos(q, "front", [(s * 118, 106, 24, 16), (s * 138, 92, 18, 18), (s * 146, 68, 16, 18)])
        for (a, b, c, e, f, g), k in (((92, 134, 116, 138, 100, 124), "mo"), ((104, 146, 126, 147, 80, 102), "gr_l"), ((120, 170, 138, 154, 50, 80), "gr")): pk.quader(q, s * c, s * e, a, b, f, g, k)
UT = pk.dicht(((-272, 134, 158, 34), (-262, 130, 162, 39), (-225, 126, 158, 41), (-185, 120, 160, 46), (-160, 112, 168, 56), (-138, 110, 176, 72), (-108, 112, 180, 76), (-84, 116, 172, 72)), 16)
LT = pk.dicht(((-256, 48, 64, 34), (-246, 44, 68, 40), (-205, 48, 72, 46), (-180, 52, 82, 56), (-150, 52, 98, 68), (-120, 54, 116, 77), (-88, 58, 130, 78)), 16)
def _head():
    q, d = part("Head", (0, -96, 135), "Body")
    pk.ybody(q, UT, lambda i, j: M["red_d"] if math.sin(math.radians(pk.ang(j, 20))) < -.75 else gru(i, j), n=20, ex=.4, front="gr", back="gr_d")
    pk.quader(q, -30, 30, -279, -262, 134, 158, "gr_l"); pk.quader(q, -15, 15, -274, -240, 154, 167, "mo_d"); pk.quader(q, -22, 22, -254, -218, 158, 173, "mo"); pk.quader(q, -14, 14, -210, -170, 156, 166, "gr_l"); pk.quader(q, -21, 21, -168, -120, 170, 183, "mo_d"); pk.quader(q, -12, 12, -142, -118, 180, 190, "mo")
    for s in (1, -1):
        pk.quader(q, s * 37, s * 77, -172, -118, 133, 160, "gr_d"); pk.quader(q, s * 41, s * 74, -177, -122, 136, 158, "yel", .98); pk.quader(q, s * 41, s * 53, -185, -160, 137, 158, "eye", .98)
        pk.quader(q, s * 60, s * 79, -174, -124, 136, 158, "yel", .98); pk.quader(q, s * 60, s * 85, -169, -154, 137, 158, "eye", .98)
        lo = [(s * 24, -188, 148), (s * 82, -180, 161), (s * 82, -180, 178), (s * 24, -188, 164)]; pk.bp.hexa(q, [p3(*p) for p in lo], [p3(x, -108, z) for x, y, z in lo], M["mo_d"]); pk.quader(q, s * 44, s * 70, -158, -122, 172, 182, "gr_l")
        moos(q, "left" if s > 0 else "right", [(-96, 160, 18, 14), (-200, 148, 24, 12), (-256, 146, 22, 14), (-92, 138, 16, 14)]); pk.quader(q, s * 14, s * 24, -276, -264, 156, 163, "gr_d")
        for x, y, L, r in ((13, -271, 21, 6.4), (28, -266, 15, 5.2), (38, -248, 22, 6), (40, -230, 15, 5), (42, -212, 21, 6), (44, -196, 14, 5), (50, -174, 17, 5.4)): pk.zahn(q, (s * x, y, 131 if y < -190 else 124), (s * x * .97, y - 1, (131 if y < -190 else 124) - L), r, "tooth" if L > 16 else "tooth2")
    j, dj = part("Jaw", (0, -98, 100), "Head"); pk.ybody(j, LT, lambda i, k: M["red" if i < 8 else "red_d"] if math.sin(math.radians(pk.ang(k, 20))) > .8 else bei(i, k), n=20, ex=.42, front="bei_l", back="bei_d")
    pk.pillow(j, (0, -190, 76), (28, 44, 5), M["red"], (0, -1, -.32), ch=.35); pk.quader(j, -30, 30, -260, -244, 42, 58, "bei_l"); pk.quader(j, -24, 24, -226, -120, 36, 48, "bei_d")
    pk.pillow(q, (0, -112, 118), (52, 16, 22), M["mouth"], ch=.2)
    for s in (1, -1):
        for x, y, z, L, r in ((13, -250, 62, 20, 5.8), (31, -244, 64, 27, 6.2), (41, -222, 68, 16, 5), (43, -204, 70, 24, 6), (50, -180, 78, 18, 5.4), (38, -238, 66, 13, 4)): pk.zahn(j, (s * x, y, z), (s * x * 1.0, y - 2, z + L), r, "tooth" if L > 16 else "tooth2")
        for y0, y1, z0, z1, x in ((-150, -118, 92, 112, 71), (-122, -90, 104, 128, 77), (-108, -82, 122, 138, 76), (-182, -146, 76, 90, 60)): pk.quader(j, s * (x - 12), s * (x + 5), y0, y1, z0, z1, "bei_l" if y0 % 4 else "bei")
def _rose():
    q, d = part("Seerose", (0, -5, 180), "Body"); pk.seeblatt(q, (0, -5, 188), 82, 12, 11); pk.seeblatt(q, (0, -5, 196), 72, 7, 9, ("pad_l", "pad")); pk.seerose(q, (0, -5, 196), 42)
STEPS = [("body", _body), ("tail", _tail), ("legs", _legs), ("head", _head), ("rose", _rose)]
pk.main("Seerosenkrokodil", "seerosenkrokodil", 0, COL, FUR, STEPS, HERE, light=1.1, passform=dict(keep=[("Head", .6)]), shots=[((0, -190, 120), 25, 8, 260), ((40, 0, 150), 60, 12, 320)])
