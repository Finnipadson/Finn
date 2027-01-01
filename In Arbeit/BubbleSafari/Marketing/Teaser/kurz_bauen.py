"""Fuenf kurze TikTok-Videos aus denselben Bausteinen (1440x2560, 60 echte Bilder/s, eigene Musik 120 BPM, Ende "COMING SOON" + Folgen).
Aufruf: python kurz_bauen.py <rarest2|antwort2|schatten|zahlen|machart> Aufnahmen <FredokaOne.ttf> <ziel.mp4> [Follower] [Spieler]
Aufnahmen/prompt: donner/nashorn/krake.mp4 (vorn 1,8 s, kreis 2,5 s), s_*.mp4 (schwarz, ab 2,8 s in Farbe), alle in Zeitlupe (0,25); Startzeiten stehen in T0.
Aufnahmen/machart (zeitlupe/machart.lua): bau1/bau2 = leere Platte -> Wiese -> Laeden, tiere = ein Hase -> 90 Tiere, o01-o12.png = jede Welt senkrecht von oben."""
import os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import lese
from musik import musik
T0 = {"donner_vorn": 215.13743, "donner_kreis": 218.15410, "nashorn_vorn": 221.85914, "nashorn_kreis": 224.86547, "krake_vorn": 228.57036, "krake_kreis": 231.58600,
      "behemoth_vorn": 208.41470, "behemoth_kreis": 211.43230, "raptor_vorn": 201.68813, "raptor_kreis": 204.71073, "s_skorpion": 235.29565, "s_pfau": 240.89530, "s_motte": 246.49957, "s_rochen": 252.10428}
