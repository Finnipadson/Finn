"""TikTok-Video "Tomorrow" (1440x2560, 60 echte Bilder/s): Hase -> alle 90 Tiere, BLOW / FLY / CATCH / COLLECT, acht schnelle Schnitte, TOMORROW. Alles im Takt (140 BPM).
Aufruf: python morgen_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>   (startet sich selbst dreimal gleichzeitig und setzt die Teile zusammen)
Aufnahmen/parade = alle Tiere auf der Blumenwiese (Rezept: zeitlupe/parade.lua), sonst dieselben Zeitlupen-Aufnahmen wie in insane_, selten_ und welten_bauen.py."""
import subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import lese, T0
from musik import musik
SCHLAG = 60 / 140; TAKT = 4 * SCHLAG
QUELLE = {"wurf": ([f"z{i}" for i in range(1, 7)], 0), "welten": ([f"welten/w{i}" for i in range(1, 7)], 87.05618), "zoom": (["parade/zoom"], 51.73486), "seit": (["parade/seit"], 56.93739), "halt": (["parade/halt"], 59.56282)}
QUELLE |= {n: ([f"selten/{n}{i}" for i in (1, 2, 3)], T0[n]) for n in T0}
# Quelle, Spielzeit von, bis, Schlaege; schneller als die Aufnahme dicht ist = mehrere Bilder gemischt (Bewegungsunschaerfe)
STUECKE = [("zoom", .02, .95, 4), ("zoom", .95, 4.4, 8), ("wurf", 123.95, 127.05, 4), ("welten", 6.95, 11.25, 4), ("wurf", 149.4, 151.1, 4), ("seit", .15, 2.2, 4),
           ("wurf", 142.7, 143.2, 1), ("gott", 12.4, 12.83, 1), ("welten", 16.7, 17.4, 1), ("zeit", 13.6, 14.03, 1), ("wurf", 145.6, 146.1, 1), ("dim", 14.1, 14.53, 1), ("welten", 13.75, 14.45, 1), ("wurf", 151.9, 152.33, 1), ("halt", .2, 4.6, 8.93)]
