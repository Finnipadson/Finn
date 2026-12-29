"""TikTok-Video "My luck is INSANE" (1440x2560, 60 echte Bilder/s, Spielton): ganzer Wurf ohne Sprung, Ende "COMING SOON".
Aufruf: python insane_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>
z1-z4 = ein Wurf in Zeitlupe (Tempo 0,25, Spielzeit als Streifen im Bild, siehe zeitlupe/), zton = derselbe Wurf in normalem Tempo fuer den Ton. Jedes Videobild ist ein eigenes Aufnahmebild, nichts wird dazugerechnet."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B, H, FPS = 1440, 2560, 60
# Spielzeit von, bis, Videosekunden (Tempo = Verhaeltnis); der Flug laeuft durchgehend, nur etwas schneller
AB, BLITZ, FLUG, WIEDER, LETZT = 288.90, 296.93, 298.05, 303.0, 313.56
# Im weissen Blitz des Abschusses wird die Zeit uebersprungen, in der die Blase nicht im Bild ist (BLITZ -> FLUG)
STUECKE = [(AB, BLITZ, BLITZ - AB), (FLUG, FLUG + .5, .5), (FLUG + .5, FLUG + 1.1, .48), (FLUG + 1.1, WIEDER, (WIEDER - FLUG - 1.1) / 1.5), (WIEDER, WIEDER + .6, .48), (WIEDER + .6, LETZT, LETZT - WIEDER - .6)]
WELTEN = [("Kristall", 24), ("Tiefsee", 24), ("Schnee", 24), ("Gewitter", 24), ("Void", 24), ("Start", 54)]
def lies_video(f, n=None, vf="null"):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "4", "-i", f, "-map", "0:v:0", "-vf", vf, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); i = 0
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
def spielzeit(v):
    """Videosekunde -> Spielzeit, beim Tempowechsel weich"""
    for i, (a, b, d) in enumerate(STUECKE):
        if v < d or i == len(STUECKE) - 1:
            x = v / d
            if i in (2, 4): r0, r1 = (1, 1.5) if i == 2 else (1.5, 1); r0, r1 = r0 * d / (b - a), r1 * d / (b - a); return a + (b - a) * (r0 * x + (r1 - r0) * x * x / 2) / ((r0 + r1) / 2)
            return a + (b - a) * x
        v -= d
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]
    # Ton zum Bild ausrichten: Helligkeitskurven vergleichen
    def hell(f): r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v:0", "-vf", "scale=16:28,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(-1, 28, 16, 3).astype(np.float32)
    zeit, quelle, kurve = [], [], []
    for i in range(1, 5):
        d = np.load(f"{q}/z{i}.npy"); t = d[1].copy()
        if i == 1: # Streifen war waehrend des Pustens verdeckt: Spielzeit aus der Aufnahmezeit (Tempo 0,25), Ende = Anfang von z2
            bild = hell(f"{q}/z1.mp4"); p = d[0] - d[0][0]; gut = np.where((t > 288) & (t < 290.2525))[0]; letzt = gut[np.where(np.diff(gut) > 1)[0][0]] if (np.diff(gut) > 1).any() else gut[-1]
            bew = np.abs(np.diff(bild, axis=0)).mean((1, 2, 3)); steht = int(np.where(bew > .35 * np.median(bew[-300:]))[0][-1]) + 1  # danach steht das Spiel (Pause)
            print('Druck bei', round(293.459 - (p[steht] - p[letzt]) * .25, 3), 'soll 290.252')
            for k in range(letzt + 1, len(t)): t[k] = min(293.459 - (p[steht] - p[k]) * .25, 293.459)
            t = np.where(np.arange(len(t)) > letzt, np.maximum(t, 290.2522), t); print("z1: Pusten ab Bild", letzt, "steht ab", steht, "von", len(t))
        zeit += list(t); quelle += [(i, k) for k in range(len(t))]
        kurve.append(hell(f"{q}/z{i}.mp4")[:len(t)])
    zeit = np.array(zeit); kurve = np.concatenate(kurve); zt = np.load(q + "/zton.npy"); tk = hell(q + "/zton.mp4"); tz = zt[0] - zt[0][0] + zt[1][0]
    gitter = np.arange(294.5, 312.5, 1 / 60); o1 = np.argsort(zeit, kind="stable"); soll = kurve[o1][np.clip(np.searchsorted(zeit[o1], gitter), 0, len(zeit) - 1)]
    best = min((np.abs(soll - tk[np.clip(np.searchsorted(tz, gitter - v), 0, len(tz) - 1)]).mean(), v) for v in np.arange(74.0, 74.7, .01)); print("Ton-Versatz", best)
    versatz = best[1] + zt[1][0] - zt[0][0]  # Aufnahmesekunde im Ton = Spielzeit - versatz
    n1 = round(sum(s[2] for s in STUECKE) * FPS); ges = n1 + sum(n for _, n in WELTEN); wahl, vor, fehler = [], -1, []
    for i in range(n1): # jedes Aufnahmebild hoechstens einmal, immer vorwaerts
        z = spielzeit(i / FPS); k = max(int(np.abs(zeit - z).argmin()), vor + 1); k = min(k, len(zeit) - 1); wahl.append(k); vor = k; fehler.append(abs(zeit[k] - z) * 1000)
    print("Bilder", n1, "+", ges - n1, "doppelt", n1 - len(set(wahl)), "Abweichung ms Mittel/Max", round(np.mean(fehler), 2), round(max(fehler), 2), "bei", round(spielzeit(int(np.argmax(fehler)) / FPS), 2), flush=True)
    vb = lambda z: next(i for i in range(n1) if spielzeit(i / FPS) >= z)
    GELB, WEISS, TUERKIS = (255, 214, 51), (255, 255, 255), (60, 240, 215); ph = vb(312.0)
    TEXTE = [(0, 84, "MY LUCK\nIS INSANE...", 1060, .22, GELB), (vb(303.5), vb(305.15), "WHAT'S INSIDE?", 1080, .25, GELB), (ph, n1, "ETERNAL", 560, .135, TUERKIS), (ph + 6, n1, "PHOENIX", 1000, .195, WEISS),
             (n1, ges, "BUBBLE SAFARI", 1080, .27, GELB), (n1, ges, "COMING\nSOON", 1160, .47, None)]
    ton = []
    for s, (a, b, d) in enumerate(STUECKE):
        laut = "1" if s == 0 else "8" if s < len(STUECKE) - 1 else "max(1,8-4.7*t)"  # Flugwind ist in der Aufnahme fast unhoerbar
        ende = s == len(STUECKE) - 1; b2 = b + (ges - n1) / FPS if ende else b; d2 = d + (b2 - b); a1, b1 = a - versatz, b2 - versatz; pad = max(0, -a1)
        ton.append(f"[1:a:0]atrim={max(a1, 0)}:{b1},asetpts=PTS-STARTPTS,atempo={(b2 - a) / d2:.5f},aresample=48000,aformat=channel_layouts=stereo,volume='{laut}':eval=frame,adelay={int(pad * 1000)}:all=1,asetpts=N/SR/TB,apad,atrim=0:{d2:.5f}" + (f",afade=t=out:st={d2 - 1.1}:d=1.1" if ende else "") + f"[t{s}]")
    ton = ";".join(ton) + ";" + "".join(f"[t{s}]" for s in range(len(STUECKE))) + f"concat=n={len(STUECKE)}:v=0:a=1[haupt];[1:a:0]atrim={BLITZ - versatz}:{FLUG - versatz},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st=0.1:d=1.0,adelay={int((BLITZ - AB) * 1000)}:all=1,asetpts=N/SR/TB,apad,atrim=0:{ges / FPS}[knall];[haupt][knall]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[a]"
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-i", q + "/zton.mp4", "-filter_complex", ton, "-map", "0:v", "-map", "[a]", "-t", str(ges / FPS),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "18", "-maxrate", f"{int(28.4 * 8000 / (ges / FPS)) - 200}k", "-bufsize", "16000k", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    def bilder():
        for i in range(1, 5):
            br = [quelle[k][1] for k in wahl if quelle[k][0] == i]
            if not br: continue
            j = 0
            for k, b in enumerate(lies_video(f"{q}/z{i}.mp4", None, f"trim=start_frame={br[0]}:end_frame={br[-1] + 1},crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
                if j < len(br) and k == br[j] - br[0]: yield b; j += 1
            assert j == len(br), (i, j, len(br))
        for n, m in WELTEN: yield from lies_video(f"{q}/glatt/{n}.mp4", m)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    film = fuell(); schnitte = [n1 + sum(n for _, n in WELTEN[:i]) for i in range(len(WELTEN))]; nr = 0
    for b in bilder():
        stoss = [nr - s for s in schnitte if 0 <= nr - s < 24]
        if stoss:
            z = 1 + .06 * np.exp(-stoss[-1] / 6); w, h = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
        bs = nr - round((BLITZ - AB) * FPS)  # weisser Blitz ueber dem Schnitt
        if -6 <= bs < 40:
            x = (bs + 6) / 6 if bs < 0 else 1 if bs < 3 else float(np.exp(-(bs - 3) / 7)); b = (b * (1 - x) + 255 * x).astype(np.uint8)
        bild = b.copy()
        for von, bis, text, breite, y, farbe in TEXTE:
            if not von <= nr < bis: continue
            a = nr - von; g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0
            o, u, ms, mr, sch = masken(font, text, breite, y, g, farbe is None)
            f = np.minimum(next(film)[o:u].astype(np.float32) * .95, 255) if farbe is None else np.array(farbe, np.float32)
            x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + (np.float32(255) if farbe is None else np.array((28, 18, 52), np.float32)) * mr
            bild[o:u] = (x * (1 - ms) + f * ms).astype(np.uint8)
        aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); aus.wait(); print("fertig", nr, "Bilder", nr / FPS, "s")
