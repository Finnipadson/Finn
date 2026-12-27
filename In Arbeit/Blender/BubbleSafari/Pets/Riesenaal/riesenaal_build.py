"""Riesenaal - Bubble-Safari-Pet (Tiefsee, Selten) nach Konzepte/ansichten-riesenaal.webp. KEINE Plattform. Asymmetrisches S (TOP VIEW): Koerper schwingt erst nach rechts, dann nach links aus."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _tiefsee import *
start(); pk.fein(outline=.009, dichte=24)
COL = dict(FARBEN, **LICHT); COL.update(bl="#2A3CB4", bl_l="#4658DC", bl_d="#1C2A86", bl_n="#141E5E", ki="#C9D488", ki_l="#E4ECAC", ki_d="#98A660", ck="#25BEDA", ck_l="#6CECF4", ck_d="#1484AE")
FUR = ("bl", "bl_l", "bl_d", "bl_n", "ki", "ki_l", "ki_d"); AZ = 90; bl = pk.ton(("bl", 5), ("bl_l", 2), ("bl_d", 2)); S = 1.073                                     # SIDE ist 7 % kleiner gezeichnet als FRONT
def Z(p): return (p[0], p[1] * S, p[2] * S, *(r * (S if k == 0 else 1) for k, r in enumerate(p[3:])))
K = [Z(p) for p in ((8, 148, 38, 9, 9), (18, 130, 38, 14, 13), (38, 112, 45, 20, 18), (60, 88, 48, 24, 23), (67, 62, 42, 26, 26), (50, 38, 38, 26, 26), (14, 22, 36, 26, 26), (-24, 8, 31, 28, 27), (-56, -10, 29, 28, 27), (-66, -36, 27, 27, 27), (-48, -62, 27, 27, 28), (-20, -84, 29, 28, 31), (0, -110, 38, 29, 34), (0, -118, 56, 28, 36), (0, -96, 70, 25, 34), (0, -71, 84, 24, 32), (0, -50, 101, 26, 31), (0, -38, 124, 24, 31), (0, -41, 148, 31, 35), (0, -58, 163, 35, 41), (0, -84, 168, 36, 45), (0, -110, 163, 35, 46))]
P_ = catmull(K, 3)
def bauch(i, c, t): return (0, 0, -1) if i < 30 else (0, -t.z, t.y)
def key(i, w, j): return ("ki", "ki_l", "ki")[i % 3] if w < 40 else ("bl_d", "bl", "bl_d")[i % 3] if w < 80 else ("bl", "bl_l", "bl")[i % 3] if w < 130 else ("bl_l", "bl", "bl_l")[i % 3]
F = rahmen(P_, bauch)
def stueck(q, a, b): schlauch(q, P_[a:b], lambda i, c, t: F[a + i][2], lambda i, w, j: key(i + a // 3, w, j), n=14, stufe=3, wulst=.1, ende=.12)
def zickzack(q, a, b, dreh=0):
    for s in (1, -1): zickband(q, P_, F, a, b, s, dreh=dreh + 6, schritt=2, amp=13, w=2.4, h=5)
def kamm(q, i, h, w, lehn=.75, seit=0.0):
    i = int(round(i)); c, t, d, s = F[i]; o = (-d * math.cos(seit) + s * math.sin(seit)).normalized(); r = P_[i][3] * abs(math.cos(seit)) + P_[i][4] * abs(math.sin(seit)); a = c + o * (r * .66); kristall(q, tuple(a), tuple(a + o * (h + r * .16) - t * (h * lehn)), w, w * .75, ref=tuple(t.cross(o)), waist=.4, voll=.8)
def _body():
    leuchten3(); q, _ = part("Body", (0, -96, 30)); stueck(q, 21, 43); zickzack(q, 23, 38)
    for i, h in ((35, 15), (32, 18), (29, 24), (26, 28), (23.5, 32)): kamm(q, i, h, 11)
def _tail():
    q, _ = part("Tail", (10, 24, 38), "Body"); stueck(q, 6, 23); zickzack(q, 8, 23)
    for i, h in ((20.5, 36), (18, 40), (15, 38), (12, 34), (9, 26)): kamm(q, i, h, 12)
    t, _ = part("Tail2", tuple(P_[7][:3]), "Tail"); stueck(t, 0, 8); kamm(t, 5, 14, 9)
    for b, w, ref in (((12, 172, 101), 17, (0, .88, -.45)), ((20, 206, 78), 18, (0, -.5, .85)), ((14, 172, 29), 11, (0, .1, 1))): a = (7, 140, 40); kristall(t, a, Z(b)[:3] if False else (b[0], b[1] * S, b[2] * S), w, 9, ref=ref, waist=.5, voll=.84)
def _neck():
    q, _ = part("Neck", (0, -104 * S, 56), "Body"); stueck(q, 40, 64); zickzack(q, 48, 60)
    for i, h in ((43, 16), (45.5, 21), (48, 25), (50.5, 28), (53, 33), (55.5, 37)): kamm(q, i, h, 13)
    for i, a, h in ((55, .75, 24), (55, -.75, 24), (51, .85, 16), (51, -.85, 16)): kamm(q, i, h, 10, .5, a)
HT = pk.dicht(tuple((y * S, a * S, b * S, r) for y, a, b, r in ((-207, 124, 138, 22), (-191, 125, 151, 29), (-170, 126, 169, 39), (-146, 126, 186, 47), (-118, 130, 198, 49), (-98, 138, 203, 47))), 18)
def _head():
    q, _ = part("Head", (0, -100 * S, 166 * S), "Neck"); pk.ybody(q, HT, bl, n=16, ex=.68, front="bl_l", back="bl_d"); L = lambda x, y, z: (x, y * S, z * S)
    klotz(q, [(-30, 124 * S), (30, 124 * S), (31, 134 * S), (24, 140 * S), (-24, 140 * S), (-31, 134 * S)], -209 * S, -185 * S, "bl_l"); klotz(q, [(-33, 88 * S), (33, 88 * S), (36, 130 * S), (-36, 130 * S)], -126 * S, -108 * S, "mund")
    platte_y(q, ((-196 * S, 12, 150 * S), (-184 * S, 14, 161 * S), (-168 * S, 15, 173 * S), (-146 * S, 15, 189 * S)), "bl_l")
    for i, h in ((58, 42), (60.5, 38)): kamm(q, i, h, 14, .55)
    kristall(q, L(0, -150, 178), L(0, -143, 206), 9, 8, waist=.4)
    for g in (1, -1):
        for i, a, h in ((60, .56, 26), (62, .95, 16)): kamm(q, i, h, 9, .35, a * g)
    for s in (1, -1):
        balken(q, L(s * 9, -196, 161), L(s * 47, -146, 186), (s * .5, -.8, .5), 13, 13, "bl_l", 15); balken(q, L(s * 8, -180, 153), L(s * 45, -131, 177), (s * .5, -.8, .5), 15, 28, "bl_d", 17); zornauge(q, s, L(s * 28, -184, 152), (s * .62, -1, .12), 14, 13, (.3, .5), (-.4, .2, .32, .45), ("rimm", "gl", "eye"), 1.28, 5, "gl_l")
        balken(q, L(s * 30, -190, 134), L(s * 50, -128, 136), (s, -.3, 0), 17, 9, "bl", 20); f(q, L(s * 44, -128, 158), L(s * 62, -104, 170), 12, 9, (("bl_d", "bl_d"), ("bl", "bl_d"), ("bl_l", "bl"), ("bl_l", "bl")), (0, .5, 1), waist=.3)
        for x, y, z, z1, r in ((9, -203, 126, 111, 5), (22, -196, 126, 112, 4.6), (31, -176, 127, 113, 4.6), (35, -161, 127, 115, 4.4)): reisszahn(q, L(s * x, y, z), L(s * x, y - 1, z1), r, ("tooth", "zahn_d"))
        e, _ = part(f"Ear{LR(s)}", L(s * 44, -124, 132), "Head"); kristall(e, L(s * 40, -128, 133), L(s * 90, -80, 149), 13, 6, ref=(0, .1, 1), waist=.5); kristall(e, L(s * 40, -126, 128), L(s * 78, -90, 112), 11, 6, ref=(0, .3, 1), waist=.55)
    j = kiefer("Jaw", tuple((y * S, a * S, b * S, w) for y, a, b, w in ((-182, 76, 88, 17), (-166, 74, 91, 27), (-146, 82, 101, 36), (-126, 94, 114, 42), (-110, 108, 126, 44))), "ki", L(0, -114, 124), tuple((y * S, z * S, w) for y, z, w in ((-168, 91, 14), (-146, 102, 20), (-124, 116, 24))), tuple((x, y * S, z * S, z1 * S, r) for x, y, z, z1, r in ((8, -179, 86, 101, 4.6), (21, -172, 87, 103, 5), (31, -154, 95, 109, 4.6), (37, -138, 104, 117, 4))))
    for s in (1, -1): balken(j, L(s * 17, -183, 81), L(s * 38, -146, 90), (s * .8, -1, -.1), 13, 5, "ki_l", 18); balken(j, L(s * 39, -143, 91), L(s * 45, -112, 113), (s, -.2, 0), 19, 5, "ki", 20)
STEPS = [("body", _body), ("tail", _tail), ("neck", _neck), ("head", _head)]
haupt("Riesenaal", "riesenaal", COL, FUR, STEPS, HERE, AZ, [("", .25)], [((0, -170, 140), 0, 5, 220), ((0, -150, 140), 70, 5, 260), ((0, 60, 60), 70, 25, 330), ((0, -40, 150), 110, 15, 300)], TL, runden=6, sym=False)
