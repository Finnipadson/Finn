"""Teaser "SOON..." (Hochformat 1080x1920, 12,5 s) aus Studio-Aufnahmen + selbst erzeugte Musik.
Aufruf: python teaser_bauen.py <Ordner mit t1..t4.mp4> <FredokaOne.ttf> <ziel.mp4>
Aufnahmen: Szenen je 102 Bilder (39 Vorlauf), Start = letztes Magenta-Bild (Klappe). Siehe CLAUDE-NOTIZEN.md."""
import subprocess, sys, wave, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q, FONT, ZIEL = sys.argv[1:4]
B, H, FPS = 1080, 1920, 30
WELT = ["Wiese", "Pilzwald", "Sumpf", "Wueste", "Schnee", "Kristall", "Vulkan"]
ORT = {n: (1, i) for i, n in enumerate(WELT)}
ORT |= {n: (2, i) for i, n in enumerate(["Gruselwald", "Gewitter", "Tiefsee", "Ruinen", "Void"])}
ORT |= {"Pusten": (3, 5), "Start": (4, 0), "Seifen": (4, 2), "Index": (4, 3), "Trainer": (4, 4)}
T0 = {1: 28, 2: 28, 3: 28, 4: 29}
# Hintergrund, Laenge in Bildern, Fuellung der Schrift (1. Haelfte, 2. Haelfte)
PLAN = [("Start", 60, "Void", "Vulkan"), ("Schnee", 30, "Vulkan", "Wueste"), ("Vulkan", 30, "Schnee", "Tiefsee"), ("Seifen", 30, "Kristall", "Void"),
        ("Tiefsee", 30, "Wueste", "Ruinen"), ("Wueste", 30, "Kristall", "Pilzwald"), ("Index", 30, "Vulkan", "Ruinen"), ("Kristall", 30, "Wueste", "Wiese"),
        ("Gruselwald", 30, "Schnee", "Wiese"), ("Trainer", 30, "Void", "Kristall"), ("Void", 45, "Wiese", "Wiese")]
GES = sum(p[1] for p in PLAN)

def lade(name, n, b, h, ab=0):
    v, i = ORT[name]
    start = T0[v] + 102 * i + 39 + ab
    vf = f"fps={FPS},trim=start_frame={start}:end_frame={start + n},setpts=PTS-STARTPTS,scale={b}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={b}:{h},unsharp=5:5:0.5"
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{Q}/t{v}.mp4", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, h, b, 3)
    assert len(a) == n, (name, len(a), n)
    return a

def maske(gross):
    """Schrift, weisser Rand, Schatten als Masken in Bildgroesse"""
    f = ImageFont.truetype(FONT, 10)
    f = ImageFont.truetype(FONT, int(10 * 940 / f.getlength("SOON...") * gross))
    def bild(rand, dy=0, weich=0):
        m = Image.new("L", (B, H), 0)
        ImageDraw.Draw(m).text((B / 2, H * 0.545 + dy), "SOON...", font=f, fill=255, anchor="mm", stroke_width=rand)
        return np.asarray(m.filter(ImageFilter.GaussianBlur(weich)) if weich else m, np.float32)[..., None] / 255
    return bild(3), bild(15), bild(20, 14, 9) * 0.6
MASKEN = {}
def hole(g):
    g = round(g, 3)
    if g not in MASKEN: MASKEN[g] = maske(g)
    return MASKEN[g]

