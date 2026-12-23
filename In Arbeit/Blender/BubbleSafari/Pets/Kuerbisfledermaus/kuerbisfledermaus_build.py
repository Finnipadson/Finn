"""Kuerbis-Fledermaus - Bubble-Safari-Pet (Gruselwald, Gewoehnlich) nach Konzepte/ansichten-kuerbisfledermaus.webp. KEINE Plattform. Schwebt: Krallen haengen frei."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
import _grusel; importlib.reload(_grusel)
from _grusel import *
pk.fein(outline=.009, dichte=20)
COL = dict(ku="#F0761A", ku_l="#FF9434", ku_d="#D65E10", ku_t="#B4490C", pl="#4C3350", pl_l="#6C4B6B", pl_d="#38243D", ha="#BE441E", ha_d="#A03418", ho="#F06C16", ho_l="#FF8424", st="#6A3E46", st_l="#90606A", st_d="#4E2C34", bl="#5FA22C", bl_l="#82C442", bl_d="#47801F", gl="#FFC01A", gl_l="#FFE636", gl_d="#FF9A10", dot="#FFFFFF")
FUR = ("ku", "ku_l", "ku_d", "ku_t"); AZ = 90; Y = lambda u, x=0: y_side(u, x, AZ); PL = ("pl", "pl_l", "pl_d", "pl")
CY, KX = -33, 1.04; PR = linie([(43, 22), (47, 38), (56, 48), (70, 55), (95, 59), (116, 58), (132, 53), (145, 46), (153, 37), (158, 18)])
def F(x, z, e=0):
    r = PR(z) + e; t = max(0, 1 - (x / max(r, 1)) ** 2) ** .5; return (x, CY - r * KX * t, z)
def _body():
    leuchten(); q, d = part("Body", (0, CY, 95)); rnd = random.Random(4); N = 14; Z = (43, 49, 62, 80, 98, 117, 134, 147, 155)
    for i in range(N):                                                            # 14 Rippen, jede aus versetzten Bloecken mit gewoelbter Front
        a = 2 * math.pi * i / N - math.pi / 2; w = math.pi / N; zz = [Z[0]] + [z + (0 if k in (0, 6) else rnd.uniform(-3.5, 3.5)) for k, z in enumerate(Z[1:-1])] + [Z[-1]]
        P_ = lambda z, t, f: V((math.cos(a + t * w) * PR(z) * f, CY + math.sin(a + t * w) * PR(z) * f * KX, z))
        for k, (z0, z1) in enumerate(zip(zz, zz[1:])):
            key = rnd.choice(("ku_l", "ku_l", "ku")) if z0 > 125 else rnd.choice(("ku", "ku", "ku_l", "ku_d")) if z0 > 70 else rnd.choice(("ku_d", "ku", "ku_d")); R = []
            for z in (z0, z1): R.append([p3(*(P_(z, t, f) if f > .8 else V((0, CY, 98)).lerp(P_(z, t, .945), .74))) for t, f in ((-.97, .7), (-.97, .925), (-.5, 1.015), (.5, 1.015), (.97, .925), (.97, .7))])
            pk._als_haut(pk.bp.loft)(q, R, M[key])
    pk.bp.loft(q, [[p3(math.cos(t) * PR(z) * .86, CY + math.sin(t) * PR(z) * .86 * KX, z) for t in [2 * math.pi * k / 14 for k in range(14)]] for z in (46, 60, 80, 100, 120, 140, 152)], M["ku_t"])
    # Gesicht: ausgeschnittene Hoehlen (dunkler Rand), Glut, davor Brauen und Zaehne
    with grp(q):
        lin = lambda a, b, n: [a + (b - a) * k / n for k in range(n + 1)]
        for s in (1, -1):
            G = lambda x, z, e: F(s * x, z, e)
            kachel(q, G, lin(6, 46, 6), linie([(6, 101), (40, 126), (46, 122)]), linie([(6, 95), (18, 91), (44, 93), (46, 98)]), -6, 2.4, "ku_t"); kachel(q, G, lin(9, 38, 5), linie([(9, 100.5), (33, 118), (38, 112)]), linie([(9, 98), (16, 95.5), (30, 94.5), (38, 102)]), 0, 4, "gl_l")
            kachel(q, G, lin(9, 38, 5), linie([(9, 98.4), (16, 97), (30, 97.5), (38, 103)]), linie([(9, 97.8), (16, 94.8), (30, 93.8), (38, 101.5)]), 0, 4.3, "gl")
            kachel(q, G, lin(1, 41, 6), linie([(1, 119), (12, 113), (41, 134)]), linie([(1, 104), (8, 102), (41, 125)]), -3, 7, "ku_l" if s > 0 else "ku"); kachel(q, G, lin(41, 50, 1), linie([(41, 134), (50, 124)]), linie([(41, 122), (50, 104)]), -3, 4.5, "ku")
            kachel(q, G, lin(10, 47, 5), linie([(10, 93), (24, 90), (47, 97)]), linie([(10, 84), (28, 82.5), (47, 94)]), -2, 5, "ku_d")
            for x, w in ((20, 5),): kachel(q, G, (x - w, x + w), lambda x: 85, lambda x: 77, -1, 6.6, "ku_d")                # obere Zaehne
            kachel(q, G, (10, 21), lambda x: 68, lambda x: 56, -1, 6.6, "ku_d"); kachel(q, G, (28, 33), lambda x: 73, lambda x: 62, -1, 6, "ku_d")
        kachel(q, F, (-7, 7), lambda x: 92, lambda x: 75, -1, 7, "ku_d"); kachel(q, F, lin(-11, 11, 2), lambda x: 118, lambda x: 107, -2, 7.6, "ku_l"); kachel(q, F, lin(-10, 10, 2), lambda x: 94, lambda x: 85, -2, 5.4, "ku_d")
        kachel(q, F, (-5.5, 0, 5.5), linie([(-5.5, 91.5), (0, 99), (5.5, 91.5)]), lambda x: 91, 0, 6.4, "gl")
        O = linie([(-45, 95), (-28, 83), (0, 80), (28, 83), (45, 95)]); U = linie([(-45, 93), (-36, 74), (-26, 64), (-10, 59.5), (10, 59.5), (26, 64), (36, 74), (45, 93)])
        kachel(q, F, lin(-48, 48, 14), lambda x: O(x) + 3, lambda x: U(x) - 5, -6, 2.4, "ku_t"); kachel(q, F, lin(-45, 45, 14), O, U, 0, 4, "gl_l"); kachel(q, F, lin(-43, 43, 14), lambda x: U(x) + 3.5, U, 0, 4.4, "gl")
    # Stiel mit Haken, Blatt
    ST = [(0, -26, 150, 13, 12), (0, -26, 164, 10, 10), (-1, -26, 176, 8.4, 9), (-5, -22, 189, 7.8, 9), (-2, -17, 200, 7.6, 9), (5, -28, 212, 7.6, 8), (13, -38, 209, 7.4, 7.6), (17, -44, 199, 7, 7), (15, -43, 186, 6, 6.4)]
    with grp(q): beinkette(q, ST, ("st", "st", "st_l", "st", "st_l", "st_l", "st_l", "st"), (0, 1, 0))
    flamme(q, (9, -28, 174), (43, 18, 191), 15, 11, ref=(0, -.3, 1), waist=.5, voll=.84, keys=(("bl_d", "bl"), ("bl", "bl_l"), ("bl_l", "bl"), ("bl_l", "bl")))
def _ears():
    for s in (1, -1): e, _ = part(f"Ear{LR(s)}", (s * 35, -50, 140), "Body"); katzenohr(e, (s * 33, -50, 137), (s * 41, -56, 184), (s * .55, -1, .1), 42, 40, PL, ("ho", "ho_l"), form=((0, .78), (.3, 1), (.7, .72), (1, .1)), rand=.3)
def _wings():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 44, -12, 124), "Body"); S = lambda P_: [(s * p[0], p[1] * .96, *p[2:]) for p in P_]
        ARM = S([(42, -14, 120, 9, 9), (56, 6, 138, 9, 9), (65, 24, 157, 9, 9), (70, 33, 180, 8.6, 8.6), (75, 39, 204, 8, 8)]); AU = S([(76, 42, 202, 8, 8), (107, 65, 184, 7.6, 8.2), (131, 85, 161, 7.2, 7.6), (145, 95, 128, 6.4, 6.4), (151, 97, 86, .8, .8)])
        MI = S([(77, 42, 200, 5.6, 5.6), (93, 49, 167, 5.6, 5.6), (102, 52, 130, 5.4, 5.4), (106, 51, 98, 5, 5), (107, 50, 63, .7, .7)]); IN = S([(72, 36, 188, 5.4, 5.4), (76, 28, 152, 5.4, 5.4), (75, 21, 116, 5, 5), (72, 18, 76, .7, .7)])
        fl = ("ha_d", "ha", "ha", "ho", "ho"); flughaut(q, AU, MI, .3, 5, 3, fl); flughaut(q, MI, IN, .24, 5, 3, fl); flughaut(q, IN, S([(66, 24, 158), (54, 4, 134), (50, -6, 108), (54, -6, 82)]), .1, 4, 2, ("ha_d", "ha_d", "ha"))
        for P_, k in ((IN, ("pl", "pl_d")), (MI, ("pl_d", "pl")), (AU, ("pl_l", "pl", "pl_l", "pl")), (ARM, ("pl", "pl_d", "pl", "pl_l"))): beinkette(q, P_, k, (0, 1, .2))
        with grp(q): klotz(q, [(s * x, z) for x, z in ((62, 207), (68, 215), (80, 219), (90, 215), (84, 206), (70, 201))][::s], 30, 55, "pl_l")
def _legs():
    for s in (1, -1):
        q, d = part(f"Leg{LR(s)}", (s * 29, -32, 48), "Body"); pk._limb0(q, [(s * 28, -30, 54, 8.5, 10), (s * 28, -30, 40, 7.4, 9.5), (s * 28, -30, 32, 9.5, 11)], M["pl"], .26)
        for i, y in ((-1, -53), (0, -56), (1, -48)):
            x = 28 + i * 11.5; horn(q, [(s * (28 + i * 6), -28, 36, 7), (s * x, (y - 28) / 2 - 3, 31, 7), (s * (x + i * .5), y, 21, 6.4), (s * x, y - 3, 11 + abs(i) * 2, 5.4), (s * (x - i), y + 1, 1 + abs(i) * 4, .7)], (("pl", "pl_d"), ("pl_l", "pl"), ("pl", "pl_d"), ("pl_l", "pl")), 6)
        horn(q, [(s * 28, -26, 34, 7), (s * 28, -21, 30, 5), (s * 28, -20, 22, .8)], (("pl", "pl_d"),), 6)
STEPS = [("body", _body), ("ears", _ears), ("wings", _wings), ("legs", _legs)]
pk.main("Kuerbisfledermaus", "kuerbisfledermaus", 0, COL, FUR, STEPS, HERE, light=1.5, glow=LEU, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(keep=[("Body", .5), ("Leg", .15)], mix=float(os.environ.get('MIX', .5)), sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 4))), shots=[((0, -90, 90), 0, 5, 150), ((0, -40, 130), 70, 5, 220), ((100, 40, 150), 0, 5, 200), ((0, -30, 180), 20, 15, 140)])
