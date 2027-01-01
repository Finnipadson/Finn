"""TikTok-Video "One throw. All 12 worlds." (1440x2560, 60 echte Bilder/s): kurzer Blick aufs Schwarze Loch, dann ein Wurf am Stueck ohne Schnitt mit COSMIC BUBBLE durch alle 12 Welten, Zaehler 1/12 bis 12/12, Enthuellung RIESIGER Void-Behemoth, Ende "OUT NOW ON ROBLOX".
Aufruf: python wurf12_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4> [soon]   (soon = Ende "COMING SOON" + Folgen, sonst "OUT NOW")
Aufnahmen/wurf12b: w1-w5.mp4/.npy = ein Wurf in Zeitlupe (0,25), ton1.mp4 = derselbe Wurf in normalem Tempo fuer den Ton (Rezept: zeitlupe/aufnahme.lua, Abschnitt "12 Welten").
Im Flug ist das Spiel fast still (-45 dB): Wind, steigende Toene je Welt und der Aufbau am Anfang werden hier gerechnet."""
import os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import lese
VON, BIS, VERSATZ, DRUCK = 189.55, 219.14, 190.08, 190.3  # Spielzeit; Tonsekunde = Spielzeit - Versatz (ueber die Helligkeit gemessen)
WECHSEL = [199.92, 200.17, 200.53, 200.96, 201.43, 201.91, 202.45, 203.05, 203.71, 204.48, 205.44, 206.69]  # Weltname wechselt in der Anzeige
FARBEN = [(150, 235, 110), (215, 150, 255), (170, 215, 90), (255, 200, 90), (215, 240, 255), (170, 160, 255), (255, 120, 70), (255, 160, 60), (130, 170, 255), (70, 215, 225), (255, 205, 110), (225, 120, 255)]
WELTEN = [("Kristall", 26), ("Vulkan", 26), ("Tiefsee", 26), ("Start", 100)]
LOCH, N0 = 195.3, 56  # Einstieg: kurzer Blick aufs Schwarze Loch (Spielzeit, Bilder), danach der Wurf am Stueck
T0 = N0 / FPS
SR = 48000
def eigene_toene(laenge):
    """Aufbau vor dem Abschuss, Wind im Flug, je Welt ein hoeherer Ton + Zischen, Knall zum Schluss"""
    rng = np.random.default_rng(5); n = int(laenge * SR); aus = np.zeros((n, 2)); t0 = lambda z: z - VON + T0
    def dazu(ab, x, pan=0.):
        i = int(ab * SR); x = x[:n - i]; aus[i:i + len(x), 0] += x * (1 - max(pan, 0)); aus[i:i + len(x), 1] += x * (1 + min(pan, 0))
    def rauschen(m, tief, hoch):  # gefiltertes Rauschen
        f = np.fft.rfft(rng.standard_normal(m)); fr = np.fft.rfftfreq(m, 1 / SR); f *= np.exp(-(fr / hoch) ** 2) * (1 - np.exp(-(fr / tief) ** 2)); x = np.fft.irfft(f, m); return x / np.abs(x).max()
    # Zeiger-Ticken + ansteigender Ton bis zum Druck
    d = DRUCK - VON; t = np.arange(int(d * SR)) / SR; f = 110 * 2 ** (1.3 * t / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR); dazu(T0, .10 * x * (.35 + .65 * t / d) * np.minimum(1, (d - t) / .02) * np.minimum(1, t / .01))
    for k in range(4): tt = np.arange(int(.05 * SR)) / SR; dazu(T0 + k * d / 4, .13 * np.sin(2 * np.pi * (900 + 90 * k) * tt) * np.exp(-tt * 90))
    tt = np.arange(int(.5 * SR)) / SR; dazu(T0 + d, .22 * (np.sin(2 * np.pi * 1318.5 * tt) + .5 * np.sin(2 * np.pi * 1976 * tt)) * np.exp(-tt * 9) * np.minimum(1, tt / .003))  # Treffer
    tt = np.arange(int(.9 * SR)) / SR  # Einstieg: tiefer Schlag + Rauschen zum Schnitt
    dazu(0, .5 * np.sin(2 * np.pi * (42 * tt + 12 * (1 - np.exp(-tt * 20)))) * np.exp(-tt * 3.5)); m = int(.5 * SR); q = np.arange(m) / m; dazu(T0 - .42, .25 * rauschen(m, 900, 6000) * np.minimum(q / .84, (1 - q) / .16) ** 2)
    # Wind im Flug
    a, b = t0(199.54), t0(210.04); m = int((b - a) * SR); t = np.arange(m) / m; h = np.minimum(1, t / .06) * np.clip((1 - t) / .35, 0, 1) ** .7
    for s in (-.5, .5): dazu(a, .20 * h * rauschen(m, 250, 2200) * (1 + .25 * np.sin(2 * np.pi * 1.3 * t * (b - a) + s)), s)
    dazu(a, .20 * h * rauschen(m, 40, 170))
    # je Welt: Pluck in Moll-Pentatonik aufwaerts + Zischen + kleiner Bass
    for i, z in enumerate(WECHSEL):
        note = 57 + (0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24, 27)[i]; f = 440 * 2 ** ((note - 69) / 12); la = i == 11; tt = np.arange(int((1.6 if la else .7) * SR)) / SR
        for v, l in ((1, 1), (1.004, .7), (2, .5), (3, .22), (4, .1)): dazu(t0(z), .13 * l * np.sin(2 * np.pi * f * v * tt) * np.exp(-tt * (2.6 if la else 6.5) * (1 + .3 * v)) * np.minimum(1, tt / .002), .35 * (-1) ** i if not la else 0)
        m = int(.34 * SR); t = np.arange(m) / m; dazu(max(t0(z) - .12, 0), .22 * rauschen(m, 1200, 7000) * np.sin(np.pi * t) ** 2, .5 * (-1) ** i)
        tt = np.arange(int(.3 * SR)) / SR; dazu(t0(z), .30 * np.sin(2 * np.pi * (48 * tt + 9 * (1 - np.exp(-tt * 28)))) * np.exp(-tt * 13))
    # Schlusskarte
    e = t0(BIS); tt = np.arange(int(2.3 * SR)) / SR; dazu(e, .55 * np.sin(2 * np.pi * (45 * tt + 14 * (1 - np.exp(-tt * 20)))) * np.exp(-tt * 3.2))
    for f, l in ((220, .5), (277.2, .4), (329.6, .4), (440, .35), (659.3, .2)): dazu(e, .13 * l * 2 * (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.003 * tt)) * np.exp(-tt * 1.5) * np.minimum(1, tt / .004))
    return aus
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; s = q + "/wurf12b/"; n1 = round((BIS - VON) * FPS); vb = lambda z: N0 + round((z - VON) * FPS); ende0 = N0 + n1; ges = ende0 + sum(m for _, m in WELTEN)
    zeit, quelle = [], []
    for i in range(1, 6): t = np.load(f"{s}w{i}.npy")[1]; zeit += list(np.where((t > 188) & (t < 222), t, -9)); quelle += [(i, k) for k in range(len(t))]
    zeit = np.array(zeit); wahl, vor, fehler = [], -1, []
    for i in range(n1):  # jedes Aufnahmebild hoechstens einmal, immer vorwaerts
        z = VON + i / FPS; k = max(int(np.abs(zeit - z).argmin()), vor + 1)
        while zeit[k] < 0: k += 1
        wahl.append(k); vor = k; fehler.append(abs(zeit[k] - z) * 1000)
    print("Bilder", N0, "+", n1, "+", ges - ende0, "Abweichung ms Mittel/Max", round(np.mean(fehler), 2), round(max(fehler), 1), "bei", round(VON + int(np.argmax(fehler)) / FPS, 2), flush=True)
    def bilder():
        t = np.load(s + "w2.npy")[1]; br = [int(np.abs(t - LOCH - i / FPS).argmin()) for i in range(N0)]; j = 0
        for k, b in enumerate(lese(f"{s}w2.mp4", br[0], br[-1] - br[0] + 1, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
            if j < N0 and k == br[j] - br[0]: yield b; j += 1
        assert j == N0
        for i in range(1, 6):
            br = [quelle[k][1] for k in wahl if quelle[k][0] == i]; j = 0
            for k, b in enumerate(lese(f"{s}w{i}.mp4", br[0], br[-1] - br[0] + 1, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
                if j < len(br) and k == br[j] - br[0]: yield b; j += 1
            assert j == len(br), (i, j, len(br))
        for n, m in WELTEN: yield from lies_video(f"{q}/glatt/{n}.mp4", m)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    GELB, WEISS = (255, 214, 51), (255, 255, 255); w = [vb(z) for z in WECHSEL]
    TEXTE = [(-30, N0, "1% CHANCE", 1150, .76, WEISS), (N0, vb(191.7), "ONE THROW.\nALL 12 WORLDS.", 1200, .2, GELB)] + [(w[i], w[i + 1] if i < 11 else vb(208.3), f"{i + 1}/12", 430 if i < 9 else 520, .745, FARBEN[i]) for i in range(12)]
    TEXTE += [(vb(208.84), vb(210.74), "WHAT'S INSIDE?", 1120, .28, GELB), (vb(216.64), ende0, "GIANT VOID BEHEMOTH", 1300, .115, WEISS), (vb(216.99), ende0, "DIVINE", 600, .17, GELB)]
    if sys.argv[4:] == ["soon"]: TEXTE += [(ende0, ges, "BUBBLE SAFARI", 1080, .2, GELB), (ende0, ges, "COMING FRIDAY", 1300, .31, None), (ende0 + 8, ges, "JANUARY 8 ON ROBLOX", 1180, .405, WEISS), (ende0 + 22, ges, "FOLLOW SO YOU\nDON'T MISS IT", 1160, .57, GELB)]
    else: TEXTE += [(ende0, ges, "BUBBLE SAFARI", 1080, .27, GELB), (ende0, ges, "OUT NOW", 1300, .39, None), (ende0 + 14, ges, "ON ROBLOX", 1000, .5, WEISS)]
    d = ges / FPS; tmp = os.path.join(tempfile.mkdtemp(), "eigen.wav"); x = (np.clip(eigene_toene(d), -1, 1) * 32767).astype("<i2")
    with wave.open(tmp, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(x.tobytes())
    l = LOCH - VERSATZ; ende = BIS - VERSATZ; spaet = round((T0 + VERSATZ - VON) * 1000); k = T0 - VON; form = "asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo"
    ton = (f"[1:a:0]asplit=2[x][y];[x]atrim={l}:{l + T0},{form},afade=t=in:d=0.03,afade=t=out:st={T0 - .08}:d=0.08[loch];"
           f"[y]atrim=0:{ende + .3},{form},afade=t=out:st={ende}:d=0.3,adelay={spaet}:all=1,volume='1+4*between(t,{200.44 + k},{209.74 + k})':eval=frame,asetpts=N/SR/TB,apad,atrim=0:{d}[spiel];"
           f"[spiel][loch][2:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.75:level=false,afade=t=out:st={d - .5}:d=0.5[a]")
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-i", s + "ton1.mp4", "-i", tmp, "-filter_complex", ton, "-map", "0:v", "-map", "[a]", "-t", str(d),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    schnitte = [N0] + [ende0 + sum(m for _, m in WELTEN[:i]) for i in range(len(WELTEN))]; film, nr = fuell(), 0
    for b in bilder():
        stoss = [nr - x for x in schnitte if 0 <= nr - x < 24]
        if stoss:
            z = 1 + .06 * np.exp(-stoss[-1] / 6); bw, bh = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - bw) / 2, (H - bh) / 2, (B + bw) / 2, (H + bh) / 2)))
        bild = b.copy()
        for von, bis, text, breite, y, farbe in TEXTE:
            if not von <= nr < bis: continue
            a = nr - von + (5 if text.endswith("/12") else 0); g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0  # Zaehler startet schon gross, die ersten Welten dauern nur 0,25 s
            o, u, ms, mr, sch = masken(font, text, breite, y, g, farbe is None)
            f = np.minimum(next(film)[o:u].astype(np.float32) * .95, 255) if farbe is None else np.array(farbe, np.float32)
            x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + (np.float32(255) if farbe is None else np.array((28, 18, 52), np.float32)) * mr
            bild[o:u] = (x * (1 - ms) + f * ms).astype(np.uint8)
        aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); aus.wait(); os.remove(tmp); print("fertig", nr, "von", ges, "Bilder", nr / FPS, "s", flush=True)
