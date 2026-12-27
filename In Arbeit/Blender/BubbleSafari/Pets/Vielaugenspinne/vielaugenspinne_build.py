"""Vielaugen-Spinne - Bubble-Safari-Pet (Void, ungewoehnlich) nach Konzepte/ansichten-vielaugenspinne.webp. KEINE Plattform. 4 Beine je Seite (FRONT, BACK, TOP); rechte Beine um halben Schritt versetzt (SIDE zeigt sie dazwischen)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _void import *
los()
COL = dict(FARBEN, **VOID); COL.update(ak="#A83CF0", ak_l="#DC70FF", ak_d="#6C24C0"); FUR = ("vi", "vi_l", "vi_d", "vi_n"); AZ = 90; vi = vt(5, 1, 4)
BT = pk.dicht(((-30, 88, 160, 44), (-12, 70, 173, 62), (18, 61, 182, 73), (54, 60, 182, 76), (88, 70, 170, 70), (110, 86, 155, 55), (125, 106, 138, 30)), 16)
def _body():
    leuchten3(); q, _ = part("Body", (0, 0, 110)); pk.ybody(q, ((-76, 72, 150, 38), (-50, 62, 164, 47), (-14, 62, 160, 50)), vi, n=16, ex=.74, front="vi_d", back="vi_d")
    q, _ = part("Hinterleib", (0, -8, 118), "Body"); pk.ybody(q, BT, vi, n=20, ex=.86, front="vi_d", back="vi_d"); panzerung(q, BT, (-24, 10, 46, 82, 114), (-58, -16, 26, 66, 90), 8, ex=.86, seed=6, versatz=.5, k=.84)
    platten(q, "back", [(0, 124, 20, 16, "vi_l"), (30, 134, 13, 15, "vi"), (-30, 134, 13, 15, "vi"), (0, 98, 20, 12, "vi")], 6)
    for (y, z), (ty, tz), r in (((-18, 164), (-11, 184), 9), ((4, 174), (13, 199), 12), ((32, 178), (39, 206), 13), ((60, 177), (66, 205), 13), ((86, 168), (91, 196), 12), ((104, 156), (112, 186), 11)): kristall(q, (0, y, z), (0, ty, tz), r, r * .92, waist=.3, voll=.55, keys=KRI)
    for s in (1, -1):
        kristall(q, (s * 25, 36, 172), (s * 30, 38, 200), 11, 10, waist=.3, voll=.55, keys=KRI); kristall(q, (s * 43, 42, 160), (s * 48, 44, 186), 9, 8.5, waist=.3, voll=.55, keys=KRI)
        glut(q, "left" if s > 0 else "right", [(70, 137), (76, 129), (78, 121), (75, 111), (70, 105)], 4.4)
BEINE = (((36, -50, 84), (51, -64, 104), (60, -84, 73), (65, -96, 41), (67, -105, 1)), ((44, -28, 86), (74, -33, 109), (90, -40, 76), (97, -45, 42), (101, -49, 1)), ((48, 6, 88), (88, 11, 113), (109, 17, 80), (121, 21, 44), (127, 25, 3)), ((36, 50, 84), (46, 74, 108), (46, 90, 76), (42, 100, 44), (38, 108, 4)))
VER = (10, 32, 22, -32)
def _legs():
    for s in (1, -1):
        for i, B in enumerate(BEINE):
            w = lambda k: (.15, .5, .85, 1, 1)[k] * (VER[i] if s < 0 else 0); P_ = [(s * p[0], p[1] + w(k), p[2]) for k, p in enumerate(B)]; q, _ = part(f"Leg{i + 1}{LR(s)}", P_[0], "Body"); r = 10.8; m = lambda k, f: (*P_[k], r * f, r * f * 1.04); up = (0, 1, 0)
            q2 = V(P_[1]).lerp(V(P_[2]), .5); beinkette(q, [m(0, 1.1), m(1, 1.3), m(2, 1.08), m(3, .96)], ("vi_d", "vi", "vi_d"), up); kissen(q, P_[1], (r * 1.12, r * 1.16, 10), "vi_l", tuple(V((s * .35, 0, 1))), (0, 1, 0), .3, .7)
            A, E = V(P_[1]), V(P_[2]); u = (E - A).normalized(); y_ = V((0, 1, 0)); y_ = (y_ - u * y_.dot(u)).normalized(); x_ = u.cross(y_); x_ = x_ if x_.x * s > 0 else -x_
            for n_, t_ in ((x_, y_), (-y_, x_), (y_, x_)):                                     # Platte + Leuchtwinkel aussen und vorne
                M_ = A.lerp(E, .56); L = (E - A).length; kissen(q, tuple(M_ + n_ * r * 1.03), (r * .9, 4.4, L * .4), "vi_l", tuple(n_), tuple(-u), .16, .86); e = n_ * (r * 1.03 + 4.8); a0, a1 = A.lerp(E, .3), A.lerp(E, .8); g = -1 if t_ is y_ else 1
                Z = n_ is not y_ and [a0 + e + t_ * (g * r * .28), a1 + e + t_ * (g * r * .62), a1 + e - t_ * (g * r * .5)]; Z and (band(q, Z, n_, 7, 4, "gl_d"), band(q, [z + n_ * 1.6 for z in Z], n_, 4.2, 3, "gl_l"))
                A2, E2 = E, V(P_[3]); n2 = (n_ - (E2 - A2).normalized() * n_.dot((E2 - A2).normalized())).normalized(); kissen(q, tuple(A2.lerp(E2, .52) + n2 * r * .96), (r * .76, 4, (E2 - A2).length * .4), "vi", tuple(n2), tuple(-(E2 - A2)), .16, .84)
            kristallfuss(q, tuple(V(P_[3]).lerp(V(P_[4]), -.06)), P_[4], r * 1.2, (("ak_d", "ak_d"), ("ak", "ak_d"), ("ak_l", "ak"), ("ak", "ak_d")))
def _head():
    q, _ = part("Head", (0, -52, 122), "Body"); HT = pk.dicht(((-124, 90, 128, 28), (-117, 82, 150, 40), (-102, 76, 163, 47), (-80, 74, 172, 50), (-56, 80, 174, 48), (-40, 90, 168, 42)), 13); pk.ybody(q, HT, vi, n=16, ex=.72, front="vi_d", back="vi_d")
    panzerung(q, HT, (-98, -78, -58, -42), (-30, -2, 26, 56, 90), 6, ex=.72, seed=8); platten(q, "top", [(0, -106, 23, 10, "vi_l")], 6); balken(q, (-23, -116, 152), (23, -116, 152), (0, -1, .8), 17, 10, "vi_l", 17); kissen(q, (0, -122, 95), (17, 7, 8), "vi_l", (0, -1, -.15)); kissen(q, (0, -114, 80), (15, 6, 8), "vi_d", (0, -1, -.3))
    leuchtauge(q, sitz(q, (0, -122, 131), (0, -1, .12), 17, 17, 3, 1), (0, -1, .12), 17, 1.3)
    for s in (1, -1):
        [leuchtauge(q, sitz(q, c_, n_, 11, 11, 1, .9), n_, 9, 1.5) for c_, n_ in (((s * 36, -108, 122), (s * .7, -1, .05)), ((s * 27, -115, 100), (s * .5, -1, -.08)))]
        balken(q, (s * 21, -118, 141), (s * 57, -86, 157), (s * .45, -.8, .5), 14, 15, "vi_l", 16); kissen(q, (s * 48, -88, 116), (13, 5, 11), "vi", (s, -.45, 0)); kissen(q, (s * 40, -96, 90), (13, 5, 9), "vi_d", (s, -.7, -.2))
        z_, _ = part(f"Zahn{LR(s)}", (s * 16, -112, 84), "Head"); reisszahn(z_, (s * 16, -114, 88), (s * 14, -113, 60), 7.6, ("ex_l", "ex"), 3)
STEPS = [("body", _body), ("legs", _legs), ("head", _head)]
haupt("Vielaugenspinne", "vielaugenspinne", COL, FUR, STEPS, HERE, AZ, [("Head", .6), ("Zahn", .6), ("Leg", .6)], [((0, -120, 120), 0, 5, 200), ((0, -100, 120), 70, 5, 260), ((90, -60, 60), 45, 10, 240), ((0, 60, 140), 150, 30, 330)], TV, runden=4)
