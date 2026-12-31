"""TikTok-Video "Which one is the rarest?" (1440x2560, 60 echte Bilder/s, Spielton, alles im normalen Tempo): Augen-Montage, drei Szenen als 1/2/3, alle drei Tiere, "COMING SOON ON ROBLOX".
Aufruf: python selten_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>
Aufnahmen/selten: <szene>1-3.mp4/.npy = eine Szene in Zeitlupe (0,25), ton_<szene>.mp4 = dieselbe in normalem Tempo fuer den Ton (Aufnahme-Rezept: zeitlupe/szene.lua)."""
import subprocess, sys
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from insane_bauen import B, H, FPS, lies_video, masken
T0 = {"zeit": 214.265, "gott": 280.328, "dim": 312.6245} # Spielzeit beim Start der Szene
# Szene, von, bis (Sekunden ab T0); Schnitte liegen auf Blitzen und Schnitten der Szene
STUECKE = [("dim", 4.35, 5.05), ("gott", 9.02, 9.64), ("zeit", 5.62, 6.38),
           ("zeit", 8.35, 10.1), ("zeit", 12.55, 15.4), ("gott", 7.9, 10.65), ("gott", 11.9, 13.9), ("dim", 5.88, 6.76), ("dim", 10.56, 15.0)]
ALLE, WELTEN = (16.0, 192), [("Tiefsee", 26), ("Gewitter", 26), ("Schnee", 26), ("Start", 60)]
AUSSCHNITT = {"zeit": (.47, .475, 1440), "gott": (.5, .46, 1534), "dim": (.49, .455, 1400)} # Mitte des Tiers im Bild, Breite des Ausschnitts
def lese(f, von, n, b, h, vf):
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "4", "-i", f, "-map", "0:v:0", "-vf", f"trim=start_frame={von}:end_frame={von + n}," + vf, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        x = r.stdout.read(b * h * 3)
        if len(x) < b * h * 3: break
        yield np.frombuffer(x, np.uint8).reshape(h, b, 3)
