"""Stachel-Kugelfisch - Bubble-Safari-Pet (Tiefsee, Gewoehnlich) nach Konzepte/ansichten-stachelkugelfisch.webp. KEINE Plattform, schwebt."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _tiefsee import *
start(); pk.fein(outline=.009, dichte=26)
COL = dict(FARBEN, **LICHT); COL.update(bl="#4B47CE", bl_l="#5F60E0", bl_d="#3A38AE", li="#A995E0", li_l="#C3B2F0", li_d="#8E7CCB", ro="#D968CE", ro_l="#F79BEB", ro_d="#A443A8", na="#312F88", na_l="#4644AC", na_d="#1F1E5C")
FUR = ("bl", "bl_l", "bl_d", "li", "li_l", "li_d"); AZ = 90; bl = pk.ton(("bl", 6), ("bl_l", 2), ("bl_d", 1)); li = pk.ton(("li", 5), ("li_l", 3), ("li_d", 1))
C = V((0, -14, 114)); S3 = ("ro_l", "ro", "ro_d"); NA = (("na_l", "na"), ("na", "na_d"), ("na_l", "na")); NB = (("na", "na_d"), ("na_l", "na"), ("na", "na_d"))
def kugel():
    T = []
    for w in (-84, -66, -50, -34, -19, 0, 18, 34, 50, 66, 84): a = math.radians(w); c = math.cos(a); z = 114 + 98 * math.sin(a); T.append((z, -14 - 98 * c - (6 * c if abs(w) < 40 else 0), -14 + 96 * c, 92 * c))
    return T
def _body():
    leuchten3(); q, d = part("Body", (0, -14, 114)); T = kugel(); R = pk.zbody(q, T, lambda i, j=0, lit=False: (li if i < 4 else bl)(i, j), n=20, ex=.96, top="bl", bottom="li"); H = Haut(q, R, 1.03)
    for s in (1, -1):
        for x, z in ((52, 85), (62, 87), (72, 90), (51, 95), (61, 98), (71, 102)): punkt(q, H, "front", s * x, z, 4, "gl_l")
    # Lippen
    K = [(-26, -108, 85, 4), (-18, -118, 92, 7.4), (-9, -124, 98, 8.6), (0, -125, 97, 7.8), (9, -124, 98, 8.6), (18, -118, 92, 7.4), (26, -108, 85, 4)]; horn(q, K, (("bl_d", "na"), ("bl", "bl_d"), ("bl", "bl_d")), 8); horn(q, [(-19, -113, 83, 4), (-10, -120, 82, 6.8), (0, -123, 81.5, 7.4), (10, -120, 82, 6.8), (19, -113, 83, 4)], (("li", "li_d"), ("li_l", "li")), 8); kissen(q, (0, -117, 89), (18, 5, 2.4), "rimm", (0, -1, 0))
    E = [((0, -84, 210), 13, 0)] + [((x, y, z), r, 1) for x, y, z, r in ((50, -80, 197, 12.5), (41, -41, 230, 12.5), (79, -5, 206, 13), (62, 40, 200, 11), (34, 66, 206, 11), (98, -12, 176, 11.5), (97, 44, 151, 11), (52, 81, 182, 13), (79, 76, 144, 11), (94, 62, 104, 12), (58, 94, 118, 10.5),
        (100, -26, 66, 12), (84, -8, 39, 12.5), (82, 44, 53, 11), (60, -90, 50, 12), (24, -106, 175, 9), (45, -42, 14, 12.5), (45, 32, 15, 12.5), (22, -70, 11, 8), (46, 90, 66, 11.5), (62, 66, 38, 11))] + [((0, -106, 34), 11, 0), ((0, -15, 0), 12.5, 0), ((0, 70, 33), 11.5, 0)]
    for t, r, p in E:
        for s in (1, -1) if p else (1,):
            B = V((s * t[0], t[1], t[2])); u = (B - C).normalized(); h = H.t.ray_cast(p3(*(C + u * 200)) - H.o, -u); a = (h[0] + H.o) * 100 if h[0] else C + u * 95; kegel(q, tuple(a - u * 2), tuple(B + u * 5), r * 1.12, S3, 7, "li" if t[2] < 80 else "bl")
    f_, _ = part("Flosse", (0, 14, 206), "Body"); PF = [(-31, 200), (-22, 216), (-9, 231), (6, 243), (22, 249), (36, 254), (39, 247), (37, 230), (54, 224), (53, 211), (46, 196), (20, 190)]
    flosse(f_, PF, lambda a, b, e: (e, a, b), 14, ("na", "na_l", "na_d"), k=.62, rand=.3, mitte=(14, 208)); lappen(f_, (8, 14, 200), (6, 40, 226), 9, 5, (0, 1, -.4), NA); lappen(f_, (-8, 14, 200), (-6, 40, 226), 9, 5, (0, 1, -.4), NA)
    t_, _ = part("Tail", (0, 82, 112), "Body")
    lappen(t_, (0, 78, 112), (0, 124, 152), 17, 9, (0, -.7, .7), NA); lappen(t_, (0, 78, 112), (0, 122, 78), 17, 9, (0, .7, .7), NA); flosse(t_, [(78, 112), (98, 134), (118, 152), (117, 134), (124, 113), (117, 94), (118, 78), (98, 92)], lambda a, b, e: (e, a, b), 9, ('na', 'na_l', 'na_d'), mitte=(100, 113)); lappen(t_, (0, 78, 112), (0, 128, 113), 18, 18, (0, 0, 1), NB)
def _flossen():
    for s in (1, -1):
        q, _ = part(f"Wing{LR(s)}", (s * 88, -34, 114), "Body"); o = (s * 86, -38, 114); ref = V((0, 0, 1)); h = V((s * .62, .78, 0))
        for tip, k, w in (((116, 0, 147), NA, 18), ((116, 0, 81), NA, 18), ((132, 19, 115), NB, 18)): t = V((s * tip[0], tip[1], tip[2])); u = (t - V(o)).normalized(); r = ref - u * u.z; lappen(q, o, tuple(t), w, 7, tuple(r), k, form=((0, .55), (.4, .85), (.76, 1), (1, .55)))
def _gesicht():
    q, _ = part("Head", (0, -90, 125), "Body")
    for s in (1, -1):
        n = V((s * .72, -1, .08)); rundauge(q, s, (s * 38.5, -114, 126), tuple(n), 16.5, 1.06, (-.28, .1, .5), 5); balken(q, (s * 9, -129, 134), (s * 65, -84, 161), (s * .6, -.9, .25), 18, 12, "na_l", 17); balken(q, (s * 9.5, -128, 131), (s * 64, -83, 157), (s * .6, -.9, .1), 14, 13.4, "na", 13)
STEPS = [("body", _body), ("flossen", _flossen), ("gesicht", _gesicht)]
haupt("Stachelkugelfisch", "stachelkugelfisch", COL, FUR, STEPS, HERE, AZ, [("Head", .6), ("Tail", .8)], [((0, -110, 110), 0, 5, 200), ((0, -60, 120), 62, 5, 260), ((60, 0, 120), 90, 10, 200), ((0, 80, 120), 150, 20, 300)], TL, runden=4)
