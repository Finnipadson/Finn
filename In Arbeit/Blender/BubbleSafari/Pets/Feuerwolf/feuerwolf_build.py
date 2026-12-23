"""Feuerwolf - Bubble-Safari-Pet (Vulkan, Selten) nach Konzepte/ansichten-feuerwolf.webp. KEINE Plattform. Masse in px der SIDE-Ansicht (FRONT 1.063 x groesser)."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
from _vulkan import *
pk.fein(outline=.009, dichte=20)
COL = dict(FARBEN, wo="#583A46", wo_l="#714E5B", wo_d="#412933", wo_h="#866070", sn="#8E5A58", nase="#1E1A24", tooth="#FFF8F0", zahn_d="#DCD2D6", rt="#E8321E", rt_d="#B8221C", ro_l="#96201E", og="#F8701A", og_l="#FF8E1E"); FUR = ("wo", "wo_l", "wo_d", "wo_h"); AZ = 75
wo = pk.ton(("wo", 5), ("wo_l", 3), ("wo_d", 2)); Y = lambda u, x=0: y_side(u, x, AZ)
BT = pk.dicht(((-72, 84, 165, 36), (-48, 76, 165, 42), (-10, 72, 157, 43), (30, 77, 155, 41), (65, 82, 154, 43), (95, 95, 149, 40), (112, 110, 138, 28)), 21)
def _body():
    gluehen(); q, d = part("Body", (0, 10, 115)); R = pk.ybody(q, BT, wo, n=18, ex=.66, front="wo_d", back="wo_d"); H = Haut(q, R, 1.02)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; panzer(q, H, v, [(-6, 74), (-4, 92), (18, 92), (20, 78)], 5, "og_d")
        for y, z, w, h, k in ((-12, 138, 12, 12, "wo_l"), (12, 142, 11, 10, "wo"), (36, 142, 12, 9, "wo_h"), (12, 116, 12, 13, "wo_l"), (-14, 112, 12, 12, "wo"), (34, 112, 10, 14, "wo_d"), (60, 144, 11, 8, "wo_l")): r = H(v, y, z); r and pk._pillow0(q, tuple(r[0]), (w, 4.5, h), M[k], tuple(r[1]), (0, 0, 1), .2, .88)
        # Flammen am Ruecken, seitliche Lage
        for u, u1, z1 in ((4, 26, 190), (30, 54, 178), (54, 74, 168)): flamme(q, (s * 9, Y(u), 146), (s * 17, Y(u1), z1), 8, 11, keys=ORA)
    for u, u1, z1, w in ((-2, 30, 203, 15), (28, 60, 191, 14), (52, 79, 177, 12)): flamme(q, (0, Y(u), 146), (0, Y(u1), z1), w * .9, w + 3, waist=.4, keys=GEL)
    klotz(q, [(-14, 70), (14, 70), (14, 82), (-14, 82)], 60, 108, "og_d")
def _legs():
    for s in (1, -1):
        o = 0 if s > 0 else -26
        for nm, A, fx, fy, fw in (("F", ((43, -48, 128, 18, 26), (45, -54, 100, 18, 27), (45, -62, 76, 16, 24), (45, -68, 52, 15, 20), (46, -72, 24, 16, 16)), 49, -92, 29), ("B", ((40, 64, 136, 18, 28), (43, 68, 108, 19, 31), (42, 84 + o * .4, 80, 17, 26), (41, 106 + o * .8, 56, 17, 17), (41, 114 + o, 24, 17, 14)), 42, 100 + o, 26)):
            q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 10), "Body"); beinkette(q, [(s * a[0], *a[1:]) for a in A], ("wo_l", "wo", "wo_d", "wo") if nm == "F" else ("wo", "wo_l", "wo", "wo_l"))
            v = "left" if s > 0 else "right"; H = Haut(q); ay = lambda z: next(a[1] + (b[1] - a[1]) * (a[2] - z) / (a[2] - b[2]) for a, b in zip(A, A[1:]) if z >= b[2])
            for z, dy, w, h, k in ((112, -12, 13, 11, "wo_l"), (112, 13, 12, 11, "wo"), (86, 12, 12, 10, "wo_l"), (66, -9, 11, 9, "wo"), (64, 11, 10, 9, "wo_l"), (40, 3, 13, 9, "wo_l")): r = H(v, ay(z) + dy, z); r and pk._pillow0(q, tuple(r[0]), (w, 4, h), M[k], tuple(r[1]), (0, 0, 1), .2, .88)
            for vv in ("front", "back"):
                for z, dx, w, h, k in ((104, 0, 17, 10, "wo_l"), (82, -7, 8.5, 9, "wo"), (82, 9, 8.5, 9, "wo_l"), (60, 1, 15, 10, "wo"), (38, -7, 8, 9, "wo_l"), (38, 9, 8, 9, "wo")): r = H(vv, s * (A[2][0] + dx), z); r and pk._pillow0(q, tuple(r[0]), (w, 3.6, h), M[k], tuple(r[1]), (0, 0, 1), .2, .88)
            H = Haut(q)
            if nm == "F": naht(q, H, v, [(ay(50) - 14, 48), (ay(60) - 8, 62), (ay(68) + 4, 67), (ay(80) + 8, 82)], 3.2, (s, 0, 0)); naht(q, H, "front", [(s * 47, 48), (s * 44, 62), (s * 40, 64), (s * 40, 76)], 3.2, (0, -1, 0))
            else: naht(q, H, v, [(ay(104) + 4, 104), (ay(84) + 2, 84), (ay(72) + 8, 74), (ay(58) + 4, 58)], 3.2, (s, 0, 0)); naht(q, H, "back", [(s * 45, 76), (s * 47, 64), (s * 51, 52)], 3.2, (0, 1, 0))
            pk._limb0(q, [(s * fx, fy + 7, 0, fw, 27), (s * fx, fy + 7, 20, fw, 27), (s * fx, fy + 3, 33, fw * .84, 22)], M["og"], .2, (0, 1, 0))
            for t in (-1.5, -.5, .5, 1.5): e = V((s * fx + t * fw * .5, fy - 18, 0)); zehe(q, e + V((0, 10, 0)), (t * .05, -1, 0), fw * .25, 17, 34 - abs(t), "og_l" if t < 0 else "og", "og_d"); zehe(q, e + V((0, -2, 0)), (t * .05, -1, 0), fw * .19, 21 - 2 * abs(t), 23 - abs(t), "ge_l", "ge")
            for t in (-.5, .5): pk._pillow0(q, (s * fx + t * fw, fy + 33, 13), (fw * .46, 3, 12), M["og_d" if t > 0 else "og"], (0, 1, 0), (0, 0, 1), .18, .9)
            pk._pillow0(q, (s * (fx + fw), fy + 18, 12), (15, 3, 11), M["og_d"], (s, 0, 0), (0, 0, 1), .18, .9)
HT = pk.dicht(((-148, 146, 184, 26), (-136, 142, 196, 36), (-118, 128, 203, 41), (-96, 122, 203, 40), (-80, 128, 196, 34)), 20)
def _head():
    q, d = part("Head", (0, -84, 160), "Body"); pk.ybody(q, HT, wo, n=18, ex=.6, front="wo", back="wo_d")
    # Schnauze
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, (z0 + z1) / 2), (.72, z1), (-.72, z1), (-1, (z0 + z1) / 2))] for y, w, z0, z1 in ((-196, 17, 138, 156), (-182, 22, 136, 162), (-160, 25, 139, 167), (-136, 27, 144, 172))], M["sn"]); pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (.8, z0 + 6), (-.8, z0 + 6))] for y, w, z0 in ((-188, 13, 158), (-160, 16, 164), (-138, 16, 172), (-124, 17, 194), (-100, 16, 201))], M["wo_l"])
    klotz(q, [(-8, 141), (8, 141), (14, 149), (11, 157), (-11, 157), (-14, 149)], -206, -190, "nase"); pk._pillow0(q, (0, -204, 139), (3, 3, 4), M["nase"])
    for s in (1, -1):
        blick(q, s, 24, 166, 10.5, 6.6, 5.5, .8, ("nase", "lv_l", "eye", "dot"), None, pup=None, glanz=False, rand=2.2); balken(q, (s * 9, -166, 171), (s * 42, -118, 193), (s * .5, -.8, .9), 17, 12, "wo_h", 17)
        pk._pillow0(q, (s * 32, -138, 150), (15, 8, 9), M["wo_l"], (s, -.7, 0), (0, 0, 1), .24, .86); pk._pillow0(q, (s * 38, -112, 140), (16, 8, 15), M["wo"], (s, -.2, 0), (0, 0, 1), .24, .86); flamme(q, (s * 34, -126, 156), (s * 54, -100, 163), 7, 7, keys=(("wo", "wo_d"), ("wo_l", "wo"), ("wo_l", "wo"), ("wo_h", "wo_l")))
        reisszahn(q, (s * 16, -189, 138), (s * 16, -186, 114), 5.4, ("tooth", "zahn_d")); reisszahn(q, (s * 20, -168, 140), (s * 20, -168, 126), 4.2, ("tooth", "zahn_d"))
        for x in (3.5, 9): reisszahn(q, (s * x, -193, 138), (s * x, -193, 130), 2.8, ("tooth", "zahn_d"))
        e, _ = part(f"Ear{LR(s)}", (s * 34, -112, 196), "Head"); katzenohr(e, (s * 34, -118, 188), (s * 53, -103, 240), (s * .62, -1, .12), 47, 15, ("wo_d", "wo", "wo_l", "wo_h"), ("og", "og_d"), form=((0, .9), (.3, 1), (.75, .62), (1, .16)), rand=.26)
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((-182, 14, 135, 140), (-150, 20, 136, 144), (-122, 24, 118, 144))], M["mund"])
    j, _ = part("Jaw", (0, -118, 134), "Head"); K = [(-174, 95, 109, 14), (-162, 95, 114, 17), (-144, 104, 122, 20), (-126, 116, 134, 24), (-112, 122, 140, 26)]
    pk.bp.loft(j, [[p3(x * w, y, z) for x, z in ((-.8, z0), (.8, z0), (1, (z0 + z1) / 2), (1, z1), (-1, z1), (-1, (z0 + z1) / 2))] for y, z0, z1, w in K], M["wo_l"]); pk.bp.loft(j, [[p3(x * w * .84, y, z1 + e) for x, e in ((-1, -3), (1, -3), (1, 1.5), (-1, 1.5))] for y, z0, z1, w in K], M["mund_d"]); pk.bp.loft(j, [[p3(x * w, y, z + f) for x, f in ((-1, 0), (1, 0), (.8, 5), (-.8, 5))] for y, z, w in ((-168, 109, 8), (-156, 115, 11), (-138, 124, 13), (-122, 136, 13))], M["zu"])
    for s in (1, -1):
        reisszahn(j, (s * 12, -170, 108), (s * 12, -171, 127), 5, ("tooth", "zahn_d")); reisszahn(j, (s * 16, -154, 116), (s * 16, -155, 128), 3.8, ("tooth", "zahn_d"))
        reisszahn(j, (s * 4, -173, 107), (s * 4, -173, 114), 2.8, ("tooth", "zahn_d"))
def _maehne():
    q, d = part("Maehne", (0, -80, 152), "Head"); Z0 = 151
    def lage(n, a0, r0, y0, rx, ro, ru, yt, w, keys, th, seed=0):
        rnd = random.Random(seed)
        for i in range(n):
            for s in (1, -1):
                a = math.radians(a0 + (180 - 2 * 0) * 0 + (i + .5) * 180 / n - 90); ca, sa = math.cos(a), math.sin(a); R = (ro if sa > 0 else ru); k = rnd.uniform(.985, 1.015) * (.86 if .7 < sa < .93 else 1); T = V((s * ca * rx * k, yt(sa), Z0 + sa * R * k)); A = V((s * ca * r0, y0 + max(0, -sa) * -8, Z0 + sa * r0 * 1.05))
                N = V((s * ca, -.85, sa)); u = (T - A).normalized(); flamme(q, A, T, w * (.9 if abs(sa) > .9 else 1), th, ref=tuple(u.cross(N)), waist=.46, keys=keys, voll=.76)
    red = lambda sa: 4 - 42 * max(0, sa) ** 1.4 - 78 * max(0, -sa) ** 1.2; ora = lambda sa: -12 - 44 * max(0, sa) ** 1.4 - 78 * max(0, -sa) ** 1.2; gel = lambda sa: -38 - 34 * max(0, sa) - 70 * max(0, -sa)
    lage(8, 0, 38, -66, 96, 108, 88, red, 18.5, ROT, 8, 1); lage(8, 11, 38, -78, 76, 98, 68, ora, 18, ORA, 8, 2); lage(7, 0, 36, -92, 72, 84, 56, gel, 18, GEL, 8, 3)
    # Schopf: grosse Flammen in der Mitte, Brustspitze
    flamme(q, (0, -88, 186), (0, Y(-60), 270), 19, 13, waist=.42, keys=ORA); flamme(q, (0, -112, 190), (0, Y(-106), 247), 14, 9, waist=.4, keys=GEL); flamme(q, (0, -62, 180), (0, Y(-32), 268), 17, 13, keys=ROT)
    for s in (1, -1): flamme(q, (s * 14, -108, 190), (s * 25, Y(-108, s * 0), 236), 9, 8, keys=GEL); flamme(q, (s * 16, -92, 188), (s * 30, Y(-84), 254), 11, 9, keys=ORA)
    flamme(q, (0, -106, 118), (0, -100, 56), 17, 10, keys=ORA)
    for s in (1, -1): flamme(q, (s * 14, -98, 118), (s * 23, -88, 76), 12, 9, keys=ROT)
    # Nackenflammen von hinten (Blick auf den Ruecken)
    for u, z, u1, z1, w, k in ((-52, 178, -6, 232, 17, ORA), (-44, 164, 6, 186, 17, ORA), (-60, 188, -28, 215, 14, GEL)):
        flamme(q, (0, Y(u), z), (0, Y(u1), z1), w, 11, keys=k)
        for s in (1, -1): flamme(q, (s * 20, Y(u), z - 6), (s * 34, Y(u1) - 4, z1 - 10), w * .85, 10, keys=k if w > 14 else ROT)
def _tail():
    q, d = part("Tail", (0, 104, 140), "Body"); pk._limb0(q, [(0, 98, 138, 17, 15), (0, 116, 146, 15, 14), (0, 134, 160, 11, 11)], M["ro_l"], .28)
    for x, u, z, x1, u1, z1, w, dd, k in ((24, 112, 136, 36, 150, 107, 12, 14, ROT), (22, 118, 142, 46, 188, 160, 13, 16, ROT), (20, 122, 150, 40, 194, 206, 13, 16, ROT), (17, 104, 146, 34, 96, 186, 10, 11, ROT), (17, 112, 150, 28, 107, 208, 11, 13, ROT), (13, 122, 148, 28, 180, 196, 13, 15, ORA), (12, 128, 160, 24, 170, 247, 13, 17, ORA), (13, 112, 145, 20, 130, 186, 12, 13, ORA), (10, 118, 158, 14, 119, 232, 11, 13, ORA), (8, 132, 160, 12, 156, 234, 11, 14, GEL)):
        for s in (1, -1): flamme(q, (s * x * .7, Y(u), z), (s * x1, Y(u1), z1), w, dd, keys=k, waist=.45)
    flamme(q, (0, Y(140), 165), (0, Y(130), 270), 15, 21, waist=.48, keys=GEL, bow=-9); flamme(q, (0, Y(122), 138), (0, Y(176), 122), 13, 14, keys=ROT); flamme(q, (0, Y(140), 160), (0, Y(186), 222), 14, 16, keys=ORA)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("maehne", _maehne), ("tail", _tail)]
pk.main("Feuerwolf", "feuerwolf", 0, COL, FUR, STEPS, HERE, light=1.5, glow=GLUT, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(keep=[("Head", .7), ("Jaw", .7), ("Ear", .7)], mix=float(os.environ.get('MIX', .5)), sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 2))), shots=[((0, -150, 150), 0, 5, 150), ((0, -140, 155), 70, 5, 200), ((0, -40, 150), 80, 20, 260), ((0, 140, 180), 90, 10, 220)])
