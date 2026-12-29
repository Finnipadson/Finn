"""TikTok-Video "My luck is INSANE" (1440x2560, echte 60 Bilder/s, Spielton): ganzer Wurf mit OVERCHARGE, Meteorit, Phoenix, Ende "COMING SOON".
Aufruf zweimal mit denselben Angaben: python insane_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4> - erst mit Python aus HighlightCutter/.venv (OpenCV: glaettet), dann mit dem normalen (PIL: schneidet).
i2 = Wurf, i3 = Landung + Enthuellung. Studio nimmt nur 30 Bilder/s auf -> Zwischenbilder per optischem Fluss (wie glaetten.py), Teile in Aufnahmen/insane/."""
import subprocess, sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
try: import cv2  # nur zum Glaetten
except ImportError: cv2 = None
try: from PIL import Image, ImageDraw, ImageFont, ImageFilter  # nur zum Schneiden
except ImportError: Image = None
B, H, FPS = 1440, 2560, 60
# Aufnahme, von, bis, Tempo
SZENEN = [("i2", 1.30, 9.75, 1), ("i2", 9.75, 14.55, 2), ("i3", 3.10, 4.55, 1), ("i3", 5.32, 13.05, 1)]
WELTEN = [("Kristall", 24), ("Tiefsee", 24), ("Schnee", 24), ("Gewitter", 24), ("Void", 24), ("Start", 54)]
BLOCK = 90
def zeiten(f):
    p = np.array(sorted(float(x.strip(", \r")) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split("\n") if x.strip(", \r")))
    return p
