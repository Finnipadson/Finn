# Hingucker der aufgewerteten alten Welten (wiese, sumpf, wueste, schnee, kristall). Wird von voxel_neue_welten.py ausgefuehrt, nutzt dessen Helfer. Front -Y.
def ell(Z, cx, cy, cz, rx, ry, rz, lab, wo=lambda x, y, z: True):             # Ellipsoid
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for z in range(max(0, int(cz - rz) - 1), int(cz + rz) + 2):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 + ((z + .5 - cz) / rz) ** 2 <= 1 and wo(x, y, z): Z[(x, y, z)] = lab
def spitzdach(Z, x0, x1, y0, y1, z0, lab, stufe=1):                           # Satteldach, First laengs y
    t = 0
    while x0 + t < x1 - t: box(Z, x0 + t, x1 - t, y0, y1, z0 + t * stufe, z0 + (t + 1) * stufe, lab); t += 1
def fenster(Z, x, y, z, b, h, rahmen):                                        # leuchtendes Fenster mit Rahmen und Kreuz auf der Vorderseite y
    box(Z, x - 1, x + b + 1, y, y + 1, z - 1, z + h + 1, rahmen); box(Z, x, x + b, y - 1, y, z, z + h, "G"); box(Z, x + b // 2, x + b // 2 + 1, y - 1, y, z, z + h, rahmen)
def kegel(Z, x, y, r, z0, h, lab):
    for t in range(h): zyl(Z, x, y, max(.8, r * (1 - t / h)), z0 + t, z0 + t + 1, lab)
def bogen88(fn):                                                              # Mittellinie eines Bogens ueber die Schlucht: x -44..43
    for x in range(-44, 44): fn(x, 1 - (x / 44) ** 2)

if WELT == "wiese":
    Z = {}                                                                   # Windmuehle, Fluegel extra (drehen sich)
    zyl(Z, 0, 0, 13, 0, 5, "sf")
    for t in range(40): zyl(Z, 0, 0, 11.4 - t * .1, 5 + t, 6 + t, "st" if t % 13 else "ho")
    zyl(Z, 0, 0, 14, 17, 18, "ho"); [box(Z, int(math.cos(a * .52) * 13), int(math.cos(a * .52) * 13) + 1, int(math.sin(a * .52) * 13), int(math.sin(a * .52) * 13) + 1, 18, 22, "ho") for a in range(12)]
    [Z.__setitem__((x, y, 22), "ho") for x in range(-15, 15) for y in range(-15, 15) if 12.4 < math.hypot(x + .5, y + .5) < 13.6]
    zyl(Z, 0, 0, 9.4, 45, 47, "ho")
    for t in range(11): zyl(Z, 0, 0, 9.2 * math.sqrt(1 - (t / 11.5) ** 2), 47 + t, 48 + t, "ro")
    box(Z, -1, 1, -14, 0, 49, 51, "ho"); box(Z, -1, 1, -1, 1, 58, 62, "ge")
    box(Z, -4, 4, -13, -10, 0, 12, "ho"); box(Z, -3, 3, -14, -12, 0, 11, "br"); Z[(1, -15, 5)] = "ge"
    fenster(Z, -2, -11, 27, 4, 6, "ho"); fenster(Z, -2, -10, 38, 4, 5, "ho")
    for s in (-1, 1): ell(Z, s * 10, -11, 1, 3, 2, 3, "gs"); [Z.__setitem__((int(s * 10 + a), -13, 2 + b), "pk") for a, b in ((-1, 0), (1, 1), (0, 0))]
    T["Muehle"] = Z
    Z = {}; scheibe_xz(Z, 0, -1, 0, 3, "ge"); scheibe_xz(Z, 0, 0, 0, 3, "ho")
    for k in range(4):
        c_, s_ = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
        for l in range(2, 29):
            for w in range(-1, 8):
                x, z = c_ * l - s_ * w, s_ * l + c_ * w
                if w < 1: Z[(x, 0, z)] = "ho"
                elif l > 6: Z[(x, 0, z)] = "ho" if l % 7 == 0 or w == 7 or l == 28 else ("ro" if (l // 7) % 2 else "we")
    T["Fluegel"] = Z
    for n, l in (("TulpeP", "pk"), ("TulpeO", "or"), ("TulpeV", "vi")):
        Z = {}
        for t in range(34): zyl(Z, 3 * math.sin(t / 34 * 3), 0, 2 + 1.2 * math.exp(-t / 3), t, t + 1, "gs")
        for s in (-1, 1):
            for t in range(26): w = 4.2 * math.sin((t + 2) / 28 * 3.14); X = s * (2 + 9 * math.sin(t / 26 * 1.9)); box(Z, int(X - 1), int(X + 1), int(-w), int(w) + 1, t, t + 1, "gs")
        for t in range(20):
            r = 11 * min(1, .55 + t * .09) * (1 - max(0, t - 11) * .025)
            for x in range(-13, 14):
                for y in range(-13, 14):
                    d = math.hypot(x + .5, y + .5); a = (math.atan2(y + .5, x + .5) + math.pi) / 6.2832 * 6 % 1; ob = 20 - 8 * (abs(a - .5) * 2) ** 2
                    if d < r and (d > r - 2.2 or t < 4) and t < ob: Z[(x, y, 34 + t)] = l if abs(a - .5) < .44 else l + "2"
        zyl(Z, 0, 0, 3, 38, 48, "G"); T[n] = Z
    Z = {}                                                                   # Heissluftballon
    for x in range(-18, 19):
        for y in range(-18, 19):
            for z in range(18, 60):
                q = 18 if z > 38 else 18 * (1 - ((38 - z) / 25) ** 2 * .82); d = math.hypot(x + .5, y + .5)
                if (d / q) ** 2 + (max(0, z - 38) / 19) ** 2 < 1: Z[(x, y, z)] = ("ro", "we", "ge", "bl")[int((math.atan2(y + .5, x + .5) + math.pi) / 6.2832 * 12) % 4] if not 36 < z < 40 else "vi"
    box(Z, -4, 4, -4, 4, 0, 7, "ho"); box(Z, -5, 5, -5, 5, 6, 8, "or"); weg(Z, -3, 3, -3, 3, 3, 8); [box(Z, x, x + 1, y, y + 1, 8, 19, "br") for x in (-4, 3) for y in (-4, 3)]; zyl(Z, 0, 0, 2, 13, 18, "G"); T["Ballon"] = Z
    Z = {}                                                                   # Baumhaus
    for t in range(38): zyl(Z, math.sin(t * .12) * 1.5, 0, 6 + 5 * math.exp(-t / 5), t, t + 1, "ho")
    for a in range(6): kapsel(Z, (math.cos(a) * 5, math.sin(a) * 5, 4), (math.cos(a) * 13, math.sin(a) * 13, 0), 2, "ho")
    for x, y, z, r in ((0, 4, 50, 19), (-14, 2, 42, 12), (15, 5, 43, 13), (2, 12, 40, 12), (-4, -2, 60, 12)): ell(Z, x, y, z, r, r * .9, r * .7, "gs", lambda x, y, z: hsh(x // 2, y // 2, z // 2, 3) > .06)
    for _ in range(46):
        a, b = R.uniform(0, 6.28), R.uniform(.1, 1.2); X, Y, zz_ = int(math.cos(a) * math.cos(b) * 19), int(4 + math.sin(a) * math.cos(b) * 17), int(50 + math.sin(b) * 13); box(Z, X, X + 2, Y, Y + 2, zz_, zz_ + 2, R.choice(("pk", "we", "ge")))
    box(Z, -11, 11, -20, -3, 20, 22, "ho"); box(Z, -8, 8, -16, -4, 22, 34, "st"); spitzdach(Z, -11, 11, -19, -3, 34, "ro"); fenster(Z, -6, -17, 26, 4, 5, "ho"); box(Z, 2, 6, -18, -16, 22, 31, "ho")
    for x in range(-11, 11): Z[(x, -20, 26)] = "ho"; (x % 4 == 0) and box(Z, x, x + 1, -20, -19, 22, 26, "ho")
    for z in range(0, 22): Z[(3, -21, z)] = "br"; Z[(7, -21, z)] = "br"; (z % 3 == 0) and box(Z, 3, 8, -21, -20, z, z + 1, "br")
    T["Baumhaus"] = Z
    Z = {}                                                                   # Regenbogen ueber die Schlucht
    for x in range(-44, 44):
        for z in range(0, 45):
            d = math.hypot(x + .5, z * 1.0)
            if 33 <= d < 44: box(Z, x, x + 1, -2, 2, z, z + 1, ("vi", "bl", "gr", "ge", "or", "ro")[min(5, int((d - 33) / 1.84))])
    for s in (-1, 1): [ell(Z, s * 38 + a, 0, 0, r, r, r * .8, "we") for a, r in ((-6, 6), (0, 8), (6, 6))]
    T["Bogen"] = Z
    for n, l in (("FalterP", "pk"), ("FalterB", "bl"), ("FalterO", "or")):    # ein Schmetterlingsfluegel, haengt an x=0
        Z = {}; [Z.__setitem__((x, y, 0), l if math.hypot((x - 6) / 6, (y + 4) / 5) < .72 else "br") for x in range(0, 13) for y in range(-10, 2) if math.hypot((x - 6) / 6, (y + 4) / 5) < 1]
        [Z.__setitem__((x, y, 0), "ge" if math.hypot(x - 4.5, y - 4.5) < 3 else "br") for x in range(0, 10) for y in range(0, 10) if math.hypot(x - 4.5, y - 4.5) < 4.6]; Z[(7, -5, 0)] = "we"; Z[(8, -5, 0)] = "we"; box(Z, 0, 1, -7, 7, 0, 2, "br"); T[n] = Z
    Z = {}
    for x, y, h, l in ((0, 0, 11, "pk"), (5, 2, 8, "or"), (-5, 1, 9, "vi"), (2, -4, 6, "ge"), (-3, -5, 7, "ro")):
        box(Z, x, x + 1, y, y + 1, 0, h, "gs"); box(Z, x - 1, x + 2, y - 1, y + 2, h, h + 4, l); [Z.pop((x + a, y + b, h + 3), 0) for a, b in ((0, 0), (0, -1), (0, 1), (1, 0), (-1, 0))]; box(Z, x + 1, x + 3, y, y + 1, 1, 4, "gs")
    T["Tulpen"] = Z
    Z = {}
    for x, y, h, r in ((0, 0, 15, 4.2), (6, 2, 10, 3.2), (-5, -2, 8, 2.8)):
        box(Z, x, x + 1, y, y + 1, 0, h, "gs"); ell(Z, x + .5, y + .5, h + r, r, r, r, "we", lambda x, y, z: hsh(x, y, z, 1) > .3); ell(Z, x + .5, y + .5, h + r, 1.6, 1.6, 1.6, "G")
    box(Z, -3, 4, 0, 1, 0, 2, "gs"); T["Pusteblume"] = Z
elif WELT == "sumpf":
    def moos(Z, n=.75, seed=3): [Z.__setitem__(k, "mo") for k in list(Z) if Z[k] == "st" and (k[0], k[1], k[2] + 1) not in Z and hsh(k[0] // 3, k[1] // 3, k[2], seed) > 1 - n]
    Z = {}                                                                   # versunkener Stufentempel
    for i in range(5): r = 30 - i * 5; box(Z, -r, r, -r, r, i * 7, i * 7 + 6, "st"); box(Z, -r - 1, r + 1, -r - 1, r + 1, i * 7 + 5, i * 7 + 7, "st")
    for k in list(Z):
        if max(abs(k[0]), abs(k[1])) > 13 and hsh(k[0] // 4, k[1] // 4, k[2] // 4, 8) > .955: Z.pop(k)
    for t in range(35): y = -34 + int(t * .62); box(Z, -6, 6, y, -8, t, t + 1, "dk" if t % 2 else "st")
    for s in (-1, 1):
        for t in range(35): y = -35 + int(t * .62); box(Z, s * 7 - 1, s * 7 + 1, y, -8, t, t + 2, "st")
        zyl(Z, s * 12, -33, 3, 0, 7, "dk"); zyl(Z, s * 12, -33, 2.2, 7, 11, "G")
    box(Z, -11, 11, -9, 9, 35, 50, "st"); box(Z, -13, 13, -11, 11, 50, 53, "st"); box(Z, -9, 9, -7, 7, 53, 57, "st"); box(Z, -4, 4, -10, -9, 35, 45, "G"); [box(Z, s * 6 - 1, s * 6 + 1, -11, -8, 35, 50, "dk") for s in (-1, 1)]
    muster(Z, -12, -4, 54, ["x......x", "xx.xx.xx", ".xxxxxx."], "G"); moos(Z)
    for _ in range(60):                                                       # Ranken
        a, i = R.randint(-28, 28), R.randint(0, 3); r = 30 - i * 5
        if abs(a) < r and abs(a) > 8:
            for t in range(R.randint(3, 9)): Z[(a, -r - 2, i * 7 + 6 - t) if i * 7 + 6 - t >= 0 else (a, -r - 2, 0)] = "mo"
    T["Tempel"] = Z
    Z = {}                                                                   # Froschgoetze
    box(Z, -17, 17, -16, 14, 0, 4, "dk"); box(Z, -15, 15, -14, 12, 4, 8, "st"); ell(Z, 0, 0, 20, 14, 12, 14, "st"); ell(Z, 0, -2, 34, 15, 12, 9, "st")
    for s in (-1, 1):
        ell(Z, s * 13, -1, 14, 6, 10, 8, "st"); box(Z, s * 13 - 4, s * 13 + 4, -14, -4, 8, 11, "st"); kapsel(Z, (s * 9, -9, 24), (s * 7, -13, 9), 2.6, "st"); box(Z, s * 7 - 4, s * 7 + 4, -16, -10, 8, 10, "st")
        ell(Z, s * 8, -5, 43, 5, 5, 5, "st"); scheibe_xz(Z, s * 8, -11, 43, 3.6, "G"); box(Z, s * 8 - 1, s * 8 + 1, -12, -11, 40, 46, "dk"); scheibe_xz(Z, s * 8, -10, 43, 4.4, "dk")
    for x in range(-13, 13):
        z = 33 - int(3 * math.cos(x / 9)); ys = [y for y in range(-20, 0) if (x, y, z) in Z]
        if ys: Z[(x, ys[0] - 1, z)] = "dk"; Z[(x, ys[0], z)] = "dk"
    scheibe_xz(Z, 0, -12, 20, 5, "dk"); muster(Z, -14, -3, 17, ["..xx..", ".xxxx.", "xx..xx", "xx..xx", ".xxxx.", "..xx.."], "G"); moos(Z, .5, 5); T["Froschgoetze"] = Z
    Z = {}                                                                   # Haengeweide
    for t in range(34): zyl(Z, math.sin(t * .1) * 3, 0, 5 + 5 * math.exp(-t / 5), t, t + 1, "ho")
    for a in range(8): kapsel(Z, (math.cos(a * .8) * 5, math.sin(a * .8) * 5, 5), (math.cos(a * .8) * 15, math.sin(a * .8) * 15, 0), 2, "ho")
    for a in range(6): kapsel(Z, (0, 0, 30), (math.cos(a) * 14, math.sin(a) * 14, 40), 2, "ho")
    ell(Z, 0, 0, 42, 25, 24, 12, "mo", lambda x, y, z: z > 37 and hsh(x // 2, y // 2, z // 2, 4) > .05)
    for a in range(60):
        w = a / 60 * 6.283; r = R.uniform(15, 24); X, Y, l = int(math.cos(w) * r), int(math.sin(w) * r), R.randint(10, 26)
        box(Z, X, X + 2, Y, Y + 1, 39 - l, 40, "gr")
        if a % 6 == 0: box(Z, X - 1, X + 2, Y - 1, Y + 2, 35 - l, 39 - l, "G")
    T["Weide"] = Z
    Z = {}                                                                   # Hexenhuette auf Stelzen
    for x in (-10, 9): [kapsel(Z, (x, y, 0), (x * .8, y * .8, 17), 1.3, "ho") for y in (-9, 9)]
    box(Z, -13, 13, -13, 12, 16, 18, "ho")
    for t in range(16): d = int(t * .16); box(Z, -9 + d, 9 + d, -8, 9, 18 + t, 19 + t, "st2" if t % 4 else "ho")
    for t in range(26): d = int(2 + t * t * .012); r = 13 - t * .5; box(Z, int(d - r), int(d + r) + 1, int(-r) + 1, int(r) + 1, 33 + t, 34 + t, "ro")
    box(Z, 8, 11, 2, 5, 36, 50, "dk"); fenster(Z, -6, -9, 23, 4, 5, "ho"); box(Z, 2, 7, -10, -8, 18, 28, "ho"); Z[(3, -11, 23)] = "G"
    for x in range(-13, 13): Z[(x, -13, 22)] = "ho"; (x % 4 == 0) and box(Z, x, x + 1, -13, -12, 18, 22, "ho")
    for t in range(16): box(Z, 2, 8, -14 - t // 2, -13 - t // 2, 15 - t, 17 - t, "ho") if 15 - t >= 0 else None
    box(Z, -13, -12, -13, -12, 22, 32, "ho"); box(Z, -16, -12, -13, -12, 31, 32, "ho"); box(Z, -17, -14, -14, -11, 26, 30, "G"); box(Z, -17, -14, -14, -11, 30, 31, "dk")
    T["Hexenhuette"] = Z
    Z = {}                                                                   # Wurzelbogen
    for s, (r, h, w) in enumerate(((2.6, 22, 0), (2, 20, 2.1), (1.7, 24, 4.2))):
        p = None
        for x in range(-46, 47, 3):
            q = (x, 4 * math.sin(x * .11 + w), h * (1 - (x / 47) ** 2) + 3 * math.cos(x * .11 + w) + 2)
            if p: kapsel(Z, p, q, r + (abs(x) / 46) ** 3 * 2, "ho")
            p = q
    for k in list(Z):
        if (k[0], k[1], k[2] + 1) not in Z and hsh(k[0] // 4, k[1] // 3, 1, 5) > .35: Z[(k[0], k[1], k[2] + 1)] = "mo"
    for x in range(-40, 41, 3):
        z = int(20 * (1 - (x / 47) ** 2)); l = 3 + int(hsh(x, 2, 7) * 9); box(Z, x, x + 1, -1, 0, z - l, z + 3, "gr")
        if x % 4 == 0: box(Z, x - 1, x + 2, -2, 1, z - l - 3, z - l, "G")
    T["Bruecke"] = Z
    Z = {}
    for x, y, h, d in ((0, 0, 17, 1), (4, 3, 12, 1), (-3, 1, 13, -1), (1, -4, 9, -1)):
        for t in range(h): box(Z, x + int(d * t * t * .02), x + int(d * t * t * .02) + 1, y, y + 1, t, t + 1, "mo")
        X = x + int(d * h * h * .02); box(Z, min(X, X + d * 3), max(X, X + d * 3) + 1, y, y + 1, h, h + 1, "mo"); box(Z, X + d * 3 - 1, X + d * 3 + 2, y - 1, y + 2, h - 4, h, "G"); box(Z, X + d * 3 - 1, X + d * 3 + 2, y - 1, y + 2, h, h + 1, "ro")
    T["Leuchtglocken"] = Z
    Z = {}
    for x, y, h, r in ((0, 0, 7, 5), (6, 1, 4, 3.4), (-4, 4, 5, 3)): zyl(Z, x, y, 1.6, 0, h, "gr"); zyl(Z, x, y, r, h, h + 1, "G"); zyl(Z, x, y, r, h + 1, h + 2, "ro"); zyl(Z, x, y, r * .75, h + 2, h + 3, "ro"); zyl(Z, x, y, r * .4, h + 3, h + 4, "G")
    T["Sumpfpilz"] = Z
elif WELT == "wueste":
    Z = {}                                                                   # Pyramide
    for t in range(33): r = 34 - t; box(Z, -r, r, -r, r, t, t + 1, "st" if t % 8 else "ro")
    for t in range(33, 40): r = max(1, 40 - t); r = min(r, 34 - t + 4); box(Z, -r, r, -r, r, t, t + 1, "go")
    box(Z, -8, 8, -36, -22, 0, 15, "st"); box(Z, -9, 9, -37, -22, 13, 16, "go"); box(Z, -4, 4, -37, -36, 0, 11, "G"); [box(Z, s * 6 - 1, s * 6 + 1, -38, -36, 0, 13, "tu") for s in (-1, 1)]
    box(Z, -6, 6, -17, -10, 18, 30, "tu"); scheibe_xz(Z, 0, -18, 24, 4.6, "go"); scheibe_xz(Z, 0, -19, 24, 2.8, "G")
    T["Pyramide"] = Z
    Z = {}                                                                   # Sphinx, liegt nach vorn
    box(Z, -15, 15, -38, 30, 0, 3, "dk"); box(Z, -10, 10, -12, 26, 3, 20, "st"); ell(Z, 0, 20, 14, 13, 11, 13, "st"); box(Z, -11, 11, -14, -4, 3, 26, "st")
    for s in (-1, 1): box(Z, s * 8 - 4, s * 8 + 4, -36, -10, 3, 9, "st"); [box(Z, s * 8 - 4 + a, s * 8 - 2 + a, -37, -36, 3, 6, "go") for a in (0, 3, 6)]; box(Z, s * 13 - 2, s * 13 + 2, 8, 28, 3, 9, "st")
    for z in range(20, 46):
        w = 13 - max(0, z - 38) * .8 + (2 if z < 26 else 0); box(Z, int(-w), int(w), -13 + max(0, z - 40), 3, z, z + 1, "go" if z // 2 % 2 else "tu")
    box(Z, -8, 8, -17, -8, 24, 42, "st"); box(Z, -9, 9, -17, -8, 40, 43, "go"); box(Z, -2, 2, -20, -17, 42, 48, "go"); box(Z, -1, 1, -19, -17, 30, 35, "st"); box(Z, -4, 4, -18, -17, 27, 28, "dk"); box(Z, -2, 2, -20, -15, 15, 24, "tu")
    for s in (-1, 1): box(Z, s * 4 - 2, s * 4 + 2, -18, -17, 34, 37, "br"); box(Z, s * 4 - 1, s * 4 + 1, -19, -18, 34, 37, "G"); box(Z, s * 4 - 3, s * 4 + 3, -18, -17, 38, 39, "br")
    T["Sphinx"] = Z
    Z = {}                                                                   # Obelisk
    box(Z, -10, 10, -10, 10, 0, 4, "dk"); box(Z, -8, 8, -8, 8, 4, 8, "st")
    for t in range(46): r = 5.6 - t * .045; box(Z, -int(r + .5), int(r + .5), -int(r + .5), int(r + .5), 8 + t, 9 + t, "ro")
    for t in range(5): box(Z, -5 + t, 5 - t, -5 + t, 5 - t, 54 + t, 55 + t, "go")
    for z, m in ((14, [".xx.", "x..x", ".xx.", "xxxx", ".xx."]), (24, ["x..x", ".xx.", "x..x", "x..x"]), (33, ["xxxx", "..x.", ".x..", "xxxx"]), (43, [".xx.", "xxxx", ".xx."])):
        ys = [y for y in range(-12, 0) if (0, y, z) in Z]; muster(Z, ys[0] - 1, -2, z, m, "G")
    for x, y in ((-8, -8), (7, -8), (-8, 7), (7, 7)): zyl(Z, x, y, 2.4, 8, 10, "go"); zyl(Z, x, y, 1.6, 10, 13, "G")
    T["Obelisk"] = Z
    Z = {}                                                                   # Saeulentempel
    box(Z, -26, 26, -16, 16, 0, 3, "dk"); box(Z, -24, 24, -14, 15, 3, 6, "st"); box(Z, -20, 20, -4, 14, 6, 30, "ro"); box(Z, -5, 5, -5, -4, 6, 23, "G")
    for x in (-20, -11, 10, 19): zyl(Z, x + .5, -9, 3.2, 6, 28, "st"); zyl(Z, x + .5, -9, 4.2, 6, 8, "go"); zyl(Z, x + .5, -9, 4.4, 26, 30, "tu"); [zyl(Z, x + .5, -9, 3.5, z, z + 1, "go") for z in (13, 20)]
    box(Z, -25, 25, -14, 15, 30, 35, "st"); box(Z, -26, 26, -15, 16, 35, 37, "go"); box(Z, -7, 7, -15, -13, 30, 41, "st"); scheibe_xz(Z, 0, -16, 36, 4.4, "go"); scheibe_xz(Z, 0, -17, 36, 2.8, "G")
    for s in (-1, 1): [box(Z, min(s * x, s * x + s), max(s * x, s * x + s), -17, -16, 35 + (x - 5) // 4, 39, "tu") for x in range(5, 17)]; box(Z, s * 15 - 2, s * 15 + 2, -6, -5, 9, 26, "tu"); box(Z, s * 15 - 1, s * 15 + 1, -7, -6, 11, 24, "go")
    T["Saeulentempel"] = Z
    Z = {}                                                                   # Felsbogen
    for x in range(-46, 46):
        m = 19 * (1 - (x / 46) ** 2); d = 5 + (abs(x) / 46) ** 2 * 9 + 2 * math.sin(x * .35) * hsh(x // 5, 1, 1); b = 5 + (abs(x) / 46) ** 2 * 5 + 1.5 * math.sin(x * .27)
        for z in range(int(m - d * .35), int(m + d)): box(Z, x, x + 1, int(-b), int(b), z, z + 1, ("ro", "st", "ro", "dk")[(z + int(2 * math.sin(x * .09))) // 3 % 4])
    for x in (-32, -20, 20, 32):
        z = int(19 * (1 - (x / 46) ** 2)) - 2; box(Z, x, x + 1, -1, 0, z - 6, z, "br"); box(Z, x - 2, x + 3, -3, 2, z - 7, z - 6, "go"); box(Z, x - 1, x + 2, -2, 1, z - 11, z - 7, "G"); box(Z, x - 2, x + 3, -3, 2, z - 12, z - 11, "go")
    T["Bruecke"] = Z
    Z = {}; box(Z, -4, 4, -4, 4, 0, 2, "dk"); box(Z, -2, 2, -2, 2, 2, 10, "st"); box(Z, -4, 4, -4, 4, 10, 11, "tu"); box(Z, -5, 5, -5, 5, 11, 13, "go"); [kegel(Z, x, y, 2.3, 13, h, "G") for x, y, h in ((0, 0, 9), (-2, 1, 6), (2, -1, 6))]; T["Feuerschale"] = Z
    Z = {}                                                                   # runder Kaktus mit Bluete, Kruege
    for t in range(18): zyl(Z, 0, 0, 3.4 - (.8 if t > 15 else 0), t, t + 1, "kk")
    for s, z in ((-1, 6), (1, 9)): kapsel(Z, (0, 0, z), (s * 7, 0, z), 1.8, "kk"); kapsel(Z, (s * 7, 0, z), (s * 7, 0, z + 7), 1.8, "kk"); box(Z, s * 7 - 1, s * 7 + 1, -1, 1, z + 9, z + 10, "pk")
    box(Z, -2, 2, -2, 2, 18, 20, "pk"); box(Z, -1, 1, -1, 1, 20, 21, "go"); [Z.__setitem__(k, "we") for k in list(Z) if Z[k] == "kk" and hsh(*k, 6) > .93]
    for t in range(6): zyl(Z, 9, -5, (2, 2.8, 3.2, 2.8, 1.8, 2.2)[t], t, t + 1, "ro" if t != 2 else "tu")
    T["Kaktus"] = Z
elif WELT == "schnee":
    def haube(Z, dicke=1, seed=2, nur=None):                                 # Schnee auf allem, was nach oben offen ist
        for k in [k for k in Z if (k[0], k[1], k[2] + 1) not in Z and Z[k] != "G" and (nur is None or Z[k] in nur)]:
            if hsh(k[0] // 2, k[1] // 2, 1, seed) > .12: Z[(k[0], k[1], k[2] + 1)] = "we"; dicke > 1 and Z.__setitem__((k[0], k[1], k[2] + 2), "we")
    def eiszapfen(Z, x, y, z, l): [Z.__setitem__((x, y, z - t), "st") for t in range(l)]; box(Z, x, x + 2, y, y + 2, z - l // 2, z + 1, "st")
    Z = {}                                                                   # Eisschloss
    box(Z, -26, 26, -18, 18, 0, 3, "bl"); box(Z, -22, 22, -14, 14, 3, 20, "st")
    for x in range(-22, 22, 4): [box(Z, x, x + 2, y, y + 2, 20, 23, "st") for y in (-14, 12)]
    for x, y, r, h, d in ((-22, -13, 6, 30, 16), (22, -13, 6, 30, 16), (-20, 13, 6, 38, 18), (20, 13, 6, 38, 18), (0, 4, 9, 50, 24), (-10, 0, 5, 40, 16), (11, 1, 5, 43, 16)):
        zyl(Z, x, y, r, 3, h, "st"); zyl(Z, x, y, r + 1, h - 2, h, "bl"); zyl(Z, x, y, r + .6, 10, 11, "bl"); kegel(Z, x, y, r + 1.4, h, d, "bl"); box(Z, int(x), int(x) + 1, int(y), int(y) + 1, h + d, h + d + 3, "G")
        for z in range(14, h - 6, 9): box(Z, int(x) - 1, int(x) + 1, int(y - r) - 1, int(y - r) + 1, z, z + 4, "G")
    box(Z, -7, 7, -17, -13, 3, 19, "bl"); box(Z, -4, 4, -18, -17, 3, 14, "G"); box(Z, -3, 3, -18, -17, 14, 16, "G"); [box(Z, x, x + 1, -19, -18, 3, 15, "bl") for x in (-3, 0, 2)]
    for t in range(4): box(Z, -8, 8, -19 - t, -18 - t, 0, 3 - t if t < 3 else 1, "we")
    haube(Z, 1, 2, ("st",)); T["Eisschloss"] = Z
    Z = {}                                                                   # Lichtertanne
    zyl(Z, 0, 0, 5, 0, 10, "ho")
    for i, (z, r, h) in enumerate(((8, 23, 16), (19, 19, 15), (30, 15, 14), (40, 11, 13), (49, 7, 13))):
        for t in range(h): zyl(Z, 0, 0, max(.8, r * (1 - t / (h * 1.25)) + (.8 if t % 3 == 0 else 0)), z + t, z + t + 1, "gs")
        for a in range(int(r * 6.3)):
            w = a / (r * 6.3) * 6.283
            for d in (0, 1, 2): X, Y = int(math.cos(w) * (r - d)), int(math.sin(w) * (r - d)); Z[(X, Y, z + 1)] = "we"; hsh(a // 2, i, 3) > .5 and Z.__setitem__((X, Y, z), "we")
        n = max(5, int(r * .7))
        for a in range(n): w = a / n * 6.283 + i; X, Y = int(math.cos(w) * (r - .5)), int(math.sin(w) * (r - .5)); box(Z, X - 1, X + 1, Y - 1, Y + 1, z - 2, z, "G" if a % 2 else "ro")
        for a in range(n): w = a / n * 6.283 + i + .5; q = r * .62; X, Y = int(math.cos(w) * (q + 1)), int(math.sin(w) * (q + 1)); box(Z, X - 1, X + 1, Y - 1, Y + 1, z + 6, z + 8, "go" if a % 2 else "G")
    muster(Z, -1, -4, 61, ["....x....", "...xx....", "xxxxxxxx.", ".xxxxxx..", ".xx..xx..", ".x....x.."], "G"); [Z.__setitem__((k[0], y, k[2]), "G") for k in list(Z) if k[2] >= 61 and k[1] == -1 for y in (0, 1)]
    T["Lichtertanne"] = Z
    Z = {}                                                                   # Schneemann
    ell(Z, 0, 0, 13, 17, 16, 15, "we"); ell(Z, 0, 0, 34, 13, 12, 11, "we"); ell(Z, 0, 0, 50, 10, 9.5, 9, "we")
    zyl(Z, 0, 0, 10.5, 42, 45, "ro"); box(Z, 4, 9, -13, -10, 30, 43, "ro"); box(Z, 4, 9, -13, -10, 30, 32, "go"); zyl(Z, 0, 0, 12, 57, 59, "br"); zyl(Z, 0, 0, 8, 59, 70, "br"); zyl(Z, 0, 0, 8.4, 59, 62, "ro")
    for s in (-1, 1): box(Z, s * 4 - 1, s * 4 + 1, -10, -7, 52, 55, "br"); kapsel(Z, (s * 11, 0, 36), (s * 25, -3, 46), 1.2, "ho"); kapsel(Z, (s * 21, -2, 43), (s * 21, -5, 50), .9, "ho"); kapsel(Z, (s * 22, -2, 44), (s * 28, -2, 42), .9, "ho")
    for t in range(10): zyl_r = max(.7, 2 - t * .18); [Z.__setitem__((x, -9 - t, z), "or") for x in range(-2, 3) for z in range(47, 53) if math.hypot(x, z - 49.5) < zyl_r]
    for x, z in ((-5, 46), (-3, 45), (0, 44), (3, 45), (5, 46)): box(Z, x, x + 1, -10, -7, z, z + 1, "br")
    for z in (27, 34): box(Z, -1, 1, -13, -10, z, z + 2, "br")
    T["Schneemann"] = Z
    Z = {}                                                                   # Blockhuette
    box(Z, -19, 19, -15, 15, 0, 3, "sf")
    for z in range(3, 21): box(Z, -16, 16, -12, 13, z, z + 1, "ho" if z % 3 else "br")
    spitzdach(Z, -20, 20, -16, 16, 21, "br"); spitzdach(Z, -20, 20, -16, 16, 23, "we"); box(Z, 8, 13, 2, 7, 21, 44, "sf"); box(Z, 7, 14, 1, 8, 43, 46, "we")
    fenster(Z, -12, -13, 9, 6, 7, "br"); fenster(Z, 7, -13, 9, 6, 7, "br"); box(Z, -4, 4, -14, -12, 3, 16, "ro"); box(Z, -5, 5, -13, -12, 3, 17, "br"); Z[(2, -15, 9)] = "go"; fenster(Z, -2, -17, 27, 4, 5, "br")
    for x in range(-19, 19, 3): Z[(x, -17, 20 + (19 - abs(x)))] = "G"
    for x, y, r in ((-20, -14, 5), (21, -12, 6), (16, -18, 4)): ell(Z, x, y, 0, r, r, r * .7, "we")
    T["Huette"] = Z
    Z = {}                                                                   # Eisbruecke
    for x in range(-46, 46):
        z = int(9 * (1 - (x / 46) ** 2)); box(Z, x, x + 1, -5, 5, z, z + 3, "st" if x % 6 else "bl"); box(Z, x, x + 1, -5, 5, z + 3, z + 4, "we")
        for y in (-6, 5): box(Z, x, x + 1, y, y + 1, z, z + 9 if x % 6 < 2 else z + 4, "st"); Z[(x, y, z + 9)] = "we"
        if x % 3 == 0: eiszapfen(Z, x, -5 if x % 2 else 3, z, 3 + int(hsh(x, 1, 4) * 9))
    for x in (-34, -18, 17, 33): z = int(9 * (1 - (x / 46) ** 2)); box(Z, x - 1, x + 2, -7, -4, z, z + 12, "bl"); box(Z, x - 1, x + 2, -7, -4, z + 12, z + 16, "G"); box(Z, x - 2, x + 3, -8, -3, z + 16, z + 18, "we")
    T["Bruecke"] = Z
    Z = {}; [gem(Z, x, y, 0, h, r, dx, dy, l, False) for x, y, h, r, dx, dy, l in ((0, 0, 20, 3, 0, 0, "st"), (-4, 1, 13, 2.3, -.24, .05, "bl"), (4, -1, 14, 2.4, .24, -.08, "st"), (1, -4, 8, 2, .05, -.25, "we"))]; zyl(Z, 0, 0, 6, 0, 1, "we"); T["Eiskristall"] = Z
    Z = {}; zyl(Z, 0, 0, 4.6, 0, 2, "we"); box(Z, -1, 1, -1, 1, 0, 15, "br"); box(Z, -3, 3, -3, 3, 15, 16, "br"); box(Z, -2, 2, -2, 2, 16, 21, "G"); [box(Z, x, x + 1, y, y + 1, 16, 21, "br") for x in (-3, 2) for y in (-3, 2)]; box(Z, -4, 4, -4, 4, 21, 22, "br"); box(Z, -3, 3, -3, 3, 22, 24, "we"); T["Laterne"] = Z
elif WELT == "kristall":
    for n, l, m in (("RieseC", "cy", "vi"), ("RieseP", "pi", "vi"), ("RieseV", "vi", "cy")):
        Z = {}
        for t in range(5): zyl(Z, 0, 0, 17 - t * 2 + hsh(t, 1, 1) * 2, t, t + 1, "st")
        for x, y, h, r, dx, dy, k in ((0, 0, 56, 7, .04, 0, l), (-8, 2, 38, 5, -.26, .06, l), (9, -2, 40, 5, .27, -.08, m), (3, 8, 28, 4, .08, .3, l), (-3, -8, 24, 4, -.1, -.3, m), (13, 6, 18, 3, .4, .2, l), (-12, -5, 17, 3, -.4, -.15, m)): gem(Z, x, y, 1, h, r, dx, dy, k)
        for k in [k for k in Z if Z[k] == l and k[0] < -1 and k[1] < 0 and hsh(k[0] // 3, 1, k[2] // 5, 4) > .8]: Z[k] = "we"
        T[n] = Z
    Z = {}                                                                   # Geode, vorn offen
    for x in range(-24, 25):
        for y in range(-20, 21):
            for z in range(0, 46):
                d = math.sqrt((x + .5) ** 2 + (y + .5) ** 2 * 1.3 + (z - 21) ** 2) + 1.2 * math.sin(x * .5) * math.cos(z * .4)
                if d < 23 and (y > -4 + 2 * math.sin(x * .4)): 
                    if d > 18.5: Z[(x, y, z)] = "st"
                    elif d > 16.5: Z[(x, y, z)] = "we"
                    elif d > 14.5: Z[(x, y, z)] = "vi"
    for _ in range(46):
        a, b = R.uniform(0, 6.28), R.uniform(-1.2, 1.2); v = Vector((math.cos(a) * math.cos(b), abs(math.sin(a) * math.cos(b)) * .85, math.sin(b))); p = Vector((0, 0, 21)) + v * 16; l = R.uniform(5, 10); f = R.choice(("pi", "cy", "pi", "vi"))
        if p.z > 3: kapsel(Z, p, p - v * l * .7, 1.7, f); kapsel(Z, p - v * l * .7, p - v * l, .9, "G")
    ell(Z, 0, 5, 21, 4, 4, 4, "G"); [gem(Z, x, y, 0, h, 2.4, dx, -.1, f) for x, y, h, dx, f in ((-17, -9, 13, -.2, "cy"), (18, -8, 15, .2, "pi"), (10, -12, 8, .1, "vi"))]; T["Geode"] = Z
    Z = {}                                                                   # Kristallbaum
    for t in range(30): zyl(Z, math.sin(t * .14) * 2, 0, 4 + 5 * math.exp(-t / 4), t, t + 1, "st")
    for a in range(7): kapsel(Z, (math.cos(a * .9) * 4, math.sin(a * .9) * 4, 4), (math.cos(a * .9) * 13, math.sin(a * .9) * 13, 0), 1.8, "st")
    for a in range(9):
        w, h = a * .7, 34 + (a % 3) * 6; X, Y = math.cos(w) * 14, math.sin(w) * 12; kapsel(Z, (0, 0, 27), (X, Y, h), 1.8, "st"); f = ("cy", "pi", "vi")[a % 3]
        for b in range(4): gem(Z, X, Y, h - 1, 11 + b % 2 * 4, 2.6, math.cos(w + b * 1.6) * .45, math.sin(w + b * 1.6) * .45, f)
        gem(Z, X, Y, h - 1, 16, 3, 0, 0, f)
    gem(Z, 0, 0, 30, 34, 4.5, 0, 0, "cy"); T["Kristallbaum"] = Z
    Z = {}                                                                   # schwebender Doppelkristall mit Splittern
    gem(Z, 0, 0, 0, 30, 7, 0, 0, "cy"); U = {}; gem(U, 0, 0, 0, 22, 7, 0, 0, "vi"); [Z.__setitem__((k[0], k[1], -1 - k[2]), v) for k, v in U.items()]
    zyl(Z, 0, 0, 8, -1, 1, "we")
    for a in range(6): X, Y = math.cos(a * 1.05) * 15, math.sin(a * 1.05) * 15; gem(Z, X, Y, int(3 * math.sin(a * 2)), 8, 2.2, 0, 0, "pi" if a % 2 else "cy"); [box(Z, int(X) - 1, int(X) + 1, int(Y) - 1, int(Y) + 1, int(3 * math.sin(a * 2)) - 3, int(3 * math.sin(a * 2)) + 1, "vi")]
    T["Schwebe"] = Z
    Z = {}                                                                   # Kristallbogen
    for x in range(-46, 46):
        m = 18 * (1 - (x / 46) ** 2); d = 5 + (abs(x) / 46) ** 2 * 8; b = 4 + (abs(x) / 46) ** 2 * 5 + math.sin(x * .3)
        for z in range(int(m - d * .3), int(m + d)): box(Z, x, x + 1, int(-b), int(b), z, z + 1, "st")
        if hsh(x, 3, 3) > .4: Z[(x, int(-b) - 1, int(m + d * .3 + 2 * math.sin(x * .7)))] = "G"
    for x in range(-40, 41, 8):
        m = 18 * (1 - (x / 46) ** 2); f = ("cy", "pi", "vi")[abs(x) // 8 % 3]; gem(Z, x, 0, int(m + 4), 13 - abs(x) // 8, 2.6, x * .006, 0, f)
        U = {}; gem(U, x + 4, 0, 0, 8 + int(hsh(x, 1, 1) * 7), 2.2, 0, 0, f); [Z.__setitem__((k[0], k[1], int(m) - k[2]), v) for k, v in U.items()]
    T["Bruecke"] = Z
    for n, l, m in (("KlusterC", "cy", "vi"), ("KlusterP", "pi", "cy")):
        Z = {}; [gem(Z, x, y, 0, h, r, dx, dy, f) for x, y, h, r, dx, dy, f in ((0, 0, 21, 3.2, 0, 0, l), (-4, 1, 14, 2.5, -.26, .05, m), (4, -1, 15, 2.6, .26, -.08, l), (1, -4, 9, 2, .05, -.26, m), (0, 4, 11, 2.2, -.05, .25, l))]; T[n] = Z
