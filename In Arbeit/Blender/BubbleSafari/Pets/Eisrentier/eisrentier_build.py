"""Eis-Rentier - Bubble-Safari-Pet (Schnee, Legendaer) nach Konzepte/ansichten-schnee-selten.webp Zeile 2. KEINE Plattform."""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(fur="#7C5642", fur_l="#94694E", fur_d="#5E4034", fur_h="#AC7E5C", spot="#45404E", cream="#E4DBD0", cream2="#CFC4BA", cream3="#F2ECE4", cgr="#A8A2A6", hoof="#343A54", hoof_l="#4A5272", nose="#23242E", rimm="#241A1C", glo="#5CE0FF", shine="#FFFFFF",
           cy_l="#A6F2FF", cy="#36C6FA", cy_d="#1C86E8", ice="#4C8CF0", ice_l="#6CB0F8", ice_d="#3464CC", mane="#7CB0EA", mane_l="#A4CDF4", mane_d="#5488D0")
FUR = ("fur", "fur_l", "fur_d", "fur_h"); fur = pk.ton(("fur", 6), ("fur_l", 3), ("fur_d", 2), ("fur_h", 1)); cre = pk.ton(("cream", 4), ("cream2", 2), ("cream3", 2)); KR = ("cy_l", "cy", "cy_d", "cy"); G_ = lambda: [M[k] for k in KR]
BT = pk.dicht(((-66, 104, 142, 24), (-54, 86, 152, 36), (-32, 80, 152, 42), (0, 84, 148, 40), (34, 86, 146, 40), (60, 76, 146, 40), (80, 84, 138, 34), (92, 100, 126, 22)), 12)
def kri(q, p, d, h, r, w=.42): pk.bp.gem(q, p3(*p), V(d), r / 100, h / 100, G_(), waist=w)
def _body():
    q, d = part("Body", (0, 0, 115))
    pk.ybody(q, BT, lambda i, j: cre(i, j) if math.sin(math.radians(pk.ang(j, 22))) < -.8 else fur(i, j), n=22, ex=.72, front="cream", back="fur")
    pk.tube(q, [(0, -44, 128, 27, 26), (0, -58, 148, 23, 24), (0, -66, 170, 20, 20)], fur, 14, seed=2)
    for v in ("left", "right"):
        for y, z, w in ((14, 126, 9), (28, 130, 8), (46, 130, 11), (56, 118, 11), (54, 102, 14), (68, 100, 11), (72, 86, 8), (74, 124, 9), (38, 112, 8), (4, 116, 8)): pk.fleck(q, v, y, z, w, w * .85, "spot", 1.6)
    # Brustlatz: dichte Zotteln
    for ri, (z, hw, y) in enumerate(((92, 14, -66), (104, 24, -74), (116, 32, -79), (128, 33, -80), (140, 28, -78), (152, 22, -76), (163, 16, -76))):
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
        for y, z in ((-34, 156), (-38, 144), (-24, 146), (-12, 142), (-44, 168), (18, 140), (34, 136), (4, 138)):
            r = pk.auf(q, "left" if s > 0 else "right", y, z)
            if r: pk.feder(q, r[0], (r[0][0] + s * 4, y + 15, z - 16), (s, 0, .3), 14, (("mane", "mane_l", "ice")[int(abs(y)) % 3],), 6, .15)
        kri(q, (s * 44, -14, 126), (s * .55, .12, .75), 40, 11.5); kri(q, (s * 44, -16, 124), (s * .1, -.35, -.9), 18, 9); kri(q, (s * 30, -10, 142), (s * .55, .1, 1), 26, 9)
    for y, z, h, r, dy in ((0, 148, 30, 10, .45), (30, 146, 54, 15, .62), (58, 142, 24, 9, .7), (82, 134, 40, 12, .55), (16, 148, 20, 8, .3)): kri(q, (0, y, z), (0, dy, 1), h, r)
    T, _ = part("Tail", (0, 84, 128), "Body")
    for k, (dz, L, x, w) in enumerate(((.75, 40, 0, 17), (.45, 42, 6, 15), (.45, 42, -6, 15), (.12, 38, 0, 17), (-.2, 28, 5, 14), (-.2, 28, -5, 14))): pk.feder(T, (x * .4, 82, 126 + k), (x, 82 + L, 126 + dz * L), (x * .05, -.3, 1), w, ("cream2", "cream", "cream3") if k < 4 else ("cgr", "cream2"), 8, .2)