anf = [round(sum(s[3] for s in STUECKE[:i]) * SCHLAG * FPS) for i in range(len(STUECKE) + 1)]; GES = anf[-1]; TEILE = [range(0, 2), range(2, 6), range(6, len(STUECKE))]
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]
    if len(sys.argv) < 5:
        tmp = tempfile.mkdtemp(); sek = [a / FPS for a in anf]
        musik(tmp + "/m.wav", GES, [], FPS, SCHLAG, 0, 11 * TAKT - TAKT)
        def lade(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "44100", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        ton = lade(tmp + "/m.wav") * .75; ui = "../../UI/szenen/"
        def dazu(t, f, laut):
            x = lade(f if f.startswith(q) else ui + f); i = max(int(t * 44100), 0); n = min(len(x), len(ton) - i); ton[i:i + n] += x[:n] * laut
        w = lade(ui + "zeit/vorbei.wav"); sp = float(np.argmax(np.convolve(np.abs(w).mean(1), np.ones(2205), "same"))) / 44100
        for t in [sek[1] + .75, sek[2]] + [sek[3] + (x - 6.95) / 4.3 * TAKT for x in (7.99, 9.46, 10.93)] + sek[6:15]: dazu(t - sp, "zeit/vorbei.wav", .45)
        dazu(sek[3] - .35, q + "/knall.wav", .8); dazu(sek[3] - .25, "meteor/einschlag.wav", .45); dazu(sek[4] + .45, "zeit/glanz.wav", .4); dazu(sek[10], "meteor/einschlag.wav", .4); dazu(sek[14], "meteor/einschlag.wav", .5); dazu(sek[14] + .05, "kueken/tadaa.wav", .35)
        for t in (sek[0] + .25, sek[1] + 1.45, sek[5], sek[5] + SCHLAG, sek[5] + 2 * SCHLAG): dazu(t, "kueken/plopp.wav", .5)
        ton = np.tanh(ton * 1.05); ton *= .75 / np.abs(ton).max(); e = 13230; ton[-e:] *= np.linspace(1, 0, e)[:, None]
        with wave.open(tmp + "/t.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(44100); f.writeframes((ton * 32767).astype("<i2").tobytes())
        lauf = [subprocess.Popen([sys.executable, __file__, q, font, f"{tmp}/{i}.mp4", str(i)]) for i in range(3)]; assert not any([p.wait() for p in lauf])
        open(tmp + "/l.txt", "w").write("".join(f"file '{i}.mp4'\n" for i in range(3)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", tmp + "/l.txt", "-i", tmp + "/t.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(GES / FPS), "-movflags", "+faststart", ziel], check=True)
        print("fertig", GES, "Bilder", GES / FPS, "s", "Schnitte", [round(s, 2) for s in sek]); sys.exit()
    def stueck(i):
        n, von, bis, _ = STUECKE[i]; m = anf[i + 1] - anf[i]; dateien, t0 = QUELLE[n]; je = (bis - von) / m
        zeiten = []
        for d in dateien:
            t = np.load(f"{q}/{d}.npy")[1] - t0; g = np.abs(t - np.array([np.median(t[max(k - 2, 0):k + 3]) for k in range(len(t))])) < .05; t[~g] = -1e6; zeiten.append(t)
        alle = np.concatenate(zeiten); start = np.cumsum([0] + [len(z) for z in zeiten]); plan, vor = [], -1
        for k in range(m):
            t = von + k * je; a = max(int(np.abs(alle - t).argmin()), vor + 1); assert abs(alle[a] - t) < .03, (i, n, t, alle[a])
            b = max(a + 1, int(np.abs(alle - t - je).argmin())) if je > .03 else a + 1; plan.append((a, b)); vor = b - 1
        p, summe = 0, None
        for d in range(len(dateien)):
            x, y = max(plan[0][0], start[d]), min(plan[-1][1], start[d + 1])
            if x >= y: continue
            for k, bild in enumerate(lese(f"{q}/{dateien[d]}.mp4", x - start[d], y - x, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos,setpts=N/30/TB"), x):
                if p == m: break
                a, b = plan[p]
                if k < a: continue
                if b - a == 1: yield bild; p += 1; continue
                summe = bild.astype(np.uint16) if k == a else summe + bild
                if k == b - 1: yield (summe // (b - a)).astype(np.uint8); p += 1
        assert p == m, (i, n, p, m)
    def fuell():
        while True:
            for n in ("Vulkan", "Tiefsee", "Void", "Wueste"): yield from lies_video(f"{q}/glatt/{n}.mp4", 45)
    GELB, WEISS, TUERKIS, ROSA = (255, 214, 51), (255, 255, 255), (60, 240, 215), (255, 140, 205); e = anf[14]
    TEXTE = [(-30, anf[1] + 25, "THIS BUNNY IS\nWAITING FOR YOU", 1240, .16, GELB), (anf[1] + 84, anf[2], "AND SO ARE\n89 OTHERS", 1080, .16, WEISS)]
    TEXTE += [(anf[2 + i], anf[3 + i], w, b, .19, f) for i, (w, b, f) in enumerate([("BLOW", 860, TUERKIS), ("FLY", 660, WEISS), ("CATCH", 1000, GELB), ("COLLECT", 1200, ROSA)])]
    TEXTE += [(e + 14, GES, "BUBBLE SAFARI", 940, .1, GELB), (e, GES, "TOMORROW", 1330, .19, None), (e + 26, GES, "ON ROBLOX", 820, .275, WEISS)]
    teil = TEILE[int(sys.argv[4])]; film, nr = fuell(), anf[teil[0]]
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-threads", "5", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-video_track_timescale", "15360", ziel], stdin=subprocess.PIPE)
    for i in teil:
        for b in stueck(i):
            d = nr - anf[i]
            if i >= 2 and d < 24:
                z = 1 + .06 * np.exp(-d / 6); x, y = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - x) / 2, (H - y) / 2, (B + x) / 2, (H + y) / 2)))
            bild = b.copy()
            if i == 14 and d < 10: bild = (bild + (255 - bild) * (.8 * np.exp(-d / 3))).astype(np.uint8)
            for von, bis, text, breite, y, farbe in TEXTE:
                if not von <= nr < bis: continue
                a = nr - von; g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0
                if von < 0 and bis - nr <= 5: g *= (bis - nr) / 6
                o, u, ms, mr, sch = masken(font, text, breite, y, g, farbe is None)
                f = np.minimum(next(film)[o:u].astype(np.float32) * .95, 255) if farbe is None else np.array(farbe, np.float32)
                x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + (np.float32(255) if farbe is None else np.array((28, 18, 52), np.float32)) * mr
                bild[o:u] = (x * (1 - ms) + f * ms).astype(np.uint8)
            aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); assert not aus.wait() and nr == anf[teil[-1] + 1]