def hell(f, n=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-threads", "3", "-i", f, "-map", "0:v:0", "-vf", "scale=16:28,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 28, 16, 3).astype(np.float32)
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; s = q + "/selten/"
    ZEIT = {n: [np.load(f"{s}{n}{i}.npy")[1] - T0[n] for i in (1, 2, 3)] for n in T0}
    def versatz(n): # Sekunde in der Tonaufnahme = Szenenzeit + Versatz, ueber die Helligkeit gefunden
        z = np.concatenate(ZEIT[n]); k = np.concatenate([hell(f"{s}{n}{i}.mp4")[:len(ZEIT[n][i - 1])] for i in (1, 2, 3)]); o = np.where(z >= 0)[0]; z, k = z[o], k[o]
        zt = np.load(f"{s}ton_{n}.npy"); tk = hell(f"{s}ton_{n}.mp4"); tz = zt[1] - zt[1][0]; g = np.arange(1.2, 14, 1 / 60); soll = k[np.clip(np.searchsorted(z, g), 0, len(z) - 1)]
        best = min((float(np.abs(soll - tk[np.clip(np.searchsorted(tz, g + v), 0, len(tk) - 1)]).mean()), round(float(v), 2)) for v in np.arange(0, 4, .02)); print("Ton", n, best, flush=True); return best[1]
    with ThreadPoolExecutor(3) as ex: VERSATZ = dict(zip(T0, ex.map(versatz, T0)))
    def wahl(n, von, anzahl): # Aufnahmebilder zu den Videobildern, je Datei
        aus, vor = [], (-1, -1)
        for i in range(anzahl):
            t = von + i / FPS; d = next(j for j in (2, 1, 0) if t >= ZEIT[n][j][ZEIT[n][j] > -1][0] or j == 0); k = int(np.abs(ZEIT[n][d] - t).argmin())
            if d == vor[0]: k = max(k, vor[1] + 1)
            assert k < len(ZEIT[n][d]) and abs(ZEIT[n][d][k] - t) < .02, (n, t, d, k); vor = (d, k); aus.append(vor)
        return aus
    def holen(n, von, anzahl, b=B, h=H, vf=f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos"):
        w = wahl(n, von, anzahl)
        for d in sorted({x[0] for x in w}):
            k = [x[1] for x in w if x[0] == d]; j = 0
            for i, bild in enumerate(lese(f"{s}{n}{d + 1}.mp4", k[0], k[-1] - k[0] + 1, b, h, vf)):
                if i == k[j] - k[0]: yield bild; j += 1
            assert j == len(k), (n, d, j, len(k))
    N = [round((b - a) * FPS) for _, a, b in STUECKE]; anf = [sum(N[:i]) for i in range(len(N) + 1)]; al = anf[-1]; we = al + ALLE[1]; ges = we + sum(m for _, m in WELTEN)
    HB = 848; LUECKE = 8
    def alle(): # drei Tiere uebereinander, jedes in Bewegung
        r = []
        for n in ("zeit", "gott", "dim"): x, y, b = AUSSCHNITT[n]; h = round(b * HB / B); r.append(holen(n, ALLE[0], ALLE[1], B, HB, f"crop={b}:{h}:{max(0, min(int(1536 * x - b / 2), 1536 - b))}:{int(2730 * y - h / 2)},scale={B}:{HB}:flags=lanczos"))
        for drei in zip(*r):
            bild = np.full((H, B, 3), 255, np.uint8)
            for i, x in enumerate(drei): o = i * (HB + LUECKE); bild[o:o + HB] = x
            yield bild
    def bilder():
        for (n, a, _), m in zip(STUECKE, N): yield from holen(n, a, m)
        yield from alle()
        for n, m in WELTEN: yield from lies_video(f"{q}/glatt/{n}.mp4", m)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    GELB, WEISS, TUERKIS = (255, 214, 51), (255, 255, 255), (60, 240, 215); NR = [anf[3], anf[5], anf[7], al]; mitte = lambda i: (i * (HB + LUECKE)) / H
    TEXTE = [(0, anf[3], "WHICH ONE IS\nTHE RAREST?", 1080, .2, GELB)] + [(NR[i], NR[i + 1], str(i + 1), 170, .175, (TUERKIS, GELB, (205, 160, 255))[i]) for i in range(3)]
    TEXTE += [(al + 10 * i, we, str(i + 1), 120, mitte(i) + .24 * HB / H + (.06 if i == 0 else 0), (TUERKIS, GELB, (205, 160, 255))[i], -510) for i in range(3)] + [(al + 40, we, "COMMENT 1, 2 OR 3", 1180, (2 * HB + LUECKE * 1.5) / H, WEISS)]
    TEXTE += [(we, ges, "BUBBLE SAFARI", 1080, .27, GELB), (we, ges, "COMING SOON", 1300, .42, None), (we + 14, ges, "ON ROBLOX", 1000, .52, WEISS)]
    ton, ein = [], []
    for i, (n, a, _) in enumerate(STUECKE):
        d = N[i] / FPS; letzt = i == len(STUECKE) - 1; d = (ges - anf[i]) / FPS if letzt else d; k = list(T0).index(n) + 1; ab = a + VERSATZ[n]; r = min(d, 19.9 - ab + 3) if letzt else d
        ton.append(f"[{k}:a:0]atrim={ab}:{ab + r},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={(r - 1.5) if letzt else r - .03}:d={1.5 if letzt else .03},asetpts=N/SR/TB,apad,atrim=0:{d:.5f}[t{i}]")
    ton = ";".join(ton) + ";" + "".join(f"[t{i}]" for i in range(len(N))) + f"concat=n={len(N)}:v=0:a=1,volume=0.85,alimiter=limit=0.75:level=false[a]"
    for n in T0: ein += ["-i", f"{s}ton_{n}.mp4"]
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", *ein, "-filter_complex", ton, "-map", "0:v", "-map", "[a]", "-t", str(ges / FPS),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    schnitte = anf[1:] + [we + sum(m for _, m in WELTEN[:i]) for i in range(len(WELTEN))]; film, nr = fuell(), 0
    print("Abschnitte s", [round(x / FPS, 2) for x in anf], "alle", al / FPS, "Ende", we / FPS, ges / FPS, flush=True)
    for b in bilder():
        stoss = [nr - x for x in schnitte if 0 <= nr - x < 24]
        if stoss and not al <= nr < we:
            z = 1 + .06 * np.exp(-stoss[-1] / 6); w, h = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
        bild = b.copy()
        for von, bis, text, breite, y, farbe, *dx in TEXTE:
            if not von <= nr < bis: continue
            a = nr - von; g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0
            o, u, ms, mr, sch = masken(font, text, breite, y, g, farbe is None)
            if dx: ms, mr, sch = (np.roll(m, dx[0], 1) for m in (ms, mr, sch))
            f = np.minimum(next(film)[o:u].astype(np.float32) * .95, 255) if farbe is None else np.array(farbe, np.float32)
            x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + (np.float32(255) if farbe is None else np.array((28, 18, 52), np.float32)) * mr
            bild[o:u] = (x * (1 - ms) + f * ms).astype(np.uint8)
        aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); aus.wait(); print("fertig", nr, "von", ges, "Bilder", nr / FPS, "s")