def _legs():
    for s in (1, -1):
        for fr in (1, 0):
            nm = f"Leg{'F' if fr else 'B'}{'L' if s > 0 else 'R'}"; off = (0 if s > 0 else -13) if fr else (0 if s > 0 else -15); q, d = part(nm, (s * 30, -40 if fr else 64, 112), "Body"); y0 = (-38 if fr else 96) + off; X = s * 38
            if fr: pk.zbody(q, pk.dicht(((18, y0 - 13, y0 + 11, 13, X), (50, y0 - 13, y0 + 9, 13, X), (72, y0 - 11, y0 + 13, 13.5, X), (90, y0 - 16, y0 + 18, 15, s * 36), (112, -58, -14, 17, s * 34), (130, -52, -18, 13, s * 32)), 11), fur, n=12, ex=.65, seed=5 + s, top="fur")
            else: pk.zbody(q, pk.dicht(((18, y0 - 15, y0 + 11, 13, X), (50, y0 - 13, y0 + 9, 13, X), (66, y0 - 17, y0 + 8, 14, X), (86, 48 + off, 92 + off * .5, 17, s * 36), (112, 38, 86, 17, s * 33), (132, 46, 80, 13, s * 29)), 11), fur, n=12, ex=.65, seed=7 + s, top="fur")
            for dx in (-1, 1): pk.limb(q, [(X + dx * 7, y0 + 12, 9, 6.6, 8), (X + dx * 7.5, y0 - 12, 9, 7.2, 9), (X + dx * 8, y0 - 26, 6, 6, 6)], M["hoof" if dx > 0 else "hoof_l"], .25, (0, 0, 1))
            pk.limb(q, [(X, y0 - 1, 25, 15.5, 16), (X, y0 - 1, 36, 15.5, 16)], lambda j: M[("cy", "cy_l", "cy", "cy_d")[j % 4]], .25)            # Eisband + Zacken
            for k in range(10): a = 2 * math.pi * k / 10; c, sn = math.cos(a), math.sin(a); pk.kristall(q, (X + c * 14.5, y0 - 1 + sn * 15, 31), (c * .16, sn * .16, 1), 4.6, (22, 15, 19)[k % 3], ("cy_l", "cy", "cy_l", "cy_d"))
            kri(q, (X + s * 11, y0 + 8, 56 if fr else 60), (s * .5, .3, .9), 28, 8.5); kri(q, (X, y0 + 12, 36), (0, .55, .8), 23, 7)
            if fr: pk.fleck(q, "front", X, 70, 14, 12, "fur_d", 2.5)
HT = pk.dicht(((-122, 160, 178, 12), (-112, 158, 183, 15), (-98, 158, 190, 19), (-88, 158, 200, 27), (-74, 158, 206, 30), (-60, 164, 206, 28), (-50, 172, 200, 20)), 10)
def _head():
    q, d = part("Head", (0, -66, 175), "Body")
    def mat(i, j): s = math.sin(math.radians(pk.ang(j, 20))); return cre(i, j) if s < -.1 and HT[i][0] < -97 or s < -.88 else fur(i, j)
    pk.ybody(q, HT, mat, n=20, ex=.62, front="cream", back="fur")
    pk.pillow(q, (0, -122, 160), (13, 9, 6), M["cream3"], ch=.3); pk.pillow(q, (0, -127, 172), (11, 7, 8), M["nose"], (0, -1, .15), ch=.35); pk.pillow(q, (0, -129, 164), (2, 3, 3), M["nose"], ch=.2); pk.pillow(q, (0, -104, 186), (8, 18, 4), M["fur_d"], (0, -1, .38), ch=.25)
    pk.line(d, [(-13, -122, 158), (-7, -131, 161), (0, -131.5, 162.5), (7, -131, 161), (13, -122, 158)], 1.8, 2)
    for s in (1, -1):
        pk.line(d, [(s * 15, -120, 162), (s * 17, -108, 160), (s * 20, -98, 164)], 1.8, 2, (s, 0, 0)); n = (s * .7, -1, 0); X = s * 20; Y = pk.auf(q, "front", X, 182)[0][1]
        pk.pillow(q, (X, Y, 181), (11, 3, 7), M["rimm"], n, (s * -.3, 0, 1), .35); pk.pillow(q, (X + s * .5, Y - 2.5, 180.5), (8.5, 2.5, 4.6), M["glo"], n, (s * -.3, 0, 1), .35); pk.pillow(q, (X, Y - 4.6, 181.5), (3.5, 1, 2), M["shine"], n, (s * -.3, 0, 1), .35)
        pk.bp.hexa(q, [p3(s * 5, Y - 1, 184), p3(s * 31, Y + 14, 193), p3(s * 30, Y + 14, 201), p3(s * 5, Y - 1, 193)], [p3(s * 5, Y - 9, 184), p3(s * 31, Y + 7, 192), p3(s * 30, Y + 8, 198), p3(s * 5, Y - 8, 192)], M["fur_l"])
        pk.pillow(q, (s * 25, -84, 168), (6, 12, 7), M["fur_h"], (s * .4, -1, 0), ch=.3)
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 26, -58, 192), "Head"); pk.ohr(e, (s * 27, -56, 188), (s * 62, -30, 202), (s * .5, -1, .1), 19, 6, ("fur", "fur_l"), ("cream2", "cream", "cream3"), rows=8, seed=3 + s, step=2.5)
    for x, y, h, r in ((0, -98, 23, 9), (11, -94, 14, 7), (-11, -94, 14, 7), (6, -84, 12, 6), (-6, -84, 12, 6)): pk.bp.gem(q, p3(x, y, 199), V((x * .02, -.2, 1)), r / 100, h / 100, G_(), waist=.5)
