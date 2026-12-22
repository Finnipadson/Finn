"""Wuestenschildkroete - Bubble-Safari-Pet nach Konzepte/ansichten-wueste.webp Zeile 4 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(sa="#DE9E5C", sa_l="#EDB676", sa_d="#C68648", sa_h="#FACB94", or_="#C87434", or_l="#DE8C46", or_d="#AC5E28", li="#6E4450", li_l="#85566A", li_d="#563440", sp="#EBCDA8", sp_l="#FFE8CC", sp_d="#CDA882", cream="#F6D8AE", cream2="#E6C294", kr="#FFE8CC", fuss="#7A5048", rot="#C2442E", nas="#5A3424", rimm="#1E120E", yel="#FFD21E", yel_h="#FFAE00", eye="#140C08", shine="#FFFFFF", brow="#6E4028")
FUR = ("sa", "sa_l", "sa_d", "sa_h", "or_", "or_l", "or_d", "li", "li_l", "li_d", "cream", "cream2"); fur = pk.ton(("sa", 4), ("sa_l", 3), ("sa_d", 2)); ora = pk.ton(("or_", 3), ("or_l", 2), ("or_d", 2)); li = pk.ton(("li", 3), ("li_l", 1), ("li_d", 2)); cr = pk.ton(("cream", 2), ("cream2", 1))
def _body():
    q, d = part("Body", (0, 0, 70)); pk.ybody(q, pk.dicht(((-70, 32, 80, 46), (-46, 28, 90, 64), (20, 26, 90, 72), (76, 28, 86, 66), (108, 40, 78, 46))), lambda i, j: M["sa_d"] if (i + j) % 3 else M["or_d"], n=26, ex=.7, front="sa_d", back="or_d")
    # Panzer: grosse, gewoelbte Platten in 6 Ringen, orange/violett gestreift
    C = V((0, 24, 68)); rnd = random.Random(4); W = lambda a, t: C + V((math.cos(a) * 94 * math.cos(t) ** .75, math.sin(a) * 102 * math.cos(t) ** .75, math.sin(t) * 104 + max(0, -math.sin(a)) * 26 * math.cos(t)))
    ts = [-.06, .16, .36, .58, .82, 1.1, 1.4]; nn = (22, 22, 18, 15, 11, 7)
    for i in range(6):
        for k in range(nn[i]):
            e = .012; a0, a1 = [2 * math.pi * (k + x + (i % 2) * .5) / nn[i] for x in (e, 1 - e)]; t0, t1 = ts[i] + .008, ts[i + 1] - .008; am, tm = (a0 + a1) / 2, (t0 + t1) / 2; o = rnd.uniform(4, 9) if i else 11; cen = V((0, 24, 60)); out = lambda p, s: p + (p - cen).normalized() * s
            A = [W(a0, t0), W(a1, t0), W(a1, t1), W(a0, t1)]; m = sum(A, V()) / 4; B = [out(m + (p - m) * .86, o) for p in A]; sy = math.sin(am); key = li(i, k) if (i == 0 or (i in (1, 2) and int(am * 5) % 3 == 0) or (i in (3, 4) and int(am * 4) % 3 == 1)) else (ora if (i + k) % 5 else fur)(i, k)
            pk.bp.loft(q, [[p3(*out(p, -14)) for p in A], [p3(*out(p, o * .35)) for p in A], [p3(*p) for p in B]], key)
    pk._pillow0(q, tuple(C + V((0, 0, 108))), (22, 24, 9), M["or_l"], (0, 0, 1), (0, 1, 0), .3)
    pk.limb(q, [(0, 24, 70, 70, 74), (0, 24, 120, 58, 62), (0, 24, 150, 34, 38)], lambda j: M["li_d"], .3)
    for a, t, h, r in ((-1.57, 1.2, 26, 13), (-.45, .62, 22, 12), (-2.69, .62, 22, 12), (-.2, .26, 24, 13), (-2.94, .26, 24, 13), (.5, .95, 25, 13), (2.64, .95, 25, 13), (1.57, 1.1, 30, 14), (1.1, .5, 26, 13), (2.04, .5, 26, 13), (.45, .28, 24, 13), (2.69, .28, 24, 13), (-.9, .42, 18, 11), (-2.24, .42, 18, 11), (1.57, .2, 24, 12), (0, 1.42, 26, 13)):
        p = W(a, t); n = (p - V((0, 24, 50))).normalized(); n = (n + V((0, .1, .35))).normalized(); p = p + n * 3; _, u, sd = pk.frame(n)
        for f0, k in ((0, "sp"), (1, "sp_l"), (2, "sp_d"), (3, "sp")): c = [V(sd) * x + V(u) * z for x, z in ((-r, -r), (r, -r), (r, r), (-r, r))]; pk.bp.loft(q, [[p3(*(p - n * 5 + (c[f0] + c[(f0 + 1) % 4]) / 2 + (c[f0] - c[(f0 + 1) % 4]) / 2)), p3(*(p - n * 5 + c[(f0 + 1) % 4])), p3(*(p - n * 5))], [p3(*(p + n * h + (c[f0]) * .05)), p3(*(p + n * h + c[(f0 + 1) % 4] * .05)), p3(*(p + n * h))]], M[k])
    for s in (1, -1):
        for vv, y, x in ((True, -30, 72), (False, 92, 70)):
            l, _ = bein(s, vv, pk.dicht(((12, y - 4, x + 4, 25, 25), (32, y, x, 25, 25), (54, y + 4, x - 3, 26, 24), (72, y + 6, x - 10, 21, 18))), fur, (4, 12.5, 12, 19, ("fuss", "fuss"), "kr", 10), top="sa_l", kissen="fuss"); v = "left" if s > 0 else "right"
            for u, z, w, h, k in ((y - 12, 60, 22, 18, "sa_l"), (y + 10, 56, 22, 18, "or_l"), (y - 6, 40, 24, 18, "sa_h"), (y + 16, 38, 16, 18, "sa_d")): pk.fleck(l, v, u, z, w, h, k, 5)
            for u, z, w, h, k in ((x - 12, 60, 20, 18, "or_l"), (x + 8, 58, 20, 18, "sa_l"), (x - 4, 40, 24, 18, "sa_h"), (x + 16, 40, 14, 18, "or_")): pk.fleck(l, "front", s * u, z, w, h, k, 5)
HT = pk.dicht(((-146, 60, 100, 28), (-138, 54, 114, 38), (-118, 52, 122, 43), (-92, 52, 124, 43), (-68, 56, 118, 38)))
def _head():
    q, d = part("Head", (0, -66, 80), "Body"); pk.ybody(q, HT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < .05 else fur(i, j), n=24, ex=.55, front="sa_h", back="sa_d"); pk.limb(q, [(0, -76, 80, 30, 26), (0, -48, 78, 32, 26)], lambda j: M["sa_d"], .3, (0, 0, 1))
    for x, y, w, h, k in ((0, -120, 24, 26, "sa_l"), (0, -94, 26, 24, "sa"), (-24, -112, 20, 24, "sa_l"), (24, -112, 20, 24, "sa_l")): pk.fleck(q, "top", x, y, w, h, k, 5)
    with grp(q):
        pk.quader(q, -24, 24, -151, -122, 70, 98, "cream"); pk.quader(q, -13, 13, -152, -126, 92, 108, "sa_h")
        for s in (1, -1): pk.quader(q, s * 7, s * 12, -153.5, -146, 84, 90, "nas"); pk._limb0(q, [(0, -152, 67, 1.6), (s * 18, -152, 64, 1.6), (s * 34, -142, 66, 1.6), (s * 42, -122, 68, 1.6), (s * 43.5, -96, 74, 1.4)], M["nas"], .2)
    for s in (1, -1): blick(q, s, 31, 92, 11, 11, 5, .6, ("rimm", "yel", "eye", "shine"), "brow", 8, 8, (-.76, .08), hoch=1, rand=2, yel2="yel_h")
    for s in (1, -1):
        with grp(q): 
            for t in (1, -1): pk._limb0(q, [(s * 44, -86 - 7 * t, 73, 1.8, 3), (s * 44, -86 + 7 * t, 87, 1.8, 3)], M["rot"], .1, (1, 0, 0))
STEPS = [("body", _body), ("head", _head)]
pk.main("Wuestenschildkroete", "wueste", 3, COL, FUR, STEPS, HERE, side_az=72, passform=dict(runden=2, far=24, keep=[("Head", .6), ("Body", .6)]), shots=[((0, -110, 90), 15, 8, 240), ((0, 30, 110), 60, 25, 340)])
