"""Geister-Eule - Bubble-Safari-Pet (Gruselwald, Selten) nach Konzepte/ansichten-geistereule.webp. KEINE Plattform. Masse in px der FRONT-Ansicht."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
import _grusel; importlib.reload(_grusel)
from _grusel import *
pk.fein(outline=.009, dichte=20)
COL = dict(fe="#6DB8BC", fe_l="#8FD6D4", fe_d="#4C959E", fe_t="#37767F", we="#D4F6F0", we_d="#A9DEDB", ru="#4A7275", ru_l="#5D8A8C", ru_d="#385A5E", ru_t="#2C484D", mi="#8DF0D6", mi_l="#BDFFEC", mi_d="#56CDB4", da="#2E4049", da_l="#43586282"[:7], da_d="#1F2C33", gl="#1FD8AE", gl_l="#7DFFE6", gl_d="#0E8E74", eye="#0E5A50")
FUR = ("fe", "fe_l", "fe_d", "ru", "ru_l"); AZ = 65; Y = lambda u, x=0: y_side(u, x, AZ)
A1 = (("fe_t", "fe_t"), ("fe_d", "fe_t"), ("fe", "fe_d"), ("fe_l", "fe")); A2 = (("fe_d", "fe_t"), ("fe", "fe_d"), ("fe_l", "fe"), ("fe_l", "fe")); W1 = (("we_d", "fe_l"), ("we", "we_d"), ("we", "we_d"), ("we", "we_d")); R1 = (("ru_d", "ru_t"), ("ru", "ru_d"), ("ru_l", "ru"), ("ru_l", "ru")); R2 = (("ru_t", "ru_t"), ("ru_d", "ru_t"), ("ru", "ru_d"), ("ru", "ru_d"))
SF = (("fe_t", "fe_t"), ("fe_d", "fe_t"), ("fe", "fe_d"), ("mi_l", "mi"), ("mi_l", "mi")); SD = (("fe_t", "fe_t"), ("fe_d", "fe_t"), ("fe_d", "fe_t"), ("mi", "mi_d"), ("mi_l", "mi")); H1 = (("fe", "fe_d"), ("mi_d", "fe"), ("mi", "mi_d"), ("mi_l", "mi"), ("mi_l", "mi")); H2 = (("fe_d", "fe_t"), ("fe", "fe_d"), ("mi_d", "fe"), ("mi", "mi_d"), ("mi_l", "mi"))
A1 = (("fe_d", "fe_t"), ("fe", "fe_d")); A2 = (("fe", "fe_d"), ("fe_l", "fe")); A3 = (("fe_d", "fe_t"),); W1 = (("we_d", "fe_l"), ("we", "we_d")); R1 = (("ru_d", "ru_t"), ("ru_l", "ru")); R2 = (("ru_t", "ru_t"), ("ru", "ru_d")); F1 = (("fe_d", "fe_t"), ("fe", "fe_d"), ("fe", "fe_d"), ("fe_l", "fe")); F2 = (("fe", "fe_d"), ("fe_l", "fe"), ("fe_l", "fe"), ("fe_l", "fe"))
BT = ((44, -74, -38, 28), (60, -87, -28, 36), (85, -102, -18, 42), (110, -104, -14, 44), (132, -100, -12, 45), (148, -94, -10, 42))
HT = ((134, -92, -22, 38), (148, -100, -16, 47), (168, -103, -11, 51), (188, -100, -11, 50), (204, -96, -18, 43), (216, -84, -28, 28))
def _body():
    leuchten(); q, d = part("Body", (0, -56, 95)); pk.zbody(q, BT, pk.ton(("fe_d", 5), ("fe_t", 4)), n=16, ex=.8, top="fe_d", bottom="fe_t")
    for z0, z1, n, a0, a1, w, k in ((70, 42, 6, 210, 330, 15, (A3,)), (88, 56, 6, 200, 340, 17, (A3, A1)), (106, 74, 6, 198, 342, 17, (A1,)), (124, 92, 5, 200, 340, 19, (A2, A1))): schuppenring(q, BT, z0, z1, n, a0, a1, w, 6, k)
    for z0, z1, k in ((72, 31, A3), (92, 49, A1), (110, 69, A1)): schuppe(q, BT, z0, z1, 270, 16, 7, k, e1=9)
    schuppenring(q, BT, 138, 108, 6, 205, 335, 14, 7, (A2, W1, W1), 0, e1=9); [schuppe(q, BT, 138, 103, 270 + s * 32, 13, 7, W1, e1=11) for s in (1, -1)]; schuppe(q, BT, 140, 91, 270, 17, 8, W1, e1=13)
    for z0, z1, n, a0, a1, w, k in ((78, 44, 6, 10, 170, 16, (A3,)), (98, 62, 5, 25, 155, 17, (A1,)), (120, 82, 5, 28, 152, 18, (R2, R1)), (142, 104, 5, 22, 158, 19, (R1, R2))): schuppenring(q, BT, z0, z1, n, a0, a1, w, 7, k)
    schuppe(q, BT, 146, 97, 90, 18, 8, R1, e1=9)
def _legs():
    for s in (1, -1):
        q, d = part(f"Leg{LR(s)}", (s * 27, -56, 56), "Body"); beinkette(q, [(s * 27, -56, 66, 16, 18), (s * 27, -56, 48, 16, 17), (s * 27, -57, 34, 14, 14)], ("fe_d", "fe")); 
        for x, y, r in ((27, -74, (1, 0, 0)), (16, -72, (1, 0, 0)), (38, -72, (1, 0, 0)), (43, -56, (0, 1, 0)), (27, -40, (1, 0, 0))): flamme(q, (s * x, y, 64), (s * x, y, 34), 8, 5, ref=r, waist=.5, voll=.85, keys=F1)
        pk._limb0(q, [(s * 28, -57, 38, 9, 9), (s * 30, -58, 22, 9.5, 10)], M["da_l"], .26); pk._limb0(q, [(s * 34, -53, 0, 20, 15), (s * 34, -53, 14, 20, 15), (s * 32, -54, 24, 13, 12)], M["da"], .24, (0, 1, 0))
        for x, f, L in ((18, -.1, 18), (37, .12, 21), (53, .42, 16)):
            e = V((s * f, -1, 0)).normalized(); P = V((s * x, -54 + abs(x - 37) * .35, 0)); zehe(q, P, e, 8.4, L, 21, "da_l" if x == 37 else "da", "da_d"); c = P + e * (L - 4); horn(q, [(*(c + V((0, 0, 14))), 4.6), (*(c + e * 6 + V((0, 0, 13))), 5), (*(c + e * 11 + V((0, 0, 7))), 3.6), (*(c + e * 13 + V((0, 0, 1))), .8)], (("mi", "mi_d"), ("mi_l", "mi")), 6)
        horn(q, [(s * 34, -46, 14, 7), (s * 34, -38, 14, 6.4), (s * 34, -32, 8, 4), (s * 34, -29, 1, .8)], (("da", "da_d"), ("mi", "mi_d"), ("mi_l", "mi")), 6)
def _head():
    q, d = part("Head", (0, -56, 138), "Body"); pk.zbody(q, HT, pk.ton(("fe_d", 5), ("fe", 3)), n=18, ex=.8, top="fe_d", bottom="fe_t")
    F = lambda s: (lambda a, b, e: (s * a, -107 + a * .36 + max(0, abs(b - 166) - 14) * .16 - e, b))
    for s in (1, -1):
        G = F(s); n = 11; cx, cz = 25, 163
        for k in range(n):                                                       # Gesichtsscheibe aus Strahlenplatten
            a0, a1 = [2 * math.pi * (k + e) / n for e in (.02, .98)]; o = lambda a, r: (max(1, cx + math.cos(a) * r), cz + math.sin(a) * r * 1.02); tafel(q, [o(a0, 9), o(a0, 28), o((a0 + a1) / 2, 29), o(a1, 28), o(a1, 9)], G, -8, 6 + (k % 2) * .6, "ru" if k % 2 else "ru_l", .95)
        O = lambda r, rz, n=12: [(24 + math.cos(t) * r, 166 + math.sin(t) * rz) for t in [2 * math.pi * (i + .5) / n for i in range(n)]]
        with grp(q): tafel(q, O(15, 15.5), G, 2, 7.7, "ru_t"); tafel(q, O(13, 13.5), G, 4, 8.5, "gl_d"); tafel(q, O(11.4, 12), G, 5, 9.3, "gl"); tafel(q, O(9.6, 10.2), G, 6, 10, "gl_l", .9)
        horn(q, [(s * 5, -118, 167, 5), (s * 16, -118, 177, 7.4), (s * 34, -108, 191, 8.4), (s * 50, -91, 203, 7), (s * 66, -68, 214, 1)], (("da", "da_d"), ("da_l", "da"), ("da_l", "da"), ("da", "da_d")), 6, up=(0, -.6, 1))
        # Stirnfedern nach oben
        for a, b, w, k in (((9, -109, 174), (14, -106, 211), 9, F2), ((18, -105, 180), (31, -95, 210), 9, F1), ((8, -100, 198), (16, -82, 222), 10, F2), ((22, -94, 200), (30, -76, 217), 9, F1)): flamme(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), w, 6, waist=.55, voll=.82, keys=k)
        # Wangen
        for a, z0, z1, w, k in ((347, 178, 145, 17, A1), (352, 200, 168, 17, A1), (338, 158, 131, 14, A1), (322, 202, 182, 12, A2), (341, 192, 160, 14, A2), (340, 174, 143, 13, A2), (312, 142, 124, 12, A2)): schuppe(q, HT, z0, z1, a if s > 0 else 540 - a, w, 7, k, e1=9, da=8 * s)
        # Federhoerner
        klinge(q, [(s * 24, -92, 206, 6), (s * 34, -80, 214, 11), (s * 49, -58, 231, 13), (s * 52, -38, 252, 11.5), (s * 45, -24, 269, 7), (s * 33, -14, 285, .6)], .85, (1, 0, -.2), H1)
        klinge(q, [(s * 32, -90, 206, 6), (s * 47, -74, 215, 10), (s * 61, -56, 228, 11), (s * 65, -42, 241, 8), (s * 63, -30, 255, .6)], .85, (1, 0, -.4), H1); klinge(q, [(s * 28, -84, 208, 6), (s * 38, -64, 220, 9), (s * 43, -46, 238, 8), (s * 39, -36, 257, .6)], .9, (1, .2, 0), H2)
        klinge(q, [(s * 34, -80, 204, 6), (s * 46, -62, 212, 9), (s * 56, -48, 219, 7), (s * 65, -35, 226, .6)], .5, (0, 0, 1), H2)
    flamme(q, (0, -110, 176), (0, -99, 212), 10, 7, waist=.6, voll=.84, keys=(W1[0], W1[1], W1[1], W1[1])); flamme(q, (0, -100, 200), (0, -80, 224), 11, 7, waist=.55, voll=.84, keys=F2)
    # Schnabel
    pk.bp.loft(q, [[p3(x * w, y + abs(x) * yy, z) for x, yy in ((0, 0), (.6, 5), (1, 14), (0, 16), (-1, 14), (-.6, 5))] for z, y, w in ((167, -112, 5), (159, -121, 10), (149, -130, 13), (139, -133, 11.5), (130, -130, 7), (122, -122, .8))], lambda j: M["da_l" if j in (0, 5) else "da"])
    # Hinterkopf
    for z0, z1, n, a0, a1, w, k in ((172, 138, 5, 28, 152, 19, (R2, R1)), (194, 157, 4, 38, 142, 21, (R1, R2)), (213, 178, 4, 30, 150, 21, (R1,))): schuppenring(q, HT, z0, z1, n, a0, a1, w, 8, k, e1=7)
    schuppe(q, HT, 215, 148, 90, 20, 9, R1, e1=10)
    R4 = (R1[0], R1[1], R1[1], R1[1])
    for s in (1, -1): flamme(q, (s * 16, -66, 214), (s * 17, -18, 209), 14, 6, waist=.5, voll=.84, keys=R4)
    flamme(q, (0, -76, 216), (0, -20, 214), 15, 7, waist=.5, voll=.84, keys=R4)
ROOT = ((76, -26, 150), (72, -30, 142), (66, -36, 134), (60, -42, 126), (56, -48, 117), (52, -52, 108), (48, -54, 98)); TIP = ((113, 44, 205), (129, 52, 166), (135, 50, 113), (129, 33, 80), (115, 12, 43), (91, -12, 23), (65, -24, 38)); BR = (12.5, 14, 15, 14, 13, 12, 10)
def _wings():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 42, -52, 130), "Body"); T = [V((s * a, b, c)) for a, b, c in TIP]; W = [V((s * a, b, c)) for a, b, c in ROOT]
        for i in range(7):
            r = T[max(i - 1, 0)] - T[min(i + 1, 6)]; A, B = W[i], T[i]; u = (B - A); b = V(((s * 9, 0, -10), (s * 5, 0, -13), (0, 0, -5), (0, 0, 3), (0, 0, 3), (0, 0, 0), (0, 0, 0))[i]); P = lambda t, k: (*(A.lerp(B, t) + b * math.sin(math.pi * t)), BR[i] * k); klinge(q, [P(-.05, .5), P(.3, .8), P(.58, 1), P(.62, 1.02), P(.86, .95), P(1, .12)], .42, tuple(r), SF if i < 5 else SD)
            flamme(q, tuple(A), tuple(A.lerp(B, .5)), BR[i] * .86, 7, ref=tuple(r), waist=.55, voll=.84, keys=F1 if i % 2 else F2)
        for i in range(6):
            r = T[i] - T[i + 1]; A = (W[i] + W[i + 1]) / 2; B = A.lerp((T[i] + T[i + 1]) / 2, .3); flamme(q, tuple(A), tuple(B), 9, 10, ref=tuple(r), waist=.55, voll=.84, keys=F2 if i % 2 else F1)
        for a, b, w in (((42, -54, 134), (64, -42, 116), 12), ((44, -52, 142), (72, -34, 128), 13), ((50, -46, 148), (88, -16, 146), 12), ((44, -54, 124), (58, -48, 104), 11)): flamme(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), w, 13, ref=(-s * .4, 0, 1), waist=.5, voll=.86, keys=(("fe", "fe_d"), ("fe_l", "fe"), ("fe_l", "fe"), ("fe_l", "fe")))
def _tail():
    q, d = part("Tail", (0, -22, 70), "Body")
    f = lambda a, b, w, k, h=10: klinge(q, [(*a, w * .5), (*tuple(V(a).lerp(V(b), .35) + V((0, 0, h * .8))), w * .9), (*tuple(V(a).lerp(V(b), .62) + V((0, 0, h))), w), (*tuple(V(a).lerp(V(b), .66) + V((0, 0, h))), w * 1.02), (*tuple(V(a).lerp(V(b), .88) + V((0, 0, h * .4))), w * .8), (*b, .8)], .4, (1, 0, 0), k)
    for s in (1, -1): f((s * 12, -24, 56), (s * 14, 48, 6), 10, SD, 2); f((s * 14, -24, 62), (s * 23, 80, 8), 12, SF, 6); f((s * 20, -26, 72), (s * 36, 88, 33), 11, SF, 8); f((s * 20, -34, 60), (s * 33, 22, 18), 9, SD, 2)
    f((0, -22, 54), (0, 72, 4), 11, SD, 2); f((0, -20, 74), (0, 126, 3), 15, SF, 10); f((0, -18, 86), (0, 74, 44), 13, F2, 8)
    for s in (1, -1): f((s * 10, -20, 88), (s * 20, 48, 58), 11, F2, 6)
    flamme(q, (0, -18, 104), (0, 38, 72), 14, 8, waist=.5, voll=.84, keys=F1); [flamme(q, (s * 14, -20, 102), (s * 22, 22, 74), 12, 7, waist=.5, voll=.84, keys=F1) for s in (1, -1)]
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("wings", _wings), ("head", _head)]
pk.main("Geistereule", "geistereule", 0, COL, FUR, STEPS, HERE, light=1.5, glow=dict(LEU, gl=.8, gl_l=1.9), side_az=int(os.environ.get("SAZ", AZ)), passform=dict(paare=True, keep=[("Head", .7), ("Leg", .6)], mix=float(os.environ.get('MIX', .4)), sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 3))), shots=[((0, -110, 165), 0, 5, 150), ((0, -90, 165), 60, 5, 220), ((90, 0, 120), 20, 5, 200), ((0, 0, 140), 150, 15, 320)])
