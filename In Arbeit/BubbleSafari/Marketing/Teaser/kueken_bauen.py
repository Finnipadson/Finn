"""TikTok-Video "I thought I got the worst pet..." (1440x2560, 60 echte Bilder/s, Spielton): die falsche Enthuellung am Stueck (Kueken -> Kristalldrache), Ende "COMING SOON ON ROBLOX".
Aufruf: python kueken_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>
Aufnahmen/kueken: k1-3.mp4/.npy = Szene in Zeitlupe (0,25), ton.mp4 = dieselbe Szene in normalem Tempo fuer den Ton (Rezept: zeitlupe/szene.lua, _G.los("Kueken", "Kristalldrache Ewig normal stolz 1 nur 4902"))."""
import subprocess, sys
import numpy as np
from PIL import Image
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import lese
T0, VERSATZ = 74.308, .2  # Spielzeit beim Start des Tests; Tonaufnahme = Szenenzeit + Versatz
VON, BIS = 1.3, 18.7  # Szenenzeit: 1,87 plopp, 3,22 TA-DAA, 6,02 Lampen aus, 8,13 Blitz, 9,87 Grossaufnahme, 11 Panik, 14,32 Einschlag, ab 15,7 Drache frei
WELTEN = [("Vulkan", 26), ("Gewitter", 26), ("Schnee", 26), ("Start", 72)]
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; s = q + "/kueken/"; Z = [np.load(f"{s}k{i}.npy")[1] - T0 for i in (1, 2, 3)]; bild_nr = lambda t: round((t - VON) * FPS); we = bild_nr(BIS); ges = we + sum(n for _, n in WELTEN)
    wahl, vor = [], (-1, -1)
    for i in range(we):
        t = VON + i / FPS; d = next(j for j in (2, 1, 0) if j == 0 or t >= Z[j][0]); k = int(np.abs(np.where(Z[d] > 30, -9, Z[d]) - t).argmin())
        if d == vor[0]: k = max(k, vor[1] + 1)  # jedes Aufnahmebild hoechstens einmal
        assert k < len(Z[d]) and abs(Z[d][k] - t) < .02, (t, d, k); vor = (d, k); wahl.append(vor)
    def bilder():
        for d in sorted({x[0] for x in wahl}):
            k = [x[1] for x in wahl if x[0] == d]; j = 0
            for i, b in enumerate(lese(f"{s}k{d + 1}.mp4", k[0], k[-1] - k[0] + 1, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
                if i == k[j] - k[0]: yield b; j += 1
            assert j == len(k), (d, j, len(k))
        for n, m in WELTEN: yield from lies_video(f"{q}/glatt/{n}.mp4", m)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    GELB, WEISS, TUERKIS = (255, 214, 51), (255, 255, 255), (60, 240, 215)
    TEXTE = [(-30, bild_nr(3.12), "I THOUGHT I GOT\nTHE WORST PET...", 1220, .17, GELB), (bild_nr(6.1), bild_nr(8.05), "WAIT...", 760, .15, WEISS), (bild_nr(9.95), bild_nr(10.9), "UH OH", 760, .15, GELB),
             (bild_nr(15.75), we, "CRYSTAL DRAGON", 1220, .15, WEISS), (bild_nr(16.1), we, "ETERNAL", 640, .215, TUERKIS),
             (we, ges, "BUBBLE SAFARI", 1080, .27, GELB), (we, ges, "COMING SOON", 1300, .39, None), (we + 14, ges, "ON ROBLOX", 1000, .5, WEISS)]
    d = ges / FPS; ton = f"[1:a:0]atrim={VON + VERSATZ}:{VON + VERSATZ + d},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={d - 1}:d=1,apad,atrim=0:{d},volume=0.95,alimiter=limit=0.75:level=false[a]"
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-i", s + "ton.mp4", "-filter_complex", ton, "-map", "0:v", "-map", "[a]", "-t", str(d),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    schnitte = [we + sum(m for _, m in WELTEN[:i]) for i in range(len(WELTEN))]; film, nr = fuell(), 0
    for b in bilder():
        stoss = [nr - x for x in schnitte if 0 <= nr - x < 24]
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
    aus.stdin.close(); aus.wait(); print("fertig", nr, "von", ges, "Bilder", nr / FPS, "s, Ende ab", we / FPS)
