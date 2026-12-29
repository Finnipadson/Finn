"""Teaser "SOON..." (Hochformat 2K = 1440x2560, 20 s) aus Studio-Aufnahmen in 1536x2752.
Aufruf: python teaser_bauen.py <Ordner mit t7..t9.mp4> <FredokaOne.ttf> <ziel.mp4> [ton] [kurz | songlang | songkurz] [glatt]   (ohne "ton" = stumm, "kurz" = 12 s mit mehr Spawn)
Aufnahmen: Szenen je 102 Bilder (39 Vorlauf), Start = letztes Magenta-Bild (Klappe). Siehe CLAUDE-NOTIZEN.md."""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from musik import musik
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q, FONT, ZIEL = sys.argv[1:4]
GLATT = "glatt" in sys.argv[4:]  # 60 Bilder/s aus Aufnahmen/glatt (vorher glaetten.py), nur mit songlang/songkurz
B, H, FPS = 1440, 2560, 60 if GLATT else 30
Z = FPS / 30  # Zeitmasse der Effekte sind in 30-Bilder-Schritten gedacht
M = B / 1080  # Schriftmasse sind fuer 1080 Breite gedacht
TON = "ton" in sys.argv[4:]
ORT = {n: (7 + i // 6, i % 6) for i, n in enumerate(["Wiese", "Pilzwald", "Sumpf", "Wueste", "Schnee", "Kristall", "Vulkan", "Gruselwald", "Gewitter", "Tiefsee", "Ruinen", "Void",
    "Start", "Tor", "Seifen", "Index", "Trainer", "Kessel"])}
T0 = {7: 15, 8: 15, 9: 15}
# Hintergrund, Laenge in Bildern (hoechstens 62), Fuellung der Schrift (1. Haelfte, 2. Haelfte)
PLAN = [("Start", 60, "Void", "Vulkan"), ("Tor", 45, "Kristall", "Void"), ("Schnee", 30, "Vulkan", "Wueste"), ("Vulkan", 30, "Schnee", "Tiefsee"), ("Seifen", 45, "Kristall", "Void"),
        ("Tiefsee", 30, "Wueste", "Ruinen"), ("Wueste", 30, "Kristall", "Pilzwald"), ("Kristall", 30, "Wueste", "Wiese"), ("Index", 45, "Vulkan", "Ruinen"), ("Pilzwald", 30, "Vulkan", "Wueste"),
        ("Gruselwald", 30, "Schnee", "Wiese"), ("Sumpf", 30, "Void", "Kristall"), ("Trainer", 45, "Void", "Vulkan"), ("Gewitter", 30, "Wueste", "Schnee"), ("Ruinen", 30, "Kristall", "Tiefsee"), ("Void", 60, "Wiese", "Schnee")]
if "kurz" in sys.argv[4:]:  # 12 s: erst Spawn und Laeden, dann durchs Tor in die Welten
    PLAN = [("Start", 45, "Void", "Vulkan"), ("Seifen", 30, "Kristall", "Void"), ("Trainer", 30, "Void", "Vulkan"), ("Index", 30, "Vulkan", "Wueste"), ("Kessel", 30, "Kristall", "Void"), ("Tor", 30, "Vulkan", "Kristall"),
            ("Kristall", 30, "Wueste", "Wiese"), ("Vulkan", 30, "Schnee", "Tiefsee"), ("Tiefsee", 30, "Wueste", "Ruinen"), ("Schnee", 30, "Vulkan", "Void"), ("Void", 45, "Wiese", "Schnee")]
PULS, VOR, DROP = 15, 0, -1  # Schrift-Puls in Bildern, Versatz, Bild des Drops
if "songlang" in sys.argv[4:] or "songkurz" in sys.argv[4:]:  # auf "Estilo Horizonte Diamante (Super Slowed)" geschnitten: Takt 2,9296 s, erster Takt bei 0,14 s
    v = [("Start", 2, "Void", "Vulkan"), ("Seifen", 2, "Kristall", "Void"), ("Trainer", 2, "Void", "Vulkan"), ("Index", 2, "Vulkan", "Wueste"), ("Kessel", 2, "Kristall", "Void"), ("Tor", 2, "Vulkan", "Kristall"),
         ("Wiese", 1, "Void", "Vulkan"), ("Pilzwald", 1, "Vulkan", "Wueste"), ("Sumpf", 1, "Kristall", "Void"), ("Wueste", 1, "Tiefsee", "Kristall")] if "songlang" in sys.argv[4:] else \
        [("Start", 2, "Void", "Vulkan"), ("Seifen", 1, "Kristall", "Void"), ("Trainer", 1, "Void", "Vulkan"), ("Index", 1, "Vulkan", "Wueste"), ("Kessel", 1, "Kristall", "Void"), ("Tor", 2, "Vulkan", "Kristall")]
    nach = [("Kristall", 1, "Wueste", "Wiese"), ("Vulkan", 1, "Schnee", "Tiefsee"), ("Tiefsee", 1, "Wueste", "Ruinen"), ("Schnee", 1, "Vulkan", "Void"), ("Gewitter", 1, "Wueste", "Schnee"), ("Ruinen", 1, "Kristall", "Tiefsee"), ("Void", 2, "Wiese", "Schnee")]
    bild_bei = lambda viertel: round(FPS * (0.14 + 2.9296 / 4 * viertel)) if viertel else 0
    PLAN, q = [], 0
    for n, d, a, b in v + nach: PLAN.append((n, bild_bei(q + d) - bild_bei(q), a, b)); q += d
    PULS, VOR, DROP = FPS * 2.9296 / 4, FPS * 0.14, bild_bei(sum(x[1] for x in v))
