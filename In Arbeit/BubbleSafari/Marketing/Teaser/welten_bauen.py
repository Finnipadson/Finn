"""TikTok-Video "Which world would you visit first?" (1440x2560, 60 echte Bilder/s): eine Kamerafahrt ohne Schnitt durch alle 12 Welten im Takt der Musik, danach alle 12 als Kacheln mit Nummer, "SATURDAY ON ROBLOX".
Aufruf: python welten_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4>   (startet sich selbst viermal gleichzeitig, je Teil etwa 1 min, und setzt die Teile ohne Neuberechnung zusammen)
Aufnahmen/welten/w1-w6.mp4/.npy = die Fahrt in achtfacher Zeitlupe (Aufnahme-Rezept: zeitlupe/weltenflug.lua). Beim Rasen werden alle Aufnahmebilder eines Videobildes gemischt = echte Bewegungsunschaerfe."""
import os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image
from insane_bauen import B, H, FPS, masken
from selten_bauen import lese
from musik import musik
T0 = 87.05618 # Spielzeit beim Start der Fahrt
RAST, TAKT = .42, 60 / 140 * 4
GLEIT = [1.9] + [1.05] * 10 + [1.6]; AB = [sum(GLEIT[:i]) + RAST * i for i in range(12)] # Spielzeit: Ankunft je Welt
AN = [0] + [TAKT * (i + .5) for i in range(1, 12)]; ENDE = TAKT * 12.5; GES = round((ENDE + 2 * TAKT + .4) * FPS) # Videozeit: Ankunft auf der Eins
NAMEN = ["FLOWER\nMEADOW", "MUSHROOM\nFOREST", "SWAMP", "DESERT\nOASIS", "SNOWY\nPEAKS", "CRYSTAL\nCAVE", "VOLCANO", "SPOOKY\nFOREST", "STORM\nMOUNTAINS", "DEEP SEA", "RUINED\nTEMPLE", "VOID"]
BREIT = [760, 960, 680, 720, 700, 800, 860, 740, 1040, 880, 780, 560]
def spielzeit(v): # Videosekunde -> (Spielzeit, rast)
    i = max(j for j in range(12) if v >= AN[j] - 1e-9)
    ruhe = (AN[i + 1] - RAST if i < 11 else ENDE) - AN[i]
    return (AB[i] + (v - AN[i]) * GLEIT[i] / ruhe, False) if v < AN[i] + ruhe else (AB[i] + GLEIT[i] + v - AN[i] - ruhe, True)
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; teil = int(sys.argv[4]) if len(sys.argv) > 4 else None; w = q + "/welten/"
    zeiten = [np.load(f"{w}w{i}.npy")[1] - T0 for i in range(1, 7)]; alle = np.concatenate(zeiten); start = np.cumsum([0] + [len(z) for z in zeiten])
    def folge(a, b, br, h, vf): # Aufnahmebilder a..b ueber Dateigrenzen
        for d in range(6):
            x, y = max(a, start[d]), min(b, start[d + 1])
            if x < y: yield from lese(f"{w}w{d + 1}.mp4", x - start[d], y - x, br, h, vf + ",setpts=N/30/TB")
    ne = round(ENDE * FPS); plan = []; vor = int(np.searchsorted(alle, 0))
    for i in range(ne):
        t, rast = spielzeit(i / FPS)
        k = max(int(np.abs(alle - t).argmin()), vor + 1); assert abs(alle[k] - t) < .02, (i, t, alle[k])
        k2 = max(int(np.searchsorted(alle, t + 1 / FPS)), k + 1) if rast else k + 1
        plan.append((k, k2)); vor = k2 - 1
    GRENZEN = [0, round(ne / 3), round(ne * 2 / 3), ne, GES]
    if teil is None:
        # Ton: eigene Musik (140 BPM), Rauschen beim Rasen, Plopp zu jedem Namen
        tmp = tempfile.mkdtemp(); musik(tmp + "/m.wav", GES, [round(a * FPS) for a in AN[1:]], FPS, TAKT / 4, 2, ENDE + TAKT)
        def lade(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "44100", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        ton = lade(tmp + "/m.wav") * .8; ui = "../../UI/szenen/"
        def dazu(t, f, laut):
            x = lade(ui + f); i = max(int(t * 44100), 0); n = min(len(x), len(ton) - i); ton[i:i + n] += x[:n] * laut
        wusch = lade(ui + "zeit/vorbei.wav"); spitze = float(np.argmax(np.convolve(np.abs(wusch).mean(1), np.ones(2205), "same"))) / 44100
        for a in AN[1:]: dazu(a - RAST / 2 - spitze, "zeit/vorbei.wav", .55)
        dazu(ENDE, "zeit/glanz.wav", .35); dazu(ENDE + TAKT, "kueken/tadaa.wav", .3)
        ton = np.tanh(ton * 1.05); ton *= .75 / np.abs(ton).max()
        with wave.open(tmp + "/t.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(44100); f.writeframes((ton * 32767).astype("<i2").tobytes())
        lauf = [subprocess.Popen([sys.executable, __file__, q, font, f"{tmp}/{i}.mp4", str(i)]) for i in range(4)]
        assert not any([p.wait() for p in lauf])
        open(tmp + "/l.txt", "w").write("".join(f"file '{i}.mp4'\n" for i in range(4)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", tmp + "/l.txt", "-i", tmp + "/t.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(GES / FPS), "-movflags", "+faststart", ziel], check=True)
        print("fertig", GES, "Bilder", GES / FPS, "s"); sys.exit()
    if teil is not None and teil < 3: plan = plan[GRENZEN[teil]:GRENZEN[teil + 1]]
    def fahrt():
        p, summe = 0, None
        for k, bild in enumerate(folge(plan[0][0], plan[-1][1], B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=bilinear"), plan[0][0]):
            a, b = plan[p]
            if k < a: continue
            if b - a == 1: yield bild; p += 1
            else:
                summe = bild.astype(np.uint16) if k == a else summe + bild
                if k == b - 1: yield (summe // (b - a)).astype(np.uint8); p += 1
            if p == len(plan): return
    KB, KH, nk = 480, 640, GES - ne
    def kacheln():
        r = []
        for i in range(12): # letzter Teil des Gleitens (ohne den Farbblitz am Tor), in Zeitlupe
            e = int(np.searchsorted(alle, AB[i] + GLEIT[i])); n = min(nk, e - int(np.searchsorted(alle, AB[i] + .1)))
            r.append(list(folge(e - n, e, KB, KH, f"crop=1536:2048:0:330,scale={KB}:{KH}:flags=area")))
        print("Kacheln", [len(x) for x in r], flush=True)
        for j in range(nk):
            bild = np.empty((H, B, 3), np.uint8)
            for i, x in enumerate(r): # Anfang und Ende weich, reicht das Material nicht, laeuft es rueckwaerts weiter
                l = len(x) - 1; m = j % (2 * l); z, s = divmod(i, 3); bild[z * KH:(z + 1) * KH, s * KB:(s + 1) * KB] = x[m if m <= l else 2 * l - m]
            for s in (1, 2): bild[:, s * KB - 4:s * KB + 4] = 255
            for z in (1, 2, 3): bild[z * KH - 4:z * KH + 4] = 255
            yield bild
    GELB, WEISS = (255, 214, 51), (255, 255, 255); an = [round(a * FPS) for a in AN] + [ne]; we = round((ENDE + TAKT) * FPS)
    TEXTE = [(-30, an[1] - 14, "WHICH WORLD WOULD\nYOU VISIT FIRST?", 1240, .40, GELB)]
    for i in range(12):
        von = an[i] - 6 if i else 40; bis = an[i + 1] - (20 if i < 11 else 0); zwei = "\n" in NAMEN[i]
        TEXTE += [(von, bis, f"{i + 1}/12", 210 if i < 9 else 260, .107, GELB), (von + 3, bis, NAMEN[i], BREIT[i], .215 if zwei else .182, WEISS)]
        TEXTE.append((ne + 2 * i, we, str(i + 1), 100 if i < 9 else 170, (i // 3 * KH + (500 if i // 3 == 2 else 115)) / H, GELB, (i % 3 - 1) * KB))
    TEXTE += [(ne + 20, we, "COMMENT\nYOUR NUMBER", 1200, .5, WEISS), (we, GES, "BUBBLE SAFARI", 1080, .36, GELB), (we, GES, "SATURDAY", 1220, .48, WEISS), (we + 10, GES, "ON ROBLOX", 1000, .585, GELB)]
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-",
        "-c:v", "libx264", "-threads", "4", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-vf", "unsharp=5:5:0.4,scale=out_color_matrix=bt709", "-video_track_timescale", "15360", ziel], stdin=subprocess.PIPE)
    nr = GRENZEN[teil]
    for b in (fahrt() if teil < 3 else kacheln()):
        d = min((nr - x for x in (ne, we) if nr >= x), default=99)
        if d < 24:
            z = 1 + .06 * np.exp(-d / 6); x, y = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - x) / 2, (H - y) / 2, (B + x) / 2, (H + y) / 2)))
        bild = (b * .42).astype(np.uint8) if nr >= we else b.copy()
        if ne <= nr < ne + 8: bild = (bild + (255 - bild) * (.7 * np.exp(-(nr - ne) / 2.5))).astype(np.uint8)
        for von, bis, text, breite, y, farbe, *dx in TEXTE:
            if not von <= nr < bis: continue
            a = nr - von; g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0
            if bis - nr <= 5 and bis not in (GES, ne, we): g *= (bis - nr) / 6
            o, u, ms, mr, sch = masken(font, text, breite, y, g, False)
            if dx: ms, mr, sch = (np.roll(m, dx[0], 1) for m in (ms, mr, sch))
            x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + np.array((28, 18, 52), np.float32) * mr
            bild[o:u] = (x * (1 - ms) + np.array(farbe, np.float32) * ms).astype(np.uint8)
        aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); aus.wait(); assert nr == GRENZEN[teil + 1], (teil, nr)
