"""Nebelschlange - Bubble-Safari-Pet (Sumpf, Mythisch) nach Konzepte/ansichten-sumpf-selten.webp Zeile 3. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(te="#2C7488", te_l="#3E94A0", te_d="#235A6E", nv="#35507A", nv_d="#2A3E5E", nv_l="#48648A", sage="#8FAE9C", sage_l="#A8C2AC", sage_d="#6A8C82", cre="#D8D6B6", cre_l="#E8E6C8", cre_d="#BCBE9E", mo="#8CB01C", mo_l="#A8CA2C", mo_d="#6A8E1C", glo="#5CF0FF", mouth="#16264A", mouth2="#2A3C66", lil="#5C5C84",
           pad="#5A9222", pad_l="#6CA62C", pad_d="#4A7C1E", lot="#F284AE", lot_l="#FBB4CE", lot_d="#D8608E", yolk="#FFD21E", fang="#7CF4F4", fang_d="#48D0DC")
FUR = ("te", "te_l", "te_d", "nv", "nv_d"); ob = pk.ton(("te", 4), ("te_l", 3), ("te_d", 2), ("nv", 4), ("nv_d", 2), ("nv_l", 2), ("lil", 1)); un = pk.ton(("sage", 4), ("sage_l", 2), ("sage_d", 3)); FL = V((0, -1, 0))
def wuerfel(q, P_, seed=1):
    """Mooswuerfel-Haufen auf einer Flaeche: (view, u, z, [ (du, dz, g) ])."""
    rnd = random.Random(seed)
    for v, u, z, L in P_:
        for du, dz, g in L:
            r = pk.auf(q, v, u + du, z + dz)
            if r: pk.pillow(q, V(r[0]) + V(r[1]) * 2, (g / 2, 6, g / 2), M[("mo", "mo_l", "mo_d")[rnd.randrange(3)]], r[1], (0, 0, 1) if abs(r[1][2]) < .8 else (0, 1, 0), .1, .95)
def ring_(q, rx, ry, z, rw, rh, n, seed, a0=0, a1=360, mat=None, step=9):
    """Liegender Koerperring aus grossen Bloecken."""
    R = []
    for a in range(a0, a1 + 1, step):
        t = math.radians(a); c = V((math.cos(t) * rx, math.sin(t) * ry, z(a))); o = V((math.cos(t) * ry, math.sin(t) * rx, 0)).normalized(); f = 1 if a1 - a0 >= 360 else min(1, (a1 - a) / 60 + .3)
        R.append([p3(*(c + o * (pk.sg(math.cos(b), .7) * rw * f) + V((0, 0, pk.sg(math.sin(b), .7) * rh * f)))) for b in [2 * math.pi * (k + .5) / n for k in range(n)]])
    pk.skin(q, R, mat, seed=seed, wide=(1, 2, 2), relief=4.5)
def _body():
    q, d = part("Body", (0, 0, 40))
    mat = lambda i, j: un(i, j) if math.sin(math.radians(pk.ang(j, 14))) < -.25 and not (j % 7 == i % 5 and i % 3 == 0) else ob(i, j)
    ring_(q, 113, 135, lambda a: 45, 45, 44, 14, 3, 0, 360, mat); ring_(q, 88, 106, lambda a: 60 + 14 * math.sin(math.radians(a)), 30, 24, 14, 5, 0, 360, ob)
    pk.pillow(q, (0, 0, 30), (80, 26, 98), M["nv_d"], (0, 0, 1), (0, 1, 0), .4, .9)
    T3 = [(0, 0, 18), (14, 8, 16), (-13, -6, 14), (4, -17, 17)]; K = [(0, 0, 17), (-15, -2, 15), (15, 2, 14), (0, 16, 15), (0, -17, 16)]
    wuerfel(q, [("front", -100, 62, T3), ("front", -44, 62, [(0, 0, 17), (15, 1, 16), (-8, -8, 12)]), ("front", 14, 38, K), ("front", 114, 64, T3 + [(16, -18, 15)]), ("left", -76, 40, K), ("left", 44, 58, T3 + [(-16, 4, 15), (12, -30, 16)]), ("left", -118, 64, [(0, 0, 18), (16, 0, 16), (-16, -3, 14)]), ("left", 112, 72, T3), ("right", -60, 50, T3), ("right", 50, 44, K), ("right", 0, 66, T3), ("back", -60, 50, K), ("back", 40, 60, T3), ("back", 100, 44, K),
                ("top", -130, 40, [(0, 0, 20), (16, 6, 18), (2, 18, 16)]), ("top", 128, -30, [(0, 0, 20), (-4, 18, 18), (6, 34, 16)]), ("top", -84, 100, [(0, 0, 22), (18, 0, 20), (-16, -8, 18)]), ("top", 60, -120, [(0, 0, 18), (-18, 4, 18)]), ("top", 118, 60, [(0, 0, 18), (6, 16, 16)]), ("top", -100, -90, [(0, 0, 18), (14, -10, 16)])], 4)
    for x, y, z in ((-88, 88, 112), (-74, 92, 116), (-100, 96, 108)): pk.quader(q, x - 9, x + 9, y - 9, y + 9, 100, z + 10, "mo" if x < -80 else "mo_l")
    s, _ = part("Seerose", (84, 100, 106), "Body"); pk.seeblatt(s, (80, 100, 114), 50, 9, 11); pk.seeblatt(s, (80, 100, 120), 43, 5, 9, ("pad_l", "pad")); pk.seerose(s, (80, 100, 121), 30)
C = [(0, -18, 66, 33, 33), (0, -4, 92, 33, 32), (0, 14, 120, 33, 31), (0, 28, 150, 34, 31), (0, 34, 180, 46, 32), (0, 27, 210, 64, 34), (0, 4, 236, 74, 36), (0, -30, 248, 66, 33), (0, -66, 246, 54, 30), (0, -92, 240, 46, 27)]
def _neck():
    q, d = part("Neck", (0, -10, 70), "Body"); pk.tube(q, C, ob, 20, .72, 6)
    for k in range(17):                                                          # Bauchschilde auf der Innenseite der Biegung
        t = k * .5 + .15; c, sd, up, tg, (rs, ru) = pk._tframe(C, t); inn = V((0, tg.z, -tg.y)) * -1; inn = inn if inn.dot(V((0, -1, -.3 if t > 4 else 0))) > 0 else -inn
        w = rs * (.8 if t < 4 else .86); pk.pillow(q, c + inn * (ru - 1), (w, 7.5, 9.6), M[("cre", "cre_l", "cre_d")[k % 3] if t < 5 else ("cre", "sage_l")[k % 2]], tuple(inn), tuple(tg), .14, .92)
        for s in (1, -1): pk.pillow(q, c + inn * (ru * .62) + sd * (s * rs * .84), (7, 8, 9), M[("sage_l", "cre_d", "sage")[k % 3]], tuple((inn + sd * s * .9).normalized()), tuple(tg), .14, .92)
    wuerfel(q, [("top", 0, 20, [(0, 0, 20), (-24, 4, 16), (22, 6, 16)]), ("top", 0, -46, [(0, 0, 26), (20, -4, 16), (-20, 2, 16)]), ("top", 46, -10, [(0, 0, 18), (12, 12, 16)]), ("top", -46, -8, [(0, 0, 18), (-12, 14, 16)]), ("left", -30, 246, [(0, 6, 17), (6, -14, 15), (14, -28, 15)]), ("right", -30, 246, [(0, 6, 17), (6, -14, 15), (14, -28, 15)]), ("back", 0, 236, [(0, 0, 18), (18, -12, 16)]), ("back", -14, 200, [(0, 0, 18), (-16, 10, 15)]), ("back", 22, 166, [(0, 0, 16)]), ("back", -8, 130, [(0, 0, 16), (14, 10, 14)])], 7)
    for x, y, h in ((22, 6, 14), (-22, 8, 14), (6, 30, 12), (26, -54, 12), (-26, -56, 12)): z = pk.auf(q, "top", x, y)[0][2]; pk.quader(q, x - 8, x + 8, y - 8, y + 8, z - 5, z + h * .8, "mo_l")
UT = pk.dicht(((-178, 200, 222, 24), (-166, 198, 234, 32), (-140, 200, 248, 42), (-112, 202, 258, 50), (-86, 206, 266, 54), (-64, 212, 268, 52)), 13)
def _head():
    q, d = part("Head", (0, -70, 238), "Neck"); pk.ybody(q, UT, lambda i, j: M["mouth"] if math.sin(math.radians(pk.ang(j, 20))) < -.8 else ob(i, j), n=20, ex=.5, front="te", back="te_d")
    pk.quader(q, -22, 22, -182, -166, 199, 212, "sage"); pk.quader(q, -24, 24, -181, -150, 210, 226, "te_d"); pk.quader(q, -14, 14, -174, -140, 224, 240, "lil"); pk.quader(q, -17, 17, -160, -112, 238, 252, "nv"); pk.quader(q, -12, 12, -128, -76, 254, 268, "te_l")
    for s in (1, -1):
        pk.quader(q, s * 20, s * 33, -176, -150, 201, 216, "te"); pk.quader(q, s * 14, s * 26, -166, -148, 234, 246, "nv_l")
        A = [(-1, 214, 226), (1, 226, 244)]                                       # Augenschlitze: Front + Seite, leuchtend
        F = [p3(s * x, y, z) for x, y, z in ((24, -161, 217), (43, -136, 229), (43, -136, 243), (24, -161, 226))]; o = V((s * .55, -.8, 0)) * .05; pk.bp.hexa(q, [p - o for p in F], [p + o for p in F], M["mouth"]); F2 = [p3(s * x, y, z) for x, y, z in ((26, -160, 219), (42, -138, 230), (42, -138, 241), (26, -160, 226))]; pk.bp.hexa(q, F2, [p + o * 1.7 for p in F2], M["glo"])
        G = [p3(s * x, y, z) for x, y, z in ((41, -142, 219), (52, -102, 231), (52, -102, 245), (41, -142, 231))]; o = V((s, -.25, 0)) * .05; pk.bp.hexa(q, [p - o for p in G], [p + o for p in G], M["mouth"]); G2 = [p3(s * x, y, z) for x, y, z in ((42, -139, 221), (52, -104, 232), (52, -104, 243), (42, -139, 230))]; pk.bp.hexa(q, G2, [p + o * 1.6 for p in G2], M["glo"])
        B = [(s * 12, -166, 234), (s * 50, -140, 250), (s * 50, -138, 262), (s * 12, -160, 246)]; pk.bp.hexa(q, [p3(x, y - 4, z) for x, y, z in B], [p3(x * 1.05, y + 38, z + 6) for x, y, z in B], M["te_l"])
        pk.quader(q, s * 46, s * 62, -112, -72, 212, 232, "te"); pk.quader(q, s * 44, s * 58, -106, -66, 240, 258, "nv_l"); pk.quader(q, s * 50, s * 66, -92, -56, 200, 216, "cre_d")
        pk.zahn(q, (s * 16, -164, 202), (s * 15, -160, 180), 6.5, "fang"); pk.zahn(q, (s * 22, -146, 202), (s * 21, -143, 186), 5, "fang_d")
    wuerfel(q, [("top", 0, -80, [(0, 0, 24), (18, -4, 15)]), ("top", 34, -96, [(0, 0, 16), (6, 16, 16)]), ("top", -34, -92, [(0, 0, 16), (-6, 16, 16)])], 5)
    j, dj = part("Jaw", (0, -84, 204), "Head"); pk.pillow(q, (0, -96, 196), (40, 16, 18), M["mouth"], ch=.2)
    T = [(0, -78, 196, 46, 9), (0, -100, 186, 40, 8), (0, -122, 170, 33, 7), (0, -138, 158, 27, 6.5), (0, -156, 154, 23, 6)]
    for a, b, k in zip(T, T[1:], ("cre_d", "sage_l", "sage", "sage_l")): pk.limb(j, [a, b], M[k], .15, (0, 0, 1))
    pk.limb(j, [(0, -84, 200, 36, 6), (0, -118, 180, 27, 5), (0, -146, 162, 18, 3)], M["mouth2"], .15, (0, 0, 1)); pk.quader(j, -12, 12, -154, -130, 158, 164, "fang_d")
    for s in (1, -1):
        for (a, b), k in zip((((s * 44, -80, 206, 6, 10), (s * 38, -106, 192, 6, 10)), ((s * 38, -104, 193, 5.5, 9), (s * 29, -130, 172, 5.5, 9)), ((s * 29, -128, 173, 5, 7), (s * 21, -152, 161, 5, 6))), ("cre", "sage_l", "cre_d")): pk.limb(j, [a, b], M[k], .15, (0, 0, 1))
        pk.zahn(j, (s * 17, -152, 160), (s * 16, -157, 178), 5.5, "fang"); pk.zahn(j, (s * 21, -136, 164), (s * 20, -139, 178), 4.6, "fang_d"); pk.zahn(j, (s * 14, -146, 152), (s * 13, -148, 138), 4.6, "fang"); pk.zahn(j, (s * 19, -134, 152), (s * 18, -134, 140), 4, "fang_d")
STEPS = [("body", _body), ("neck", _neck), ("head", _head)]
pk.main("Nebelschlange", "nebelschlange", 0, COL, FUR, STEPS, HERE, light=1.1, glow={"glo": .9, "fang": .5}, passform=dict(sym=False), shots=[((0, -130, 215), 30, 8, 180), ((0, -20, 60), 40, 20, 380)])
