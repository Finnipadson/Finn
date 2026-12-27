"""Void-Wurm - Bubble-Safari-Pet (Void, selten) nach Konzepte/ansichten-voidwurm.webp. KEINE Plattform. x aus FRONT, y aus SIDE. Hals und Schwanz in Glieder geteilt."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _void import *
los()
COL = dict(FARBEN, **VOID); COL.update(ex="#BFA8EE", ex_l="#D6C6FA", ex_d="#9A82CE", ak="#A83CF0", ak_l="#DC70FF", ak_d="#6C24C0", ey="#3FDCFF", ey_l="#BDF8FF", ey_d="#1590C8"); FUR = ("vi", "vi_l", "vi_d", "ex"); AZ = 90; vi = vt(5, 1, 4)
def rk(o=0):
    """Ringfarbe: oben heller, unten dunkler, Facetten im Wechsel."""
    return lambda w, i: "vi_n" if i in (0, 3) and False else ("vi_l", "vi", "vi", "vi_l", "vi", "vi_d", "vi_d", "vi", "vi_d", "vi", "vi_l", "vi")[(int(w / 30) + o) % 12]
def _body():
    gluehen(("gl", "gl_l", "gl_d", "ey", "ey_l", "ey_d")); q, _ = part("Body", (0, -50, 30)); BT = pk.dicht(((-122, 5, 38, 44), (-108, 2, 46, 58), (-82, 1, 58, 69), (-44, 1, 62, 71), (-8, 2, 60, 66)), 18); pk.ybody(q, BT, vi, n=16, ex=.7, front="vi_d", back="vi_d")
    for s in (1, -1): platten(q, "left" if s > 0 else "right", [(-78, 30, 15, 25, "vi_l", 14), (-46, 30, 14, 26, "vi", 8), (-18, 30, 12, 26, "vi_l")], 5)
    ringstueck(q, (0, -69, 42), (0, -61, 92), (63, 48), (57, 42), rk()); bauchplatte(q, 39, 40, 1, -132, -141, -122, zm=26, rund=5, tief=40); bauchplatte(q, 37, 86, 38, -112, -143, -139, rund=5, tief=46, v=11)
    for s in (1, -1): v = "left" if s > 0 else "right"; glut(q, v, [(-98, 32), (-88, 43), (-90, 53), (-78, 60)], 5); glut(q, v, [(-82, 72), (-77, 86)], 4)
def _hals():
    q, _ = part("Neck", (0, -60, 88), "Body"); ringstueck(q, (0, -52, 84), (0, -41, 132), (56, 47), (51, 40), rk(1)); bauchplatte(q, 34, 124, 80, -90, -125, -121, rund=5, tief=46, v=11)
    for s in (1, -1): glut(q, "left" if s > 0 else "right", [(-82, 98), (-76, 106), (-58, 109)], 4.6); glut(q, "left" if s > 0 else "right", [(-60, 122), (-55, 132)], 4)
    q, _ = part("Neck2", (0, -42, 128), "Neck"); ringstueck(q, (0, -34, 122), (0, -24, 168), (50, 45), (46, 38), rk(3)); bauchplatte(q, 30, 158, 117, -68, -101, -98, rund=5, tief=44, v=11)
    ringstueck(q, (0, -24, 160), (0, -27, 206), (47, 40), (41, 34), rk(2))
    for s in (1, -1): glut(q, "left" if s > 0 else "right", [(-54, 136), (-50, 142), (-38, 143)], 4.4); glut(q, "left" if s > 0 else "right", [(-46, 158), (-42, 168), (-34, 171)], 4); glut(q, "left" if s > 0 else "right", [(-44, 180), (-42, 192)], 3.6)
HT = pk.dicht(((-138, 184, 222, 34), (-122, 182, 237, 43), (-100, 178, 249, 48), (-74, 176, 257, 50), (-48, 184, 254, 46), (-28, 194, 240, 36)), 16)
def _head():
    q, _ = part("Head", (0, -48, 200), "Neck2"); pk.ybody(q, HT, vi, n=16, ex=.68, front="vi_d", back="vi_d")
    keil(q, ((-159, 18, 184, 200), (-146, 28, 181, 208), (-122, 34, 180, 214)), "vi"); platte_y(q, ((-158, 11, 200), (-146, 14, 208), (-134, 15, 219)), "vi_l", .8, 5); klotz(q, [(-14, 205), (14, 205), (17, 197), (8, 188), (-8, 188), (-17, 197)], -165, -148, "vi_l", .84)
    for s in (1, -1): kissen(q, (s * 7, -164, 196), (4, 2.4, 3), "nase", (s * .3, -1, 0))
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((-150, 22, 177, 184), (-124, 28, 172, 184), (-108, 30, 150, 184), (-92, 30, 146, 184))], M["mund"]); kissen(q, (0, -110, 166), (22, 3, 14), "mund_d", (0, -1, 0))
    leuchtauge(q, sitz(q, (0, -134, 230), (0, -1, .75), 9, 9, 2, .9), (0, -1, .75), 10.5, 1.35, 1.15)
    klotz(q, [(-14, 246), (14, 246), (17, 262), (0, 279), (-17, 262)], -116, -94, "vi_l", .86); platte_y(q, ((-104, 14, 258), (-80, 15, 262), (-56, 14, 260), (-36, 11, 250)), "vi_l", .8, 7)
    for s in (1, -1):
        zorn(q, s, (27, -132, 213), (.78, -1, .08), 15.5, 11.5, (.06, .55), ("rimm", "ey", "eye"), "ey_l"); balken(q, (s * 12, -141, 223), (s * 50, -98, 246), (s * .5, -.6, .75), 17, 14, "vi_l", 22)
        kissen(q, (s * 26, -146, 193), (13, 6, 9), "vi_l", (s * .8, -.7, 0)); kissen(q, (s * 43, -112, 196), (14, 6, 12), "vi_l", (s, -.4, 0)); kissen(q, (s * 24, -100, 256), (11, 7, 13), "vi", (s * .5, -.4, 1), (0, 1, .4))
        balken(q, (s * 38, -104, 190), (s * 27, -116, 146), (s, -.5, 0), 26, 9, "vi", 18); kissen(q, (s * 38, -92, 172), (15, 6, 15), "vi_l", (s, -.3, -.1))
        for a, b, w, k in (((48, -96, 214), (64, -54, 200), 14, 0), ((46, -92, 196), (62, -52, 180), 14, 1), ((46, -76, 232), (62, -40, 222), 13, 1), ((34, -58, 244), (44, -14, 226), 13, 0), ((36, -56, 216), (46, -4, 208), 13, 1)): f(q, a, b, w, 10, ((("vi_d", "vi_n"), ("vi", "vi_d"), ("vi_l", "vi"), ("vi_l", "vi")), (("vi_n", "vi_n"), ("vi_d", "vi_n"), ("vi", "vi_d"), ("vi", "vi_d")))[k], (0, -.2, 1), s, voll=.88)
        reisszahn(q, (s * 22, -146, 188), (s * 21, -144, 157), 8, ("tooth", "zahn_d"), 2); reisszahn(q, (s * 8, -156, 185), (s * 8, -154, 167), 5, ("tooth", "zahn_d"), 1)
        h, _ = part(f"Horn{LR(s)}", (s * 32, -80, 252), "Head"); HK = (("ak_d", "ak_d"), ("ak", "ak_d"), ("ak_l", "ak"), ("ak_l", "ak"), ("ak_l", "ak"), ("ak_l", "ak"))
        for P_ in ([(28, -92, 252, 12), (40, -76, 266, 14), (46, -54, 280, 11), (39, -32, 289, 6.5), (27, -12, 297, .9)], [(42, -70, 244, 11), (56, -48, 260, 13), (63, -22, 270, 10), (62, 2, 272, 5.5), (56, 21, 268, .9)], [(48, -60, 224, 10), (69, -38, 235, 13), (82, -10, 243, 10), (84, 16, 243, 5.6), (79, 39, 234, .9)]): horn(h, glatt([(s * x, y, z, w) for x, y, z, w in P_], 2), (("ak_d", "ak_d"), ("ak_d", "ak"), ("ak_d", "ak"), ("ak", "ak_l"), ("ak", "ak_l"), ("ak_l", "ak_l"), ("ak", "ak_l")), 6)
    j, _ = part("Jaw", (0, -100, 168), "Head"); keil(j, ((-139, 17, 130, 141), (-128, 23, 127, 143), (-112, 28, 132, 153), (-96, 32, 148, 176)), "vi"); pk.bp.loft(j, [[p3(x * w, y, z + e) for x, e in ((-1, -3), (1, -3), (1, 1.6), (-1, 1.6))] for y, z, w in ((-135, 141, 14), (-126, 144, 18), (-112, 154, 22), (-98, 174, 25))], M["mund"]); pk.bp.loft(j, [[p3(x * w, y, z + e) for x, e in ((-1, 0), (1, 0), (.8, 5), (-.8, 5))] for y, z, w in ((-126, 145, 8), (-114, 153, 10), (-100, 168, 11))], M["zu"])
    kissen(j, (0, -139, 135), (15, 5, 7), "vi_l", (0, -1, -.1))
    for s in (1, -1): reisszahn(j, (s * 13, -134, 139), (s * 13, -138, 162), 6.4, ("tooth", "zahn_d")); reisszahn(j, (s * 20, -120, 146), (s * 20, -122, 162), 4.4, ("tooth", "zahn_d")); kissen(j, (s * 27, -116, 148), (13, 4, 8), "vi_l", (s, -.3, -.2), (0, .5, 1))
def _tail():
    for i, (c0, c1, r0, r1, pv) in enumerate((((0, -14, 31), (0, 38, 35), (62, 32), (56, 35), -10), ((0, 28, 35), (0, 72, 35), (55, 35), (47, 34), 30), ((0, 64, 33), (0, 99, 29), (45, 33), (37, 28), 66), ((0, 90, 28), (0, 114, 26), (36, 27), (27, 20), 92))):
        q, _ = part("Tail" + ("" if i == 0 else str(i + 1)), (0, pv, 30), "Body" if i == 0 else "Tail" + ("" if i == 1 else str(i))); ringstueck(q, c0, c1, r0, r1, rk(i))
    flamme(q, (0, 106, 25), (0, 163, 21), 18, 18, ref=(1, 0, 0), waist=.34, voll=.6, keys=KRI)
STEPS = [("body", _body), ("hals", _hals), ("head", _head), ("tail", _tail)]
haupt("Voidwurm", "voidwurm", COL, FUR, STEPS, HERE, AZ, [("Head", .55), ("Jaw", .55), ("Horn", .5)], [((0, -140, 205), 0, 5, 220), ((0, -100, 205), 70, 5, 270), ((60, -60, 90), 60, 10, 280), ((0, 40, 120), 150, 25, 380)], dict(TV, ey=1.1, ey_l=1.5, ey_d=.75), runden=4)
