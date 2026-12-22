"""Eis-Rentier - Bubble-Safari-Pet (Schnee, Legendaer) nach Konzepte/ansichten-schnee-selten.webp Zeile 2. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
import _tier; importlib.reload(_tier)
pk.fein(dichte=15)
COL = dict(fur="#7C5642", fur_l="#94694E", fur_d="#5E4034", fur_h="#AC7E5C", spot="#45404E", cream="#E4DBD0", cream2="#CFC4BA", cream3="#F2ECE4", cgr="#A8A2A6", hoof="#343A54", hoof_l="#4A5272", nose="#23242E", rimm="#241A1C", glo="#5CE0FF", shine="#FFFFFF",
           cy_l="#A6F2FF", cy="#36C6FA", cy_d="#1C86E8", ice="#4C8CF0", ice_l="#6CB0F8", ice_d="#3464CC", mane="#7CB0EA", mane_l="#A4CDF4", mane_d="#5488D0")
FUR = ("fur", "fur_l", "fur_d", "fur_h"); fur = pk.ton(("fur", 6), ("fur_l", 4), ("fur_d", 1), ("fur_h", 1)); cre = pk.ton(("cream", 4), ("cream2", 2), ("cream3", 2)); KR = ("cy_l", "cy", "cy_d", "cy"); G_ = lambda: [M[k] for k in KR]
BT = pk.dicht(((-66, 104, 142, 24), (-54, 86, 152, 36), (-32, 80, 152, 42), (0, 84, 148, 40), (34, 86, 146, 40), (60, 76, 146, 40), (80, 84, 138, 34), (92, 100, 126, 22)), 15)
def kri(q, p, d, h, r, w=.42): pk.bp.gem(q, p3(*p), V(d), r / 100, h / 100, G_(), waist=w)
def _body():
    q, d = part("Body", (0, 0, 115))
    pk.ybody(q, BT, lambda i, j: cre(i, j) if math.sin(math.radians(pk.ang(j, 22))) < -.8 else fur(i, j), n=22, ex=.72, front="cream", back="fur")
    pk.tube(q, [(0, -44, 128, 27, 26), (0, -58, 148, 23, 24), (0, -66, 170, 20, 20)], fur, 14, seed=2)
    for v in ("left", "right"):
        for y, z, w in ((14, 126, 9), (28, 130, 8), (46, 130, 11), (56, 118, 11), (54, 102, 14), (68, 100, 11), (72, 86, 8), (74, 124, 9), (38, 112, 8), (4, 116, 8)): pk.fleck(q, v, y, z, w, w * .85, "spot", 1.6)
    # Brustlatz: dichte Zotteln
    for ri, (z, hw, y) in enumerate(((92, 14, -66), (104, 24, -74), (116, 32, -79), (128, 33, -80), (140, 28, -78), (152, 24, -82), (162, 22, -88), (172, 18, -89))):
        c = max(2, round(hw * 2 / 11))
        for k in range(c + 1): x = -hw + 2 * hw * k / c; a = (x, y + abs(x) * .55, z + 4); pk.feder(q, a, (x * .86, y - 6 + abs(x) * .55, z - 21 + abs(x) * .2), (x * .03, -1, 0), 14, (("cream", "cream3", "cream2", "cream")[(k + ri) % 4] if ri > 0 else "cgr",), 6, .3)
        if ri > 1:
            for s in (1, -1):
                for m in range(2): pk.feder(q, (s * (hw + 1), y + 18 + m * 11, z + 4), (s * (hw + 2), y + 14 + m * 12, z - 20), (s, -.4, 0), 14, (("cream", "cream2", "cream3")[(m + ri) % 3],), 5, .3)
    # Eismaehne + Kristalle auf dem Ruecken
    rnd = random.Random(4)
    for y, z, hw in ((52, 148, 14), (38, 150, 20), (24, 152, 24), (10, 153, 28), (-4, 155, 30), (-18, 158, 30), (-30, 166, 28), (-40, 176, 24), (-46, 188, 18)):
        for k in range(5):
            x = (k / 4 - .5) * 2 * hw; zz = z - (abs(x) / hw) ** 2 * (12 if y > -20 else 26); pk.feder(q, (x, y, zz), (x * 1.18, y + 21, zz - 9 + rnd.uniform(-2, 4)), (x * .04, .1, 1), 16, (("mane", "mane_l", "ice", "mane_d")[rnd.randrange(4)],), 6, .15)
    for s in (1, -1):
        for y, z in ((-34, 156), (-38, 144), (-24, 146), (-12, 142), (-44, 168), (18, 140), (34, 136), (4, 138), (-52, 178), (-50, 158), (-30, 134), (26, 128), (46, 138), (10, 128)):
            r = pk.auf(q, "left" if s > 0 else "right", y, z)
            if r: pk.feder(q, r[0], (r[0][0] + s * 4, y + 15, z - 16), (s, 0, .3), 14, (("mane", "mane_l", "ice")[int(abs(y)) % 3],), 6, .15)
        kri(q, (s * 45, -19, 107), (s * .3, .32, .95), 42, 14.5); kri(q, (s * 34, -8, 136), (s * .5, .1, 1), 28, 10)
    for y, z, h, r, dy in ((-2, 146, 34, 11, .5), (30, 146, 54, 15, .62), (56, 142, 26, 9.5, .7), (80, 132, 44, 12.5, .5), (16, 148, 20, 8, .3)): kri(q, (0, y, z), (0, dy, 1), h, r)
    T, _ = part("Tail", (0, 84, 128), "Body")
    for k, (dz, L, x, w) in enumerate(((.75, 40, 0, 17), (.45, 42, 6, 15), (.45, 42, -6, 15), (.12, 38, 0, 17), (-.2, 28, 5, 14), (-.2, 28, -5, 14))): pk.feder(T, (x * .4, 82, 126 + k), (x, 82 + L, 126 + dz * L), (x * .05, -.3, 1), w, ("cream2", "cream", "cream3") if k < 4 else ("cgr", "cream2"), 8, .2)
def _legs():
    for s in (1, -1):
        for fr in (1, 0):
            nm = f"Leg{'F' if fr else 'B'}{'L' if s > 0 else 'R'}"; off = (0 if s > 0 else -13) if fr else (0 if s > 0 else -15); q, d = part(nm, (s * 30, -40 if fr else 64, 112), "Body"); y0 = (-38 if fr else 96) + off; X = s * 38
            if fr: pk.zbody(q, pk.dicht(((18, y0 - 13, y0 + 11, 13, X), (50, y0 - 13, y0 + 9, 13, X), (72, y0 - 11, y0 + 13, 13.5, X), (90, y0 - 16, y0 + 18, 15, s * 36), (112, -58, -14, 17, s * 34), (130, -52, -18, 13, s * 32)), 11), fur, n=12, ex=.65, seed=5 + s, top="fur")
            else: pk.zbody(q, pk.dicht(((18, y0 - 15, y0 + 11, 13, X), (50, y0 - 13, y0 + 9, 13, X), (66, y0 - 17, y0 + 8, 14, X), (86, 48 + off, 92 + off * .5, 17, s * 36), (112, 38, 86, 17, s * 33), (132, 46, 80, 13, s * 29)), 11), fur, n=12, ex=.65, seed=7 + s, top="fur")
            pk._pillow0(q, (X, y0 + 6, 11), (15, 11, 10), M["hoof"], ch=.25)
            for dx in (-1, 0, 1): pk._limb0(q, [(X + dx * 10, y0 + 8, 10, 5.6, 10), (X + dx * 11, y0 - 10 - (dx == 0) * 3, 9, 6.2, 9), (X + dx * 12, y0 - 20 - (dx == 0) * 4, 6, 5.4, 6)], M["hoof_l" if dx == 0 else "hoof"], .28, (0, 0, 1))
            for k in range(12):
                a = 2 * math.pi * k / 12; c, sn = math.cos(a), math.sin(a); m_ = max(abs(c), abs(sn)) ** .5; pk._pillow0(q, (X + c * 16 / m_ * .95, y0 - 1 + sn * 16 / m_ * .95, 31.5 + k % 2), (4.9, 3.2, 6.2), M[("cy", "cy_l", "cy", "ice_l")[k % 4]], (c, sn, 0), (0, 0, 1), .2)
                       # Eisband + Zacken
            for k in range(10): a = 2 * math.pi * k / 10; c, sn = math.cos(a), math.sin(a); pk.kristall(q, (X + c * 14.5, y0 - 1 + sn * 15, 33), (c * .16, sn * .16, 1), 5, (22, 13, 18)[k % 3], ("cy_l", "cy", "cy_l", "cy_d"))
            kri(q, (X + s * 11, y0 + 8, 56 if fr else 60), (s * .5, .3, .9), 28, 8.5); kri(q, (X, y0 + 12, 36), (0, .55, .8), 23, 7)
            if not fr:
                for y, z, w in ((50, 122, 10), (64, 126, 9), (76, 116, 9), (56, 108, 12), (70, 102, 11), (82, 96, 8), (46, 98, 8), (62, 90, 9)): pk.fleck(q, "left" if s > 0 else "right", y, z, w, w * .8, "spot", 1.8)
            if fr: pk.fleck(q, "front", X, 70, 14, 12, "fur_d", 2.5)
HT = pk.dicht(((-122, 160, 177, 10), (-110, 158, 181, 13), (-98, 158, 188, 18), (-88, 158, 199, 26), (-74, 158, 206, 30), (-60, 162, 206, 29), (-46, 172, 202, 22)), 13)
def _head():
    q, d = part("Head", (0, -66, 175), "Body")
    def mat(i, j): s = math.sin(math.radians(pk.ang(j, 16))); return M["cream3"] if s < -.35 and HT[i][0] < -92 else M["fur_h"] if HT[i][0] > -96 and -.75 < s < -.1 and HT[i][0] < -62 else fur(i, j)
    pk.ybody(q, HT, mat, n=16, ex=.55, front="cream3", back="fur")
    pk._limb0(q, [(0, -92, 163, 15, 7), (0, -110, 162, 12.5, 7), (0, -126, 161, 9, 6)], M["cream3"], .3, (0, 0, 1)); pk._limb0(q, [(0, -84, 194, 9, 5), (0, -104, 184, 7.5, 5), (0, -118, 178, 6, 4)], M["fur_d"], .3, (0, 0, 1))        # Unterkiefer, dunkler Nasenruecken
    pk._pillow0(q, (0, -126, 174), (10, 7, 6.5), M["nose"], (0, -1, .2), ch=.35); pk._pillow0(q, (0, -130, 167), (4.5, 3, 4), M["nose"], ch=.3); pk._pillow0(q, (-2.5, -132.5, 176), (3, 1, 1.4), M["hoof_l"], (0, -1, .2), ch=.3)
    for s in (1, -1):
        pk.line(d, [(0, -133, 162.5), (s * 6, -131, 161), (s * 11.5, -122, 160.5), (s * 14.5, -108, 162), (s * 17, -98, 166)], 1.6, 2, (s * .5, -1, 0)); X = s * 19; n = V((s * .75, -1, .05)).normalized(); Y = pk.auf(q, "front", X, 183)[0][1]
        C = V((X, Y, 183)); sd = V((s, .75, 0)).normalized() ; E_ = lambda u, z, e: p3(*(C + sd * u + V((0, 0, 1)) * z + n * e))                                                                                              # Mandelauge: aussen hoch, innen spitz
        for O, e0, e1, key in (([(-11, -5.5), (3, -6.5), (12, -1), (14, 6), (6, 7), (-5, 3)], -5, 1.2, "rimm"), ([(-8, -3.6), (2.5, -4.4), (9.5, 0), (11, 4.4), (5, 5), (-4, 1.6)], 0, 2.4, "glo"), ([(-1, -1.6), (3, -1.8), (5.5, 1), (4, 2.8), (0, 1.4)], 0, 3.2, "shine")): pk.bp.loft(q, [[E_(u, z, e) for u, z in O] for e in (e0, e1)], M[key])
        pk.bp.hexa(q, [p3(*(C + sd * u + V((0, 0, z)) + n * -3)) for u, z in ((-15, 1), (15, 8), (15, 15), (-14, 9))], [p3(*(C + sd * u + V((0, 0, z)) + n * 7)) for u, z in ((-14, 2), (14, 8.5), (13, 13), (-13, 8))], M["fur_l"])
        pk._pillow0(q, (s * 25, -80, 169), (6, 12, 7), M["fur_h"], (s, -.3, 0), ch=.3)
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 24, -58, 192), "Head"); yo = lambda x, z: -57 + (abs(x) - 24) * .7
        with _tier.grp(e): _tier.platte(e, [(s * u, z) for u, z in OHR], yo, 4.5, "fur_l"); _tier.platte(e, [(s * u, z) for u, z in OHRI], yo, 1.6, "cream", .9, -4.6); _tier.platte(e, [(s * (43 + (u - 43) * .6), 193 + (z - 193) * .55) for u, z in OHRI], yo, 1.4, "cream3", .85, -6)
        for u, z in ((30, 186), (38, 185), (46, 188)): pk.feder(e, (s * u, yo(u, z) - 6, z), (s * (u + 9), yo(u + 9, z) - 6, z + 8), (0, -1, 0), 6, ("cream3",), 3, .2)
    for x, y, z, h, r, dx in ((0, -92, 199, 27, 10, 0), (13, -92, 200, 17, 7.5, .25), (-13, -92, 200, 17, 7.5, -.25), (6, -84, 206, 14, 6.5, .1), (-6, -84, 206, 14, 6.5, -.1), (0, -99, 197, 12, 6.5, 0)): pk.bp.gem(q, p3(x, y, z), V((dx, -.12, 1)), r / 100, h / 100, G_(), waist=.5)
OHR = ((23, 196), (30, 206), (48, 208), (64, 207), (60, 196), (50, 185), (36, 180), (25, 183)); OHRI = ((30, 195), (36, 202), (49, 204), (60, 204), (56, 195), (47, 187), (36, 184))
def _antlers():
    D, I, J = ("ice_d", "ice"), ("ice", "ice_l", "ice_d", "ice"), ("ice_l", "cy", "ice_l")
    for s in (1, -1):
        q, _ = part(f"Antler{'L' if s > 0 else 'R'}", (s * 14, -72, 204), "Head"); P = lambda *t: [(s * x, y, z, r) for x, y, z, r in t]
        pk.ast(q, P((13, -74, 201, 9), (30, -58, 209, 9), (48, -36, 214, 8.8)), D, 2); pk.ast(q, P((46, -38, 213.5, 8.8), (72, -6, 220, 8.6), (92, 22, 226, 8.2)), I, 3); pk.ast(q, P((91, 21, 225, 8), (110, 48, 235, 7.6), (121, 68, 246, 7)), J, 4)      # Hauptstange
        pk.ast(q, P((20, -72, 204, 7.4), (27, -80, 213, 7.2), (32, -87, 224, 7)), I, 5)                                                                       # vorn, kurz
        pk.ast(q, P((62, -18, 218, 8.2), (72, -10, 236, 8), (76, -4, 250, 7.8)), I, 6); pk.ast(q, P((76, -5, 249, 7.6), (80, 3, 259, 7.4), (84, 5, 266, 7)), J, 7); pk.ast(q, P((75, -8, 238, 8), (66, -24, 244, 8), (52, -32, 253, 7.6), (48, -32, 264, 7)), J, 8)
        pk.ast(q, P((56, -26, 216, 7.6), (65, -48, 224, 8), (68, -60, 238, 7.4)), I, 9); pk.ast(q, P((90, 20, 226, 7.6), (90, 42, 239, 7.4), (86, 54, 252, 7)), J, 10)
        for (x, y, z), d_, h, r in (((32, -88, 222), (.05, -.08, 1), 26, 10), ((84, 5, 263), (.08, .05, 1), 29, 11.5), ((47, -31, 262), (.1, .05, 1), 25, 10.5), ((57, -28, 256), (.55, .15, .8), 17, 8), ((68, -61, 239), (.05, -.1, 1), 30, 10.5), ((86, 55, 251), (-.02, .2, 1), 35, 11.5),
                                    ((121, 69, 244), (.18, .35, 1), 31, 11.5), ((100, 30, 223), (.8, .35, -.1), 24, 9.5), ((108, 50, 236), (.75, .3, .5), 15, 7), ((68, -10, 222), (.4, .3, -.5), 12, 6.5)):
            pk.bp.gem(q, p3(s * x, y, z), V((s * d_[0],) + d_[1:]), r / 100, h / 100, G_(), waist=.45)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("antlers", _antlers)]
pk.main("Eisrentier", "eisrentier", 0, COL, FUR, STEPS, HERE, light=1.15, glow={"cy": .45, "glo": .8}, passform=dict(grob=("Antler",), runden=2, keep=[("Head", .4), ("Ear", .4), ("Antler", .3)]), shots=[((0, -100, 190), 25, 8, 130), ((40, 0, 130), 75, 10, 200)])
