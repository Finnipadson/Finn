"""Schneeleopard - Bubble-Safari-Pet (Schnee, Episch) nach Konzepte/ansichten-schnee-selten.webp Zeile 1. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(fur="#D2D2E2", fur_l="#E6E6F0", fur_d="#B4B5CC", fur_h="#EDEDF6", grey="#8E90AE", spot="#4C4E6C", spot_l="#5E6080", bl="#7C97BE", bl_d="#5C76A2", bl_l="#9DB4D2", white="#F6F6FC", white2="#E4E4F0", nose="#2C2C3E", rimm="#26263A",
           claw="#34364C", claw_l="#484A64", yel="#FFC818", yel_d="#E8960C", eye="#1E1410", dot="#FFFFFF", mouth="#4A1A24", tongue="#E0586A", tongue2="#C84458", tooth="#FFF8EC", cy_l="#A8F0FF", cy="#38C4FA", cy_d="#1E7CE4")
FUR = ("fur", "fur_l", "fur_d", "fur_h"); fur = pk.ton(("fur", 5), ("fur_l", 4), ("fur_d", 2), ("fur_h", 2)); blau = pk.ton(("bl", 4), ("bl_d", 3), ("bl_l", 2)); sp = pk.ton(("spot", 3), ("spot_l", 1)); wh = pk.ton(("white", 3), ("white2", 2)); KR = ("cy_l", "cy", "cy_d", "cy")
BT = pk.dicht(((-104, 96, 180, 44), (-88, 82, 188, 66), (-60, 78, 192, 84), (-28, 78, 186, 84), (6, 80, 174, 74), (40, 78, 170, 76), (72, 74, 162, 74), (100, 84, 144, 60), (118, 98, 128, 38)), 13)
def flecken(q, v, P_, seed=1):
    rnd = random.Random(seed)
    for u, z, w, h in P_:                                                       # gestufter Fleck: 2-3 versetzte Bloecke
        pk.fleck(q, v, u, z, w, h, "spot", 1.8)
        if w > 13: pk.fleck(q, v, u + w * 0.34, z - h * 0.34, w * 0.6, h * 0.6, "spot_l", 1.6); pk.fleck(q, v, u - w * 0.36, z + h * 0.3, w * 0.55, h * 0.55, "spot", 1.6)
def _body():
    q, d = part("Body", (0, 0, 130))
    def mat(i, j):
        s = math.sin(math.radians(pk.ang(j, 24))); return blau(i, j) if s < -0.72 else M["grey"] if s > 0.93 and i % 2 else fur(i, j)
    pk.ybody(q, BT, mat, n=24, ex=0.78, front="bl", back="fur")
    S = [(-70, 168, 16, 13), (-46, 150, 17, 18), (-66, 148, 9, 14), (-54, 118, 18, 20), (-34, 134, 9, 12), (-20, 150, 12, 12), (-26, 108, 12, 20), (2, 162, 16, 12), (8, 138, 19, 15), (48, 146, 20, 14), (56, 120, 22, 20), (72, 94, 16, 14), (34, 92, 14, 22), (88, 134, 10, 16), (-6, 124, 7, 8), (30, 128, 8, 8), (92, 112, 12, 12), (-86, 132, 10, 13)]
    for v in ("left", "right"): flecken(q, v, S)
    for k, (y, x, w) in enumerate(((56, 20, 14), (56, -20, 14), (20, 30, 13), (24, -34, 13), (-6, 44, 14), (-8, -44, 14), (76, 0, 16), (90, 26, 12), (90, -26, 12), (-40, 56, 14), (-40, -56, 14))): pk.fleck(q, "top", x, y, w, w, "spot", 1.8)
    pk.schuppen(q, "top", [(y, -26, 26, 4) for y in (44, 24, 4, -18, -40, -62)], ("fur", "fur_d", "grey", "fur_l"), 24, 17, 5, flow=(0, 1, 0.1))
    for x, y, h, r, dy in ((0, -58, 44, 17, .55), (-28, -72, 28, 11, .4), (28, -72, 28, 11, .4), (0, -16, 38, 15, .7), (20, -34, 20, 8, .5), (-20, -34, 20, 8, .5), (0, 22, 30, 12, .8), (-16, 4, 17, 7, .7), (16, 4, 17, 7, .7)):
        z = pk.auf(q, "top", x, y)[0][2]; pk.bp.gem(q, p3(x, y, z - 5), V((x * 0.008, dy, 1)), r / 100, h / 100, [M[k] for k in KR], waist=0.45)
def _legs():
    for s in (1, -1):
        v = "left" if s > 0 else "right"; dy = 0 if s > 0 else -26
        q, d = part(f"LegF{'L' if s > 0 else 'R'}", (s * 78, -46, 130), "Body")
        pk.zbody(q, pk.dicht(((14, -128 + dy * .4, -62 + dy * .4, 36, s * 98), (36, -116 + dy * .4, -54 + dy * .4, 31, s * 97), (60, -96, -34, 29, s * 92), (88, -84, -18, 32, s * 86), (120, -84, -18, 32, s * 78), (150, -76, -26, 26, s * 72)), 13), fur, n=16, ex=0.7, seed=3 + s, top="fur")
        pk.pillow(q, (s * 98, -94 + dy * .4, 17), (38, 32, 17), M["white2"], ch=0.25); pk.zehen(q, s * 98, -112 + dy * .4, 16, 4, 18.5, 28, 31, ("white", "white2"), "claw", 7, 0.08)
        flecken(q, v, [(-46, 96, 16, 16), (-60, 70, 15, 13), (-34, 66, 14, 16), (-78, 48, 14, 12), (-50, 122, 18, 18)]); flecken(q, "front", [(s * 84, 76, 22, 16), (s * 92, 48, 18, 11), (s * 114, 68, 10, 14), (s * 92, 114, 14, 22), (s * 106, 100, 8, 14)], 4); pk.schuppen(q, "back", [(60, s * 72, s * 108, 3), (80, s * 64, s * 108, 3), (100, s * 60, s * 104, 3)], ("fur", "fur_d", "fur_l"), 20, 18, 3)
        dy = 0 if s > 0 else -24
        q, d = part(f"LegB{'L' if s > 0 else 'R'}", (s * 60, 70, 110), "Body")
        pk.zbody(q, pk.dicht(((14, 62 + dy, 134 + dy, 32, s * 66), (36, 76 + dy, 132 + dy, 26, s * 66), (60, 74 + dy * .6, 128 + dy * .6, 26, s * 66), (88, 34, 116, 32, s * 62), (118, 26, 108, 32, s * 58), (142, 40, 96, 26, s * 52)), 13), fur if s > 0 else (lambda i, j: blau(i, j) if i < 4 else fur(i, j)), n=16, ex=0.72, seed=6 + s, top="fur")
        pk.pillow(q, (s * 66, 104 + dy, 16), (33, 26, 16), M["white2"], ch=0.25); pk.zehen(q, s * 66, 84 + dy, 15, 4, 16, 26, 29, ("white", "white2"), "claw", 7, 0.06)
        flecken(q, v, [(58, 118, 20, 18), (72, 92, 16, 15), (108, 66, 14, 18), (34, 94, 14, 20), (100, 90, 9, 9), (92, 116, 10, 12)])
HT = pk.dicht(((-164, 106, 154, 30), (-155, 98, 170, 44), (-140, 92, 186, 56), (-122, 90, 196, 60), (-100, 96, 196, 58), (-84, 104, 188, 48)), 12)
def _head():
    q, d = part("Head", (0, -88, 140), "Body")
    pk.ybody(q, HT, lambda i, j: blau(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -0.8 and i > 2 else fur(i, j), n=24, ex=0.72, front="fur", back="fur")
    # Schnauze
    pk.pillow(q, (0, -178, 129), (18, 24, 14), M["fur"], (0, -1, -0.1), ch=0.25); pk.pillow(q, (0, -168, 146), (13, 20, 12), M["fur_l"], (0, -1, 0.35), ch=0.25)
    pk.pillow(q, (0, -199, 128), (15, 7, 7.5), M["nose"], ch=0.35); pk.pillow(q, (0, -199, 121), (7, 5, 4), M["nose"], ch=0.3)
    for s in (1, -1):
        pk.pillow(q, (s * 13, -184, 114), (15, 21, 9.5), M["white"], (s * 0.15, -1, 0), ch=0.35); pk.pillow(q, (s * 30, -166, 118), (14, 18, 12), M["white"], (s * 0.6, -1, 0), ch=0.3)
        for dx, dz in ((20, 118), (23, 112), (16, 112)): pk.pillow(d, (s * dx, -205 + abs(dx - 13) * .12, dz), (1.1, 1, 1.1), M["nose"])
        for k, (z0, x1, z1, y1) in enumerate(((116, 74, 121, -196), (112, 78, 106, -190), (108, 60, 94, -198))): pk.limb(q, [(s * 22, -198, z0, 1.6), (s * (22 + x1) / 2, -201, (z0 + z1) / 2 + 2, 1.4), (s * x1, y1 + 14, z1, .8)], M["white"], .2)
        # Augen
        n = (s * 0.5, -1, 0.05); X = s * 29; Y = pk.auf(q, "front", X, 145)[0][1]
        pk.pillow(q, (X, Y + 1, 145), (15.5, 4, 12.5), M["rimm"], n, (0, 0, 1), 0.35); pk.pillow(q, (X, Y - 2.5, 144.5), (12.5, 3, 9), M["yel_d"], n, (0, 0, 1), 0.4); pk.pillow(q, (X, Y - 4, 145), (10.5, 2.5, 8.2), M["yel"], n, (0, 0, 1), 0.4)
        pk.pillow(q, (X - s * 1, Y - 6.2, 146), (5, 1.6, 6), M["eye"], n, (0, 0, 1), 0.35); pk.pillow(q, (X - s * 1 - 2, Y - 8, 148.5), (1.5, .8, 1.5), M["dot"], n)
        br = lambda key, z0, z1, h, y, e=7: pk.bp.hexa(q, [p3(s * 9, y - 5, z0), p3(s * 50, y + 14, z1), p3(s * 50, y + 14, z1 + h), p3(s * 9, y - 5, z0 + h)], [p3(s * 9, y - 5 - e, z0), p3(s * 50, y + 14 - e, z1), p3(s * 50, y + 14 - e, z1 + h * .9), p3(s * 9, y - 5 - e, z0 + h * .9)], M[key])
        br("spot", 137, 154, 10, Y - 2); br("white", 147, 163, 12, Y)
        # Backenfell
        for ri, (z, y0, L) in enumerate(((104, -150, 34), (114, -156, 42), (125, -158, 44), (136, -150, 40), (148, -140, 34), (160, -130, 30))):
            for k in range(3):
                r = pk.auf(q, "left" if s > 0 else "right", y0 + k * 17, z)
                if r: a = V(r[0]); pk.feder(q, a, a + V((s * 0.35, 0.85, -0.18 + (z - 128) * 0.003)).normalized() * L * (0.72 + 0.14 * k), (s, -0.45, 0.1), 15, ("white", "white2") if ri in (1, 2) else (("fur_l", "fur_h") if ri % 2 else ("fur", "fur_l")), 5, 0.12)
        flecken(q, "left" if s > 0 else "right", [(-126, 150, 11, 13), (-112, 168, 10, 10)]); pk.fleck(q, "front", s * 26, 174, 11, 8, "spot", 1.8, s * 0.5); pk.fleck(q, "front", s * 24, 185, 7, 5, "spot", 1.8); pk.fleck(q, "front", s * 52, 150, 8, 14, "spot", 1.8)
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 52, -104, 180), "Head")
        E = lambda k, y, o: [p3(s * (56 + (x - 56) * k), y + o, 188 + (z - 188) * k) for x, z in ((36, 176), (76, 172), (74, 204), (60, 205))]
        pk.bp.hexa(e, E(1, -112, 0), E(0.96, -88, 0), M["spot"]); pk.bp.hexa(e, [p + V((s * .03, 0, -.03)) for p in E(.72, -115, 0)], [p + V((s * .03, 0, -.03)) for p in E(.72, -108, 0)], M["white"]); pk.bp.hexa(e, [p + V((s * .05, 0, -.06)) for p in E(.4, -117, 0)], [p + V((s * .05, 0, -.06)) for p in E(.4, -108, 0)], M["white2"])
        pk.bp.hexa(e, [p3(s * 77, -110, 176), p3(s * 77, -92, 176), p3(s * 75, -92, 200), p3(s * 75, -106, 200)], [p3(s * 79, -108, 178), p3(s * 79, -94, 178), p3(s * 77, -94, 196), p3(s * 77, -104, 196)], M["white2"])
    for x, z, w, h in ((0, 184, 24, 13), (0, 169, 18, 9)): pk.fleck(q, "front", x, z, w, h, "spot", 1.8)
    pk.schuppen(q, "top", [(y, -38, 38, 5) for y in (-104, -120, -136, -150)], ("fur", "spot_l", "fur_d", "grey"), 21, 15, 4, flow=(0, 1, 0.2))
    # Brustfell blau
    for ri, (z, y) in enumerate(((96, -134), (84, -122), (74, -110))):
        for k in range(7 - ri): x = (k - (6 - ri) / 2) * 15; pk.feder(q, (x * 1.05, y + abs(x) * .25, z + 8), (x * .9, y + 4 + abs(x) * .25, z - 16 + abs(x) * .12), (x * .01, -1, 0), 17, (("bl", "bl_l", "bl_d")[(k + ri) % 3],), 6, .3)
    j, dj = part("Jaw", (0, -140, 104), "Head")
    pk.pillow(q, (0, -170, 95), (22, 18, 13), M["mouth"], ch=.2)
    pk.limb(j, [(0, -140, 88, 25, 12), (0, -164, 77, 22, 9), (0, -186, 71, 18, 7)], M["white2"], .25, (0, 0, 1)); pk.pillow(j, (0, -188, 72), (15, 5, 8), M["white"], ch=.3); pk.pillow(j, (0, -164, 84), (16, 20, 4), M["mouth"], ch=.2); pk.pillow(j, (0, -170, 87), (11, 16, 3.5), M["tongue"], (0, -1, -.15), ch=.4); pk.pillow(j, (0, -183, 84.5), (8, 3, 3), M["tongue2"], ch=.4)
    for s in (1, -1):
        pk.limb(j, [(s * 21, -146, 96, 3, 12), (s * 19, -184, 82, 3, 6)], M["rimm"], .2, (0, 0, 1)); pk.zahn(j, (s * 13, -187, 78), (s * 13, -190, 92), 4.4); pk.zahn(j, (s * 16, -168, 83), (s * 16, -168, 91), 3)
        pk.zahn(q, (s * 14, -193, 107), (s * 14, -192, 92), 4.6); pk.zahn(q, (s * 19, -176, 106), (s * 19, -176, 99), 3)
        for x in (3, 8): pk.zahn(q, (s * x, -199, 107), (s * x, -198, 102), 2.2); pk.zahn(j, (s * (x - .5), -190, 78), (s * (x - .5), -191, 83), 2.2)
def _tail():
    q, d = part("Tail", (0, 104, 120), "Body"); C = [(0, 92, 128, 30, 30), (0, 116, 108, 21, 21), (0, 140, 90, 19, 19), (0, 164, 82, 19, 19), (0, 188, 92, 19, 19), (0, 206, 116, 20, 20), (0, 206, 142, 20, 20), (0, 192, 164, 18, 18), (0, 168, 172, 16, 16), (0, 156, 170, 15, 15)]
    def mat(i, j): return sp(i, j) if i % 4 in (0,) or i >= 15 or (i % 4 == 1 and j % 5 == 0) else fur(i, j)
    pk.tube(q, C, mat, 14, seed=3, cap1="spot")
    for d_, L, r in (((0, -.9, .15), 44, 16), ((.35, -.55, .75), 38, 13), ((-.35, -.5, .85), 38, 13), ((.2, -.7, -.6), 32, 12), ((-.25, -.7, -.5), 30, 11)): pk.bp.gem(q, p3(0, 158, 170), V(d_), r / 100, L / 100, [M[k] for k in KR], waist=.5)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("tail", _tail)]
pk.main("Schneeleopard", "schneeleopard", 0, COL, FUR, STEPS, HERE, light=1.3, glow={"cy": 0.5}, passform=dict(keep=[("Head", .7)]), shots=[((0, -150, 140), 20, 6, 190), ((60, 0, 120), 80, 10, 320)])
