# Event-Platz "Winterkugel" fuer Bubble Safari. Vorlage: BubbleSafari/UI/winterkugel/Kugel.png. Front = -Y.
# Label "G_..." = eigenes Teil <Name>_G (leuchtet in Roblox als Neon).
# Headless: blender -b --factory-startup --python voxel_eventplatz.py -- <ausgabeordner>
import os, math
NAME = "eventplatz"
PAL = {
    "schnee0": "#d5e6f7", "schnee1": "#eaf3fc", "schnee2": "#ffffff", "eis0": "#5fb4ea", "eis1": "#8fd0f6", "eis2": "#c4eafc",
    "navy0": "#141b42", "navy1": "#1e2858", "navy2": "#2b3872", "gold0": "#c07a10", "gold1": "#f0a51c", "gold2": "#ffc83a", "gold3": "#ffe47a",
    "tanne0": "#14603a", "tanne1": "#1d7a48", "tanne2": "#2f9a58", "holz0": "#5a3620", "holz1": "#7a4b2b",
    "rot0": "#a8141f", "rot1": "#d8232f", "rot2": "#f0454d", "weiss": "#fbfbff", "schwarz": "#10142e", "auge": "#ffffff",
    "stein0": "#8fa6c4", "stein1": "#a7bbd6", "stein2": "#bfd0e6", "fuge": "#7288a8",
    "lila0": "#6a2bc4", "lila1": "#8a45e6", "gruen0": "#168a3c", "gruen1": "#25b052", "blau0": "#1c5fd0", "blau1": "#2f80f4", "licht": "#ffd75a",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())

PFOTE = [".X..X.", ".X..X.", "X....X", "X.XX.X", ".XXXX.", ".XXXX."]
STERN = ["....XX....", "....XX....", "...XXXX...", "XXXXXXXXXX", ".XXXXXXXX.", "..XXXXXX..", "..XXXXXX..", ".XXX..XXX.", ".XX....XX."]
def pfote_xz(Z, x0, y, z0, lab):
    for r, zeile in enumerate(PFOTE):
        for c, ch in enumerate(zeile):
            if ch == "X": Z[(x0 + c, y, z0 + 5 - r)] = lab