GELB, WEISS, TUERKIS, LILA, ROT, GRUEN, PINK = (255, 214, 51), (255, 255, 255), (60, 240, 215), (205, 160, 255), (255, 84, 84), (120, 255, 150), (255, 140, 220)
if __name__ == "__main__":
    art, q, font, ziel, *zahl = sys.argv[1:]; teile, TEXTE, TON, BLITZ, UHR = [], [], [], [], []; nr = 0
    def holen(name, von, n, tempo=1., b=B, h=H, vf=f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos"):
        datei = f"{q}/prompt/{name if name.startswith('s_') else name.split('_')[0]}"; t = np.load(datei + ".npy")[1] - T0[name]; w, vor = [], -1
        for i in range(n):
            z = von + i / FPS * tempo; k = max(int(np.abs(t - z).argmin()), vor + 1); assert abs(t[k] - z) < .02, (name, i, z, t[k]); w.append(k); vor = k
        j = 0
        for i, bild in enumerate(lese(datei + ".mp4", w[0], w[-1] - w[0] + 1, b, h, vf)):
            if j < n and i == w[j] - w[0]: yield bild; j += 1
        assert j == n, (name, j, n)
    HB, LUECKE = 848, 8
    def drei(tiere, von, n, tempo):  # drei Tiere uebereinander, alle in Bewegung
        r = []
        for t, (br, y) in tiere: h = round(br * HB / B); r.append(holen(t, von, n, tempo, B, HB, f"crop={br}:{h}:{(1536 - br) // 2}:{max(0, int(2730 * y - h / 2))},scale={B}:{HB}:flags=lanczos"))
        for x in zip(*r):
            bild = np.full((H, B, 3), 255, np.uint8)
            for i, a in enumerate(x): bild[i * (HB + LUECKE):i * (HB + LUECKE) + HB] = a
            yield bild
    def dunkel(g, n):  # fast schwarz, wird kurz vor dem Blitz etwas heller
        for i, b in enumerate(g): yield (b.astype(np.float32) * (.1 + .16 * (i / n) ** 2)).astype(np.uint8)
    def welt(n, m, ab=0):
        for i, b in enumerate(lies_video(f"{q}/glatt/{n}.mp4", ab + m)):
            if i >= ab: yield b
    def dazu(gen, n):
        global nr
        teile.append((gen, n)); nr += n; return nr - n
    def text(ab, bis, t, breite, y, farbe=WEISS, dx=0): TEXTE.append((ab, bis, t, breite, y, farbe, dx))
    def ton(bild, datei, laut=.5, spitze=True): TON.append((bild / FPS, datei, laut, spitze))
    def ende(welten, zeile="FOLLOW SO YOU\nDON'T MISS IT", lang=110, letzt="Start"):
        a = nr
        for w in welten: ton(dazu(welt(w, 30), 30), "zeit/vorbei.wav", .3)
        dazu(welt(letzt, lang), lang); ton(a, "kueken/tadaa.wav", .4, False)
        text(a, 10 ** 6, "BUBBLE SAFARI", 1080, .2, GELB); text(a, 10 ** 6, "COMING FRIDAY", 1300, .31, None); text(a + 8, 10 ** 6, "JANUARY 8 ON ROBLOX", 1180, .405); text(a + 22, 10 ** 6, zeile, 1160, .57, GELB); return a
    REIHE = [("donner_vorn", (1536, .37)), ("nashorn_vorn", (1536, .36)), ("krake_vorn", (1536, .44))]; NFARBE = (TUERKIS, LILA, GELB)
    def ziffern(ab, bis, versatz=10):
        for i in range(3): text(ab + versatz * i, bis, str(i + 1), 120, i * (HB + LUECKE) / H + .24 * HB / H + (.06 if i == 0 else 0), NFARBE[i], -510)
    if art == "rarest2":
        for i, (t, ab) in enumerate((("krake_vorn", .9), ("donner_vorn", .5), ("nashorn_vorn", .02))): ton(dazu(holen(t, ab, 42), 42), "meteor/stampf.wav", .5)
        ton(0, "kueken/knurr.wav", .6, False); text(-30, nr, "ONLY ONE OF\nTHESE IS DIVINE", 1180, .105, GELB)
        for i, t in enumerate(("donner", "nashorn", "krake")):
            a = dazu(holen(t + "_kreis", .03, 138), 138); text(a, nr, str(i + 1), 190, .17, NFARBE[i]); ton(a, "zeit/vorbei.wav", .45); ton(a + 6, ("goetter/donner.wav", "meteor/stampf.wav", "zeit/unterwasser.wav")[i], .35)
        a = dazu(drei(REIHE, .02, 190, .52), 190); ziffern(a, nr); text(a + 34, nr, "COMMENT 1, 2 OR 3", 1180, (2 * HB + LUECKE * 1.5) / H); ton(a, "meteor/einschlag.wav", .5)
        ende(("Gewitter", "Tiefsee", "Kristall"), "FOLLOW FOR\nTHE ANSWER", letzt="Ruinen")
    elif art == "antwort2":
        a = dazu(drei(REIHE, .02, 102, .75), 102); ziffern(-30, nr, 0); text(-30, nr, "ONLY 1 IS DIVINE...", 1240, (HB + LUECKE / 2) / H, GELB); ton(0, "meteor/stampf.wav", .5)
        for t, z, n, s, f, br in (("nashorn", "NOT 2", "OBSIDIAN RHINO", "SECRET", LILA, 1120), ("donner", "NOT 1", "THUNDER DRAGON", "ETERNAL", TUERKIS, 1160)):
            a = dazu(holen(t + "_kreis", .03, 138), 138); text(a, nr, z, 640, .1, ROT); text(a + 14, nr, n, br, .165); text(a + 26, nr, s, 540, .22, f); ton(a, "meteor/einschlag.wav", .5)
        a = dazu(dunkel(holen("krake_vorn", .2, 140, .58), 140), 140); text(a + 6, nr, "THE RAREST ONE IS...", 1240, .14); ton(a, "zeit/vorbei.wav", .4)
        for k in range(4): ton(a + 10 + 30 * k, "goetter/herz.wav", .55 + .1 * k)
        a = dazu(holen("krake_kreis", .0, 146), 146); BLITZ.append(a); text(a + 2, nr, "NUMBER 3!", 1000, .1, GELB); text(a + 34, nr, "KRAKEN", 760, .175); text(a + 46, nr, "DIVINE", 560, .24, GELB); ton(a, "goetter/einschlag.wav", .7); ton(a, "goetter/chor.wav", .45, False)
        a = dazu(holen("krake_vorn", 1.0, 42), 42); text(a, nr, "DID YOU\nGET IT RIGHT?", 1100, .13, GELB); ton(a, "kueken/knurr.wav", .6, False)
        ende(("Wueste", "Vulkan", "Gewitter"), letzt="Schnee")
    elif art == "schatten":
        for i, (t, stufe, n, s, f, sf, br) in enumerate((("s_skorpion", "EASY", "ARMORED SCORPION", "MYTHIC", PINK, GRUEN, 1240), ("s_motte", "MEDIUM", "CRYSTAL MOTH", "SECRET", LILA, GELB, 1080), ("s_pfau", "HARD", "ROSE PEACOCK", "EPIC", LILA, ROT, 1100))):
            a = dazu(holen(t, 0 if i else .25, 168 if i else 153), 168 if i else 153); e = nr; dazu(holen(t, 2.825, 82), 82)
            if i == 0: text(-30, e, "GUESS THE PET\nBY ITS SHADOW", 1240, .13, GELB); text(a, e, stufe, 380, .8, sf)
            else: text(a, e, stufe, 560, .12, sf)
            UHR.append((a, e)); BLITZ.append(e); text(e, nr, n, br, .12); text(e + 12, nr, s, 460, .185, f); ton(a, "zeit/vorbei.wav", .4); ton(e, "kueken/tadaa.wav", .45, False)
            for k in range(3): ton(e - 30 * (3 - k), "zeit/tick.wav", .9)
        a = dazu(holen("s_rochen", 1.3, 172, .5), 172); text(a, nr, "NOBODY GETS\nTHIS ONE", 1160, .14, ROT); text(a + 44, nr, "COMMENT YOUR GUESS", 1260, .79); ton(a, "meteor/einschlag.wav", .55)
        ende(("Gruselwald", "Wueste", "Void"), "FOLLOW FOR\nTHE ANSWER", letzt="Kristall")
    elif art == "zahlen":
        foll, spieler = (zahl + ["3", "0"])[:2] if zahl else ("3", "0")
        a = dazu(holen("behemoth_kreis", .9, 90), 90); text(-30, nr, f"{foll} FOLLOWERS.", 1180, .1, WEISS); text(18, nr, f"{spieler} PLAYERS.", 940, .165, ROT); text(36, nr, "1 GAME.", 700, .23, GELB); ton(0, "meteor/stampf.wav", .5); ton(18, "meteor/stampf.wav", .5); ton(36, "meteor/einschlag.wav", .55)
        a = dazu(holen("raptor_kreis", .03, 90), 90); text(a, nr, "I BUILT IT\nANYWAY", 1040, .13, GELB); ton(a, "zeit/vorbei.wav", .45)
        a = nr
        for w in ("Wiese", "Pilzwald", "Sumpf", "Wueste", "Schnee", "Kristall", "Vulkan", "Gruselwald", "Gewitter", "Tiefsee", "Ruinen", "Void"):
            k = (nr - a) // 15; x = dazu(welt(w, 15, 20), 15); text(x, nr, str(k + 1), 260 if k < 9 else 420, .15, GELB); ton(x, "zeit/vorbei.wav", .3)
        text(a, a + 15, "WORLD", 760, .245); text(a + 15, nr, "WORLDS", 900, .245)
        pz = np.load(f"{q}/parade/halt.npy")[1] - 59.56282
        def halt(n, von):
            w, vor = [], -1
            for i in range(n): k = max(int(np.abs(pz - von - i / FPS).argmin()), vor + 1); w.append(k); vor = k
            j = 0
            for i, b in enumerate(lese(f"{q}/parade/halt.mp4", w[0], w[-1] - w[0] + 1, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
                if j < n and i == w[j] - w[0]: yield b; j += 1
        a = dazu(halt(120, .2), 120); text(a, nr, "90 PETS", 980, .13, GELB); text(a + 20, nr, "ALL BUILT FROM BLOCKS", 1240, .2); ton(a, "meteor/einschlag.wav", .5)
        a = dazu(holen("donner_kreis", .03, 90), 90); text(a, nr, "30,000 LINES\nOF CODE", 1160, .13, GELB); ton(a, "goetter/donner.wav", .4)
        a = dazu(holen("krake_kreis", .03, 90), 90); text(a, nr, "6 WEEKS\nOF WORK", 1000, .13, GELB); ton(a, "zeit/vorbei.wav", .45)
        a = dazu(welt("Start", 120), 120); text(a, nr, "AND NOBODY\nHAS PLAYED IT YET", 1260, .235); ton(a, "zeit/stille.wav", .5)
        ende(("Vulkan", "Kristall", "Void"), "WILL YOU BE\nPLAYER NUMBER 1?", 120, "Ruinen")
    elif art == "machart":  # "How I made my Roblox game": leere Platte -> Wiese -> Laeden -> Hase -> 90 Tiere -> Karte mit 12 Welten
        def clip(datei, ab, bilder):
            s = np.load(f"{q}/machart/{datei}.npy")[1] - ab; w, vor = [], -1
            for i in bilder: k = max(int(np.abs(s - i / FPS).argmin()), vor + 1); assert abs(s[k] - i / FPS) < .012, (datei, i, s[k]); w.append(k); vor = k
            j = 0
            for i, b in enumerate(lese(f"{q}/machart/{datei}.mp4", w[0], w[-1] - w[0] + 1, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
                if j < len(w) and i == w[j] - w[0]: yield b; j += 1
            assert j == len(w)
        def bau(): yield from clip("bau1", 258.41506, range(0, 183)); yield from clip("bau2", 258.41506, range(183, 336))
        KARTE, SCHLUSS = 165, 185; AB = [-30] + [16 + 9 * k for k in range(11)]; TB, TH = B / 4, H / 3
        def karte(n):  # Fenster startet auf der Wiese und zieht auf, bis alle 12 Welten zu sehen sind
            roh = []
            for i in range(12):
                im = Image.open(f"{q}/machart/o{i + 1:02d}.png").convert("RGB").crop((0, 0, 1536, 2720)); br = 2720 * TB / TH; roh.append(im.crop((round(768 - br / 2), 0, round(768 + br / 2), 2720)))
            stufen = {m: [im.resize((round(TB * m), round(TH * m)), Image.LANCZOS) for im in roh] for m in (1.5, 2.5, 4)}
            for i in range(n):
                u = min(max((i - 8) / 62, 0), 1); u = 1 - (1 - u) ** 3; z = 4 * (1 / 4) ** u * (1 + .0007 * max(i - 70, 0)); m = 1.5 if z < 1.5 else 2.5 if z < 2.5 else 4
                mx, my = B / 2 + (TB / 2 - B / 2) * (1 - u), H / 2 + (TH / 2 - H / 2) * (1 - u); aus = Image.new("RGB", (B, H), (28, 18, 52))
                for k in range(12):
                    a = i - AB[k]
                    if a < 0: continue
                    g = 1 + .9 * np.exp(-a / 3.2) * np.cos(a * .45) if a < 26 else 1.; cx, cy = ((k % 4 + .5) * TB - mx) * z + B / 2, ((k // 4 + .5) * TH - my) * z + H / 2; w, h = (TB - 8 / z) * z * g, (TH - 8 / z) * z * g
                    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2; l, o, r, un = max(0, int(np.floor(x0))), max(0, int(np.floor(y0))), min(B, int(np.ceil(x1))), min(H, int(np.ceil(y1)))
                    if r <= l or un <= o: continue
                    im = stufen[m][k]; fx, fy = im.width / w, im.height / h
                    aus.paste(im.resize((r - l, un - o), Image.BICUBIC, box=(max((l - x0) * fx, 0), max((o - y0) * fy, 0), min((r - x0) * fx, im.width), min((un - y0) * fy, im.height))), (l, o))
                b = np.asarray(aus); d = min(max((i - KARTE) / 14, 0), 1)
                yield (b * (1 - .5 * d)).astype(np.uint8) if d else b
        a = dazu(bau(), 336); text(-30, 92, "HOW I MADE MY\nROBLOX GAME", 1240, .13, GELB); text(92, 210, "1. GRASS", 900, .085, WEISS); text(210, nr, "2. A LITTLE SHOP", 1240, .085, WEISS)
        ton(4, "kueken/sprung.wav", .5); ton(88, "zeit/vorbei.wav", .5); ton(212, "zeit/vorbei.wav", .4)
        for i, l in ((128, .35), (146, .45), (164, .4), (240, .35), (256, .4), (270, .45), (284, .4)): ton(i, "meteor/stampf.wav", l)
        a = dazu(clip("tiere", 122.825627, range(36, 261)), 225); text(a, a + 56, "3. ONE BUNNY", 1120, .085, WEISS); text(a + 58, nr, "THEN I GOT\nCARRIED AWAY", 1140, .1, GELB); ton(a, "kueken/quietsch.wav", .5)
        for k in range(14): ton(a + 60 + 7 * k, "kueken/plopp.wav", .45)
        a = dazu(karte(KARTE + SCHLUSS), KARTE + SCHLUSS); text(a + 6, a + KARTE, "AND BUILT\n12 WORLDS", 1120, .12, GELB); ton(a, "zeit/vorbei.wav", .5)
        for k in range(1, 12): ton(a + AB[k] + 3, "meteor/stampf.wav", .28)
        a += KARTE; ton(a, "kueken/tadaa.wav", .4, False); text(a, 10 ** 6, "BUBBLE SAFARI", 1080, .2, GELB); text(a, 10 ** 6, "COMING FRIDAY", 1300, .31, None); text(a + 8, 10 ** 6, "JANUARY 8 ON ROBLOX", 1180, .405); text(a + 22, 10 ** 6, "LAVA, ICE OR VOID?\nCOMMENT + FOLLOW", 1240, .57, GELB)
    GES = nr; SR = 44100; tmp = tempfile.mkdtemp(); musik(tmp + "/m.wav", GES, [], FPS, .5, 0, (GES - 90) / FPS)
    def lade(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "44100", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    spur = lade(tmp + "/m.wav")[:int(GES / FPS * SR)].copy() * .6; klang = {}
    for t, f, laut, spitze in TON:
        x = klang.setdefault(f, lade("../../UI/szenen/" + f)); v = float(np.argmax(np.convolve(np.abs(x[:SR * 2]).mean(1), np.ones(2205), "same"))) / SR if spitze else 0
        i = int((t - min(v, .5)) * SR); x = x[max(-i, 0):][:SR * 3]; i = max(i, 0); n = min(len(x), len(spur) - i); h = np.minimum(1, (n - np.arange(n)) / (.2 * SR))[:, None]; spur[i:i + n] += x[:n] * laut * h
    spur = np.tanh(spur * 1.05); spur *= .75 / np.abs(spur).max(); e = int(.35 * SR); spur[-e:] *= np.linspace(1, 0, e)[:, None]
    with wave.open(tmp + "/t.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((spur * 32767).astype("<i2").tobytes())
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-i", tmp + "/t.wav", "-map", "0:v", "-map", "1:a", "-t", str(GES / FPS),
        "-c:v", "libx264", "-threads", "8", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.3,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    def fuell():
        while True:
            for n in ("Vulkan", "Wueste", "Void"): yield from lies_video(f"{q}/glatt/{n}.mp4", 40)
    film = fuell(); anf = []; x = 0
    for _, n in teile: anf.append(x); x += n
    stoesse = [a for a in anf[1:] if not (art == "schatten" and a in BLITZ)]; nr = 0
    for g, n in teile:
        m = 0
        for b in g:
            st = [nr - x for x in stoesse if 0 <= nr - x < 24]
            if st: z = 1 + .06 * np.exp(-st[-1] / 6); w, h = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
            bild = b.copy(); bl = [nr - x for x in BLITZ if 0 <= nr - x < 16]
            if bl: k = .92 * (1 - bl[-1] / 16) ** 2; bild = (bild * (1 - k) + 255 * k).astype(np.uint8)
            for a, e in UHR:  # Zeitbalken beim Raten
                if a <= nr < e: u = 1 - (nr - a) / (e - a); im = Image.fromarray(bild[2130:2200]); d = ImageDraw.Draw(im); d.rounded_rectangle((220, 8, B - 220, 62), 27, fill=(28, 18, 52)); d.rounded_rectangle((230, 18, 230 + max(36, (B - 460) * u), 52), 17, fill=GELB if u > .34 else ROT); bild[2130:2200] = np.asarray(im)
            for von, bis, t, breite, y, farbe, dx in TEXTE:
                if not von <= nr < bis: continue
                a = nr - von + (5 if breite in (260, 420) else 0); gr = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0; o, u, ms, mr, sch = masken(font, t, breite, y, gr, farbe is None)
                if dx: ms, mr, sch = (np.roll(k, dx, 1) for k in (ms, mr, sch))
                f = np.minimum(next(film)[o:u].astype(np.float32) * .95, 255) if farbe is None else np.array(farbe, np.float32)
                x = bild[o:u].astype(np.float32) * (1 - sch); x = x * (1 - mr) + (np.float32(255) if farbe is None else np.array((28, 18, 52), np.float32)) * mr; bild[o:u] = (x * (1 - ms) + f * ms).astype(np.uint8)
            aus.stdin.write(bild.tobytes()); nr += 1; m += 1
        assert m == n, ("Teil zu kurz", m, n)
    aus.stdin.close(); aus.wait(); print("fertig", art, nr, "von", GES, nr / FPS, "s", "Schnitte", [round(a / FPS, 2) for a in anf], flush=True)
