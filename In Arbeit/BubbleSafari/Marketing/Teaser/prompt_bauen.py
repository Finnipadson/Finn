"""TikTok-Serie "From prompt to game" (1440x2560, 60 echte Bilder/s): Tier im Spiel -> Prompt tippt sich -> Konzeptblatt -> Blender Block fuer Block -> Tier rennt durch seine Welt -> "COMMENT AN ANIMAL".
Aufruf: python prompt_bauen.py Aufnahmen <FredokaOne.ttf> <ziel.mp4> [Magmaraptor | Voidbehemoth | Vulkan | Void]
Aufnahmen/prompt: r_vorn/seite/kreis.mp4 + .npy (zeitlupe/lauf.lua), <tier>/b0000.jpg ... + zeiten.npy (blockbau.py); Aufnahmen/parade/halt.mp4 = alle Tiere (morgen_bauen.py). Schnitte liegen auf dem Takt (120 BPM)."""
import os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from insane_bauen import B, H, FPS, lies_video, masken
from selten_bauen import lese
from musik import musik
GELB, WEISS, GRUEN = (255, 214, 51), (255, 255, 255), (120, 255, 150)
RA, BE = "raptor", "behemoth"; RV, RK, BV, BK = 201.68813, 204.71073, 208.41470, 211.43230  # Spielzeit beim Start der Aufnahme
# clip = (Datei in Aufnahmen/prompt, Startzeit, von) oder ("glatt/<Welt>",); hook, spiel1 (wird lebendig), spiel2 (Name)
TIERE = {"Magmaraptor": dict(name="MAGMA RAPTOR", selten="COSMIC", farbe=(165, 150, 255), ordner="magmaraptor", blatt="../../Konzepte/ansichten-magmaraptor.webp", hook=("r_vorn", 135.2022406698989, .1), spiel1=("r_kreis", 139.81005354585886, .05), spiel2=("r_seite", 137.60682837120922, .05),
    spruch="THIS PET STARTED\nAS A PROMPT", hy=.15, leben="4. IT'S ALIVE!",
    prompt=["Create a 3D game pet:", "MAGMA RAPTOR", "- stands on two long legs", "- charred red-brown blocks", "- orange throat and belly", "- yellow tiger stripes", "- crest of 5 flame blades", "- 3 flames on the tail tip", "- one giant sickle claw", "  on each foot", "- mouth open, sharp teeth", "- wild hunting look"]),
  "Voidbehemoth": dict(name="VOID BEHEMOTH", selten="DIVINE", farbe=GELB, ordner="voidbehemoth", blatt="../../Konzepte/ansichten-voidbehemoth.webp", hook=(BE, BK, .95), spiel1=(BE, BV, .02), spiel2=(BE, BK, .03),
    spruch="I TYPED THIS\nMONSTER", hy=.12, leben="4. IT'S ALIVE!",
    prompt=["Create a 3D game pet:", "VOID BEHEMOTH", "- colossal void beast", "- 4 massive pillar legs", "- dark violet stone blocks", "- a round black hole", "  in the chest", "- two giant crystal horns", "- blazing magenta eyes", "- 4 crystal fangs", "- thick segmented tail", "- fierce and cool"]),
  "Vulkan": dict(welt=("welt_vulkan", 186.92739693927277, .1), name="VOLCANO WORLD", selten="WORLD 7 OF 12", farbe=(255, 150, 60), blatt="../../Konzepte/biom-07-vulkan.webp", hook=("welt_vulkan", 186.92739693927277, 2.5), spiel1=(RA, RV, .02), spiel2=(RA, RK, .03), ende=("Pilzwald", "Schnee", "Tiefsee", "Wueste", "Kristall"),
    spruch="I TYPED A PROMPT.\nI GOT A VOLCANO.", hy=.15, leben="4. RUN!",
    prompt=["Voxel game world:", "VOLCANO", "- one long open canyon", "- 3 terraces on each side", "- black obsidian, basalt", "- glowing lava cracks", "- lava streams and pools", "- burnt dead trees", "- glowing red crystals", "- a huge erupting volcano", "- a giant fossil skull", "- dark smoky red sky"]),
  "Void": dict(welt=("welt_void", 194.55046121749945, .1), name="VOID WORLD", selten="WORLD 12 OF 12", farbe=(225, 120, 255), blatt="../../Konzepte/biom-12-void.webp", hook=("welt_void", 194.55046121749945, 2.5), spiel1=(BE, BV, .02), spiel2=(BE, BK, .03), ende=("Pilzwald", "Wueste", "Gruselwald", "Gewitter", "Schnee"),
    spruch="ONE PROMPT.\nONE WHOLE WORLD.", hy=.15, leben="4. SOMETHING LIVES HERE",
    prompt=["Voxel game world:", "THE VOID", "- pitch black space sky", "- a giant black hole", "- purple nebula and stars", "- walls that break apart", "  into floating cubes", "- glowing purple cracks", "- dark crystals", "- a swirling void portal", "- a broken floating planet", "- a tiny lost tree"])}
