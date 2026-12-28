"""Weitere TikTok-Videos (1080x1920, 30 fps). Aufruf: python videos_bauen.py <Aufnahmen> <FredokaOne.ttf> <Zielordner> <wurf|enthuellung|welten|tomorrow|outnow>"""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from musik import musik
Q, FONT, ZIELORDNER, NAME = sys.argv[1:5]
B, H, FPS = 1080, 1920, 30
ORT = {n: (5, i) for i, n in enumerate(["Wiese", "Pilzwald", "Sumpf", "Wueste", "Schnee", "Kristall", "Vulkan"])}
ORT |= {n: (6, i) for i, n in enumerate(["Gruselwald", "Gewitter", "Tiefsee", "Ruinen", "Void"])}
ORT |= {"Start": (4, 0), "Seifen": (4, 2), "Index": (4, 3), "Trainer": (4, 4)}
T0 = {4: 29, 5: 16, 6: 16}
GELB, WEISS, ROSA, BLAU = (255, 214, 51), (255, 255, 255), (255, 120, 215), (120, 225, 255)

def quelle(ort, n):
    """ort = Szenenname oder (Datei, Startsekunde, Tempo) -> liefert n Bilder"""
    if isinstance(ort, str):
        v, i = ORT[ort]; datei, ab, tempo = f"t{v}", (T0[v] + 102 * i + 39) / FPS, 1; nah = ""
    else:
        datei, ab, tempo = ort[:3]
        nah = "crop=iw*0.8:ih*0.8:iw*0.1:ih*0.01," if len(ort) > 3 else ""  # Ausschnitt ohne Tierkarte (deren Chance kommt vom Testschalter!)
    vf = (f"trim=start={ab},setpts=(PTS-STARTPTS)/{tempo},fps={FPS},{nah}scale={B}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={B}:{H},unsharp=5:5:0.5")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "3", "-i", f"{Q}/{datei}.mp4", "-an", "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    for k in range(n):
        r = p.stdout.read(B * H * 3)
        assert len(r) == B * H * 3, (ort, k, n)
        yield np.frombuffer(r, np.uint8).reshape(H, B, 3)
    p.stdout.close(); p.wait()

CACHE = {}
def masken(text, breite, y, g, film):
    """Schrift, weisser Rand/dunkler Rand, Schatten; nur der Streifen, in dem die Schrift steht"""
    key = (text, breite, y, round(g, 3), film)
    if key not in CACHE:
        zeilen = text.split("\n"); f = ImageFont.truetype(FONT, 100)
        gr = min(100 * breite / max(f.getlength(z) for z in zeilen), 250) * key[3]
        f = ImageFont.truetype(FONT, max(int(gr), 4)); hoch = gr * 1.12
        oben = max(int(H * y - hoch * len(zeilen) / 2 - 60), 0); unten = min(int(H * y + hoch * len(zeilen) / 2 + 80), H)
        def bild(rand, dy=0, weich=0):
            m = Image.new("L", (B, unten - oben), 0); d = ImageDraw.Draw(m)
            for i, z in enumerate(zeilen): d.text((B / 2, H * y - oben + (i - (len(zeilen) - 1) / 2) * hoch + dy), z, font=f, fill=255, anchor="mm", stroke_width=rand)
            return np.asarray(m.filter(ImageFilter.GaussianBlur(weich)) if weich else m, np.float32)[..., None] / 255
        r = max(int(gr * (0.085 if film else 0.055)), 6)
        CACHE[key] = oben, unten, bild(2 if gr > 120 else 0), bild(r), bild(r + 5, 12, 9) * 0.6
    return CACHE[key]

# Video: Szenen (Ort, Bilder) + Texte (von, bis, Text, Breite, Hoehe 0..1, Farbe oder [Szenen als Fuellung])
W = lambda ab, tempo=1: ("w3", ab, tempo)
E = lambda ab, tempo=1: ("w2", ab, tempo)
def welten():
    l = [("Wiese", "FLOWER MEADOW"), ("Pilzwald", "MUSHROOM FOREST"), ("Sumpf", "SWAMP"), ("Wueste", "DESERT OASIS"), ("Schnee", "SNOWY PEAKS"), ("Kristall", "CRYSTAL CAVE"),
         ("Vulkan", "VOLCANO"), ("Gruselwald", "SPOOKY FOREST"), ("Gewitter", "STORM MOUNTAINS"), ("Tiefsee", "DEEP SEA"), ("Ruinen", "RUINED TEMPLE"), ("Void", "VOID")]
    s, t, nr = [("Start", 45)], [(0, 45, "12 WORLDS", 900, 0.42, GELB)], 45
    for i, (o, n) in enumerate(l):
        d = 60 if o == "Void" else 30
        s.append((o, d)); t += [(nr, nr + d, f"{i + 1}/12", 210, 0.15, GELB), (nr, nr + d, n, min(110 * len(n), 900), 0.23, WEISS)]; nr += d
    t.append((nr - 45, nr, "WHICH ONE IS\nYOUR FAVORITE?", 860, 0.6, GELB))
    return s, t
