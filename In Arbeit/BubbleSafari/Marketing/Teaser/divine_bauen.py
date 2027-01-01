"""TikTok-Video "1 in 1,000 throws" (1440x2560, 60 echte Bilder/s): DIVINE BREATH am Stueck, Flug mit goldenen Fluegeln durch alle 12 Welten, Goettertor, Chained Stone Lion, "COMING SOON" + Folgen.
Aufruf: python divine_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>
Aufnahmen/divine: z1-z6.mp4/.npy = ein Wurf in Zeitlupe (0,25; Rezept zeitlupe/aufnahme.lua, K.SZENEN = { Kettensteinloewe = "Goetter" }, TestDivine, TestArt Kettensteinloewe), ton/ton2 = derselbe Wurf in normalem Tempo fuer den Ton (ton bis zum Flug, ton2 ab dem Flug)."""
import os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import lese
VON, BIS, WECHSEL, V1, V2 = 132.75, 158.7, 141.6, 130.24, 140.18  # Spielzeit; Tonsekunde = Spielzeit - V (ueber die Helligkeit gemessen)
WELTEN = [("Gewitter", 26), ("Vulkan", 26), ("Kristall", 26), ("Tiefsee", 100)]; SR = 44100
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; s = q + "/divine/"; n1 = round((BIS - VON) * FPS); ges = n1 + sum(m for _, m in WELTEN); vb = lambda z: round((z - VON) * FPS); zeit, quelle = [], []
    for i in range(1, 7): t = np.load(f"{s}z{i}.npy")[1]; zeit += list(np.where((t > 130) & (t < 168), t, -9)); quelle += [(i, k) for k in range(len(t))]
    zeit = np.array(zeit); wahl, vor, fehler = [], -1, []
    for i in range(n1):  # jedes Aufnahmebild hoechstens einmal, immer vorwaerts
        z = VON + i / FPS; k = max(int(np.abs(zeit - z).argmin()), vor + 1)
        while zeit[k] < 0: k += 1
        wahl.append(k); vor = k; fehler.append(abs(zeit[k] - z) * 1000)
    print("Bilder", n1, "+", ges - n1, "Abweichung ms Mittel/Max", round(np.mean(fehler), 2), round(max(fehler), 1), flush=True)
    def bilder():
        for i in range(1, 7):
            br = [quelle[k][1] for k in wahl if quelle[k][0] == i]; j = 0
            if not br: continue
            for k, b in enumerate(lese(f"{s}z{i}.mp4", br[0], br[-1] - br[0] + 1, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
                if j < len(br) and k == br[j] - br[0]: yield b; j += 1
            assert j == len(br), (i, j, len(br))
        for n, m in WELTEN: yield from lies_video(f"{q}/glatt/{n}.mp4", m)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    GELB, WEISS = (255, 214, 51), (255, 255, 255)
    TEXTE = [(-30, vb(135.0), "THIS HAPPENS ONCE\nIN 1,000 THROWS", 1290, .13, GELB), (vb(136.9), vb(139.3), "DIVINE BREATH", 1240, .12, GELB), (vb(137.25), vb(139.3), "0.1% CHANCE", 860, .19, WEISS), (vb(140.1), vb(142.6), "IT FLIES THROUGH\nALL 12 WORLDS", 1240, .15, WEISS),
        (vb(149.5), vb(151.2), "WHAT'S INSIDE?", 1120, .13, GELB), (vb(156.0), n1, "CHAINED STONE LION", 1300, .085, WEISS), (vb(156.3), n1, "DIVINE", 520, .135, GELB),
        (n1, ges, "BUBBLE SAFARI", 1080, .2, GELB), (n1, ges, "COMING FRIDAY", 1300, .31, None), (n1 + 8, ges, "JANUARY 8 ON ROBLOX", 1180, .405, WEISS), (n1 + 22, ges, "FOLLOW SO YOU\nDON'T MISS IT", 1160, .57, GELB)]
    def lade(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    N = int(ges / FPS * SR); ton = np.zeros((N, 2), np.float32); ia = lambda z: int((z - VON) * SR)
    def huelle(n, ein, aus): x = np.arange(n) / SR; return (np.clip(x / ein, 0, 1) * np.clip((n / SR - x) / aus, 0, 1))[:, None].astype(np.float32)
    def dazu(z, x, l): i = ia(z); n = min(len(x), N - i); ton[i:i + n] += x[:n] * l
    a, b = lade(s + "ton.mp4"), lade(s + "ton2.mp4"); x = a[int((VON - V1) * SR):int((WECHSEL - V1) * SR)]; dazu(VON, x * huelle(len(x), .01, .2), 1.)
    x = b[int((WECHSEL - .2 - V2) * SR):int((BIS + .6 - V2) * SR)].copy(); h = np.ones(len(x), np.float32); zz = WECHSEL - .2 + np.arange(len(x)) / SR; h += 3 * np.clip((149.4 - zz) / .5, 0, 1); dazu(WECHSEL - .2, x * h[:, None] * huelle(len(x), .2, .5), 1.)
    # Flug: das Spiel ist dort fast still, deshalb Chor der Goetterszene + Wind
    chor = lade("../../UI/szenen/goetter/chor.wav"); z = 139.5
    while z < 149.2: x = chor[:int(min(len(chor) / SR, 150 - z) * SR)]; dazu(z, x * huelle(len(x), .5, .9), .42); z += max(len(x) / SR - .9, 1)
    m = int(10 * SR); rng = np.random.default_rng(5); fr = np.fft.rfftfreq(m, 1 / SR); u = np.arange(m) / m
    for k in (0, 1): r = np.fft.irfft(np.fft.rfft(rng.standard_normal(m)) * np.exp(-(fr / 1900) ** 2) * (1 - np.exp(-(fr / 200) ** 2)), m); ton[ia(139.4):ia(139.4) + m, k] += (.13 * r / np.abs(r).max() * np.minimum(1, u / .05) * np.clip((1 - u) / .3, 0, 1) * (1 + .3 * np.sin(2 * np.pi * 1.2 * u * 10 + k))).astype(np.float32)
    dazu(BIS, lade("../../UI/szenen/kueken/tadaa.wav"), .5); x = lade("../../UI/szenen/goetter/laden.wav")[:3 * SR]; dazu(VON, x * huelle(len(x), .1, .8), .4)
    ton = np.tanh(ton * 1.1); ton *= .75 / np.abs(ton).max(); e = int(.5 * SR); ton[-e:] *= np.linspace(1, 0, e)[:, None]; tmp = os.path.join(tempfile.mkdtemp(), "t.wav")
    with wave.open(tmp, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((ton * 32767).astype("<i2").tobytes())
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-i", tmp, "-map", "0:v", "-map", "1:a", "-t", str(ges / FPS),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    schnitte = [n1 + sum(m for _, m in WELTEN[:i]) for i in range(len(WELTEN))]; film, nr = fuell(), 0
    for b in bilder():
        stoss = [nr - x for x in schnitte if 0 <= nr - x < 24]
        if stoss: z = 1 + .06 * np.exp(-stoss[-1] / 6); bw, bh = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - bw) / 2, (H - bh) / 2, (B + bw) / 2, (H + bh) / 2)))
        bild = b.copy()
        for von, bis, text, breite, y, farbe in TEXTE:
            if not von <= nr < bis: continue
            a = nr - von; g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0; o, u, ms, mr, sch = masken(font, text, breite, y, g, farbe is None)
            f = np.minimum(next(film)[o:u].astype(np.float32) * .95, 255) if farbe is None else np.array(farbe, np.float32)
            x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + (np.float32(255) if farbe is None else np.array((28, 18, 52), np.float32)) * mr; bild[o:u] = (x * (1 - ms) + f * ms).astype(np.uint8)
        aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); aus.wait(); os.remove(tmp); print("fertig", nr, "von", ges, "Bilder", nr / FPS, "s", flush=True)