PARADE = 59.56282
TEIL = [90, 210, 150, 270, 120 if "Magmaraptor" in (sys.argv[4:] or ["Magmaraptor"]) else 90, 120, 210]  # Aufhaenger, Prompt, Bild, Bauen, Spiel 1, Spiel 2, Ende
ANF = [sum(TEIL[:i]) for i in range(8)]; GES = ANF[-1]; TIPP = (10, 176)
def stumpf(t): return t * t * (3 - 2 * t)
if __name__ == "__main__":
    q, font, ziel = sys.argv[1:4]; T = TIERE[(sys.argv[4:] or ["Magmaraptor"])[0]]; s = q + "/prompt/"; WELT = T.get("welt"); zeiten = np.sort(np.random.default_rng(4).uniform(108, 210, 60) if WELT else np.load(f"{s}{T['ordner']}/zeiten.npy")); BL = len(zeiten); zeichen = sum(map(len, T["prompt"]))
    def holen(datei, t0, von, n):
        t = np.load(datei + ".npy")[1] - t0; w, vor = [], -1
        for i in range(n):
            k = max(int(np.abs(t - von - i / FPS).argmin()), vor + 1); assert abs(t[k] - von - i / FPS) < .02, (datei, i, t[k]); w.append(k); vor = k
        j = 0
        for i, b in enumerate(lese(datei + ".mp4", w[0], w[-1] - w[0] + 1, B, H, f"crop=1536:2730:0:0,scale={B}:{H}:flags=lanczos")):
            if j < n and i == w[j] - w[0]: yield b; j += 1
        assert j == n, (datei, j, n)
    def clip(c, n):
        if WELT and c[0] == "glatt": yield from lies_video(f"{q}/glatt/{c[1]}.mp4", n)
        else: yield from holen(s + c[0], c[1], c[2], n)
    def prompt(n):  # Eingabefeld: der echte Prompt (gekuerzt) tippt sich ein
        y, x = np.mgrid[0:H, 0:B].astype(np.float32); v = np.clip(1.15 - np.hypot((x - B / 2) / 1500, (y - H * .5) / 1900), 0, 1)[..., None]; grund = Image.fromarray((v * np.array((62, 26, 78), np.float32)).astype(np.uint8))
        d = ImageDraw.Draw(grund); d.rounded_rectangle((90, 560, B - 90, 1990), 56, fill=(24, 20, 34), outline=(150, 110, 220), width=7)
        for i, f in enumerate(((255, 95, 87), (255, 189, 46), (40, 200, 64))): d.ellipse((150 + i * 64, 615, 192 + i * 64, 657), fill=f)
        f1, f2 = (ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", g) for g in (72, 104)); alt, bild = -1, None
        for i in range(n):
            z = int(zeichen * np.clip((i - TIPP[0]) / (TIPP[1] - TIPP[0]), 0, 1)); schluessel = (z, i // 16 % 2 if z in (0, zeichen) else 1)
            if schluessel != alt:
                bild = grund.copy(); d = ImageDraw.Draw(bild); yy, rest = 720, z; ende = (150, yy, 80)
                for k, zeile in enumerate(T["prompt"]):
                    f = f2 if k == 1 else f1; t = zeile[:max(rest, 0)]; d.text((150, yy), t, font=f, fill=(255, 150, 60) if k == 1 else (236, 232, 245))
                    if rest >= 0: ende = (150 + f.getlength(t), yy, 104 if k == 1 else 76)
                    rest -= len(zeile); yy += 132 if k == 1 else 101
                    if rest <= 0: break
                if schluessel[1]: d.rectangle((ende[0] + 6, ende[1], ende[0] + 40, ende[1] + ende[2]), fill=GRUEN)
                alt = schluessel; fertig = np.asarray(bild)
            yield fertig
    def blatt(n):  # Konzeptblatt: obere und untere Reihe fahren gegeneinander
        im = Image.open(T["blatt"]).convert("RGB"); bb, bh = im.size; hell = im.getpixel((4, 4)); m = 2.55
        if WELT:  # Weltbild: Fahrt von links nach rechts, leicht naeher
            for i in range(n):
                u = stumpf(i / (n - 1)) * .9 + .1 * i / (n - 1); h = bh * (1 - .05 * i / n); w = h * B / H; x = u * (bb - w); yield np.asarray(im.resize((B, H), Image.LANCZOS, box=(x, (bh - h) / 2, x + w, (bh + h) / 2)))
            return
        for i in range(n):
            u = stumpf(i / (n - 1)) * .9 + .1 * i / (n - 1); aus = Image.new("RGB", (B, H), hell)
            for (o, un), yy, u2 in (((0, .512 * bh), 400, u), ((.535 * bh, .97 * bh), 1480, 1 - u)):
                br = B / m; x = u2 * (bb * (1 if yy == 400 else .87) - br); aus.paste(im.resize((B, round((un - o) * m)), Image.LANCZOS, box=(x, o, x + br, un)), (0, yy))
            yield np.asarray(aus)
    def bauen(n):
        for i in range(n): yield np.asarray(Image.open(f"{s}{T['ordner']}/b{i:04d}.jpg").convert("RGB"))
    def bilder():
        yield from clip(T["hook"], TEIL[0]); yield from prompt(TEIL[1]); yield from blatt(TEIL[2]); yield from (clip(WELT, TEIL[3]) if WELT else bauen(TEIL[3]))
        yield from clip(T["spiel1"], TEIL[4]); yield from clip(T["spiel2"], TEIL[5])
        if WELT:
            for i, w in enumerate(T["ende"]): yield from clip(("glatt", w), 30 if i < 4 else TEIL[6] - 120)
        else: yield from holen(q + "/parade/halt", PARADE, .2, TEIL[6])
    A = ANF
    TEXTE = [(-30, A[1], T["spruch"], 1240, T["hy"], GELB), (A[1], A[2], "1. THE PROMPT", 1080, .13, GELB), (A[2], A[3], "2. THE PICTURE", 1080, .085, GELB), (A[3], A[4], "3. PIECE BY PIECE" if WELT else "3. BLOCK BY BLOCK", 1240, .11, GELB),
        (A[4], A[5], T["leben"], 620 if len(T["leben"]) < 8 else 1120 if len(T["leben"]) < 16 else 1290, .12, GELB), (A[5], A[6], T["name"], 1180, .12, WEISS), (A[5] + 14, A[6], T["selten"], 860 if WELT else 560, .195, T["farbe"]),
        (A[6], GES, "WHICH WORLD NEXT?" if WELT else "COMMENT AN ANIMAL", 1280, .13, GELB), (A[6] + 26, GES, "COMMENT YOUR IDEA\n+ FOLLOW" if WELT else "I'LL BUILD THE\nMOST WANTED ONE", 1100, .235, WEISS), (A[6] + 70, GES, "BUBBLE SAFARI\nCOMING FRIDAY\nJANUARY 8 ON ROBLOX" if (sys.argv[4:] or ["Magmaraptor"])[0] == "Magmaraptor" else "BUBBLE SAFARI\nCOMING SOON ON ROBLOX", 1180, .66, GELB)]
    # Ton: Musik auf dem Takt, Tippen, Ploppen je Block, Einschlaege
    SR = 44100; tmp = tempfile.mkdtemp(); musik(tmp + "/m.wav", GES, [], FPS, .5, 0, A[6] / FPS); rng = np.random.default_rng(2)
    def lade(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "44100", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    ton = lade(tmp + "/m.wav")[:int(GES / FPS * SR)].copy() * .62; ui = "../../UI/szenen/"; klang = {}
    def dazu(t, f, laut):
        x = klang.setdefault(f, lade(ui + f)) if isinstance(f, str) else f; i = max(int(t * SR), 0); n = min(len(x), len(ton) - i); ton[i:i + n] += x[:n] * laut
    for i in range(0, zeichen, 2):  # Tastenklicks
        tt = np.arange(int(.03 * SR)) / SR; k = (rng.standard_normal(len(tt)) * .6 + np.sin(2 * np.pi * rng.uniform(1500, 2300) * tt)) * np.exp(-tt * 260); dazu((A[1] + TIPP[0] + (TIPP[1] - TIPP[0]) * i / zeichen) / FPS, np.stack([k, k], 1), .16)
    letzt = -1
    for i, z in enumerate(zeiten):  # hoechstens alle 45 ms ein Plopp, wird hoeher
        t = (A[3] + z) / FPS
        if t - letzt < .045: continue
        letzt = t; tt = np.arange(int(.09 * SR)) / SR; f = 260 * 2 ** (1.5 * i / BL) * rng.uniform(.95, 1.05); k = np.sin(2 * np.pi * (f * tt + f * 3 * tt * tt)) * np.exp(-tt * 42); pan = rng.uniform(-.4, .4); dazu(t, np.stack([k * (1 - pan), k * (1 + pan)], 1), .2)
    stelle = lambda f: float(np.argmax(np.convolve(np.abs(klang.setdefault(f, lade(ui + f))).mean(1), np.ones(2205), "same"))) / SR
    for t, f, l in ((0, "meteor/stampf.wav", .5), (A[1], "zeit/vorbei.wav", .35), (A[2], "zeit/vorbei.wav", .45), (A[3], "zeit/vorbei.wav", .45), (A[4], "meteor/einschlag.wav", .6), (A[5], "zeit/vorbei.wav", .45), (A[6], "kueken/tadaa.wav", .4)): dazu(t / FPS - stelle(f) * (f != "kueken/tadaa.wav"), f, l)
    if WELT:  # Boden klappt hoch, Waende steigen in drei Stufen, Teile prasseln herunter
        for tt, f, l in ((.6, "meteor/stampf.wav", .5), (1.25, "goetter/saeule.wav", .5), (1.65, "goetter/saeule.wav", .5), (2.1, "goetter/saeule.wav", .55), (2.9, "meteor/stampf.wav", .55), (3.5, "meteor/stampf.wav", .4)): dazu(A[3] / FPS + tt - .1 - stelle(f), f, l)
    else: dazu(.05, "kueken/knurr.wav", .6)
    dazu(A[4] / FPS + .1, "kueken/knurr.wav", .6)
    ton = np.tanh(ton * 1.05); ton *= .75 / np.abs(ton).max(); e = int(.35 * SR); ton[-e:] *= np.linspace(1, 0, e)[:, None]
    with wave.open(tmp + "/t.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((ton * 32767).astype("<i2").tobytes())
    aus = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-i", tmp + "/t.wav", "-map", "0:v", "-map", "1:a", "-t", str(GES / FPS),
        "-c:v", "libx264", "-threads", "10", "-preset", "fast", "-crf", "17", "-maxrate", "60M", "-bufsize", "90M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "unsharp=5:5:0.3,scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", ziel], stdin=subprocess.PIPE)
    fz = ImageFont.truetype(font, 92); nr = 0
    for b in bilder():
        st = [nr - x for x in A[1:7] + ([A[6] + 30 * k for k in (1, 2, 3, 4)] if WELT else []) if 0 <= nr - x < 24]
        if st: z = 1 + .06 * np.exp(-st[-1] / 6); w, h = B / z, H / z; b = np.asarray(Image.fromarray(b).resize((B, H), Image.BILINEAR, box=((B - w) / 2, (H - h) / 2, (B + w) / 2, (H + h) / 2)))
        bild = b.copy()
        if A[3] <= nr < A[4] and not WELT:  # Zaehler der Bloecke (echte Anzahl)
            im = Image.fromarray(bild[440:580]); ImageDraw.Draw(im).text((B / 2, 70), f"{int((zeiten <= nr - A[3]).sum())} / {BL} BLOCKS", font=fz, fill=WEISS, anchor="mm", stroke_width=8, stroke_fill=(28, 18, 52)); bild[440:580] = np.asarray(im)
        for von, bis, text, breite, y, farbe in TEXTE:
            if not von <= nr < bis: continue
            a = nr - von; g = max(1 - np.exp(-a / 4.4) * np.cos(a * .3), .06) if a < 28 else 1.0
            o, u, ms, mr, sch = masken(font, text, breite, y, g, False); x = bild[o:u].astype(np.float32) * (1 - sch * (.35 if A[2] <= nr < A[3] else 1)); x = x * (1 - mr) + np.array((28, 18, 52), np.float32) * mr
            bild[o:u] = (x * (1 - ms) + np.array(farbe, np.float32) * ms).astype(np.uint8)
        aus.stdin.write(bild.tobytes()); nr += 1
    aus.stdin.close(); aus.wait(); print("fertig", nr, "von", GES, nr / FPS, "s", "Schnitte", [round(x / FPS, 2) for x in A], "Bloecke", BL, flush=True)
