# Torboegen + Deko fuer die Welten 7-12 (Bubble Safari), Vorlagen Konzepte/biom-07..12-*.webp. Voxel = 0,5 Einheiten, Front -Y, Boden z=0, alles am Ursprung.
# Label "G" = leuchtet: kommt in ein eigenes Teil <Name>_G (in Roblox Neon). Headless: blender -b --factory-startup --python voxel_neue_welten.py -- <ausgabe> <welt>
import os, sys, math, random
AUS, WELT = sys.argv[sys.argv.index("--") + 1:][:2]
NAME = "welt_" + WELT
MIX = {  # "pilz" = Aufwertung der alten Welt 2 (WeltPlus.lua)
    "pilz": dict(st="e8dcc4 f4ead6 d8c8ac", li="8a3cdc a052f0 7428c4", tk="1c9cb8 28b8cc 147c9c", ro="d8202c f03840 b81424", we="fff4e0 f4e4c8", ho="7a4a28 905830" , dk="3a2418 4a3020", mo="2c8c5c 3aa46c", fe="ffd860 ffe888", gs="2a8a50 38a464", br="2a1c1a 3a2620", G="6cffd8"),
    "wiese": dict(st="f6ecd4 fff8e8 e8d8ba", ro="d83a34 f0504a c02c2c", ho="8a5a30 a06c3c 744a26", br="4a3020 5a3c28", gs="2ea83c 44c04c 24903a", pk="ff6aa8 ff8ac0", pk2="d83c80 e44c8c", ge="ffd030 ffe060", bl="3aa0f4 5cb8ff", vi="9a5cf0 b27cff", vi2="7038c8 7c44d4", or2="d8641c e07024", gr="58cc50 70dc64", we="ffffff f4f6ff", sf="8a8a98 a0a0ae 76768a", G="fff0a0", **{"or": "ff8a2c ffa048"}),
    "sumpf": dict(st="667e6e 748e7c 566c5e", st2="a08a64 b09a72", dk="24342e 2e403a", mo="5a9a3c 72b048 488230", ho="6a4a34 7c5a40 583c2a", gr="9ab87a b0cc8c", ro="7a4a94 905cac 683c80", br="2a1c18 382620", G="d8ff5a"),
    "wueste": dict(st="e8c078 f4d090 d8ac64", dk="8a5430 9c6238", ro="c8683a d87a48 b4562e", go="f0b020 ffc838", tu="1c9cb0 28b4c4", kk="3a9a48 4cb058", pk="ff5ca0 ff7cb8", we="fff0d0 ffe8c0", br="3a2418 4a3020", G="ffe070"),
    "schnee": dict(st="9cd4f4 b8e4ff 80c0ec", we="f4faff ffffff e4f0fc", bl="3a78c8 4a8cdc 2c64b0", ho="7a4e30 8c5c3a", gs="1c7a54 289064 146448", ro="e03a40 f85058", go="f0b020 ffc838", br="2c2430 3a3040", sf="7c8498 9098ac", G="ffd878", **{"or": "ff8a2c ffa048"}),
    "kristall": dict(st="3a2c7c 46368e 2e2268", cy="28c8f0 5ce0ff 1ca8dc", pi="ff4ab0 ff7ccc e02c94", vi="9a4cff b47cff 7c30e0", we="e8f0ff ffffff", br="1c1448 281c5c", G="a0f8ff"),
    # Label -> Farben (Muster in 2x2-Feldern)
    "vulkan": dict(st="332b35 3e3440 2a232c 4a3e4a", dk="1d181f 262028", kn="d8c4a4 e6d6ba c4ac88", kr="c81e2e e8323e a01424", ho="3a241c 4a3026", me="4a4450 5a5462", br="1e1418 2a1c20", G="ff7a1c"),
    "grusel": dict(st="4a4458 565066 3c364a 625a74", dk="221a2c 2c2238", ho="4a3426 5a4030 3a281e", mo="44592f 567038", kn="c8c0b0 b0a898", ku="d8701c f08a28 b85814", me="38343e 48444e", br="2a1c1a 382622", da="33284a 40325a", G="7cff4a"),
    "gewitter": dict(st="48526f 545f7e 3c4562 66739a", dk="222a4a 2c365a", kr="2a7cff 4a9cff 1c5cd8 7cc4ff", go="d89a18 ffc828", mo="3c5a4a 4a6e54", st2="8a94b0 a0aac4", tu="24327a 2c3c90", me="38405c 464f6e", br="1c2440 26305a", G="ffe45a"),
    "tiefsee": dict(st="1d4468 255478 163654 2f6488", dk="0c1c38 122848", ho="5a4430 6a5238 4a3626", kn="b8c4bc d0d8cc a0aea8", pi="ff4fa0 e83488 ff7cbc", cy="1fc4c8 2ee6e0 14a0a8", vi="8a4cf0 a86cff 7038d0", gr="2f9c4e 24803e 3cb45e", go="d89a28 ffc83c", ro="8a7a50 a08e60", br="2a2420 3a322a", tw="d8e4e8 c0d0d8", G="4af4ff"),
    "ruinen": dict(st="a8602c b86c34 985426 c67a3e", dk="5a2c14 6e361e", go="d8901c ffb52a", me="3a2c28 4a3a34", tu="28243e 343050", kn="e0b878 d0a060", gr="4a7a34 5a9040", br="3a180c 4a2212", fe="ff9a28 ffc84a", G="ffb82a"),
    "void": dict(st="2d2244 231a36 382a54 1a1329", dk="0e0818 160e24", kr="8a2cf0 a84cff 6a1cc8 c47cff", pl="7a5a78 8c6a86 68486a", me="2a2438 383048", br="140c22 1e1232", gr="3f7a3c 4f9048", er="5a4030 6a4c38", G="b84cff"),
}[WELT]
PAL = {}; ANZ = {}
for l, f in MIX.items():
    ANZ[l] = len(f.split())
    for i, h in enumerate(f.split()): PAL[f"{l}{i}"] = "#" + h
def farbe(lab, k, n):
    x, y, z = k; u = y if n[0] else x; w = y if n[2] else z
    return f"{lab}{int(hsh(u // 2, w // 2, 3 + n[0] + 2 * n[2]) * ANZ[lab])}"
sys.argv = ["x", "--", AUS]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
R = random.Random(7)
for o in list(D.objects): D.objects.remove(o)
def gem(Z, x, y, z, h, r, dx=0., dy=0., lab="kr", spitze=True):               # Kristall: dicker Schaft, Spitze leuchtet
    for t in range(h):
        q = r if t < h * .6 else max(.6, r * (1 - (t - h * .6) / (h * .42))); X, Y = x + dx * t, y + dy * t
        for i in range(int(X - q) - 1, int(X + q) + 2):
            for j in range(int(Y - q) - 1, int(Y + q) + 2):
                if abs(i + .5 - X) + abs(j + .5 - Y) <= q * 1.25: Z[(i, j, z + t)] = "G" if spitze and t > h * .82 else lab
def ast(Z, p, d, l, r, n, lab, spitz=.7, krumm=.5):
    p, d = Vector(p), Vector(d).normalized(); a = p.copy()
    for k in range(4):
        d = (d + Vector((R.uniform(-krumm, krumm), R.uniform(-krumm, krumm), R.uniform(-.2, .3)))).normalized(); b = a + d * l / 4; kapsel(Z, a, b, max(.6, r * (1 - k * .13)), lab); a = b
        if n and k in (1, 3):
            for s in (-1, 1): ast(Z, a, d + Vector((s * R.uniform(.5, 1.1), R.uniform(-.7, .7), R.uniform(-.1, .5))), l * spitz, r * .6, n - 1, lab, spitz, krumm)