def musik():
    sr = 44100; n = int(sr * GES / FPS); out = np.zeros((n + sr * 2, 2)); rng = np.random.default_rng(5)
    def dazu(t, s, pan=0.0):
        i = int(t * sr); out[i:i + len(s), 0] += s * (1 - max(pan, 0)); out[i:i + len(s), 1] += s * (1 + min(pan, 0))
    def zeit(d): return np.arange(int(d * sr)) / sr
    def kick():
        t = zeit(0.28); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 26)))) * np.exp(-t * 13) * 0.75
    def rausch(d, ab, hoch):
        t = zeit(d); r = rng.standard_normal(len(t)); r = np.diff(r, prepend=0) if hoch else r; return r * np.exp(-t * ab)
    def zupf(f, d=0.5, l=0.2):
        t = zeit(d); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 28)) * np.exp(-t * 8) * np.minimum(t / 0.003, 1) * l
    def plopp(f):
        t = zeit(0.13); return np.sin(2 * np.pi * (f * t + f * 4 * t * t)) * np.exp(-t * 26) * 0.4
    def ton(m): return 440 * 2 ** ((m - 69) / 12)
    AKK = [(60, 64, 67, 72), (57, 60, 64, 69), (65, 69, 72, 77), (67, 71, 74, 79)]
    beat = 0.5
    letzter = (GES - 45) / FPS
    for k in range(int(letzter / beat)):
        t, a = k * beat, AKK[k // 4 % 4]
        if k >= 1: dazu(t, kick())
        if k % 2 == 1: dazu(t, rausch(0.16, 26, False) * 0.12)
        if k >= 4:
            for h in (0, 0.25): dazu(t + h, rausch(0.05, 90, True) * (0.05 if h else 0.03), 0.3)
        bt = zeit(0.42); fb = ton(a[0] - 24)
        dazu(t, np.tanh(2 * np.sin(2 * np.pi * fb * bt)) * np.exp(-bt * 5) * np.minimum(bt / 0.005, 1) * 0.2)
        for h, i in ((0, 0), (0.125, 2), (0.25, 3), (0.375, 1 if k % 2 else 2)): dazu(t + h, zupf(ton(a[i] + 12), 0.45, 0.13), -0.35 if h in (0, 0.25) else 0.35)
    s = 0
    for p in PLAN:
        dazu(s / FPS, plopp(420 + (s * 7) % 260)); s += p[1]
    st = zeit(1.0); r = rng.standard_normal(len(st)); r = np.convolve(r, np.ones(12) / 12, "same"); dazu(letzter - 1.0, r * (st ** 2) * 0.25)
    dazu(letzter, kick() * 1.2)
    for i, m in enumerate((60, 64, 67, 72, 76, 84)): dazu(letzter + i * 0.03, zupf(ton(m + 12), 1.4, 0.16), (i - 2.5) / 6)
    out = np.tanh(out[:n] * 1.1); e = int(sr * 0.25); out[-e:] *= np.linspace(1, 0, e)[:, None]; out *= 0.8 / np.abs(out).max()
    with wave.open(ZIEL + ".wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype("<i2").tobytes())

musik()
aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", str(FPS), "-i", "-", "-i", ZIEL + ".wav",
    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ZIEL], stdin=subprocess.PIPE)
pool = ThreadPoolExecutor(4)  # Szenen parallel laden
nr = 0
for name, n, f1, f2 in PLAN:
    halb = n // 2
    teile = [pool.submit(lade, *a) for a in ((name, n, B, H), (f1, halb, B, H), (f2, n - halb, B, H, 10))]
    hg = teile[0].result()
    fuell = np.concatenate([teile[1].result(), teile[2].result()])
    for k in range(n):
        b = hg[k]
        z = 1 + 0.07 * np.exp(-k / 3.0)  # kleiner Stoss bei jedem Schnitt
        if z > 1.004:
            w, h = B / z, H / z
            b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
        g = 1 + 0.05 * np.exp(-(nr % 15) / 3.5)
        if nr < 14: g *= 1 - np.exp(-nr / 2.6) * np.cos(nr * 0.55)  # Schrift ploppt auf
        ms, mr, sch = hole(max(g, 0.06))
        bild = b.astype(np.float32) * (1 - sch)
        bild = bild * (1 - mr) + 255 * mr
        bild = bild * (1 - ms) + np.minimum(fuell[k].astype(np.float32) * 0.92, 255) * ms
        auf = min(1, (1 - (1 - min(nr / 11, 1)) ** 3), (1 - (1 - min((GES - 1 - nr) / 11, 1)) ** 3))  # Spalt oeffnet / schliesst
        rand = int(round(H / 2 * (1 - auf)))
        if rand: bild[:rand] = 0; bild[H - rand:] = 0
        aus.stdin.write(bild.astype(np.uint8).tobytes()); nr += 1
aus.stdin.close(); aus.wait(); os.remove(ZIEL + ".wav")
print("fertig", nr, "Bilder")