def _antlers():
    for s in (1, -1):
        q, _ = part(f"Antler{'L' if s > 0 else 'R'}", (s * 14, -72, 204), "Head"); X = lambda *p: (s * p[0],) + p[1:]; I = ("ice", "ice_l", "ice_d"); J = ("ice_l", "cy", "ice")
        pk.ast(q, [X(14, -76, 202, 8.7), X(34, -58, 212, 8.3), X(60, -28, 219, 8.3), X(88, 4, 225, 7.8), X(108, 28, 236, 7.3), X(118, 44, 248, 6.8)], I, 2)
        pk.ast(q, [X(24, -70, 208, 7.3), X(32, -72, 224, 6.8)], I, 3); pk.ast(q, [X(62, -28, 224, 7.8), X(74, -14, 240, 7.6), X(74, -6, 252, 7.3)], I, 4); pk.ast(q, [X(74, -8, 252, 6.8), X(82, -2, 262, 6.8)], J, 5); pk.ast(q, [X(72, -14, 246, 6.8), X(60, -34, 256, 6.8), X(48, -44, 262, 6.3)], J, 6)
        pk.ast(q, [X(20, -76, 208, 6.3), X(24, -88, 224, 6.3)], I, 7); pk.ast(q, [X(40, -60, 216, 6.8), X(46, -66, 238, 6.8), X(50, -70, 248, 6.3)], I, 8)
        for p, d_, h, r in (((33, -72, 222), (.15, 0, 1), 28, 9.5), ((82, -2, 260), (.05, .1, 1), 34, 11), ((50, -40, 260), (-.35, .1, 1), 32, 10), ((44, -40, 260), (-.7, -.4, .3), 14, 8), ((118, 44, 246), (.15, .55, 1), 34, 11), ((112, 34, 238), (.9, .5, .55), 20, 9), ((86, 6, 220), (1, .7, -.12), 36, 9), ((24, -90, 222), (.1, -.2, 1), 26, 9), ((50, -70, 246), (.1, .1, 1), 28, 9.5), ((88, 4, 230), (.3, .3, 1), 20, 7), ((70, -34, 236), (-.1, .3, 1), 15, 6)): pk.bp.gem(q, p3(*X(*p)), V((s * d_[0],) + d_[1:]), r * .95 / 100, h * .88 / 100, G_(), waist=.45)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("antlers", _antlers)]
pk.main("Eisrentier", "eisrentier", 0, COL, FUR, STEPS, HERE, light=1.15, glow={"cy": .45, "glo": .8}, passform=dict(grob=("Antler",), keep=[("Head", .4), ("Ear", .4)]), shots=[((0, -100, 190), 25, 8, 130), ((40, 0, 130), 75, 10, 200)])