def kette(Z, x, y, z, n, lab="me"):
    for k in range(n):
        for q in range(4):
            for s in (-1, 1):
                if k % 2: Z[(x, y + (0 if q in (0, 3) else s), z - k * 3 - q)] = lab
                else: Z[(x + (0 if q in (0, 3) else s), y, z - k * 3 - q)] = lab
def muster(Z, y, x0, z0, zeilen, lab, gr=1):
    for i, z in enumerate(reversed(zeilen)):
        for j, k in enumerate(z):
            if k == "x": box(Z, x0 + j * gr, x0 + (j + 1) * gr, y, y + 1, z0 + i * gr, z0 + (i + 1) * gr, lab)
def adern(Z, r, h, anteil, lab="G", seed=7):                                  # Risse auf den vier Pfeilerseiten, laufen nach oben
    q = random.Random(seed)
    for s in range(4):
        for _ in range(anteil):
            a, z = q.randint(-r + 1, r - 2), q.randint(min(7, h // 2 - 2), h // 2)
            for t in range(q.randint(10, 24)):
                if z < h - 1: Z[[(a, -r - 1, z), (a, r, z), (-r - 1, a, z), (r, a, z)][s]] = lab
                if q.random() < .45: a = max(-r, min(r - 1, a + q.choice((-1, 1))))
                else: z += 1
def pfeiler_basis(r=5, h=56, lab="st", rau=.3):
    Z = {}; box(Z, -r - 2, r + 2, -r - 2, r + 2, 0, 4, lab); box(Z, -r - 1, r + 1, -r - 1, r + 1, 4, 7, "dk"); box(Z, -r, r, -r, r, 7, h, lab)
    for x in range(-r - 1, r + 1):                                            # vorstehende Bloecke
        for y in range(-r - 1, r + 1):
            if (x in (-r - 1, r) or y in (-r - 1, r)):
                for z in range(7, h):
                    if hsh(x // 2, y // 2, z // 3, 9) < rau: Z[(x, y, z)] = lab
    box(Z, -r - 2, r + 2, -r - 2, r + 2, h, h + 3, lab); return Z
def schild(rahmen, medaillon=None):                                           # Brett 40x12, Rand leuchtet
    Z = {}; box(Z, -20, 20, 0, 2, 0, 12, "br"); box(Z, -21, 21, 1, 2, -1, 13, rahmen)
    for x in range(-20, 20):
        for z in (0, 11): Z[(x, -1, z)] = "G"
    for z in range(0, 12):
        for x in (-20, 19): Z[(x, -1, z)] = "G"
    if medaillon:
        scheibe_xz(Z, 0, 0, 17, 6.5, rahmen); scheibe_xz(Z, 0, 1, 17, 6.5, rahmen); w = len(medaillon[0]); muster(Z, -1, -w // 2, 17 - len(medaillon) // 2, medaillon, "G")
    return Z
def balken(lab="st", ketten=(), h=6):
    Z = {}; box(Z, -44, 44, -3, 3, 0, h, lab)
    for x in range(-44, 44):
        for y in (-4, 3):
            for z in range(0, h):
                if hsh(x // 3, y, z // 2, 5) < .3: Z[(x, y, z)] = lab
        if hsh(x // 2, 1, 4) < .4: box(Z, x, x + 1, -2, 2, h, h + 1, lab)
    for x, n in ketten: kette(Z, x, 0, 0, n)
    return Z
FLAMME = ["..x...", "..xx..", ".xxx..", ".xxxx.", "xxxxxx", "xx.xxx", ".x..x."]
SCHAEDEL = [".xxxxx.", "xxxxxxx", "x..x..x", "x..x..x", "xxx.xxx", ".xxxxx.", ".x.x.x."]
BLITZ = ["...xxx.", "..xxx..", ".xxx...", ".xxxxx.", "...xxx.", "..xxx..", "..xx...", ".xx....", ".x....."]
WELLE = ["..xxx..", ".x...x.", "x..x..x", ".xxxxx.", "...x...", "x..x..x", ".xxxxx."]
AUGE = ["..xxxxx..", ".x.xxx.x.", "x..xxx..x", ".x.xxx.x.", "..xxxxx..", "..x...x..", ".xx....x."]
STERN = ["...x...", "...x...", "..xxx..", "xxx.xxx", "..xxx..", "...x...", "...x..."]
T = {}
def insel(lab, r=9, tief=15, oben="mo"):
    Z = {}
    for t in range(tief): zyl(Z, R.uniform(-.8, .8), R.uniform(-.8, .8), max(.8, r * (1 - (t / tief) ** 1.3)), -t - 1, -t, lab if t else oben)
    return Z

if WELT == "vulkan":
    Z = pfeiler_basis(rau=.34); adern(Z, 5, 56, 5)
    for x, y, h in ((-5, -5, 11), (4, -4, 9), (3, 4, 7), (-4, 3, 6)): gem(Z, x, y, 59, h, 2.2, 0, 0, "kn", False)
    T["Pfeiler"] = Z; T["Balken"] = balken("st", ((-30, 5), (-24, 4), (24, 4), (30, 5))); T["Schild"] = schild("me", FLAMME)
    Z = {}
    for x, y, h, dx, dy in ((0, 0, 16, 0, 0), (-3, 1, 11, -.22, .05), (3, -1, 12, .25, -.08), (1, 3, 8, .05, .25), (-1, -3, 7, -.1, -.25)): gem(Z, x, y, 0, h, 2.5, dx, dy)
    for x in range(-6, 7):
        for y in range(-5, 6):
            if hsh(x, y, 3) > .55 and math.hypot(x, y) < 6: Z.setdefault((x, y, 0), "dk")
    T["Lavakristall"] = Z
    Z = {}; ast(Z, (0, 0, 0), (0, 0, 1), 22, 2.4, 2, "ho", .55); [Z.__setitem__(k, "G") for k in list(Z) if hsh(*k, 4) > .975]; T["Kohlebaum"] = Z
    Z = {}
    for i in range(-3, 4):
        for j in range(-2, 3):
            h = int(5 + 13 * math.exp(-(i * i + j * j) / 6) + hsh(i, j, 1) * 5); box(Z, i * 3, i * 3 + 3, j * 3, j * 3 + 3, 0, h, "st" if (i + j) % 2 else "dk")
            if hsh(i, j, 8) > .72: box(Z, i * 3, i * 3 + 3, j * 3, j * 3 + 3, h, h + 1, "G")
    T["Basalt"] = Z
    Z = {}
    for t in range(9): zyl(Z, 0, 0, 7 - t * .55, t, t + 1, "st")
    for x, y, z in list(Z):                                                  # Lava laeuft in Bahnen am Kegel herunter
        w = int((math.atan2(y, x) + math.pi) * 2.2)
        if math.hypot(x + .5, y + .5) > 5.2 - z * .55 and hsh(w, 1, 3) > .55 and z > hsh(w, 2, 3) * 5: Z[(x, y, z)] = "G"
    zyl(Z, 0, 0, 2.3, 8, 10, "G"); T["Schlot"] = Z
    Z = {}                                                                   # Riesenschaedel (Dino), schaut nach vorn -Y
    for y in range(-20, 14):
        t = (y + 20) / 34; br = 5 + 6 * min(1, t * 1.5) - (3 if t > .85 else 0); ob = 12 + 9 * min(1, max(0, t - .15) * 1.7) - (4 if t > .9 else 0)
        for x in range(-int(br), int(br)):
            for z in range(7, int(ob)):
                if abs(x + .5) / br + max(0, z - ob * .7) / (ob * .5) < 1.25: Z[(x, y, z)] = "kn"
    for s in (-1, 1):
        for d in range(0, 4): scheibe_xz_ = [(s * (10 - d) - (s < 0), y, z) for y in range(-2, 6) for z in range(12, 19) if math.hypot(y - 2, z - 15.5) < 3.6]; [Z.__setitem__(k, "br") if k in Z else None for k in scheibe_xz_]
        [Z.__setitem__((s * 7 - (s < 0), y, z), "G") for y in (1, 2) for z in (15, 16)]
        box(Z, s * 3 - 1, s * 3 + 1, -21, -18, 13, 15, "br")
        for y in range(-19, 2, 3): box(Z, s * (6 if y < -12 else 9) - 1, s * (6 if y < -12 else 9) + 1, y, y + 2, 4, 8, "kn")
        for y in range(-18, 12): box(Z, s * 7 - 2, s * 7 + 2, y, y + 1, 0, 3, "kn")
        for y in range(-18, 0, 3): box(Z, s * 7 - 1, s * 7 + 1, y + 1, y + 2, 3, 5, "kn")
    box(Z, -7, 7, -19, -15, 0, 3, "kn"); box(Z, -7, 7, 8, 12, 0, 12, "kn"); T["Schaedel"] = Z
    Z = {}                                                                   # Vulkanberg
    for t in range(34): zyl(Z, 0, 0, 34 - t * .75 + 3 * math.sin(t * .5) * .4 - t * t * .001, t, t + 1, "st" if (t // 4) % 3 else "dk")
    for s in range(9):
        a = s * .7 + .2
        for t in range(33, 33 - 10 - int(hsh(s, 1, 1) * 20), -1):
            r = 34 - t * .75 - t * t * .001; a += (hsh(s, t // 3, 2) - .5) * .12
            for w in (-.05, 0, .05):
                for d in (0, .8, 1.6): Z[(int(math.cos(a + w) * (r + d)), int(math.sin(a + w) * (r + d)), t)] = "G"
    for k in list(Z):
        if k[2] < 30 and all((k[0] + a, k[1] + b, k[2] + e) in Z for a, b, e in NB): Z[k] = "st"
    [Z.__setitem__((x, y, z), "st") for x in range(-9, 9) for y in range(-9, 9) for z in range(34, 36) if 5.6 < math.hypot(x + .5, y + .5) < 7.6 and (x, y, 33) in Z and hsh(x // 2, y // 2, 5) > .25]
    zyl(Z, 0, 0, 5.6, 34, 35, "G"); T["Vulkan"] = Z
elif WELT in ("wiese", "sumpf", "wueste", "schnee", "kristall"):
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxel_alte_welten.py"), encoding="utf-8").read())
elif WELT == "pilz":
    def hut(Z, cx, cy, z0, r, h, lab, punkte, seed):                          # Kappe: Kuppel, Punkte, leuchtende Lamellen darunter
        q = random.Random(seed); pk = [(q.uniform(0, 6.28), q.uniform(.15, .95), q.uniform(1.4, 1 + r * .16)) for _ in range(punkte)]
        for t in range(h):
            f = r * math.sqrt(max(0, 1 - (t / h) ** 2)); g = r * math.sqrt(max(0, 1 - ((t + 1.6) / h) ** 2)) if t + 1.6 < h else 0
            for x in range(int(-f) - 1, int(f) + 2):
                for y in range(int(-f) - 1, int(f) + 2):
                    d = math.hypot(x + .5, y + .5)
                    if d < f and (t < 1 or d > g - 1.6):
                        l = lab
                        for a, w, gr in pk:
                            if math.dist((x, y, t), (math.cos(a) * r * w, math.sin(a) * r * w, h * math.sqrt(1 - w * w))) < gr: l = "we"
                        Z[(int(cx) + x, int(cy) + y, z0 + t)] = l
        for x in range(-int(r), int(r) + 1):
            for y in range(-int(r), int(r) + 1):
                d = math.hypot(x + .5, y + .5)
                if d < r * .9: Z[(int(cx) + x, int(cy) + y, z0 - 1)] = "G" if int((math.atan2(y, x) + math.pi) * 3.2) % 2 and d > r * .3 else "st"
    def stiel(Z, x, y, h, r, bx=0., by=0.):
        for t in range(h): f = t / h; zyl(Z, x + bx * f * f, y + by * f * f, r * (1.35 - .5 * f) + 2.2 * math.exp(-t / 3), t, t + 1, "st")
        return x + bx, y + by
    for n, l, sd in (("RieseT", "tk", 3), ("RieseL", "li", 5)):
        Z = {}; stiel(Z, 0, 0, 36, 4.4, 2, 0); zyl(Z, 1.4, 0, 6.6, 27, 28, "we"); zyl(Z, 1.4, 0, 7.6, 26, 27, "we"); hut(Z, 2, 0, 36, 21, 14, l, 15, sd)
        for x, y, h, r in ((9, -7, 10, 5), (-9, -5, 7, 4)): stiel(Z, x, y, h, 1.3); hut(Z, x, y, h, r, 4, l, 4, sd + x)
        for a in range(5): z = 10 + a * 4; w = -1.6 + a * .7; X, Y = math.cos(w) * 6, math.sin(w) * 6; zyl(Z, X, Y, 3.2, z, z + 1, "G"); zyl(Z, X, Y, 2.6, z + 1, z + 2, l)
        T[n] = Z
    Z = {}; x, y = stiel(Z, -5, 0, 27, 3.2, -6, 0); hut(Z, x, y, 27, 13, 9, "li", 9, 1); x, y = stiel(Z, 4, 1, 36, 3.4, 7, 0); hut(Z, x, y, 36, 14, 10, "tk", 9, 2); stiel(Z, 2, -7, 11, 1.8, 2, -2); hut(Z, 4, -9, 11, 7, 5, "ro", 6, 3); T["Zwilling"] = Z
    Z = {}                                                                   # Pilzhaus
    for t in range(18): zyl(Z, 0, 0, 9.4 - t * .08 + 1.5 * math.exp(-t / 2), t, t + 1, "st")
    hut(Z, 0, 0, 18, 17, 13, "ro", 13, 7); box(Z, 5, 9, 2, 6, 24, 36, "dk"); box(Z, 4, 10, 1, 7, 36, 37, "me" if "me" in MIX else "ho")
    box(Z, -3, 3, -11, -8, 0, 10, "ho"); box(Z, -4, 4, -11, -8, 10, 11, "dk"); [box(Z, s * 4 - (s > 0), s * 4 + (s < 0), -11, -8, 0, 11, "dk") for s in (-1, 1)]; Z[(1, -12, 5)] = "fe"
    for s in (-1, 1):
        for z in range(9, 14):
            for k in range(-2, 3):
                a = -math.pi / 2 + s * (.95 + k * .1); X, Y = math.cos(a), math.sin(a)
                for d in (8, 8.7, 9.4): Z[(int(X * d), int(Y * d), z)] = "fe"
                if k in (-2, 2) or z in (9, 13): Z[(int(X * 10), int(Y * 10), z)] = "ho"
    for a in range(3): stiel(Z, -13 + a * 3, -9 - a, 4 + a, .9); hut(Z, -13 + a * 3, -9 - a, 4 + a, 3, 3, "li", 2, a)
    box(Z, -2, 3, -16, -11, 0, 1, "ho"); T["Pilzhaus"] = Z
    Z = {}
    for x, y, h, r in ((0, 0, 13, 5.5), (6, 2, 8, 3.6), (-5, 3, 6, 3.2), (2, -5, 4, 2.4)):
        zyl(Z, x, y, 1.2, 0, h, "we"); zyl(Z, x, y, r, h, h + 1, "G"); zyl(Z, x, y, r * .86, h + 1, h + 2, "tk"); zyl(Z, x, y, r * .7, h + 2, h + 3, "tk"); zyl(Z, x, y, r * .4, h + 3, h + 4, "G")
    T["Leucht"] = Z
    Z = {}                                                                   # Glockenblume, haengt ueber
    for t in range(40): f = t / 39; box(Z, int(9 * f * f), int(9 * f * f) + 1, 0, 1, int(26 * math.sin(f * 2.0)), int(26 * math.sin(f * 2.0)) + 2, "gs")
    for t in range(7): zyl(Z, 9.5, .5, 1.4 + t * .62, 22 - t, 23 - t, "li" if t < 6 else "we")
    zyl(Z, 9.5, .5, 2, 14, 16, "G")
    for s in (-1, 1): kapsel(Z, (0, 0, 1), (s * 7, s * 2, 6), 1.2, "gs")
    T["Glocke"] = Z
    Z = {}                                                                   # Haengebruecke, 88 lang
    for x in range(-44, 44):
        z = int(7 * (x / 44) ** 2)
        if x % 3: box(Z, x, x + 1, -4, 4, z, z + 1, "ho")
        for y in (-5, 4): Z[(x, y, z)] = "dk"; Z[(x, y, z + 6)] = "dk"; (x % 6 == 0) and box(Z, x, x + 1, y, y + 1, z, z + 6, "dk")
    for x in (-45, 44): [box(Z, x - 1, x + 2, y - 1, y + 2, 2, 17, "ho") for y in (-5, 4)]
    for x in (-32, -20, 20, 32):
        z = int(7 * (x / 44) ** 2); box(Z, x, x + 1, -5, -4, z - 5, z, "dk"); zyl(Z, x + .5, -4.5, 2.6, z - 6, z - 5, "ro"); zyl(Z, x + .5, -4.5, 1.7, z - 9, z - 6, "G")
    for x in range(-42, 43, 5): z = int(7 * (x / 44) ** 2); box(Z, x, x + 1, 4, 5, z - 2 - int(hsh(x, 3, 1) * 6), z, "mo")
    T["Bruecke"] = Z
elif WELT == "grusel":
    Z = {}
    for t in range(60):
        r = 5 + 2.5 * math.exp(-t / 5) + (1.5 if t > 54 else 0); zyl(Z, math.sin(t * .13) * 1.4, math.cos(t * .1) * 1, r, t, t + 1, "ho")
    for a in range(8): kapsel(Z, (math.cos(a * .8) * 4, math.sin(a * .8) * 4, 5), (math.cos(a * .8) * 11, math.sin(a * .8) * 11, 0), 1.6, "ho")
    for k in list(Z):
        if hsh(k[0] // 2, k[1] // 2, k[2] // 3, 6) > .86: Z[k] = "mo"
    for a in range(5): ast(Z, (0, 0, 56), (math.cos(a * 1.25), math.sin(a * 1.25), .7), 13, 1.7, 1, "ho", .6, .7)
    for z in (16, 28, 40): muster(Z, -8, -3, z, ["..x..", ".x.x.", "x...x", ".x.x.", "..x.."], "G"); [box(Z, x, x + 1, -7, -4, z + i, z + i + 1, "ho") for x in range(-3, 2) for i in range(5)]
    T["Pfeiler"] = Z; Z = {}
    for x in range(-44, 44): h = int(3 * math.cos(x / 28)); zyl(Z, 0, 0, 0, 0, 0, "ho"); box(Z, x, x + 1, -3, 3, h - 2, h + 4, "ho")
    for x in range(-40, 41, 10): ast(Z, (x, 0, 5), (R.uniform(-1, 1), 0, 1), 8, 1.2, 1, "ho", .6, .8)
    for x in (-32, -25, 25, 32):
        kette(Z, x, 0, 0, 3); box(Z, x - 2, x + 3, -2, 3, -11, -10, "me"); box(Z, x - 1, x + 2, -1, 2, -15, -11, "G"); box(Z, x - 2, x + 3, -2, 3, -16, -15, "me")
        for a in (-2, 2):
            for b in (-2, 2): box(Z, x + a, x + a + 1, b, b + 1, -15, -11, "me")
    T["Balken"] = Z; T["Schild"] = schild("ho", SCHAEDEL)
    Z = {}; box(Z, -4, 4, -1, 2, 0, 9, "st"); box(Z, -3, 3, -1, 2, 9, 11, "st"); box(Z, -5, 5, -3, 3, 0, 1, "dk"); box(Z, -1, 1, -2, -1, 3, 9, "dk"); box(Z, -2, 2, -2, -1, 6, 7, "dk"); box(Z, -4, -2, -1, 2, 8, 11, "mo"); T["Grabstein"] = Z
    Z = {}; box(Z, -1, 1, -1, 1, 0, 12, "st"); box(Z, -4, 4, -1, 1, 7, 9, "st"); box(Z, -3, 3, -2, 2, 0, 2, "dk"); T["Kreuz"] = Z
    Z = {}
    for x in range(-7, 8):
        for y in range(-7, 8):
            for z in range(0, 11):
                if (x / 6.8) ** 2 + (y / 6.3) ** 2 + ((z - 4.8) / 5.6) ** 2 < 1 - .1 * (abs(int(math.atan2(y, x) * 5.1)) % 3 == 0): Z[(x, y, z)] = "ku"
    ge = ["x.......x", "xx.....xx", "xxx...xxx", ".........", "x.x.x.x.x", "xxxxxxxxx", ".xx.x.xx."]
    for i, r in enumerate(reversed(ge)):
        for j, k in enumerate(r):
            if k == "x":
                ys = [y for y in range(-8, 0) if (j - 4, y, 2 + i) in Z]
                if ys: Z[(j - 4, ys[0] - 1, 2 + i)] = "G"
    box(Z, -1, 1, -1, 1, 10, 13, "mo"); box(Z, 0, 2, -1, 1, 12, 14, "mo"); T["Kuerbis"] = Z
    Z = {}
    for x, y, h, r in ((0, 0, 9, 4.6), (5, 2, 5, 2.8), (-4, 3, 4, 2.4)):
        zyl(Z, x, y, 1.2, 0, h, "kn"); zyl(Z, x, y, r, h, h + 1, "G"); zyl(Z, x, y, r * .85, h + 1, h + 3, "G"); zyl(Z, x, y, r * .5, h + 3, h + 4, "G")
    T["Leuchtpilz"] = Z
    Z = {}; ast(Z, (0, 0, 0), (.1, 0, 1), 30, 2.8, 2, "br", .6, .75); T["Spukbaum"] = Z
    Z = {}; box(Z, -1, 1, -1, 1, 0, 18, "br"); box(Z, 0, 6, -1, 1, 16, 17, "br"); box(Z, 3, 7, -2, 2, 14, 15, "me"); box(Z, 4, 6, -1, 1, 11, 14, "G"); box(Z, 3, 7, -2, 2, 10, 11, "me"); T["Laterne"] = Z
    Z = {}
    for x in range(-14, 15, 7): box(Z, x, x + 2, 0, 2, 0, 8 + int(hsh(x, 1, 1) * 3), "ho")
    box(Z, -15, 17, 0, 1, 5, 6, "ho"); box(Z, -15, 10, 0, 1, 2, 3, "ho"); T["Zaun"] = Z
    Z = {}; box(Z, -14, 14, -8, 10, 0, 22, "st"); box(Z, 6, 16, -10, 0, 0, 40, "st")   # Spukhaus
    for t in range(12): box(Z, -16 + t, 14 - t // 3, -10 + t, 12 - t, 22 + t, 23 + t, "da")
    for t in range(14): box(Z, 5 + t // 2, 17 - t // 2, -11 + t // 2, 1 - t // 2, 40 + t, 41 + t, "da")
    box(Z, 10, 12, -6, -4, 53, 60, "me")
    for x, z in ((-11, 5), (-4, 5), (-11, 14), (-4, 14)): box(Z, x, x + 4, -9, -8, z, z + 5, "G"); box(Z, x + 1, x + 2, -10, -9, z, z + 5, "br")
    for z in (8, 20, 31): box(Z, 9, 13, -11, -10, z, z + 6, "G"); box(Z, 10, 11, -12, -11, z, z + 6, "br")
    for y in (-2, 4): [box(Z, -15, -14, y, y + 3, z, z + 5, "G") for z in (5, 14)]
    T["Spukhaus"] = Z
    Z = {}                                                                   # Gesichtsbaum
    for t in range(34): zyl(Z, 0, 0, 9 + 5 * math.exp(-t / 6) + t * .06, t, t + 1, "br")
    for a in range(9): kapsel(Z, (math.cos(a * .7) * 9, math.sin(a * .7) * 9, 6), (math.cos(a * .7) * 20, math.sin(a * .7) * 20, 0), 2.4, "br")
    for a in range(7): ast(Z, (math.cos(a * .9) * 5, math.sin(a * .9) * 5, 30), (math.cos(a * .9), math.sin(a * .9), .55), 24, 3.2, 1, "br", .6, .6)
    ge = ["x..........x", "xxx......xxx", "xxxx....xxxx", ".xxx....xxx.", "............", "x..........x", "xx.xx..xx.xx", ".xxxxxxxxxx.", "..xx.xx.xx.."]
    for i, r in enumerate(reversed(ge)):
        for j, k in enumerate(r):
            if k == "x":
                for z in (11 + 2 * i, 12 + 2 * i):
                    ys = [y for y in range(-22, 0) if (j - 6, y, z) in Z]
                    if ys: Z[(j - 6, ys[0], z)] = "G"
    T["Gesichtsbaum"] = Z
elif WELT == "gewitter":
    Z = pfeiler_basis(rau=.3); [Z.__setitem__(k, "mo") for k in list(Z) if k[2] < 9 and hsh(*k, 2) > .7]; adern(Z, 5, 56, 2); muster(Z, -7, -4, 22, BLITZ, "G", 1); box(Z, -5, 5, -6, -5, 20, 33, "dk")
    for x, h in ((-6, 12), (0, 7), (3, 9)): box(Z, x, x + 3, -3, 3, 59, 59 + h, "st")
    T["Pfeiler"] = Z; Z = balken("st"); q = random.Random(3)
    for y in (-5, 4):
        z = 3
        for x in range(-44, 44):
            Z[(x, y, z)] = "G"
            if q.random() < .4: z2 = max(0, min(5, z + q.choice((-2, -1, 1, 2)))); [Z.__setitem__((x, y, w), "G") for w in range(min(z, z2), max(z, z2) + 1)]; z = z2
    T["Balken"] = Z; T["Schild"] = schild("st", BLITZ)
    Z = {}
    for x, y, h, dx, dy in ((0, 0, 20, 0, 0), (-4, 1, 13, -.2, .05), (4, -1, 14, .22, -.08), (1, 4, 9, .05, .25), (-1, -4, 9, -.1, -.22)): gem(Z, x, y, 0, h, 2.9, dx, dy)
    T["Blitzkristall"] = {k: ("st2" if v == "G" else v) for k, v in Z.items()}
    Z = {}; box(Z, -5, 5, -5, 5, 0, 3, "dk"); box(Z, -4, 4, -4, 4, 3, 20, "st"); box(Z, -5, 5, -5, 5, 20, 23, "st"); box(Z, -3, 3, -3, 3, 23, 25, "go"); gem(Z, 0, 0, 25, 10, 2.4, 0, 0, "kr", False)
    for y in (-5, 4): muster(Z, y, -4, 8, BLITZ, "G")
    T["Runensaeule"] = Z
    Z = {}; box(Z, -1, 1, 0, 2, 0, 30, "me"); box(Z, -7, 7, 0, 1, 27, 28, "me"); box(Z, -2, 2, -1, 3, 0, 2, "dk"); box(Z, -1, 1, 0, 2, 30, 32, "go")
    for t in range(17): w = 5 if t < 13 else 5 - (t - 12); box(Z, -w, w, -1, 0, 26 - t, 27 - t, "tu"); Z[(-w, -1, 26 - t)] = "go"; Z[(w - 1, -1, 26 - t)] = "go"
    muster(Z, -2, -3, 13, BLITZ, "G"); T["Banner"] = Z
    Z = insel("st", 13, 20); 
    for x, y in ((-5, 2), (4, -3), (6, 4)): gem(Z, x, y, 0, 9, 1.8)
    T["Insel"] = {k: ("st2" if v == "G" else v) for k, v in Z.items()}
    Z = {}; q = random.Random(5); x, y, z = 0, 0, 0; p = [(0, 0)]                 # Blitz: 60 hoch
    x = 0.
    for z in range(60, 0, -1):
        if z % 6 == 0: dx = q.uniform(-1.5, 1.5)
        x += dx; box(Z, int(x), int(x) + 2, 0, 2, z, z + 1, "G"); box(Z, int(min(x, x - dx)), int(max(x, x - dx)) + 2, 0, 2, z, z + 1, "G")
        if z in (42, 26): 
            xx_ = x; s = q.choice((-1, 1))
            for t in range(13): xx_ += s * q.uniform(.4, 1.6); box(Z, int(xx_), int(xx_) + 1, 0, 1, z - t, z - t + 1, "G")
    T["Blitz"] = Z
    Z = {}                                                                   # Sturmturm
    for t in range(40): r = 26 - t * .5 - 3 * ((t // 8) % 2 == 0); zyl(Z, 0, 0, r, t, t + 1, "st" if t % 8 else "dk")
    for a in range(6):
        X, Y = math.cos(a * 1.05) * 15, math.sin(a * 1.05) * 15; box(Z, int(X) - 3, int(X) + 3, int(Y) - 3, int(Y) + 3, 18, 46, "st"); box(Z, int(X) - 4, int(X) + 4, int(Y) - 4, int(Y) + 4, 46, 49, "dk"); box(Z, int(X) - 1, int(X) + 1, int(Y) - 1, int(Y) + 1, 49, 54, "go")
    gem(Z, 0, 0, 40, 36, 6.5, 0, 0, "kr"); [gem(Z, math.cos(a) * 6, math.sin(a) * 6, 40, 18, 3.4, math.cos(a) * .2, math.sin(a) * .2, "kr", False) for a in (.3, 1.6, 2.8, 4, 5.2)]
    T["Sturmturm"] = Z
elif WELT == "tiefsee":
    def kor(Z, x, y, z, h, lab, n=5):
        for a in range(n): ast(Z, (x, y, z), (math.cos(a * 6.28 / n) * .7, math.sin(a * 6.28 / n) * .7, 1), h, 1.3, 1, lab, .6, .5)
    Z = pfeiler_basis(rau=.35); [Z.__setitem__(k, "gr") for k in list(Z) if hsh(k[0] // 2, k[1] // 2, k[2] // 4, 2) > .9]
    for z, a, l in ((8, 0, "pi"), (20, 2, "vi"), (32, 4, "pi"), (44, 1, "cy"), (52, 3, "vi")): X, Y = math.cos(a * 1.4) * 6, math.sin(a * 1.4) * 6; ast(Z, (X, Y, z), (X, Y, 5), 8, 1.4, 2, l, .7, .5)
    kor(Z, -4, -4, 59, 8, "pi"); kor(Z, 3, 3, 59, 6, "cy"); T["Pfeiler"] = Z; Z = balken("ho")
    for x in range(-42, 44, 3):
        for t in range(int(hsh(x, 5, 5) * 9)): Z[(x, -3 + (x % 5), -1 - t)] = "gr"
    for x in (-36, -22, 22, 36): box(Z, x, x + 3, -4, 4, -1, 7, "ro")
    for a in range(60): X, Y = math.cos(a / 60 * 6.283) * 9, math.sin(a / 60 * 6.283) * 9; box(Z, int(30 + X), int(30 + X) + 2, -5, -3, int(9 + Y), int(9 + Y) + 2, "ho")
    for a in range(8): kapsel(Z, (30.5, -3.5, 9.5), (30.5 + math.cos(a * .785) * 12, -3.5, 9.5 + math.sin(a * .785) * 12), .7, "ho")
    T["Balken"] = Z; T["Schild"] = schild("ho", WELLE)
    for n, l in (("KoralleP", "pi"), ("KoralleC", "cy"), ("KoralleV", "vi")): Z = {}; kor(Z, 0, 0, 0, 14 if l != "cy" else 11, l); [Z.__setitem__(k, "tw") for k in list(Z) if (k[0], k[1], k[2] + 1) not in Z and hsh(*k, 5) > .7]; T[n] = Z
    Z = {}
    for s, (x, y, h) in enumerate(((0, 0, 30), (3, 2, 22), (-3, 1, 25), (1, -3, 17))):
        for z in range(h):
            X, Y = int(x + math.sin(z * .35 + s) * 1.6), y; Z[(X, Y, z)] = "gr"; Z[(X + 1, Y, z)] = "gr"
            if z % 3 == 0: w = 1 if (z // 3) % 2 else -1; box(Z, min(X, X + w * 3), max(X, X + w * 3) + 1, Y, Y + 1, z, z + 2, "gr")
    T["Seetang"] = Z
    Z = {}
    for x in range(-9, 10):
        for y in range(-7, 7):
            if (x / 9) ** 2 + (y / 6.5) ** 2 < 1: Z[(x, y, 0 if (x // 2) % 2 else 1)] = "vi"; Z[(x, y, 2)] = "tw"
    for x in range(-9, 10):
        for z in range(2, 14):
            if (x / 9) ** 2 + ((z - 2) / 11) ** 2 < 1: Z[(x, 6 + z // 5, z)] = "tw"; Z[(x, 7 + z // 5, z)] = "vi" if (x // 2) % 2 else "pi"
    for x in range(-3, 4):
        for y in range(-4, 3):
            for z in range(3, 9):
                if x * x + (y + .5) ** 2 + (z - 5.6) ** 2 < 9: Z[(x, y, z)] = "G"
    T["Muschel"] = Z
    Z = {}
    for t in range(6): zyl(Z, 0, 0, 6 - t * t * .16, 14 + t, 15 + t, "vi" if t < 4 else "pi")
    zyl(Z, 0, 0, 6.6, 13, 14, "G")
    for a in range(8):
        for z in range(13): Z[(int(math.cos(a * .785) * 4.5 + math.sin(z * .7 + a) * 1.1), int(math.sin(a * .785) * 4.5), 12 - z)] = "G" if a % 2 else "pi"
    T["Qualle"] = Z
    Z = {}; box(Z, -8, 8, -5, 5, 0, 7, "ho"); weg(Z, -7, 7, -4, 4, 5, 7); box(Z, -7, 7, -4, 4, 4, 7, "go"); [Z.__setitem__((x, y, 7), "go") for x in range(-6, 6) for y in range(-3, 3) if hsh(x, y, 4) > .4]
    for x in (-8, -1, 7): box(Z, x, x + 1 + (x == -1), -6, -5, 0, 7, "go")
    for t in range(5): box(Z, -8, 8, 5 + t // 2, 6 + t // 2, 7 + t * 2, 9 + t * 2, "ho")
    box(Z, -9, 9, 5, 6, 7, 8, "go"); T["Truhe"] = Z
    Z = {}                                                                   # Walskelett
    for y in range(-34, 34): kapsel(Z, (0, y, 22 + 4 * math.cos(y / 22)), (0, y + 1, 22 + 4 * math.cos((y + 1) / 22)), 1.9 if y % 4 else 2.8, "kn") if y > -16 else None
    for y in range(-12, 26, 5):
        g = 13 * math.cos((y - 4) / 26)
        for a in range(24):
            w = a / 23 * 2.5
            for s in (-1, 1): X, zz_ = s * math.sin(w) * g, 23 - (1 - math.cos(w)) * g * .8; box(Z, int(X) - (s < 0), int(X) + 1, y, y + 2, max(0, int(zz_)), max(0, int(zz_)) + 2, "kn")
    for y in range(-44, -15):
        t = (y + 44) / 29; b = 3 + 7 * t
        for x in range(-int(b), int(b) + 1):
            for z in range(int(19 - t * 2), int(23 + 7 * t)):
                if abs(x) / b + max(0, z - 25) / 9 < 1.2: Z[(x, y, z)] = "kn"
        for s in (-1, 1): box(Z, int(s * b) - 1, int(s * b) + 1, y, y + 1, int(8 + t * 6), int(11 + t * 6), "kn"); (y % 3 == 0) and box(Z, int(s * b) - 1, int(s * b) + 1, y, y + 1, int(11 + t * 6), int(14 + t * 5), "kn"); 
    for s in (-1, 1): box(Z, s * 8 - 2, s * 8 + 2, -24, -19, 23, 28, "br"); box(Z, s * 8 - 1, s * 8 + 1, -22, -21, 25, 26, "G")
    T["Walskelett"] = Z
    Z = {}                                                                   # Schiffswrack
    for x in range(-30, 30):
        b = 9 * (1 - (abs(x) / 32) ** 2.6); h0 = int(max(0, (abs(x) - 18) * .5))
        for z in range(h0, 14 + h0):
            w = b * min(1, .45 + (z - h0) * .06)
            for y in range(-int(w) - 1, int(w) + 1):
                rand = abs(y + .5) > w - 1.2 or z == h0
                if rand and not (hsh(x // 4, z // 3, y > 0, 4) > .87): Z[(x, y, z)] = "ho"
                if z == 10 + h0 and hsh(x // 3, y // 3, 3) > .25: Z[(x, y, z)] = "ro"
    for x in range(-24, 24, 8): [box(Z, x, x + 3, s, s + 1, 6, 9, "G") for s in (-10, 9) if hsh(x, s, 2) > .35]
    kapsel(Z, (-8, 0, 8), (-10, 0, 44), 1.4, "ho"); kapsel(Z, (12, 0, 8), (17, 0, 32), 1.4, "ho"); kapsel(Z, (-20, 0, 32), (2, 0, 35), .8, "ho"); kapsel(Z, (30, 0, 20), (42, 0, 27), 1, "ho")
    for x in range(-19, 1):
        for z in range(20, 33):
            if hsh(x // 2, z // 2, 7) > .3 + (32 - z) * .03: Z[(x, 1, z)] = "gr"
    T["Wrack"] = Z
    Z = {}                                                                   # Leuchtturm
    zyl(Z, 0, 0, 13, 0, 6, "st"); zyl(Z, 0, 0, 11, 6, 10, "dk")
    for t in range(44): zyl(Z, 0, 0, 8.5 - t * .07, 10 + t, 11 + t, "tw" if (t // 7) % 2 else "st")
    zyl(Z, 0, 0, 8, 54, 56, "dk"); zyl(Z, 0, 0, 4.6, 56, 64, "G"); [box(Z, int(math.cos(a) * 5.4), int(math.cos(a) * 5.4) + 1, int(math.sin(a) * 5.4), int(math.sin(a) * 5.4) + 1, 56, 64, "dk") for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]
    for t in range(7): zyl(Z, 0, 0, 7.5 - t, 64 + t, 65 + t, "pi")
    T["Leuchtturm"] = Z
elif WELT == "ruinen":
    Z = pfeiler_basis(rau=.22); box(Z, -7, 7, -7, 7, 24, 27, "dk"); box(Z, -4, 4, -6, -5, 28, 50, "dk"); muster(Z, -7, -4, 41, AUGE, "G"); muster(Z, -7, -3, 29, ["..xx..", ".x..x.", ".x..x.", "..xx..", "xxxxxx", "..xx..", "..xx..", "..xx..", "..xx.."], "G")
    box(Z, -5, 5, -9, 4, 59, 68, "st"); box(Z, -3, 3, -15, -9, 59, 64, "st"); box(Z, -4, 4, -10, -9, 60, 62, "dk"); [box(Z, x, x + 2, -10, -9, 65, 67, "G") for x in (-4, 2)]; [box(Z, x, x + 3, -3, 0, 68, 78, "dk") for x in (-5, 2)]; box(Z, -6, 6, -7, 6, 57, 59, "go")
    T["Pfeiler"] = Z; T["Balken"] = balken("st", ((-34, 7), (-26, 4), (26, 5), (34, 8))); T["Schild"] = schild("go", AUGE)
    for n, h in (("Saeule", 30), ("SaeuleBruch", 15)):
        Z = {}; box(Z, -6, 6, -6, 6, 0, 3, "dk")
        for t in range(h): zyl(Z, 0, 0, 4.4 - .3 * (t % 6 == 5), 3 + t, 4 + t, "st")
        if h > 20: box(Z, -6, 6, -6, 6, 33, 36, "st"); box(Z, -5, 5, -5, 5, 36, 37, "go")
        else:
            for k in list(Z):
                if k[2] > 12 + k[0] * .8 + hsh(k[0], k[1], 1) * 2: Z.pop(k)
            kapsel(Z, (9, -3, 3), (16, -7, 3), 3.4, "st")
        T[n] = Z
    Z = {}; box(Z, -4, 4, -4, 4, 0, 2, "dk"); box(Z, -2, 2, -2, 2, 2, 11, "st"); box(Z, -4, 4, -4, 4, 11, 12, "go"); box(Z, -5, 5, -5, 5, 12, 14, "dk")
    for k in range(5): x, y, h = ((0, 0, 9), (-2, 1, 6), (2, -1, 6), (1, 2, 5), (-1, -2, 5))[k]; [zyl(Z, x, y, max(.6, 2.2 * (1 - t / h)), 14 + t, 15 + t, "G" if t < h * .6 else "fe") for t in range(h)]
    T["Feuerschale"] = Z
    Z = {}
    for t in range(34): r = max(1, int(5 - t * .1)); box(Z, -r, r, -r, r, 3 + t, 4 + t, "st")
    box(Z, -7, 7, -7, 7, 0, 3, "dk")
    for t in range(4): box(Z, -2 + t // 2, 2 - t // 2, -2 + t // 2, 2 - t // 2, 37 + t, 38 + t, "G")
    for z in range(8, 32, 5): muster(Z, -6 if z < 11 else -5 if z < 24 else -4, -1, z, [".x.", "xxx", "x.x"], "G")
    T["Obelisk"] = Z
    Z = {}                                                                   # umgestuerzter Steinkopf
    box(Z, -10, 10, -8, 10, 0, 20, "st"); box(Z, -12, 12, -4, 11, 4, 24, "dk"); box(Z, -11, 11, -9, 10, 19, 24, "go"); box(Z, -2, 2, -11, -8, 7, 13, "st"); box(Z, -5, 5, -9, -8, 3, 5, "dk")
    for s in (-1, 1): box(Z, s * 5 - 2, s * 5 + 2, -9, -8, 11, 14, "br"); box(Z, s * 5 - 1, s * 5 + 1, -10, -9, 12, 13, "G"); box(Z, s * 5 - 3, s * 5 + 3, -10, -8, 15, 16, "dk")
    for z in range(5, 19, 3): [box(Z, s * 12 - (s > 0), s * 12 + (s < 0), -4, 11, z, z + 1, "go") for s in (-1, 1)]
    for k in list(Z):
        if k[0] * .7 + k[2] > 27 + hsh(k[0] // 2, k[1] // 2, 1) * 3: Z.pop(k)
    T["Steinkopf"] = Z
    Z = insel("dk", 17, 24, "st"); box(Z, -11, 11, -8, 9, 0, 3, "st")          # schwebender Tempel
    for x in range(-10, 10, 5): [box(Z, x, x + 3, y, y + 3, 3, 16, "st") for y in (-8, 5)]
    box(Z, -7, 7, -3, 5, 3, 16, "dk"); box(Z, -2, 2, -4, -3, 3, 11, "G"); box(Z, -12, 12, -9, 10, 16, 19, "st"); box(Z, -10, 10, -7, 8, 19, 21, "go"); box(Z, -8, 8, -5, 6, 21, 24, "st"); T["Tempelinsel"] = Z
    Z = {}                                                                   # Titan: sitzende Riesenstatue mit Schakalkopf
    box(Z, -16, 16, -16, 14, 0, 4, "dk"); box(Z, -14, 14, -2, 12, 4, 20, "st"); box(Z, -12, 12, 0, 11, 20, 42, "st")
    for s in (-1, 1): box(Z, s * 8 - 4, s * 8 + 4, -14, 0, 14, 21, "st"); box(Z, s * 8 - 4, s * 8 + 4, -14, -7, 4, 14, "st"); box(Z, s * 8 - 4, s * 8 + 4, -16, -7, 4, 7, "dk"); box(Z, s * 15 - 3, s * 15 + 3, 1, 10, 22, 42, "st"); box(Z, s * 14 - 3, s * 14 + 3, -12, 6, 21, 25, "st"); box(Z, s * 15 - 4, s * 15 + 4, 0, 11, 40, 45, "go"); box(Z, s * 6 - 2, s * 6 + 2, 3, 6, 60, 73, "dk")
    box(Z, -9, 9, -3, 9, 45, 61, "st"); box(Z, -4, 4, -13, -3, 46, 53, "st"); box(Z, -11, 11, 1, 12, 38, 58, "tu"); box(Z, -12, 12, -1, 12, 42, 45, "go"); [box(Z, x, x + 3, -4, -3, 55, 57, "G") for x in (-7, 4)]; box(Z, -3, 3, -1, 0, 27, 36, "go"); scheibe_xz(Z, 0, -2, 31, 3, "G")
    for z in (47, 51, 55): box(Z, -11, 11, 0, 1, z, z + 1, "go") if z > 60 else None
    T["Titan"] = Z
else:
    Z = {}; q = random.Random(4); box(Z, -7, 7, -7, 7, 0, 5, "st"); box(Z, -5, 5, -5, 5, 5, 26, "st"); adern(Z, 5, 26, 4)
    for t in range(26, 58, 6): dx, dy = q.randint(-1, 1), q.randint(-1, 1); box(Z, -4 + dx, 4 + dx, -4 + dy, 4 + dy, t, t + 5, "st"); box(Z, -2, 2, -2, 2, t + 5, t + 6, "G")
    for _ in range(16): a, z, r, g = q.uniform(0, 6.3), q.randint(12, 60), q.uniform(8, 11), q.randint(1, 3); box(Z, int(math.cos(a) * r), int(math.cos(a) * r) + g, int(math.sin(a) * r), int(math.sin(a) * r) + g, z, z + g, "dk")
    box(Z, -3, 3, -7, -5, 14, 20, "dk"); muster(Z, -8, -2, 15, ["xxxx", "x..x", "x..x", "xxxx"], "G"); box(Z, -6, 6, -6, 6, 58, 62, "st"); T["Pfeiler"] = Z
    Z = {}
    for x in range(-44, 44, 8): z = int(hsh(x, 1, 1) * 3) - 1; box(Z, x, x + 7, -3, 3, z, z + 6, "st"); box(Z, x + 7, x + 8, -1, 1, 1, 4, "G")
    for x, n in ((-30, 4), (30, 5)): kette(Z, x, 0, -1, n)
    T["Balken"] = Z; T["Schild"] = schild("st", STERN)
    Z = {}
    for x, y, h, dx, dy in ((0, 0, 22, 0, 0), (-4, 1, 14, -.22, .05), (4, -1, 15, .24, -.08), (1, 4, 9, .05, .25), (-1, -4, 9, -.1, -.22)): gem(Z, x, y, 0, h, 3, dx, dy)
    T["Voidkristall"] = Z
    Z = {}
    for x, y, z, g in ((0, 0, 0, 8), (9, 3, 7, 4), (-8, -2, 9, 5), (3, -7, 13, 3), (-3, 5, 15, 4), (8, -4, 17, 2)): box(Z, x, x + g, y, y + g, z, z + g, "st"); g > 3 and box(Z, x + g // 3, x + g - g // 3, y - 1, y, z + g // 3, z + g - g // 3, "G")
    T["Wuerfel"] = Z
    Z = {}; box(Z, -8, 8, -8, 8, 0, 3, "dk"); box(Z, -6, 6, -6, 6, 3, 10, "st"); box(Z, -7, 7, -7, 7, 10, 12, "st")
    for y in (-7, 6): muster(Z, y, -3, 4, ["xxxxxx", "x....x", "x.xx.x", "x.x..x", "x.xxxx"], "G")
    gem(Z, 0, 0, 15, 13, 3, 0, 0, "kr", False); T["Altar"] = Z
    Z = insel("st", 10, 17, "gr"); ast(Z, (0, 0, 0), (0, 0, 1), 9, 1.4, 0, "er"); [zyl(Z, 0, 0, r, 8 + i * 2, 10 + i * 2, "gr") for i, r in enumerate((5.5, 6, 4.5, 2.5))]; T["Insel"] = Z
    Z = {}                                                                   # Portalring
    for x in range(-24, 24):
        for z in range(0, 50):
            d = math.hypot(x + .5, z + .5 - 24)
            if 17 < d < 23 + (hsh(int(math.atan2(z - 24, x) * 7), 1, 1) > .5): box(Z, x, x + 1, -4, 4, z, z + 1, "st")
            elif 15.6 < d <= 17: box(Z, x, x + 1, -2, 2, z, z + 1, "G")
            elif d <= 15.6 and math.sin(math.atan2(z - 24, x) * 3 + d * .55) > .35: Z[(x, 0, z)] = "G" if d > 3 else "kr"
            elif d <= 15.6: Z[(x, 0, z)] = "kr"
    box(Z, -18, 18, -8, 8, 0, 4, "dk"); T["Portal"] = Z
    Z = {}                                                                   # zerbrochener Planet
    for x in range(-20, 21):
        for y in range(-20, 21):
            for z in range(-20, 21):
                d = math.sqrt(x * x + y * y + z * z); s = x * .7 - z * .4 + 4 * math.sin(y * .3)
                if d < 19 and not 8 < s < 11: Z[(x, y, z)] = "G" if (hsh(x // 5, y // 5, z // 5, 1) > .93 or 6.8 < s < 12.2) and d > 14 else "pl"
    for k in [k for k in Z if k[0] * .7 - k[2] * .4 > 10]: v = Z[k]; Z.pop(k); Z[(k[0] + 5, k[1], k[2] - 3)] = v
    T["Planet"] = Z

mat = paletten_material(); teile = []
for n, Z in T.items():
    a, g = {k: v for k, v in Z.items() if v != "G"}, {k: v for k, v in Z.items() if v == "G"}
    if a: teile.append(mesh_aus(f"{WELT}_{n}", a, mat))
    if g: teile.append(mesh_aus(f"{WELT}_{n}_G", g, mat))
bpy.ops.object.select_all(action="DESELECT")
for o in teile: o.select_set(True)
bpy.context.view_layer.objects.active = teile[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, NAME + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True)
# Uebersicht: alles nebeneinander, auf aehnliche Groesse gebracht
gm = D.materials.new("Glut"); gm.use_nodes = True; b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*lin(PAL["G0"]), 1); b.inputs["Emission Strength"].default_value = 1.3; b.inputs["Base Color"].default_value = (0, 0, 0, 1)
namen = list(T); sp = 5
for o in teile:
    n = o.name.split("_")[1]; i = namen.index(n); gr = [q for q in teile if q.name.split("_")[1] == n]
    co = [v.co for q in gr for v in q.data.vertices]; lo = [min(v[j] for v in co) for j in range(3)]; hi = [max(v[j] for v in co) for j in range(3)]; s = 9 / max(hi[0] - lo[0], hi[2] - lo[2], (hi[1] - lo[1]) * .6)
    o.scale = (s, s, s); o.location = ((i % sp) * 11 - (lo[0] + hi[0]) / 2 * s, 0, -(i // sp) * 11 - lo[2] * s)
    if o.name.endswith("_G"): o.data.materials.clear(); o.data.materials.append(gm)
sc = bpy.context.scene; so = D.objects.new("S", D.lights.new("S", "SUN")); so.data.energy = 3.5; so.rotation_euler = (.9, .2, -.5); sc.collection.objects.link(so)
w = D.worlds.new("H"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs["Color"].default_value = (.35, .42, .5, 1); bg.inputs["Strength"].default_value = .9
cam = D.cameras.new("K"); cam.type = "ORTHO"; rz = (len(namen) - 1) // sp + 1; cam.ortho_scale = max(56, rz * 13); co = D.objects.new("K", cam); sc.collection.objects.link(co); sc.camera = co
ziel = Vector((22, 0, 5 - (rz - 1) * 5.5)); co.location = ziel + Vector((-22, -60, 22)); co.rotation_euler = (ziel - co.location).to_track_quat("-Z", "Y").to_euler()
sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1100, int(1100 * max(rz * 13, 14) / cam.ortho_scale)
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.render.filepath = os.path.join(OUT, "Renders", NAME + ".png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, NAME + ".blend")); print("FERTIG", WELT)
