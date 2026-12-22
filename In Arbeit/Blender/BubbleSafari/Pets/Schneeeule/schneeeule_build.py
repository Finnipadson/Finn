"""Schneeeule - Bubble-Safari-Pet nach Konzepte/ansichten-schnee.webp Zeile 2 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.0045, dichte=14)
COL = dict(we="#F4F4FF", we_l="#FFFFFF", we_d="#D8DAF0", la="#A6AECB", la_l="#C4CAE0", la_d="#8892B8", dk="#545E88", dk_l="#6A76A2", ice="#7CC6F8", ice_l="#B4E4FF", ice_d="#58AEF2", schn="#343850", schn_l="#4A5070", tal="#5C5258", tal_l="#786C70", tal_d="#403A42", rimm="#14141E", yel="#FFCC1E", yel_h="#FF9E0E", eye="#120C08", shine="#FFFFFF", brow="#4A5284")
FUR = ("we", "we_l", "we_d", "la", "la_l", "la_d", "dk", "dk_l"); we = pk.ton(("we", 3), ("we_l", 2), ("we_d", 2)); la = pk.ton(("la", 2), ("la_l", 2), ("la_d", 1), ("we_d", 1))
BT = pk.dicht(((26, -30, 34, 32), (40, -44, 50, 46), (66, -54, 60, 53), (92, -56, 57, 54), (116, -54, 47, 50), (128, -46, 38, 45)), 16)
def dach(q, view, rows, keys, L=26, w=18, d=(0, 0, -1), th=5, tip=.05, tgt=None, jit=0, heb=2.0, zack=None):
    """Federkleid wie Dachziegel: rows = [(z, [u, ...])]; Treffer zuerst sammeln, unterste Reihe zuerst; keys = Liste oder f(u, z, k); zack(u) senkt die Spitzen (V-Form)."""
    ax = V({"left": (1, 0, 0), "right": (-1, 0, 0), "front": (0, -1, 0), "back": (0, 1, 0)}[view]); H = [(i, k, u, z, pk.auf(q, view, u, z - (zack(u) if zack else 0))) for i, (z, us) in enumerate(rows) for k, u in enumerate(us)]
    for i, k, u, z, h in reversed(H):
        if not h or V(h[1]).dot(ax) < .3: continue
        n = V(h[1]); n = V((n.x, n.y, n.z * .5)).normalized(); dd = V(d); dd = (dd - n * dd.dot(n)).normalized(); e0 = V(h[0]) + n * (heb + (k % 2) * 1.2) - dd * 5; key = keys(u, z, i + k) if callable(keys) else keys[(i * 3 + k) % len(keys)]
        pk.feder(tgt or q, e0, e0 + dd * L + n * 2.2, n, w, key if isinstance(key, tuple) else (key,), th, tip)
def reihe(z0, z1, dz, hw, du): return [(z0 - i * dz, [-w + (2 * w) * k / m for k in range(m + 1)]) for i in range(int((z0 - z1) / dz) + 1) for w in [hw(z0 - i * dz) - (i % 2) * du / 2] for m in [max(1, round(2 * w / du))]]
def _body():
    q, d = part("Body", (0, 0, 80)); pk.zbody(q, BT, lambda i, j: la(i, j), n=20, ex=.8, seed=3, top="we", bottom="la")
    dach(q, "front", reihe(74, 36, 12, lambda z: 48 - max(0, 60 - z) * .5, 15), ("la", "la_l", "la_d", "we_d", "la"), 21, 17)                                       # Bauch blaugrau
    dach(q, "front", [(90, (-42, -28, -14, 0, 14, 28, 42)), (80, (-34, -20, -7, 7, 20, 34))], (("ice_l", "ice"), ("ice", "ice_d"), ("ice", "ice")), 26, 17, zack=lambda u: 16 - abs(u) * .45, heb=3.4)       # hellblaues V
    dach(q, "front", [(124, (-42, -28, -14, 0, 14, 28, 42)), (112, (-36, -22, -7, 7, 22, 36)), (102, (-40, -27, -13, 0, 13, 27, 40))], ("we_l", "we", "we_l", "we_d"), 30, 18, zack=lambda u: 12 - abs(u) * .36, heb=5)   # weisser Latz, spitz
    dach(q, "back", reihe(126, 44, 12.5, lambda z: 40, 17), lambda u, z, k: ("dk_l", "we_l", "la_d")[k % 3] if z > 116 else ("la_d", "la") if abs(u) > 30 else (("we_l", "we_d"), ("we", "la_l"), ("we_l", "la"), ("we", "we_d"))[k % 4], 29, 21, th=6)       # Rueckenmantel
    for s in (1, -1):
        v = "left" if s > 0 else "right"; l, _ = part(f"Leg{LR(s)}", (s * 30, 0, 32), "Body"); pk.limb(l, [(s * 28, 2, 36, 17, 18), (s * 29, 0, 20, 12, 13)], lambda j: M["we_d"]); pk._limb0(l, [(s * 29, 0, 24, 8, 9), (s * 30, 0, 8, 9, 10)], M["tal"], .3, (0, -1, 0))
        for x, y in ((14, -14), (24, -17), (34, -17), (43, -12), (45, 2), (43, 14), (30, 18), (18, 16)): c = V((x - 29, y, 0)).normalized(); e0 = V((s * x, y, 37)); pk.feder(l, e0, e0 + V((s * c.x * .15, c.y * .15, -1)) * 21, (s * c.x, c.y, .1), 12, (("we_l", "la_l", "we_d")[int(x) % 3],), 5, .08)
        with grp(l):
            for k, (dx, L) in enumerate(((-13, 25), (-4.5, 30), (4.5, 30), (13.5, 25))): x = 31 + dx; x1 = x + dx * .3; pk._limb0(l, [(s * x, 4, 9, 4.4, 8), (s * x1, -L * .5, 8.5, 4.6, 7.5), (s * x1, -L * .85, 6.5, 4.2, 6)], M[("tal", "tal_l")[k % 2]], .3, (0, 0, 1)); pk._limb0(l, [(s * x1, -L * .8, 7, 3.4, 5), (s * x1, -L - 7, 4, 2.4, 4)], M["schn"], .3, (0, 0, 1))
            pk._limb0(l, [(s * 31, 4, 9, 9, 8), (s * 31, 20, 8, 6, 7), (s * 31, 30, 6, 4, 6)], M["tal"], .3, (0, 0, 1)); pk._limb0(l, [(s * 31, 28, 6, 3.6, 5), (s * 31, 38, 4, 2.6, 4)], M["schn"], .3, (0, 0, 1))
        # Fluegel: lange Schwungfedern in drei Lagen (unterste zuerst), darueber gescheckte Deckfedern, vorn weisse Kante
        w_, _ = part(f"Wing{LR(s)}", (s * 48, -10, 122), "Body"); pk.ybody(w_, pk.dicht(((-46, 96, 128, 9, s * 58), (-26, 78, 138, 14, s * 61), (4, 66, 138, 15, s * 63), (34, 60, 120, 12, s * 64), (56, 58, 96, 8, s * 64)), 16), la, n=14, ex=.75, seed=4, front="we", back="la"); n = (s, -.05, .2)
        for lage, (x0, x1, w, FF) in enumerate(((66, 71, 18, (((38, 74), (110, 32), "ice"), ((30, 58), (107, 15), "ice"), ((14, 52), (88, 12), "dk"), ((4, 54), (70, 10), "ice"))), (70, 76, 19, (((34, 98), (96, 66), "ice"), ((30, 84), (98, 46), "la"), ((20, 72), (78, 26), "ice"), ((2, 66), (52, 20), "dk"), ((-14, 66), (30, 24), "ice"), ((-26, 70), (8, 27), "we"))),
                                                 (75, 80, 19, (((22, 116), (76, 94), "ice"), ((22, 102), (76, 78), "we"), ((12, 90), (62, 56), "dk"), ((-4, 84), (42, 46), "ice"), ((-20, 82), (18, 44), "la"), ((-32, 84), (-6, 46), "we"))))):
            for k, ((y0, z0), (y1, z1), c) in enumerate(FF): pk.feder(w_, (s * (x0 + (k % 2) * 1.6), y0, z0), (s * (x1 + (k % 2) * 1.6), y1, z1), n, w, dict(ice=("la_l", "ice_l", "ice", "ice"), dk=("la_d", "dk_l", "dk_l", "la_d"), la=("we_d", "la_l", "la", "ice"), we=("we", "we_l", "we_d", "ice_l"))[c], 6.5, .06)
        for i, (z, y0, y1) in enumerate(((94, -34, 24), (105, -40, 34), (116, -36, 38), (127, -30, 30), (136, -20, 22))):                                  # Deckfedern
            m = round((y1 - y0) / 14)
            for k in range(m + 1): y = y0 + (y1 - y0) * k / m; x = 79 - abs(y) * .05 - max(0, z - 112) * .42; a_ = V((s * x, y, z)); pk.feder(w_, a_, a_ + V((s * .08, .62 - (k == 0) * .3, -.72)).normalized() * 25, (s, -.05, .3), 18, ((("dk_l", "la_d"), ("we_l", "we"), ("dk", "dk_l"), ("we_d", "la_l"), ("we", "we_l"), ("la_d", "la"))[(k * 2 + i * 3 + (k + i) // 3) % 6]), 6.5, .08)
        for x, y, z, x1, y1, z1, w, ks in ((66, -46, 106, 76, -34, 34, 17, ("we_d", "la_l", "ice_l", "ice")), (56, -50, 104, 61, -42, 36, 15, ("we_d", "la", "la_l", "ice")), (76, -36, 100, 85, -18, 28, 16, ("la", "la_l", "ice", "ice_d")), (62, -52, 126, 68, -52, 66, 18, ("we_l", "we_l", "we", "la_l")), (74, -42, 122, 81, -40, 62, 16, ("we", "we_d", "la_l", "la"))): y += 7; y1 += 9; pk.feder(w_, (s * x, y, z), (s * x1, y1, z1), (s * .35, -1, .05), w, ks, 7, .25)
    t_, _ = part("Tail", (0, 44, 70), "Body")
    for x, z, x1, y1, z1, w, ks in ((-26, 64, -38, 88, 22, 19, ("ice_l", "ice", "ice")), (26, 64, 38, 88, 22, 19, ("ice_l", "ice", "ice")), (-9, 60, -15, 100, 12, 20, ("ice_l", "ice", "ice")), (9, 60, 15, 100, 12, 20, ("ice_l", "ice", "ice")), (0, 66, 0, 108, 7, 21, ("ice_l", "ice", "ice_d")), (-15, 76, -23, 90, 34, 19, ("we_d", "ice_l", "ice")), (15, 76, 23, 90, 34, 19, ("we_d", "ice_l", "ice")), (0, 80, 0, 98, 30, 22, ("ice_l", "ice_l", "ice"))): pk.feder(t_, (x, 50 + (78 - z) * -.2 + (z > 70) * 8, z), (x1, y1, z1), (0, .75, .65), w, ks, 7, .05)
HT = pk.dicht(((112, -56, 24, 42), (124, -68, 28, 54), (142, -74, 30, 58), (160, -74, 30, 56), (174, -66, 28, 50), (184, -48, 20, 36)), 16)
def _head():
    q, d = part("Head", (0, -16, 118), "Body"); pk.zbody(q, HT, lambda i, j: we(i, j) if math.sin(math.radians(pk.ang(j, 20))) < .2 else la(i, j), n=20, ex=.72, seed=8, top="we", bottom="we_d")
    for s in (1, -1): dach(q, "left" if s > 0 else "right", [(z, [y + (i % 2) * 8 for y in (-52, -36, -20, -4, 10)]) for i, z in enumerate((172, 161, 150, 139, 128, 118))], ("we_l", "la_l", "we", "la", "we_d", "la_d", "we_l"), 21, 17, (0, .55, -.8), 6, .08)
    dach(q, "back", reihe(178, 116, 11.5, lambda z: 44 - max(0, z - 160) * .6, 16), ("we", "la_d", "la_l", "we_l", "la", "dk_l", "we_d"), 24, 19, (0, .3, -1), 6, .06)                                                     # Hinterkopf gescheckt
    dach(q, "front", [(132, (-46, -32, 32, 46)), (122, (-40, -26, -13, 13, 26, 40))], ("we_l", "we", "we_d"), 21, 17, (0, -.1, -1), 6, .08)
    for x, y, z, key, b in ((0, -70, 178, "we_l", 9), (-15, -67, 179, "we", 7), (15, -67, 179, "we", 7), (0, -60, 186, "la_d", 8), (-16, -56, 185, "we_l", 8), (16, -56, 185, "we_l", 8), (-30, -54, 178, "la_d", 7), (30, -54, 178, "la_d", 7), (0, -40, 189, "dk_l", 8), (-17, -36, 187, "la", 8), (17, -36, 187, "la", 8), (0, -20, 189, "we_l", 9), (-16, -14, 186, "dk_l", 8), (16, -14, 186, "dk_l", 8), (0, 2, 187, "la_d", 9)): pk._pillow0(q, (x, y, z), (b, 9, 6), M[key], (0, -.4, 1), (0, 1, .3), .25)      # Oberkopf
    with grp(q):
        pk._pillow0(q, (0, -80, 168), (8.5, 6, 17), M["we_l"], (0, -1, .15), ch=.25)
        pk.bp.loft(q, [[p3(x * f, y, z0 + (z - z0) * g) for x, z in ((-12.5, 142), (-5, 131), (5, 131), (12.5, 142), (6.5, 154), (-6.5, 154))] for y, f, g, z0 in ((-68, 1, 1, 142), (-84, .95, 1, 142), (-94, .6, .8, 141))], M["schn"])                                     # Schnabel: breit, kurz, Haken
        pk.bp.loft(q, [[p3(x, y, z) for x, z in ((-5.5, za), (5.5, za), (6.5, zb), (-6.5, zb))] for y, za, zb in ((-80, 128, 146), (-96, 127, 145), (-99, 131, 141))], M["schn_l"]); pk.bp.loft(q, [[p3(x * f, y, z) for x, y in ((-5, -95), (5, -95), (4, -82), (-4, -82))] for z, f in ((133, 1), (125, .85), (116, .35))], M["schn"])
    for s in (1, -1):
        blick(q, s, 26.5, 151, 12.5, 8.5, 5.5, .42, ("rimm", "yel", "eye", "shine"), None, 8, 8, (-.62, .38), rand=2.0, yel2=None, y=-79)
        n = V((s * .42, -1, 0)).normalized()
        for x0, z0, x1, z1, h, key, vor in ((8, 155, 33, 165.5, 11, "we_l", 0), (31, 163, 51, 172, 12, "schn_l", -1), (46, 158, 57, 164, 13, "dk_l", -4), (14, 134, 42, 137, 7, "we_l", -3)): pk.bp.hexa(q, [p3(s * x0, -66 + x0 * .3, z0), p3(s * x1, -66 + x1 * .3, z1), p3(s * x1, -66 + x1 * .3, z1 + h), p3(s * x0, -66 + x0 * .3, z0 + h)], [p3(s * x0, -85 - vor + x0 * .35, z0), p3(s * x1, -85 - vor + x1 * .35, z1), p3(s * x1, -83 - vor + x1 * .35, z1 + h), p3(s * x0, -83 - vor + x0 * .35, z0 + h)], M[key])
        e, _ = part(f"Ear{LR(s)}", (s * 38, -40, 172), "Head")
        for x, y, z, dx, dy, L, w, ks in ((40, -50, 166, .5, .4, 52, 17, ("dk", "dk_l", "la_d")), (45, -42, 163, .62, .75, 50, 16, ("la", "la_d", "dk_l")), (34, -42, 171, .3, .75, 48, 16, ("la_l", "la", "la_d")), (49, -34, 158, .75, 1.0, 44, 15, ("ice_d", "ice", "ice_l")), (40, -30, 165, .5, 1.25, 50, 15, ("la_d", "ice", "ice_l")), (51, -48, 158, .9, .35, 32, 13, ("la_l", "we_d"))): a_ = V((s * x, y, z)); pk.feder(e, a_, a_ + V((s * dx, dy, 1)).normalized() * L, (s * .5, -.8, .5), w, ks, 7, .06)
STEPS = [("body", _body), ("head", _head)]
pk.main("Schneeeule", "schnee", 1, COL, FUR, STEPS, HERE, side_az=80, light=1.0, passform=dict(runden=2, far=18, keep=[("Head", .5)]), shots=[((0, -50, 150), 10, 4, 220), ((60, 20, 90), 80, 10, 280)])
