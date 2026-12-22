"""Irrlicht-Reiher - Bubble-Safari-Pet (Sumpf, Legendaer) nach Konzepte/ansichten-sumpf-selten.webp Zeile 2. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(ind="#47508E", ind_d="#363E70", ind_l="#5C66A4", bl="#3A5A8C", bl_l="#5474AE", tea="#2E8AA0", cy="#3CC4CC", cy_l="#6EE6E2", cy_d="#2A98A8", min="#86CEB4", min_l="#A8E2C8", lav="#9A84B8", lav_l="#B6A2CC", lav_d="#7C689E", cre="#EDE2D8", cre2="#DACBC6", cre3="#F8F0E6", grl="#B2A6B4", dark="#30465A", dark2="#40586A", leg="#42484F", leg_l="#565E66", org="#F2A01C", org_d="#C4761A", org_l="#FFC040", yel="#FFD81A", eye="#141414")
FUR = ("bl", "ind", "dark", "lav"); du = pk.ton(("dark", 3), ("dark2", 2), ("bl", 2)); la = pk.ton(("lav", 4), ("lav_l", 2), ("lav_d", 2)); cr = pk.ton(("cre", 4), ("cre2", 2), ("cre3", 2))
BT = pk.dicht(((80, -4, 24, 14), (95, -22, 42, 24), (115, -38, 54, 31), (140, -50, 46, 34), (160, -52, 32, 32), (178, -47, 12, 24)), 11)
def _body():
    q, d = part("Body", (0, 5, 110)); pk.zbody(q, BT, lambda i, j: la(i, j) if i > 5 else du(i, j), n=18, ex=.75, top="lav", bottom="dark")
    K = ("cre", "cre3", "cre2", "cre")
    for ri, (z, hw, c) in enumerate(((112, 9, 3), (120, 15, 4), (128, 19, 5), (136, 22, 6), (144, 23, 6), (152, 23, 6), (160, 22, 6), (168, 19, 5), (176, 15, 4), (184, 12, 3))):
        for k in range(c):
            x = -hw + 2 * hw * k / (c - 1); r = pk.auf(q, "front", x, z)
            if r: a = r[0]; L = 26 if ri < 3 else 21; pk.feder(q, V(a) + V((0, 1, 3)), (x * 1.08, a[1] + (9 if ri < 2 else 1) - 3, z - L), (x * .02, -1, 0), 11, (K[(k + ri) % 4] if ri > 0 and abs(x) < 20 else "grl",) if ri < 7 else (("lav_l", "cre2")[k % 2],), 5, .3)
    for s in (1, -1):
        for k, (y, z) in enumerate(((-40, 128), (-34, 116), (-24, 108), (-44, 142), (-46, 156), (-40, 168), (-30, 122))):
            r = pk.auf(q, "left" if s > 0 else "right", y, z)
            if r: pk.feder(q, r[0], (r[0][0] - s * 1, y + 8, z - 22), (s, -.5, 0), 11, (("cre2", "grl", "cre")[k % 3] if z < 160 else "lav_l",), 5, .3)
    pk.schuppen(q, "back", [(92, -16, 16, 3), (108, -22, 22, 4), (126, -26, 26, 4), (144, -26, 26, 4), (160, -22, 22, 4)], ("bl", "ind", "dark2", "bl_l"), 24, 14, 5, flow=(0, .4, -1))
    pk.tube(q, [(0, -28, 170, 21, 23), (0, -26, 186, 17.5, 17), (0, -16, 200, 15.5, 14), (0, -6, 214, 16, 15)], la, 12, .75, 3)
    pk.schuppen(q, "back", [(188, -10, 10, 2), (200, -10, 10, 2), (210, -10, 10, 2)], ("lav_d", "dark2", "bl"), 17, 12, 4)
def _legs():
    for s in (1, -1):
        q, d = part(f"Leg{'L' if s > 0 else 'R'}", (s * 13, 10, 84), "Body"); dy = 13 if s > 0 else 0; x = s * 13.5
        pk.limb(q, [(x, 8 + dy * .6, 92, 7, 8), (x, 9 + dy, 78, 5.5, 6)], M["dark"], .25); pk.limb(q, [(x, 8 + dy, 80, 4.5, 4.8), (x, 14 + dy, 63, 4.6, 5)], M["leg"], .25); pk.pillow(q, (x, 14 + dy, 62), (5.8, 6, 5), M["leg_l"], ch=.3); pk.limb(q, [(x, 14 + dy, 62, 4.6, 5), (x, 8 + dy, 38, 4.3, 4.6), (x, 1 + dy, 14, 4.6, 5)], M["leg"], .25); pk.pillow(q, (x, 0 + dy, 12), (7, 8, 8), M["leg_l"], ch=.3)
        for a, L in ((-38, 34), (0, 38), (38, 34), (180, 22)):
            e = math.radians(a); f = V((math.sin(e), -math.cos(e), 0)); b = V((x, dy, 9)); pk.limb(q, [(*(b + f * 3), 5, 5.5), (*(b + f * L * .55 + V((0, 0, 0))), 5, 5.2), (*(b + f * L * .8 - V((0, 0, 3))), 4.6, 4.4), (*(b + f * L - V((0, 0, 7))), 3, 2.4)], M["leg" if a else "leg_l"], .25, (0, 0, 1))
HT = pk.dicht(((-48, 212, 230, 11), (-38, 208, 238, 19), (-20, 206, 244, 25), (0, 207, 246, 25), (14, 212, 244, 19), (22, 218, 238, 12)), 9)
def _head():
    q, d = part("Head", (0, -6, 212), "Body"); pk.ybody(q, HT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 18))) < .25 and i < 6 else du(i, j), n=18, ex=.7, front="dark", back="dark2")
    pk.limb(q, [(0, -40, 226, 9.5, 8), (0, -56, 223, 7.5, 6)], M["tea"], .2, (0, 0, 1)); pk.limb(q, [(0, -54, 223.5, 7.6, 6), (0, -84, 217, 5, 4.4), (0, -114, 209, 1.8, 2)], lambda j: M[("org", "org_l", "org", "org_d")[j % 4]], .2, (0, 0, 1))
    pk.limb(q, [(0, -40, 216, 8.5, 5), (0, -62, 213, 6, 3.6)], M["dark"], .2, (0, 0, 1)); pk.limb(q, [(0, -60, 213.5, 6, 3.4), (0, -110, 207, 1.8, 1.4)], M["org_d"], .2, (0, 0, 1))
    pk.schuppen(q, "front", [(236, -8, 8, 2), (243, -7, 7, 1)], ("cy_l", "cy"), 13, 11, 3, flow=(0, 1, .3)); pk.pillow(q, (0, -40, 236), (8, 10, 6), M["cy"], (0, -1, -.6), ch=.2); pk.pillow(q, (0, -22, 247), (9, 13, 4), M["tea"], (0, -1, -.3), ch=.2)
    for s in (1, -1):
        n = (s * 1.0, -.75, 0.05); r = pk.hit(q, (s * 70, -70, 228), (-s * .72, .69, 0)); c = r[0] if r else (s * 19, -34, 228)
        pk.pillow(q, c, (10.5, 3, 7.5), M["eye"], n, (0, 0, 1), .25); pk.pillow(q, V(c) + V(n).normalized() * 2.4, (8.6, 2.4, 5.8), M["yel"], n, (0, 0, 1), .25); pk.pillow(q, V(c) + V(n).normalized() * 4.2 + V((-s * 1.6, -2, 1)), (3.6, 1.6, 4.2), M["eye"], n, (0, 0, 1), .25)
        a, b = V(c) + V((-s * 12, -12, 0)), V(c) + V((s * 9, 12, 10)); pk.limb(q, [(*a, 3.4, 4), (*b, 4, 5)], M["dark"], .2, n); pk.limb(q, [(s * 12, -36, 238, 5, 6), (s * 20, -10, 244, 6, 8), (s * 18, 14, 240, 4, 6)], M["bl"], .2, (0, 0, 1))
        c1 = lambda P_, e, keys, sd: pk.locke(q, P_ + e, keys, sd, .8, 2, (s, -.3, .3))
        c1([(s * 7, -30, 247, 5.5), (s * 11, -14, 258, 5), (s * 15, 2, 267, 4.2)], [(s * 18, 16, 271, 3.4), (s * 20, 24, 271, 2.6)], ("bl", "tea", "ind"), 1)
        k2 = [(s * 9, -26, 248, 5.5), (s * 17, 4, 257, 5), (s * 22, 28, 256, 4.4)]; c1(k2, pk.kringel(k2[-1][:3], (s * .25, 1, .15), (0, -.2, 1), 9, .55, 4.2, 2.6, 6), ("bl", "cy_d", "cy"), 2)
        k3 = [(s * 14, -16, 247, 6), (s * 26, 12, 249, 5.5), (s * 34, 40, 244, 5), (s * 39, 60, 241, 4.8)]; c1(k3, pk.kringel(k3[-1][:3], (s * .2, 1, .1), (0, -.1, 1), 14, .72, 4.8, 2.8, 8), ("cy_d", "cy", "tea", "cy_l"), 3)
        k4 = [(s * 18, -4, 238, 5.5), (s * 30, 18, 236, 5), (s * 40, 38, 227, 4.4)]; c1(k4, pk.kringel(k4[-1][:3], (s * .3, 1, -.1), (0, -.2, 1), 7, .55, 4.2, 2.6, 6), ("tea", "cy", "cy_d"), 4)
        k5 = [(s * 20, 0, 244, 5), (s * 36, 22, 248, 4.6), (s * 44, 36, 252, 4)]; c1(k5, pk.kringel(k5[-1][:3], (s * .5, .8, .5), (-s, -.2, .5), 6, .6, 3.8, 2.4, 6), ("cy_d", "cy_l"), 5)
    pk.schuppen(q, "back", [(222, -9, 9, 2), (234, -12, 12, 3)], ("dark", "bl", "dark2"), 20, 12, 6)
def _wings():
    for s in (1, -1):
        q, d = part(f"Wing{'L' if s > 0 else 'R'}", (s * 30, -8, 168), "Body"); rnd = random.Random(7); pk.limb(q, [(s * 27, -10, 164, 7, 12), (s * 29, 12, 146, 8, 20), (s * 27, 34, 126, 6, 14)], M["ind_d"], .3, (s, 0, 0))
        # Reihen von unten (lange Schwungfedern) nach oben: (Ausgang y, z), Laenge, Farben
        R1 = [((-6, 118), (.16, .22, -1), 50), ((4, 116), (.12, .36, -1), 60), ((14, 118), (.08, .5, -1), 72), ((24, 122), (.05, .62, -1), 84), ((34, 128), (.03, .78, -1), 88), ((42, 136), (0, .95, -1), 84), ((48, 146), (0, 1.05, -.85), 80), ((50, 156), (0, 1.05, -.75), 70)]
        for k, ((y, z), f, L) in enumerate(R1): a = V((s * 33, y, z)); f = V((s * f[0], f[1], f[2])).normalized(); pk.feder(q, a, a + f * L, (s, 0, .15), 14, (("ind_d", "ind", "ind_l"), ("bl", "ind", "tea"), ("ind", "bl_l", "ind_l"))[k % 3], 6, .35)
        R2 = [((-10, 132), (.2, .15, -1), 36), ((0, 132), (.16, .3, -1), 42), ((10, 134), (.12, .45, -1), 46), ((20, 138), (.08, .6, -1), 50), ((30, 144), (.05, .8, -1), 54), ((38, 152), (.02, .95, -.85), 52), ((42, 160), (0, 1, -.7), 46)]
        for k, ((y, z), f, L) in enumerate(R2): a = V((s * 40, y, z)); f = V((s * f[0], f[1], f[2])).normalized(); pk.feder(q, a, a + f * L, (s, 0, .2), 13.5, (("lav", "bl_l"), ("bl", "ind_l"), ("lav_d", "ind"), ("tea", "cy_d"))[k % 4], 6, .4)
        R3 = [((-14, 150), (.18, .1, -1), 32), ((-5, 151), (.16, .25, -1), 34), ((4, 154), (.12, .45, -1), 34), ((13, 158), (.1, .7, -1), 34), ((22, 162), (.06, .9, -.9), 36), ((30, 168), (.03, 1, -.7), 34)]
        for k, ((y, z), f, L) in enumerate(R3): a = V((s * 44, y, z)); f = V((s * f[0], f[1], f[2])).normalized(); pk.feder(q, a, a + f * L, (s, -.2 if k < 2 else 0, .3), 13.5, (("lav_l", "lav"), ("lav", "grl"), ("min", "cy"), ("tea", "cy_l"), ("cy", "cy_l"), ("ind_l", "lav_d"))[k], 6, .45)
        R4 = [((-17, 168), (.22, .1, -1), 27), ((-8, 171), (.2, .3, -1), 26), ((1, 174), (.16, .6, -.9), 27), ((11, 176), (.1, .9, -.7), 28), ((22, 177), (.05, 1, -.5), 28)]
        for k, ((y, z), f, L) in enumerate(R4): a = V((s * 42, y, z)); f = V((s * f[0], f[1], f[2])).normalized(); pk.feder(q, a, a + f * L, (s, -.3 if k < 2 else 0, .5), 14, (("min_l", "min"), ("min", "min_l"), ("min_l", "cy_l"), ("bl_l", "ind_l"), ("lav_d", "ind"))[k], 6.5, .5)
        R5 = [((-12, 179), (.1, .5, -.8), 18), ((-2, 183), (.08, .8, -.3), 20), ((9, 184), (.05, 1, -.25), 24), ((20, 182), (0, 1, -.4), 26)]
        for k, ((y, z), f, L) in enumerate(R5): a = V((s * 31, y, z)); f = V((s * f[0], f[1], f[2])).normalized(); pk.feder(q, a, a + f * L, (s * .7, 0, 1), 15, (("bl", "tea"), ("dark2", "bl_l"), ("bl_l", "ind"), ("ind", "ind_l"))[k], 6, .5)
    b = pk.P["Body"]
    for k, (y, z) in enumerate(((36, 150), (24, 162), (12, 172), (0, 180))):
        for x in (-16, 0, 16): pk.feder(b, (x, y, z + 3), (x * 1.1, y + 32, z - 16), (0, .4, 1), 17, (("ind", "bl", "ind_d", "bl_l")[(k + int(x / 16)) % 4],), 6, .4)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("wings", _wings)]
pk.main("Irrlichtreiher", "irrlichtreiher", 0, COL, FUR, STEPS, HERE, light=1.1, glow={"cy_l": .5}, passform=True, shots=[((0, -20, 240), 50, 8, 150), ((40, 20, 130), 80, 8, 170)])
