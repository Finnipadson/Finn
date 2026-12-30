"""TikTok-Video "Out now" (1440x2560, 60 echte Bilder/s): alle 90 Tiere brechen aus und rennen durch sechs Welten, "GO CATCH THEM", OUT NOW. Alles im Takt (140 BPM), Technik wie morgen_bauen.py.
Aufruf: python start_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>   (startet sich selbst dreimal gleichzeitig und setzt die Teile zusammen)
Aufnahmen/herde = die rennende Herde (Rezept: zeitlupe/herde.lua), z1-z6 = Wurf aus insane_bauen.py."""
import subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import lese, T0
from musik import musik
SCHLAG = 60 / 140; TAKT = 4 * SCHLAG
QUELLE = {"wurf": ([f"z{i}" for i in range(1, 7)], 0), "kommt": (["herde/h1"], 113.98295), "pilz": (["herde/h2"], 118.8867), "oben": (["herde/h2"], 120.0439), "schnee": (["herde/h2"], 121.19701),
          "kristall": (["herde/h3"], 122.35065), "vulkan": (["herde/h3"], 123.50767), "void": (["herde/h3"], 124.6604), "ende": (["herde/h4"], 125.81775)}
# Quelle, Spielzeit von, bis, Schlaege; schneller als die Aufnahme dicht ist = mehrere Bilder gemischt (Bewegungsunschaerfe)
STUECKE = [("kommt", .8, 3.8, 8)] + [(n, .22, 1.08, 2) for n in ("pilz", "schnee", "oben", "kristall", "vulkan", "void")] + [("wurf", 123.7, 126.72, 4), ("ende", .15, 4.4, 10)]
anf = [round(sum(s[3] for s in STUECKE[:i]) * SCHLAG * FPS) for i in range(len(STUECKE) + 1)]; GES = anf[-1]; TEILE = [range(0, 3), range(3, 8), range(8, 9)]
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]
    if len(sys.argv) < 5:
        tmp = tempfile.mkdtemp(); sek = [a / FPS for a in anf]
        musik(tmp + "/m.wav", GES, [], FPS, SCHLAG, 0, sek[8] + TAKT)
        def lade(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "44100", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        ton = lade(tmp + "/m.wav") * .75; ui = "../../UI/szenen/"
        def dazu(t, f, laut):
            x = lade(f if f.startswith(q) else ui + f); i = max(int(t * 44100), 0); n = min(len(x), len(ton) - i); ton[i:i + n] += x[:n] * laut
        w = lade(ui + "zeit/vorbei.wav"); sp = float(np.argmax(np.convolve(np.abs(w).mean(1), np.ones(2205), "same"))) / 44100
        for t in sek[1:9]: dazu(t - sp, "zeit/vorbei.wav", .45)
        dazu(0, "goetter/grollen.wav", .5); dazu(1.7, "goetter/grollen.wav", .7); dazu(sek[1], "meteor/einschlag.wav", .45); dazu(sek[8] - .35, q + "/knall.wav", .8); dazu(sek[8], "meteor/einschlag.wav", .5); dazu(sek[8] + .05, "kueken/tadaa.wav", .35)
        for i in range(7): dazu(1.9 + i * .22, "kueken/plopp.wav", .15 + i * .05)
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
    GELB, WEISS, TUERKIS, ROSA = (255, 214, 51), (255, 255, 255), (60, 240, 215), (255, 140, 205); e = anf[8]
    TEXTE = [(-30, anf[1], "SOMEONE LEFT\nTHE GATE OPEN...", 1220, .17, GELB), (anf[1], anf[3], "90 PETS", 1080, .18, TUERKIS), (anf[3], anf[5], "12 WORLDS", 1220, .18, GELB), (anf[5], anf[7], "1 BUBBLE", 1080, .18, ROSA), (anf[7], anf[8], "GO CATCH\nTHEM!", 1060, .19, WEISS)]
    TEXTE += [(e + 14, GES, "BUBBLE SAFARI", 960, .085, GELB), (e, GES, "OUT NOW", 1300, .19, None), (e + 26, GES, "PLAY IT ON ROBLOX", 1080, .285, WEISS)]
    teil = TEILE[int(sys.argv[4])]; film, nr = fuell(), anf[teil[0]]
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-threads", "5", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-video_track_timescale", "15360", ziel], stdin=subprocess.PIPE)
    for i in teil:
        for b in stueck(i):
            d = nr - anf[i]
            if i >= 1 and d < 24:
                z = 1 + .06 * np.exp(-d / 6); x, y = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - x) / 2, (H - y) / 2, (B + x) / 2, (H + y) / 2)))
            bild = b.copy()
            if i in (1, 8) and d < 10: bild = (bild + (255 - bild) * (.8 * np.exp(-d / 3))).astype(np.uint8)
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