GES = sum(p[1] for p in PLAN)

def lade(name, n, b, h, ab=0):
    if GLATT: datei, start, ab = f"{Q}/glatt/{name}.mp4", ab, 0
    else: v, i = ORT[name]; datei, start = f"{Q}/t{v}.mp4", T0[v] + 102 * i + 39 + ab
    vf = f"fps={FPS},trim=start_frame={start}:end_frame={start + n},setpts=PTS-STARTPTS,scale={b}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={b}:{h},unsharp=5:5:0.5"
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", datei, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, h, b, 3)
    assert len(a) == n, (name, len(a), n)
    return a

OBEN, UNTEN = int(H * 0.44), int(H * 0.65)  # nur dieser Streifen wird fuer die Schrift gerechnet
def maske(gross):
    """Schrift, weisser Rand, Schatten als Masken in Bildgroesse"""
    f = ImageFont.truetype(FONT, 10)
    f = ImageFont.truetype(FONT, int(10 * 940 * M / f.getlength("SOON...") * gross))
    def bild(rand, dy=0, weich=0):
        m = Image.new("L", (B, UNTEN - OBEN), 0)
        ImageDraw.Draw(m).text((B / 2, H * 0.545 - OBEN + dy), "SOON...", font=f, fill=255, anchor="mm", stroke_width=rand)
        return np.asarray(m.filter(ImageFilter.GaussianBlur(weich)) if weich else m, np.float32)[..., None] / 255
    return bild(4), bild(int(15 * M)), bild(int(20 * M), 14 * M, 9 * M) * 0.6
MASKEN = {}
def hole(g):
    g = round(g, 3)
    if g not in MASKEN: MASKEN[g] = maske(g)
    return MASKEN[g]

schnitte = [sum(p[1] for p in PLAN[:i]) for i in range(len(PLAN))]
if TON: musik(ZIEL + ".wav", GES, schnitte)
aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", str(FPS), "-i", "-", *(["-i", ZIEL + ".wav", "-c:a", "aac", "-b:a", "192k"] if TON else ["-an"]),
    "-c:v", "libx264", *(["-crf", "19", "-maxrate", f"{int(27.0 * 8000 / (GES / FPS))}k", "-bufsize", "20000k"] if GLATT else ["-crf", "18"]), "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", ZIEL], stdin=subprocess.PIPE)
pool = ThreadPoolExecutor(4)  # Szenen parallel laden
nr = 0
for name, n, f1, f2 in PLAN:
    halb = n // 2
    teile = [pool.submit(lade, *a) for a in ((name, n, B, H), (f1, halb, B, H), (f2, n - halb, B, H, int(10 * Z)))]
    hg = teile[0].result()
    fuell = np.concatenate([teile[1].result(), teile[2].result()])
    for k in range(n):
        b = hg[k]
        z = 1 + 0.07 * np.exp(-k / Z / 3.0)  # kleiner Stoss bei jedem Schnitt
        if z > 1.004:
            w, h = B / z, H / z
            b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
        if 0 <= nr - DROP < 9 * Z and DROP > 0:  # Blitz auf dem Drop
            x = 0.75 * np.exp(-(nr - DROP) / Z / 2.2); b = (b * (1 - x) + 255 * x).astype(np.uint8)
        g = 1 + 0.05 * np.exp(-((nr - VOR) % PULS) / Z / 3.5)
        if nr < 14 * Z: g *= 1 - np.exp(-nr / Z / 2.6) * np.cos(nr / Z * 0.55)  # Schrift ploppt auf
        ms, mr, sch = hole(max(g, 0.06))
        ganz = b.copy(); bild = ganz[OBEN:UNTEN].astype(np.float32) * (1 - sch)
        bild = bild * (1 - mr) + 255 * mr
        bild = bild * (1 - ms) + np.minimum(fuell[k][OBEN:UNTEN].astype(np.float32) * 0.92, 255) * ms
        auf = min(1, (1 - (1 - min(nr / Z / 11, 1)) ** 3), (1 - (1 - min((GES - 1 - nr) / Z / 11, 1)) ** 3))  # Spalt oeffnet / schliesst
        rand = int(round(H / 2 * (1 - auf)))
        ganz[OBEN:UNTEN] = bild.astype(np.uint8)
        if rand: ganz[:rand] = 0; ganz[H - rand:] = 0
        aus.stdin.write(ganz.tobytes()); nr += 1
aus.stdin.close(); aus.wait(); TON and os.remove(ZIEL + ".wav")
print("fertig", nr, "Bilder, Drop bei Bild", DROP, "Schnitte", schnitte)