VIDEOS = {
    "wurf": lambda: ([(W(0.35), 30), (W(1.0, 1.35), 330), (W(15.85, 0.85), 45)],
        [(0, 30, "HOW FAR CAN\nONE BUBBLE FLY?", 900, 0.2, GELB), (300, 360, "WAIT...", 560, 0.24, WEISS), (360, 405, "WHAT'S INSIDE?", 920, 0.2, GELB)]),
    "enthuellung": lambda: ([(E(4.6, 3.2), 90), (E(15.0), 195), (E(21.5) + ("nah",), 180)],
        [(0, 90, "WAIT FOR IT...", 860, 0.2, GELB), (285, 465, "MYTHIC PET", 440, 0.09, ROSA), (285, 465, "VOID BEHEMOTH", 900, 0.14, WEISS), (375, 465, "WOULD YOU KEEP IT?", 860, 0.77, GELB)]),
    "welten": welten,
    "tomorrow": lambda: ([(W(2.2), 45), (W(5.2), 30), ("Kristall", 30), ("Seifen", 15), ("Index", 15), ("Vulkan", 30), ("Schnee", 30), (W(16.1), 30), (E(20.2), 30), ("Tiefsee", 15), ("Ruinen", 15), ("Void", 45)],
        [(0, 330, "TOMORROW", 960, 0.545, ["Vulkan", "Tiefsee", "Void", "Wiese", "Wueste"])]),
    "outnow": lambda: ([("Start", 45), (W(3.0), 30), (W(6.0), 30), ("Pilzwald", 15), ("Kristall", 15), ("Vulkan", 15), ("Tiefsee", 15), ("Trainer", 30), (W(17.0), 45), (E(20.2), 30), ("Schnee", 30), ("Wiese", 60)],
        [(0, 360, "BUBBLE SAFARI", 940, 0.16, GELB), (0, 360, "OUT NOW", 900, 0.545, ["Void", "Vulkan", "Kristall", "Schnee", "Wueste"]), (270, 360, "PLAY IT ON ROBLOX", 860, 0.67, WEISS)]),
}
SZ, TX = VIDEOS[NAME]()
GES = sum(n for _, n in SZ)
ZIEL = f"{ZIELORDNER}/{NAME}.mp4"
schnitte = [sum(n for _, n in SZ[:i]) for i in range(len(SZ))]
musik(ZIEL + ".wav", GES, schnitte)

def fuellung(szenen):
    while True:
        for s in szenen: yield from quelle(s, 30)
FUELL = {i: fuellung(t[5]) for i, t in enumerate(TX) if isinstance(t[5], list)}
aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", str(FPS), "-i", "-", "-i", ZIEL + ".wav",
    "-c:v", "libx264", "-threads", "4", "-crf", "19", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ZIEL], stdin=subprocess.PIPE)
nr = 0
for ort, n in SZ:
    for k, b in enumerate(quelle(ort, n)):
        z = 1 + 0.07 * np.exp(-k / 3.0)
        if z > 1.004:
            w, h = B / z, H / z
            b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
        bild = b.copy()
        for i, (von, bis, text, breite, y, farbe) in enumerate(TX):
            if not von <= nr < bis: continue
            a = nr - von
            g = max(1 - np.exp(-a / 2.2) * np.cos(a * 0.6), 0.06) if a < 14 else 1.0
            film = i in FUELL
            if film and a >= 14: g += 0.04 * np.exp(-(nr % 15) / 3.5)
            o, u, ms, mr, sch = masken(text, breite, y, g, film)
            f = np.minimum(next(FUELL[i])[o:u].astype(np.float32) * 0.92, 255) if film else np.array(farbe, np.float32)
            rand = 255.0 if film else np.array((28, 18, 52), np.float32)
            s = bild[o:u].astype(np.float32) * (1 - sch)
            s = s * (1 - mr) + rand * mr
            bild[o:u] = (s * (1 - ms) + f * ms).astype(np.uint8)
        zu = min((GES - 1 - nr) / 11, 1); balken = int(round(H / 2 * (1 - zu) ** 3))  # Spalt schliesst
        if balken: bild[:balken] = 0; bild[H - balken:] = 0
        aus.stdin.write(bild.tobytes()); nr += 1
aus.stdin.close(); aus.wait(); os.remove(ZIEL + ".wav")
print(NAME, "fertig", nr, "Bilder", nr / FPS, "s")
