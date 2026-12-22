"""Blumenigel - Bubble-Safari-Pet nach Konzepte/ansichten-wiese.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(cream="#F6D9B4", cream_l="#FFEAD0", cream_d="#E6C096", st="#8A5030", st_l="#A86A44", st_d="#653520", st_h="#C08458", ohr_="#F29A94", ohr_d="#DE7E7E", ohr_h="#FBB8B0", nose="#4E2618", kr="#7A4630", kr_l="#92583C", wim="#2A120A", eyew="#FFF8EE", eye="#24100A", iris="#5E3016", backe="#F8BFA2",
           pink="#F58BB5", pink2="#FFB6D0", lila="#B27BE0", lila2="#D3A6F2")
FUR = ("cream", "cream_l", "cream_d", "st", "st_l", "st_d", "st_h"); cr = pk.ton(("cream", 4), ("cream_l", 3), ("cream_d", 2)); br = pk.ton(("st", 3), ("st_d", 3), ("st_l", 1))
C0, RR = V((0, 18, 66)), (62, 66, 72)
def _body():
    q, d = part("Body", (0, 10, 60)); pk.ybody(q, pk.dicht(((-54, 24, 92, 44), (-30, 16, 116, 58), (10, 16, 130, 64), (50, 18, 118, 60), (78, 32, 90, 42))), lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 22))) < -.35 else br(i, j), n=22, ex=.85, front="cream", back="st_d")
    for s in (1, -1):
        bein(s, True, pk.dicht(((8, -24, 42, 15, 14), (22, -24, 42, 15, 14), (40, -20, 42, 16, 15))), cr, (3, 9.5, 12, 16, ("cream", "cream_l"), "kr", 5), top="cream", kissen="cream"); bein(s, False, pk.dicht(((8, 58, 40, 15, 14), (22, 56, 40, 17, 15), (40, 52, 42, 20, 16))), cr, (3, 9.5, 12, 15, ("cream", "cream_l"), "kr", 5), top="cream", kissen="cream")
    rnd = random.Random(4)                                                                  # Stacheln: dichte Reihen, nach hinten/aussen geneigt
    for i, th in enumerate(range(-22, 91, 9)):
        ph = math.radians(th); m = max(1, round(2 * math.pi * 76 * math.cos(ph) / 11.5))
        for k in range(m):
            a = 2 * math.pi * (k + (i % 2) * .5) / m; n = V((math.cos(a) * math.cos(ph), math.sin(a) * math.cos(ph), math.sin(ph)))
            if n.y < -.68 and n.z < .52 or n.z < -.1 and n.y < -.1: continue
            p = C0 + V((n.x * RR[0], n.y * RR[1], n.z * RR[2])); f = (n + V((0, .55, .12 if n.z > -.1 else 0)) + V([rnd.uniform(-.13, .13) for _ in range(3)])).normalized(); L = rnd.uniform(25, 33); r = rnd.uniform(4.6, 6); key = ("st", "st_l", "st_d", "st", "st_l")[rnd.randrange(5)]
            pk._limb0(q, [(*(p - f * 6), r), (*(p + f * L * .6), r * .95), (*(p + f * L), r * .55)], lambda j, kk=key: M[kk], .15, (0, 0, 1) if abs(f.z) < .8 else (0, 1, 0))
    aus = lambda n, e=22: tuple(C0 + V((n[0] * (RR[0] + e), n[1] * (RR[1] + e), n[2] * (RR[2] + e))))
    for k, (n, r, art) in enumerate((((.86, -.42, .5), 20, "pink"), ((.86, .32, .52), 21, "pink"), ((.98, .05, .08), 16, "lila"), ((.92, .62, .04), 17, "pink"), ((.85, .72, .42), 14, "lila"), ((.4, .05, .98), 20, "lila"), ((.45, .62, .82), 13, "pink"), ((.35, -.72, .82), 17, "pink"), ((-.4, -.55, .95), 20, "lila"), ((-.8, -.55, .5), 16, "pink"), ((-.98, -.2, .22), 16, "lila"), ((-.9, .4, .55), 18, "pink"), ((-.95, .35, 0), 15, "lila"), ((-.5, .3, .95), 17, "pink"), ((0, .9, .5), 18, "pink"), ((-.4, .95, .1), 15, "lila"), ((.45, .95, .2), 15, "pink"), ((-.7, -.25, .8), 13, "pink"), ((.62, -.6, .72), 13, "lila"))):
        N = V(n).normalized(); blume(q, aus(tuple(N), 20), tuple(N), r, art, k, 4)
    for k in range(26):
        a = k * 2.4; z = -.1 + (k % 9) * .12; N = V((math.cos(a), math.sin(a), z)).normalized()
        if N.y > -.6: pk.laub(q, [(aus(tuple(N), 17), tuple(N), (math.cos(k), .6, math.sin(k * 2)))], (15, 20), (10, 13), k)
HT = pk.dicht(((-92, 42, 64, 20), (-82, 34, 80, 34), (-68, 28, 92, 50), (-50, 26, 98, 56), (-34, 28, 98, 54)), 11)
def _head():
    q, d = part("Head", (0, -40, 60), "Body"); pk.ybody(q, HT, cr, n=24, ex=.68, front="cream_l", back="cream_d")
    pk.limb(q, [(0, -86, 50, 17, 13), (0, -100, 51, 11, 9), (0, -108, 53, 8, 7)], lambda j: M["cream_l" if j % 3 else "cream"], .3, (0, 0, 1)); pk._pillow0(q, (0, -112, 57), (8.5, 6, 6), M["nose"], ch=.4)
    for s in (1, -1):
        pk._limb0(q, [(0, -111, 49, 1.2), (s * 5, -108, 45, 1.2), (s * 14, -98, 44, 1.2), (s * 19, -91, 47, 1)], M["nose"], .2); kulleraugen(q, s, 31, 66, 9.5, 12, .42); pk.fleck(q, "front", s * 44, 52, 11, 7, "backe", 2.5)
        e, _ = part(f"Ear{LR(s)}", (s * 46, -44, 86), "Head"); rundohr(s, (s * 47, -48, 92), (s * .35, -1, .1), 15, 16, 12, ("st", "st_l"), ("ohr_d", "ohr_", "ohr_h"), rb=.3, m=10, piv=(s * 46, -44, 82)) if False else ohr(e, (s * 45, -54, 76), (s * 56, -52, 110), (s * .4, -1, .1), 25, 10, ("st", "st_l"), ("ohr_d", "ohr_", "ohr_h"), rows=5, seed=2 + s)
    for i, (z, w, y) in enumerate(((99, 30, -54), (108, 36, -48), (118, 34, -40), (128, 28, -30))):                       # Pony aus Stacheln
        for k in range(8 - i): x = (k / (7 - i) - .5) * 2 * w; pk._limb0(q, [(x, y + 8, z - 6, 5), (x * 1.1, y - 4, z + 9, 5), (x * 1.18, y + 1, z + 22, 3)], M[("st", "st_l", "st_d")[(k + i) % 3]], .15)
STEPS = [("body", _body), ("head", _head)]
pk.main("Blumenigel", "wiese", 2, COL, FUR, STEPS, HERE, side_az=70, gaps=.3, passform=dict(keep=[("Head", .6)]), shots=[((0, -70, 70), 10, 6, 200), ((60, 20, 90), 80, 12, 240)])
