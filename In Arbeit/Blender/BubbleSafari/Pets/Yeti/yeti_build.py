"""Yeti - Bubble-Safari-Pet (Schnee, Mythisch) nach Konzepte/ansichten-schnee-selten.webp Zeile 3. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(fur="#DADEF4", fur_l="#F2F4FD", fur_d="#B4BCE4", fur_m="#92A0D6", bl="#6C7FC8", bl_l="#8C9DD8", bl_d="#4E60A8", bl_k="#33407C", face="#6376BE", face_l="#7F92D4", face_d="#465494", rimm="#1C2248", glo="#48D8FF", shine="#FFFFFF", mouth="#2A1430", tongue="#DC5468", tongue2="#B83C54", tooth="#FFF4E2",
           cy_l="#9CF2FF", cy="#2EC4FA", cy_d="#1880E8", nose="#1E2348")
FUR = ("fur", "fur_l", "fur_d", "fur_m"); fur = pk.ton(("fur", 4), ("fur_l", 4), ("fur_d", 2)); bl = pk.ton(("bl", 5), ("bl_l", 3), ("bl_d", 2)); mi = pk.ton(("fur_d", 4), ("fur_m", 3), ("fur", 2)); KR = ("cy_l", "cy", "cy_d", "cy"); G_ = lambda: [M[k] for k in KR]
def kri(q, p, d, h, r, w=.42, out=0):
    p = tuple(V(p) + V(d).normalized() * out); pk.bp.gem(q, p3(*p), V(d), r / 100, h / 100, G_(), waist=w)
BT = pk.dicht(((84, -14, 86, 34), (102, -30, 108, 60), (122, -38, 122, 70), (150, -52, 128, 78), (178, -62, 124, 88), (206, -66, 108, 92), (236, -64, 92, 90), (262, -56, 72, 78), (284, -40, 48, 56), (296, -20, 28, 30)), 14)
def zottel(q, view, rows, keys, L, w, seed=1, flow=(0, 0, -1), lift=9, tip=.08, th=6):
    """Reihen langer Fellzotteln, unten zuerst; stehen an der Spitze ab (gezackter Umriss)."""
    rnd = random.Random(seed); P_ = []
    for ri, (z, a, b, c) in enumerate(rows):
        for k in range(c):
            r = pk.auf(q, view, a + (b - a) * (k + .5 + rnd.uniform(-.15, .15)) / c, z + rnd.uniform(-3, 3))
            if r: P_.append(r)
    for p, n in P_:
        n = V(n); f = V(flow) - n * V(flow).dot(n); f = f.normalized() if f.length > .05 else V((0, 0, -1)); Lb = L * rnd.uniform(.85, 1.2); k = keys[rnd.randrange(len(keys))]
        pk.feder(q, V(p) - f * 3, V(p) + f * Lb + n * lift, n, w * rnd.uniform(.88, 1.12), (k, k if rnd.random() < .5 else keys[(keys.index(k) + 1) % len(keys)]), th, tip)
def _body():
    q, d = part("Body", (0, 20, 140))
    def mat(i, j): a = pk.ang(j, 26); z = BT[i][0]; return bl(i, j) if math.sin(math.radians(a)) < -.3 and z < 200 else mi(i, j) if z < 150 else bl(i, j)
    pk.zbody(q, BT, mat, n=26, ex=.8, seed=2, top="fur", bottom="bl_d")
    for v, s in (("left", 1), ("right", -1)): zottel(q, v, [(126, 70, 118, 3), (150, 50, 122, 3), (174, 20, 120, 4), (198, 10, 114, 4), (222, -6, 100, 4), (246, -20, 80, 4), (268, -20, 62, 4)], ("fur", "fur_l", "fur_l", "fur_d"), 39, 32, 3, (0, .55, -1))
    zottel(q, "back", [(120, -56, 56, 4), (144, -66, 66, 5), (168, -76, 76, 6), (192, -84, 84, 6), (216, -84, 84, 6), (240, -78, 78, 5), (264, -62, 62, 5)], ("fur", "fur_l", "fur_l", "fur_d"), 40, 32, 4, (0, .3, -1))
    zottel(q, "top", [(y, -52, 52, 4) for y in (46, 24, 2, -20)], ("fur", "fur_l", "fur_l"), 38, 30, 5, (0, 1, .1))
    for s in (1, -1):
        for p, d_, h, r in (((s * 44, -6, 282), (s * .3, .3, 1), 38, 14), ((s * 70, -20, 262), (s * .75, .25, .55), 40, 14), ((s * 64, -34, 246), (s * .7, -.35, .15), 38, 15), ((s * 72, -40, 224), (s * .5, -.7, -.2), 24, 12), ((s * 52, -56, 186), (s * .1, -.6, .4), 20, 8), ((s * 26, 20, 282), (s * .3, .5, 1), 24, 9), ((s * 58, 30, 268), (s * .6, .5, .7), 26, 10)): kri(q, p, d_, h * 1.1, r * 1.15, out=12)
    for y, z, h, r, dy in ((-26, 290, 40, 16, .55), (24, 286, 44, 17, .75), (70, 254, 48, 16, .8), (-4, 288, 22, 9, .3), (50, 268, 22, 9, .8)): kri(q, (0, y, z), (0, dy, 1), h * 1.1, r * 1.1, out=9)
def _legs():
    for s in (1, -1):
        q, d = part(f"Leg{'L' if s > 0 else 'R'}", (s * 50, 60, 120), "Body"); dy = 0 if s > 0 else -88
        T_ = ((14, 52, 150, 38, s * 58), (34, 66, 152, 35, s * 58), (60, 66, 148, 32, s * 54), (90, 58, 132, 34, s * 52), (118, 40, 120, 34, s * 48), (140, 30, 100, 26, s * 42)); T_ = tuple((z, a + dy * k, b + dy * k, r, x) for (z, a, b, r, x), k in zip(T_, (1, 1, .95, .7, .35, .1)))
        pk.zbody(q, pk.dicht(T_, 14), lambda i, j: mi(i, j) if i > 1 else bl(i, j), n=18, ex=.7, seed=5 + s, top="fur_d")
        for v, a, b in (("front", s * 24, s * 88), ("left" if s > 0 else "right", 66 + dy, 146 + dy), ("back", s * 24, s * 88)): zottel(q, v, [(44, a, b, 5), (66, a, b, 5), (86, a, b, 4)] if v != "front" else [(44, a, b, 5)], ("fur_d", "fur_m", "fur"), 21, 18, 6, lift=5, tip=.15); 
        zottel(q, "front", [(60, s * 26, s * 80, 4), (78, s * 26, s * 80, 4), (96, s * 26, s * 78, 4)], ("fur_d", "fur_m"), 19, 18, 7, lift=2, tip=.5)
        pk.pillow(q, (s * 60, 104 + dy, 16), (40, 48, 17), M["bl_d"], ch=.25)
        for k in range(3): x = s * 60 + (k - 1) * 27; pk.limb(q, [(x, 76 + dy, 17, 12, 16), (x, 54 + dy, 15, 11.5, 14)], M["bl_k"], .22, (0, 0, 1)); pk.limb(q, [(x, 62 + dy, 13, 10, 12.5), (x, 46 + dy, 12, 9, 10.5), (x, 41 + dy, 9, 7.5, 7)], lambda j: M[("cy", "cy_l", "cy", "cy_d")[j % 4]], .22, (0, 0, 1))
def _arms():
    for s in (1, -1):
        dy = 0 if s > 0 else -58; q, d = part(f"Arm{'L' if s > 0 else 'R'}", (s * 90, -4, 226), "Body"); v = "left" if s > 0 else "right"
        C = [(s * 78, 2, 256, 44, 44), (s * 104, 8, 226, 42, 44), (s * 124, 22 + dy * .3, 188, 42, 44), (s * 142, 14 + dy * .7, 150, 42, 44), (s * 148, 0 + dy, 116, 38, 40), (s * 150, -20 + dy, 88, 32, 34)]
        pk.tube(q, C, lambda i, j: bl(i, j), 18, .78, 4 + s, cap1="bl_d")
        for v2, us in (("front", (s * 62, s * 184)), (v, (-62, 70)), ("back", (s * 62, s * 184))):
            rows = [(z, *us, 5) for z in (134, 156, 178, 216, 238, 258)]; zottel(q, v2, rows, ("fur", "fur_l", "fur_l", "fur_d"), 40, 34, 8, (s * .12, -.18 if v2 == v else 0, -1), 10)
        kri(q, (s * 180, 18 + dy * .6, 138), (s * .22, .05, 1), 38, 15, .35, 5); kri(q, (s * 180, 18 + dy * .6, 142), (s * -.02, -.05, -1), 30, 14, .3, 5)
        h, _ = part(f"Hand{'L' if s > 0 else 'R'}", (s * 150, -14 + dy, 96), f"Arm{'L' if s > 0 else 'R'}"); pk.pillow(h, (s * 148, -22 + dy, 86), (34, 26, 24), M["bl"], (0, -1, -.5), ch=.3); pk.pillow(h, (s * 148, -34 + dy, 98), (30, 16, 14), M["bl_l"], (0, -1, .4), ch=.3)
        for x, y, z, x1, y1, z1, r, L in ((132, -36, 84, 126, -58, 52, 10, 66), (154, -40, 74, 158, -56, 42, 10.5, 64), (172, -22, 70, 178, -30, 40, 10, 58), (110, -28, 84, 102, -48, 64, 8.5, 40)):       # Finger + Eiskrallen
            a, b = V((s * x, y + dy, z)), V((s * x1, y1 + dy, z1)); pk.limb(h, [(*a, r + 2.5), (*a.lerp(b, .5), r + 1.5), (*a.lerp(b, .85), r)], M["bl_d"], .25); dd = (b - a).normalized() + V((0, .25, -.55)); kri(h, tuple(a.lerp(b, .35) + V((0, -6, 3))), tuple(dd), L * 1.08, r + 4.5, .3)
HT = pk.dicht(((-126, 196, 262, 34), (-116, 186, 276, 44), (-96, 182, 292, 54), (-72, 188, 298, 56), (-48, 204, 296, 48), (-36, 216, 284, 36)), 13)
def _head():
    q, d = part("Head", (0, -58, 236), "Body"); pk.ybody(q, HT, fur, n=22, ex=.75, front="face", back="fur")
    # Fellkranz strahlenfoermig ums Gesicht, 4 Lagen
    rnd = random.Random(5)
    for li, (y, rx, rz, L, c) in enumerate(((-64, 54, 50, 40, 22), (-86, 50, 46, 38, 22), (-104, 46, 42, 32, 20), (-114, 40, 38, 24, 18))):
        for k in range(c):
            a = 2 * math.pi * (k + .5 * (li % 2)) / c; cx, sz = math.cos(a), math.sin(a); LL = L * (1.45 if sz < -.6 else 1.1 if sz > .7 else 1) * rnd.uniform(.88, 1.12); p = V((cx * rx, y, 238 + sz * rz)); f = V((cx * .9, .55 if sz > -.4 else .12, sz * .9 - (.25 if abs(cx) > .5 else 0))).normalized()
            kk = ("fur_l", "fur", "fur_l", "fur_d")[rnd.randrange(4)]; pk.feder(q, p - f * 6, p + f * LL, V((cx * .5, -1, sz * .5)), 21, (kk, "fur_l" if li > 1 else kk), 7, .08)
    for x in (-16, 0, 16): pk.feder(q, (x, -132, 262), (x * 1.7, -112, 304 - abs(x) * .4), (0, -1, .4), 19, ("fur_l", "fur"), 7, .08)
    # Gesicht
    pk.pillow(q, (0, -130, 244), (38, 12, 17), M["face"], ch=.3); pk.pillow(q, (0, -140, 234), (24, 14, 12), M["face"], ch=.3); pk.pillow(q, (0, -152, 238), (14, 9, 9), M["face_l"], (0, -1, .3), ch=.35); pk.pillow(q, (0, -160, 235), (13, 5, 6), M["face_l"], ch=.35)
    pk.pillow(q, (0, -146, 224), (24, 12, 5.5), M["face_d"], ch=.3)
    for s in (1, -1):
        pk.pillow(q, (s * 6, -164.5, 234.5), (3.4, 1.6, 2.6), M["nose"], (s * .3, -1, 0), ch=.3); pk.pillow(q, (s * 34, -128, 226), (12, 12, 18), M["face"], (s * .5, -1, 0), ch=.3)
        n = (s * .55, -1, 0); pk.pillow(q, (s * 22, -143, 246), (13, 4, 6.5), M["rimm"], n, (s * -.35, 0, 1), .3); pk.pillow(q, (s * 22, -146, 245.5), (8.5, 3, 4.2), M["glo"], n, (s * -.35, 0, 1), .35); pk.pillow(q, (s * 21, -148.6, 246), (3.4, 1, 2.2), M["shine"], n, (s * -.35, 0, 1), .35)
        pk.bp.hexa(q, [p3(s * 3, -146, 249), p3(s * 40, -122, 258), p3(s * 39, -122, 271), p3(s * 3, -146, 260)], [p3(s * 3, -157, 249), p3(s * 42, -136, 259), p3(s * 40, -134, 269), p3(s * 3, -156, 258)], M["face_l"])
    pk.pillow(q, (0, -136, 212), (24, 12, 13), M["mouth"], ch=.2)
    j, dj = part("Jaw", (0, -112, 210), "Head"); pk.limb(j, [(0, -112, 200, 29, 9), (0, -134, 195, 26, 7), (0, -154, 193, 21, 6)], M["face"], .25, (0, 0, 1)); pk.pillow(j, (0, -138, 202), (19, 16, 4), M["tongue2"], ch=.3); pk.pillow(j, (0, -142, 205), (13, 13, 4), M["tongue"], (0, -1, -.1), ch=.4)
    for s in (1, -1):
        pk.limb(j, [(s * 25, -116, 214, 4, 12), (s * 23, -138, 204, 4, 8), (s * 19, -152, 199, 4, 5)], M["face_d"], .2, (0, 0, 1)); pk.zahn(j, (s * 16, -152, 197), (s * 16, -155, 209), 4.2); pk.zahn(q, (s * 15, -156, 221), (s * 15, -155, 206), 4.6)
        for x in (3.5, 9): pk.pillow(q, (s * x, -157, 219), (2.5, 2, 3.4), M["tooth"], ch=.15); pk.pillow(j, (s * x, -154, 199), (2.5, 2, 3), M["tooth"], ch=.15)
        pk.pillow(q, (s * 20, -142, 218), (2, 6, 3.5), M["tooth"], ch=.15)
    for k in range(5): x = (k - 2) * 10; pk.feder(j, (x, -140 + abs(x) * .3, 192), (x * .7, -128 + abs(x) * .3, 160 + abs(x) * .6), (0, -1, -.1), 16, ("fur_l", "fur"), 7, .08)
    kri(q, (0, -98, 288), (0, .5, 1), 36, 13); kri(q, (16, -94, 286), (.4, .4, 1), 22, 8); kri(q, (-16, -94, 286), (-.4, .4, 1), 22, 8)
STEPS = [("body", _body), ("legs", _legs), ("arms", _arms), ("head", _head)]
pk.main("Yeti", "yeti", 0, COL, FUR, STEPS, HERE, light=1.3, glow={"cy": .45, "glo": .8}, passform=True, shots=[((0, -130, 235), 20, 6, 150), ((150, -20, 90), 60, 6, 170)])
