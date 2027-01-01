"""TikTok-Video "The rarest pet is..." = Aufloesung zu 3-do-rarest.mp4 (1440x2560, 60 echte Bilder/s, Spielton): alle drei Tiere, 3 raus (Yeti, Secret), 1 raus (Panzerhai, Eternal), dann das ganze Goettertor fuer die 2 (Wolken-Greif, Divine), "COMING SOON ON ROBLOX" + Aufforderung zum Folgen.
Aufruf: python aufloesung_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>   (nutzt die Aufnahmen von selten_bauen.py)"""
import subprocess, sys
import numpy as np
from PIL import Image
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import T0, AUSSCHNITT, lese
VERSATZ = .5  # Tonaufnahme = Szenenzeit + Versatz, bei allen drei Szenen gemessen (selten_bauen.py)
ALLE = (16.0, 108)  # Szenenzeit, Bilder
STUECKE = [("dim", 13.5, 15.8), ("zeit", 13.45, 15.75), ("gott", 4.6, 16.0)]
TON = [("dim", 4.35)] + [(n, a) for n, a, _ in STUECKE]
WELTEN = [("Vulkan", 26), ("Wiese", 26), ("Schnee", 26), ("Start", 100)]
HB, LUECKE = 848, 8
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; s = q + "/selten/"
    ZEIT = {n: [np.load(f"{s}{n}{i}.npy")[1] - T0[n] for i in (1, 2, 3)] for n in T0}
    def holen(n, von, anzahl, b=B, h=H, vf=f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos"):
        w, vor = [], (-1, -1)
        for i in range(anzahl):
            t = von + i / FPS; d = next(j for j in (2, 1, 0) if t >= ZEIT[n][j][ZEIT[n][j] > -1][0] or j == 0); k = int(np.abs(ZEIT[n][d] - t).argmin())
            if d == vor[0]: k = max(k, vor[1] + 1)  # jedes Aufnahmebild hoechstens einmal
            assert k < len(ZEIT[n][d]) and abs(ZEIT[n][d][k] - t) < .02, (n, t, d, k); vor = (d, k); w.append(vor)
        for d in sorted({x[0] for x in w}):
            k = [x[1] for x in w if x[0] == d]; j = 0
            for i, bild in enumerate(lese(f"{s}{n}{d + 1}.mp4", k[0], k[-1] - k[0] + 1, b, h, vf)):
                if j < len(k) and i == k[j] - k[0]: yield bild; j += 1
            assert j == len(k), (n, d, j, len(k))
    N = [ALLE[1]] + [round((b - a) * FPS) for _, a, b in STUECKE]; anf = [sum(N[:i]) for i in range(5)]; we = anf[-1]; ges = we + sum(m for _, m in WELTEN)
    def bilder():
        r = []
        for n in ("zeit", "gott", "dim"): x, y, b = AUSSCHNITT[n]; h = round(b * HB / B); r.append(holen(n, *ALLE, B, HB, f"crop={b}:{h}:{max(0, min(int(1536 * x - b / 2), 1536 - b))}:{int(2730 * y - h / 2)},scale={B}:{HB}:flags=lanczos"))
        for drei in zip(*r):
            bild = np.full((H, B, 3), 255, np.uint8)
            for i, x in enumerate(drei): o = i * (HB + LUECKE); bild[o:o + HB] = x
            yield bild
        for (n, a, _), m in zip(STUECKE, N[1:]): yield from holen(n, a, m)
        for n, m in WELTEN: yield from lies_video(f"{q}/glatt/{n}.mp4", m)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    GELB, WEISS, TUERKIS, LILA, ROT = (255, 214, 51), (255, 255, 255), (60, 240, 215), (205, 160, 255), (255, 84, 84)
    g2 = lambda t: anf[3] + round((t - STUECKE[2][1]) * FPS)  # Szenenzeit im Goettertor -> Videobild
    TEXTE = [(-30, anf[1], "THE RAREST PET IS...", 1240, (HB + LUECKE / 2) / H, GELB)] + [(-30, anf[1], str(i + 1), 120, i * (HB + LUECKE) / H + .24 * HB / H + (.06 if i == 0 else 0), (TUERKIS, GELB, LILA)[i], -510) for i in range(3)]
    TEXTE += [(anf[1], anf[2], "NOT 3", 640, .12, ROT), (anf[1] + 14, anf[2], "YETI", 380, .19, WEISS), (anf[1] + 26, anf[2], "SECRET", 520, .245, LILA)]
    TEXTE += [(anf[2], anf[3], "NOT 1", 640, .12, ROT), (anf[2] + 14, anf[3], "ARMORED SHARK", 1080, .19, WEISS), (anf[2] + 26, anf[3], "ETERNAL", 600, .245, TUERKIS)]
    TEXTE += [(g2(4.9), g2(7.3), "IT'S...", 620, .15, WEISS), (g2(9.55), g2(10.7), "NUMBER 2!", 1080, .13, GELB), (g2(12.9), we, "CLOUD GRIFFIN", 1160, .15, WEISS), (g2(13.25), we, "DIVINE", 560, .215, GELB)]
    TEXTE += [(we, ges, "BUBBLE SAFARI", 1080, .2, GELB), (we, ges, "COMING FRIDAY", 1300, .31, None), (we + 8, ges, "JANUARY 8 ON ROBLOX", 1180, .405, WEISS), (we + 22, ges, "FOLLOW SO YOU\nDON'T MISS IT", 1160, .57, GELB)]
    ein, ton = [], []
    for n in T0: ein += ["-i", f"{s}ton_{n}.mp4"]
    for i, (n, a) in enumerate(TON):
        letzt = i == 3; d = (ges - anf[3]) / FPS if letzt else N[i] / FPS; ab = a + VERSATZ
        ton.append(f"[{list(T0).index(n) + 1}:a:0]atrim={ab}:{ab + d},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d - (1 if letzt else .03)}:d={1 if letzt else .03},asetpts=N/SR/TB,apad,atrim=0:{d:.5f}[t{i}]")
    ton = ";".join(ton) + ";[t0][t1][t2][t3]concat=n=4:v=0:a=1,volume=0.85,alimiter=limit=0.75:level=false[a]"
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", *ein, "-filter_complex", ton, "-map", "0:v", "-map", "[a]", "-t", str(ges / FPS),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    schnitte = anf[1:4] + [we + sum(m for _, m in WELTEN[:i]) for i in range(len(WELTEN))]; film, nr = fuell(), 0
    for b in bilder():
        stoss = [nr - x for x in schnitte if 0 <= nr - x < 24]
        if stoss:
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
    aus.stdin.close(); aus.wait(); print("fertig", nr, "von", ges, "Bilder", nr / FPS, "s, Abschnitte", [round(x / FPS, 2) for x in anf], flush=True)