def schneekappe(Z, seed, anteil=0.8):
    """Schnee auf alle freien Oberseiten legen."""
    for (x, y, z) in list(Z):
        if (x, y, z + 1) not in Z and hsh(x // 2, y // 2, z, seed) < anteil: Z[(x, y, z + 1)] = "schnee"

def baue_sockel():
    Z = {}
    zyl(Z, 0, 0, 14, 0, 2, "navy"); zyl(Z, 0, 0, 13.2, 2, 3, "gold"); zyl(Z, 0, 0, 12, 3, 9, "raute")
    zyl(Z, 0, 0, 13, 9, 10, "gold"); zyl(Z, 0, 0, 11.4, 10, 12, "navy")
    # Schnee: Ring oben mit Zapfen, Haufen unten
    for x in range(-15, 15):
        for y in range(-15, 15):
            d = math.hypot(x + .5, y + .5); w = math.atan2(y + .5, x + .5)
            wel = math.sin(w * 7) + .7 * math.sin(w * 11 + 1)
            if d <= 13.6 and d > 10 and (y > -9 or abs(x + .5) > 5):
                Z[(x, y, 10)] = "schnee"
                if d > 12.6:
                    for k in range(int(max(0, 1.6 + wel * 1.5))): Z[(x, y, 9 - k)] = "schnee"
            if 13 < d <= 16.4 + wel * .8 and (y > -8 or abs(x + .5) > 6):
                for z in range(int(max(1, 2.3 + wel * .8 - max(0, d - 14.6)))): Z[(x, y, z)] = "schnee"
    # Medaillon mit Pfote vorne
    for r, y, lab in ((5.6, -14, "gold"), (5.6, -13, "gold"), (4.6, -15, "navy")): scheibe_xz(Z, 0, y, 6, r, lab)
    pfote_xz(Z, -3, -16, 3, "goldhell")
    # Fluegel: Goldfedern mit Eisspitzen
    for s in (-1, 1):
        for a, b, r in (((12, 0, 8), (17.5, 0, 24), 1.7), ((13, 0, 7), (21, 0, 19), 1.7), ((13, 0, 6), (22, 0, 13), 1.6), ((13, 0, 5), (20, 0, 8), 1.4)):
            a, b = Vector((a[0] * s, a[1], a[2])), Vector((b[0] * s, b[1], b[2]))
            kapsel(Z, a, a.lerp(b, .62), r, "gold"); kapsel(Z, a.lerp(b, .6), b, r * .8, "eis")
    return Z

def baue_innen():
    Z = {}; R = 16.2; cz = 24
    for x in range(-17, 17):
        for y in range(-17, 17):
            for z in range(12, 18):
                h = 15.4 + 1.3 * math.sin(x * .35 + 1) * math.cos(y * .4)
                if (x + .5) ** 2 + (y + .5) ** 2 + (z + .5 - cz) ** 2 <= R * R and z < h: Z[(x, y, z)] = "schnee"
    tx, ty = -3, 3
    zyl(Z, tx, ty, 1.5, 14, 19, "holz")
    for z0, r0, h in ((18, 8.2, 6), (23, 6.4, 5), (27, 4.6, 5), (31, 2.9, 4)):
        for k in range(h):
            r = r0 * (1 - k / (h + 1.5))
            for x in range(-13, 8):
                for y in range(-8, 14):
                    d = math.hypot(x + .5 - tx, y + .5 - ty)
                    if d <= r + .5 * hsh(x, y, z0, 2): Z[(x, y, z0 + k)] = "schnee" if (k == 0 and d > r - 1.2 and hsh(x, y, z0, 6) > .55) else "tanne"
    for i in range(20):
        w, z = i * 2.4, 18.6 + i * .75; r = 7.4 * (1 - i / 23)
        x, y = int(tx + math.cos(w) * r), int(ty + math.sin(w) * r)
        box(Z, x, x + 2, y, y + 2, int(z), int(z) + 2, "G_kugel")
    for x, z in ((0, 0), (-1, 0), (1, 0), (0, 1), (0, 2), (-2, 1), (2, 1), (-1, 1), (1, 1), (-1, -1), (1, -1), (0, 3), (0, -1)):
        Z[(tx + x, ty, 36 + z)] = "G_stern"; Z[(tx + x, ty - 1, 36 + z)] = "G_stern"
    # geheimes Tier (Schattenriss) vorne rechts
    a, b, c = 4, -10, 16
    box(Z, a, a + 9, b, b + 4, c + 2, c + 6, "tier")
    for x in (a, a + 2, a + 5, a + 7): box(Z, x, x + 2, b, b + 4, c - 1, c + 2, "tier")
    box(Z, a - 3, a + 4, b - 2, b + 4, c + 4, c + 9, "tier")
    for x in (a - 3, a + 2): box(Z, x, x + 2, b - 1, b + 1, c + 9, c + 11, "tier")
    for x in (a - 2, a + 2): box(Z, x, x + 1, b - 3, b - 2, c + 6, c + 8, "auge")
    box(Z, a + 9, a + 10, b + 1, b + 3, c + 4, c + 9, "tier")
    return Z

def baue_platz(): # Einheit 1 Stud
    Z = {}
    for x in range(-24, 24):
        for y in range(-38, 24):
            d = math.hypot(x + .5, y + .5); w = math.atan2(y + .5, x + .5)
            rand = 20.6 + 1.1 * math.sin(w * 5 + .6) + .7 * math.sin(w * 9)
            aufweg = abs(x + .5) < 5 and y < -10
            if d <= rand:
                Z[(x, y, 0)] = "pflaster" if d < 13 or aufweg else ("gold_ring" if d < 14 else "schneeb")
                if d > rand - 2 and not abs(x + .5) < 7 and hsh(x // 2, y // 2, 4) > .35: Z[(x, y, 1)] = "schneeb"
            elif aufweg and y >= -36: Z[(x, y, 0)] = "pflaster"
            elif abs(x + .5) < 7 and -36 <= y < -10 and hsh(x, y // 2, 5) > .3: Z[(x, y, 0)] = "schneeb"
    return Z

def baue_podest():
    Z = {}
    zyl(Z, 0, 0, 9, 0, 1, "schnee"); zyl(Z, 0, 0, 8, 1, 3, "eis"); zyl(Z, 0, 0, 8.6, 3, 4, "gold"); zyl(Z, 0, 0, 7.6, 4, 5, "schnee")
    return Z
def geschenk(Z, x, y, z, b, h, art):
    box(Z, x, x + b, y, y + b, z, z + h, "g_" + art); m = b // 2
    box(Z, x + m - 1, x + m + 1, y - 0, y + b, z, z + h, "band_" + art); box(Z, x, x + b, y + m - 1, y + m + 1, z, z + h, "band_" + art)
    for s in (-1, 1): box(Z, x + m + (0 if s > 0 else -3), x + m + (3 if s > 0 else 0), y + m - 1, y + m + 1, z + h, z + h + 2, "band_" + art)
def baue_geschenke():
    Z = {}
    geschenk(Z, -7, -2, 0, 8, 7, "rot"); geschenk(Z, 2, -4, 0, 6, 5, "blau"); geschenk(Z, -3, -8, 0, 5, 4, "gruen"); geschenk(Z, 2, 3, 0, 7, 8, "lila")
    return Z
def baue_zucker():
    Z = {}
    zyl(Z, 0, 0, 3, 0, 1, "schnee"); kapsel(Z, (0, 0, 0), (0, 0, 12), 1.2, "zucker")
    p = [(4 * math.cos(math.pi * (1 - i / 6)) + 4, 0, 12 + 4 * math.sin(math.pi * i / 6)) for i in range(7)] + [(8, 0, 10)]
    for a, b in zip(p, p[1:]): kapsel(Z, a, b, 1.2, "zucker")
    return Z
def baue_mast():
    Z = {}
    zyl(Z, 0, 0, 2.6, 0, 1, "schnee"); box(Z, -1, 1, -1, 1, 0, 19, "zucker"); box(Z, -2, 2, -2, 2, 1, 2, "gold"); box(Z, -2, 2, -2, 2, 18, 19, "gold")
    box(Z, -2, 2, -2, 2, 19, 22, "G_licht"); box(Z, -2, 2, -2, 2, 22, 23, "gold"); box(Z, -1, 1, -1, 1, 23, 24, "schnee")
    return Z
def baue_bogen():
    Z = {}
    for s in (-1, 1):
        x = 15 * s
        zyl(Z, x, 0, 4.2, 0, 2, "schnee"); box(Z, x - 2, x + 2, -2, 2, 0, 20, "zucker"); box(Z, x - 3, x + 3, -3, 3, 2, 4, "gold"); box(Z, x - 3, x + 3, -3, 3, 17, 19, "gold")
    box(Z, -19, 19, -1, 1, 21, 32, "navy")
    for y in (-2, 1):
        box(Z, -20, 20, y, y + 1, 20, 21, "gold"); box(Z, -20, 20, y, y + 1, 32, 33, "gold"); box(Z, -20, -19, y, y + 1, 20, 33, "gold"); box(Z, 19, 20, y, y + 1, 20, 33, "gold")
    box(Z, -20, 20, -2, 2, 33, 34, "schnee")
    for x in range(-20, 20): # Tannengruen mit Lichtern unten, Schneewellen oben
        h = 1 + int(1.6 + 1.5 * math.sin(x * .5) + math.sin(x * .9))
        box(Z, x, x + 1, -2, 2, 34, 34 + max(0, h - 1), "schnee")
        t = int(1.5 + 1.4 * math.sin(x * .45 + 1))
        box(Z, x, x + 1, -2, 2, 19 - t, 20, "tanne")
        if x % 5 == 2: box(Z, x, x + 1, -3, -2, 18, 19, "G_kugel"); box(Z, x, x + 1, 2, 3, 18, 19, "G_kugel")
    for z, zeile in enumerate(STERN):
        for x, ch in enumerate(zeile):
            if ch == "X": box(Z, x - 5, x - 4, -2, 2, 44 - z, 45 - z, "G_stern")
    return Z

def farbe(lab, k, n):
    x, y, z = k; r = hsh(x, y, z, 1); u = y if abs(n[0]) > 0 else x
    if lab.startswith("G_"): return "licht"
    if lab == "schnee": return "schnee2" if n[2] > 0 else ("schnee1" if (u // 3 + z) % 2 else "schnee0")
    if lab == "schneeb": return ["schnee1", "schnee2", "schnee2"][int(hsh(x // 4, y // 4, 3) * 3)] if n[2] else "schnee0"
    if lab == "pflaster":
        v = x + 2 * ((y // 2) % 2)
        return ["stein0", "stein1", "stein2", "stein1"][int(hsh(v // 4, y // 2, 7) * 4)]
    if lab == "gold_ring": return "gold2" if hsh(x // 2, y // 2, 2) > .4 else "gold1"
    if lab == "navy": return "navy1" if (u // 3 + z // 3) % 2 else "navy0"
    if lab == "raute":
        w = int((math.atan2(y + .5, x + .5) + math.pi) / (2 * math.pi) * 60) % 6; d = abs(w - 2.5) + abs(z - 5.5)
        return "gold2" if d < 2.6 else ("navy2" if d < 3.6 else "navy1")
    if lab == "gold": return "gold3" if n[2] > 0 else ("gold2" if (u // 2) % 2 else "gold1")
    if lab == "goldhell": return "gold3"
    if lab == "eis": return "eis2" if n[2] > 0 else ("eis1" if r > .4 else "eis0")
    if lab == "tanne": return "tanne2" if n[2] > 0 else ("tanne1" if r > .35 else "tanne0")
    if lab == "holz": return "holz1" if r > .4 else "holz0"
    if lab == "tier": return "schwarz"
    if lab == "auge": return "auge"
    if lab == "zucker": return "rot1" if ((z * 2 + u) // 4) % 2 else "weiss"
    if lab.startswith("g_"):
        a = lab[2:]; return a + ("1" if n[2] > 0 or a == "rot" and (u // 2 + z // 2) % 2 else "0")
    if lab.startswith("band_"): return "gold2" if lab != "band_blau" else "weiss"
    return "weiss"

def teile(name, Z, mat):
    fest = {k: v for k, v in Z.items() if not v.startswith("G_")}; hell = {k: v for k, v in Z.items() if v.startswith("G_")}
    out = [mesh_aus(name, fest, mat)]
    if hell: out.append(mesh_aus(name + "_G", hell, mat))
    return out

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material(); alle = []
    def stell(name, Z, x, y, z=0):
        for o in teile(name, Z, mat): o.location = (x, y, z); alle.append(o)
    stell("Sockel", baue_sockel(), 0, 0); stell("Innen", baue_innen(), 0, 0)
    stell("Podest", baue_podest(), -15, -5); stell("Geschenke", baue_geschenke(), 13, -7); stell("Zuckerstange", baue_zucker(), 10, -16)
    stell("Mast", baue_mast(), -19, 6); stell("Bogen", baue_bogen(), 0, -30)
    V = 1.0; stell("Platz", baue_platz(), 0, 0, -.6)
    fertig_machen(alle, [((16, -62, 26), (0, -6, 6), "eventplatz_vorne.png"), ((3, -26, 14), (0, 0, 10), "eventplatz_kugel.png"), ((0, -20, 75), (0, -8, 0), "eventplatz_oben.png")])