def teil(arg):
    """n Bilder ab Zeit t0 mit Tempo -> Datei"""
    q, name, t0, tempo, n, ziel = arg; cv2.setNumThreads(2); f = f"{q}/{name}.mp4"; p = zeiten(f); p -= p[0]
    a = max(np.searchsorted(p, t0) - 1, 0); e = min(max(np.searchsorted(p, t0 + n * tempo / FPS), a + n if tempo == 2 else 0) + 2, len(p))
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "3", "-i", f, "-map", "0:v:0", "-vf", f"trim=start_frame={a}:end_frame={e},scale={B}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={B}:{H}", "-fps_mode", "passthrough", "-enc_time_base", "1:90000", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-threads", "3", "-crf", "9", "-preset", "ultrafast", "-pix_fmt", "yuv420p", ziel], stdin=subprocess.PIPE)
    lies = lambda: np.frombuffer(r.stdout.read(B * H * 3), np.uint8).reshape(H, B, 3)
    klein = lambda x: cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (B // 2, H // 2), interpolation=cv2.INTER_AREA)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); xx, yy = np.meshgrid(np.arange(B // 2, dtype=np.float32), np.arange(H // 2, dtype=np.float32))
    k, x0, x1 = a, lies(), lies(); g0, g1 = klein(x0), klein(x1); F = None; hart = 0
    def zieh(im, fl):
        m = np.dstack([(xx + fl[..., 0]) * 2 + .5, (yy + fl[..., 1]) * 2 + .5]).astype(np.float32); m = cv2.resize(m, (B, H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    for i in range(n):
        t = t0 + i * tempo / FPS
        if tempo == 2:  # doppelt schnell = 60 echte Bilder/s: jedes Aufnahmebild genau einmal, kein Mischen
            if i and k + 2 < e: k += 1; x0 = x1; x1 = lies()
            w.stdin.write(x0.tobytes()); continue
        while t > p[k + 1] and k + 2 < e: k += 1; x0, g0 = x1, g1; x1 = lies(); g1 = klein(x1); F = None
        s = float(np.clip((t - p[k]) / max(p[k + 1] - p[k], 1e-4), 0, 1))
        if np.abs(g0.astype(np.int16) - g1).mean() > 34: out = x0 if s < .5 else x1; hart += 1  # Schnitt oder Blitz: nicht mischen
        elif s < .03: out = x0
        elif s > .97: out = x1
        else:
            if F is None: F = [cv2.GaussianBlur(dis.calc(*z, None), (0, 0), 1.5) for z in ((g0, g1), (g1, g0))]
            f01, f10 = F
            out = np.clip((1 - s) * zieh(x0, -s * (1 - s) * f01 + s * s * f10) + s * zieh(x1, (1 - s) ** 2 * f01 - s * (1 - s) * f10) + .5, 0, 255).astype(np.uint8)
        if name == "i3" and t < 5: out = out.copy(); z = np.s_[int(H * .1):int(H * .168), int(B * .19):int(B * .8)]; out[z] = (x0 if s < .5 else x1)[z]  # Zaehler nie mischen
        w.stdin.write(out.tobytes())
    w.stdin.close(); w.wait(); r.kill(); return (os.path.basename(ziel)[:-4], hart)
def lies_video(f, n=None):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "4", "-i", f, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); i = 0
    while n is None or i < n:
        r = p.stdout.read(B * H * 3)
        if len(r) < B * H * 3: break
        yield np.frombuffer(r, np.uint8).reshape(H, B, 3); i += 1
    p.kill()
CACHE = {}
def masken(font, text, breite, y, g, film):
    key = (text, y, round(g, 2))
    if key not in CACHE:
        z = text.split("\n"); f = ImageFont.truetype(font, 100); gr = 100 * breite / max(f.getlength(s) for s in z) * max(key[2], .05); f = ImageFont.truetype(font, max(int(gr), 4)); hoch = gr * 1.05
        o, u = max(int(H * y - hoch * len(z) / 2 - 90), 0), min(int(H * y + hoch * len(z) / 2 + 110), H)
        def bild(rand, dy=0, weich=0):
            m = Image.new("L", (B, u - o), 0); d = ImageDraw.Draw(m)
            for i, s in enumerate(z): d.text((B / 2, H * y - o + (i - (len(z) - 1) / 2) * hoch + dy), s, font=f, fill=255, anchor="mm", stroke_width=rand)
            return np.asarray(m.filter(ImageFilter.GaussianBlur(weich)) if weich else m, np.float32)[..., None] / 255
        r = max(int(gr * .075), 5); CACHE[key] = o, u, bild(2 if film else 0), bild(r), bild(r + 6, 16, 12) * .6
    return CACHE[key]
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; od = q + "/insane"; os.makedirs(od, exist_ok=True)
    laengen = [round((b - a) / t * FPS) for _, a, b, t in SZENEN]; auf, dateien = [], []
    for s, ((name, a, b, t), n) in enumerate(zip(SZENEN, laengen)):
        for i in range(0, n, 999 if t == 2 else BLOCK): z = f"{od}/{s}_{i:04d}.mp4"; auf.append((q, name, a + i * t / FPS, t, min(999 if t == 2 else BLOCK, n - i), z)); dateien.append(z)
    if cv2 and not Image:
        with ProcessPoolExecutor(6) as ex: print("harte Uebergaenge", *ex.map(teil, auf), flush=True)
        sys.exit()
    start = np.cumsum([0] + laengen); ende_ab = int(start[-1]); ges = ende_ab + sum(n for _, n in WELTEN); luft = int(start[3])
    ph = luft + round((11.36 - 5.32) * 60)  # Phoenix breitet die Fluegel aus
    GELB, WEISS, TUERKIS = (255, 214, 51), (255, 255, 255), (60, 240, 215)
    TEXTE = [(0, 84, "MY LUCK\nIS INSANE...", 1060, .22, GELB), (int(start[2]), luft, "WHAT'S INSIDE?", 1080, .25, GELB), (ph + 8, ende_ab, "ETERNAL", 560, .135, TUERKIS), (ph + 14, ende_ab, "PHOENIX", 1000, .195, WEISS),
             (ende_ab, ges, "BUBBLE SAFARI", 1080, .27, GELB), (ende_ab, ges, "COMING\nSOON", 1160, .47, None)]
    # Ton: Spielton der Szenen, unter dem Ende laeuft das Phoenix-Ausklingen weiter
    ton, namen = [], []
    for s, (name, a, b, t) in enumerate(SZENEN):
        b2 = b + ((ges - ende_ab) / FPS if s == len(SZENEN) - 1 else 0); d = (b2 - a) / t
        ton.append(f"[{1 + int(name[1]) - 2}:a:0]atrim={a}:{b2},asetpts=PTS-STARTPTS" + (f",atempo={t}" if t != 1 else "") + f",aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={d - .02 if s < 3 else d - 1.1}:d={.02 if s < 3 else 1.1}[t{s}]"); namen.append(f"[t{s}]")
    ton = ";".join(ton) + ";" + "".join(namen) + f"concat=n={len(SZENEN)}:v=0:a=1,alimiter=limit=0.89:level=false,apad[a]"
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-i", q + "/i2.mp4", "-i", q + "/i3.mp4", "-filter_complex", ton, "-map", "0:v", "-map", "[a]", "-t", str(ges / FPS),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "18", "-maxrate", f"{int(28.0 * 8000 / (ges / FPS)) - 200}k", "-bufsize", "16000k", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    def bilder():
        for d in dateien: yield from lies_video(d)
        for n, m in WELTEN: yield from lies_video(f"{q}/glatt/{n}.mp4", m)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    film = fuell(); schnitte = [ende_ab + sum(n for _, n in WELTEN[:i]) for i in range(len(WELTEN))]; nr = 0
    for b in bilder():
        stoss = [nr - s for s in schnitte if 0 <= nr - s < 24]
        if stoss:
            z = 1 + .06 * np.exp(-stoss[-1] / 6); w, h = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
        bild = b.copy()
        for von, bis, text, breite, y, farbe in TEXTE:
            if not von <= nr < bis: continue
            a = nr - von; g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0
            o, u, ms, mr, sch = masken(font, text, breite, y, g, farbe is None)
            f = np.minimum(next(film)[o:u].astype(np.float32) * .95, 255) if farbe is None else np.array(farbe, np.float32)
            x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + (np.float32(255) if farbe is None else np.array((28, 18, 52), np.float32)) * mr
            bild[o:u] = (x * (1 - ms) + f * ms).astype(np.uint8)
        aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); aus.wait(); print("fertig", nr, "Bilder", nr / FPS, "s, Teile", start.tolist())
