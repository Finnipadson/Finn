# Zeichnet die Icons der neuen Oberflaeche (Shop, Belohnung ...) als SVG und rendert sie mit Edge (headless).
# Ausgabe: neu_icons.png (1024x1024, 4x4 Zellen a 256 px), neu_kachel.png (Noppen-Raster fuer Fenster).
# Aufruf im Ordner UI: python neu_icons.py <temp-ordner>
import subprocess, sys, pathlib
from PIL import Image
T = pathlib.Path(sys.argv[1]).resolve(); T.mkdir(exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not pathlib.Path(EDGE).exists(): EDGE = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
DK = "#1a1426"

def g(i, a, b, c=None):
    m = f'<stop offset=".5" stop-color="{c}"/>' if c else ""
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>{m}<stop offset="1" stop-color="{b}"/></linearGradient>'
DEFS = "".join([g("rot", "#ff7a7a", "#d3233f"), g("rotd", "#e23a52", "#a5142f"), g("gold", "#ffe98a", "#ff9d1f"), g("goldd", "#ffb934", "#d9700f"),
    g("gruen", "#9dff6e", "#22a83c"), g("gruend", "#3fc04c", "#14793a"), g("blau", "#9be6ff", "#2f83f0"), g("blaud", "#3f8ff0", "#1f4fb8"),
    g("lila", "#dfa6ff", "#8138e0"), g("silber", "#f2f7ff", "#8c9cc0"), g("silberd", "#a9b6d6", "#5c6a92"), g("braun", "#c98348", "#7d441f"),
    g("glas", "#ffffff", "#cfe4ff"), g("haut", "#ffd9a8", "#f0a45c"), g("rosa", "#ffc0ea", "#f04fb4"),
    '<linearGradient id="regen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff2a0"/><stop offset=".35" stop-color="#ffb03c"/><stop offset=".7" stop-color="#ff7ad0"/><stop offset="1" stop-color="#8f7bff"/></linearGradient>',
    '<radialGradient id="kugel" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fffbe0"/><stop offset=".45" stop-color="#ffd84a"/><stop offset="1" stop-color="#ff8a1f"/></radialGradient>'])

def p(d, f, w=0, extra=""):  # Form; w = Kontur
    s = f' stroke="{DK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if w else ""
    return f'<path d="{d}" fill="{f}"{s} {extra}/>'
def r(x, y, w, h, rx, f, sw=0, extra=""):
    s = f' stroke="{DK}" stroke-width="{sw}"' if sw else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}"{s} {extra}/>'
def c(x, y, q, f, sw=0, extra=""):
    s = f' stroke="{DK}" stroke-width="{sw}"' if sw else ""
    return f'<circle cx="{x}" cy="{y}" r="{q}" fill="{f}"{s} {extra}/>'
W = "#ffffff"
def glanz(d, o=.55, w=9): return f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round"/>'
def drehen(s, a, x=128, y=128): return f'<g transform="rotate({a} {x} {y})">{s}</g>'
def ort(s, x, y, k): return f'<g transform="translate({x} {y}) scale({k})">{s}</g>'

geschenk = (r(48, 112, 160, 112, 14, "url(#rot)", 12) + r(48, 112, 160, 30, 0, "#8f1029", 0, 'opacity=".45"') + r(110, 112, 36, 112, 0, "url(#gold)")
    + r(34, 82, 188, 48, 14, "url(#rot)", 12) + r(108, 86, 40, 40, 0, "url(#gold)")
    + p("M128 80 C100 20 44 28 54 58 C60 78 100 82 128 80 Z", "url(#gold)", 12) + p("M128 80 C156 20 212 28 202 58 C196 78 156 82 128 80 Z", "url(#gold)", 12)
    + p("M116 70 C102 48 80 44 76 54 C76 64 98 70 116 70 Z", "#c9660c") + p("M140 70 C154 48 176 44 180 54 C180 64 158 70 140 70 Z", "#c9660c")
    + r(108, 58, 40, 32, 10, "url(#gold)", 10) + glanz("M64 154 V200") + glanz("M50 98 H92"))
korb = (p("M70 112 L110 40 M186 112 L146 40", "none", 30) + '<path d="M70 112 L110 40 M186 112 L146 40" stroke="#ff9aa6" stroke-width="10" stroke-linecap="round"/>'
    + p("M40 120 H216 L196 212 Q193 224 180 224 H76 Q63 224 60 212 Z", "url(#rot)", 12)
    + "".join(p(f"M{x} 146 L{x2} 200", "none", 16) for x, x2 in ((88, 92), (128, 128), (168, 164)))
    + r(26, 94, 204, 40, 16, "url(#rot)", 12) + glanz("M46 108 H120"))
zahn = "".join(drehen(r(104, 18, 48, 60, 12, "url(#silber)", 12), a) for a in range(0, 360, 45))
zahnrad = (zahn + c(128, 128, 78, "url(#silber)", 12) + "".join(drehen(r(111, 30, 34, 40, 6, "#c9d4ee"), a) for a in range(0, 360, 45))
    + c(128, 128, 70, "url(#silber)") + c(128, 128, 34, "#3a4468", 12) + glanz("M78 112 A54 54 0 0 1 112 78", .8))
def trank(f1, f2, zeichen):
    return (r(98, 22, 60, 34, 10, "url(#braun)", 12) + p("M104 52 H152 V96 C196 112 214 146 206 182 C200 214 172 232 128 232 C84 232 56 214 50 182 C42 146 60 112 104 96 Z", "url(#glas)", 12)
        + p("M62 150 C84 138 104 160 128 150 C152 140 172 158 194 150 C204 192 186 222 128 222 C70 222 52 192 62 150 Z", f"url(#{f1})")
        + r(92, 60, 72, 20, 8, "url(#gold)", 9) + zeichen + c(90, 128, 7, f2) + c(152, 124, 9, f2) + glanz("M72 172 C68 150 82 128 98 118", .85, 11))
klee = "".join(drehen(p("M128 188 C104 176 104 152 117 152 C124 152 128 158 128 162 C128 158 132 152 139 152 C152 152 152 176 128 188 Z", "#eaffd8", 6), a, 128, 188) for a in (0, 90, 180, 270))
blitz = p("M138 142 L100 194 H124 L114 224 L158 174 H132 Z", "#fff6b0", 7)
glueck = trank("gruen", "#7de85a", klee); training = trank("blau", "#6fc4ff", blitz)
drei = ort(glueck, 2, 6, .56) + ort(glueck, 112, 6, .56) + ort(glueck, 42, 70, .7)
def buendel(x, y):
    return (f'<g transform="translate({x} {y})">' + p("M0 34 L96 0 L176 30 L80 70 Z", "url(#gruen)", 11) + p("M0 34 L80 70 V104 L0 66 Z", "url(#gruend)", 11) + p("M80 70 L176 30 V64 L80 104 Z", "#1f8f3c", 11)
        + "".join(f'<path d="M4 {44+q} L80 {80+q} L172 {41+q}" fill="none" stroke="#0f5a28" stroke-width="3" opacity=".6"/>' for q in (2, 11, 20))
        + p("M34 21 L62 11 L144 45 V79 L114 91 V57 Z", "#fff3c4", 7) + '<ellipse cx="89" cy="35" rx="19" ry="12" fill="#1d8a3a"/>' + "</g>")
geld1 = buendel(40, 78)
geld2 = ort(buendel(0, 0), 70, 30, .92) + ort(buendel(0, 0), 14, 112, 1.0)
geld3 = ort(buendel(0, 0), 10, 34, .74) + ort(buendel(0, 0), 116, 34, .74) + ort(buendel(0, 0), 62, 78, .74) + ort(buendel(0, 0), 4, 128, .78) + ort(buendel(0, 0), 112, 128, .78)
def pfeil(x, y, k=1): return f'<g transform="translate({x} {y}) scale({k})">' + p("M0 -44 L42 2 H20 V42 H-20 V2 H-42 Z", "url(#gruen)", 12) + "</g>"
hantel = drehen(r(66, 112, 124, 32, 8, "url(#silber)", 12) + "".join(r(x, y, w, h, 12, f, 12) for x, y, w, h, f in ((20, 96, 28, 64, "url(#blaud)"), (40, 66, 40, 124, "url(#blau)"), (208, 96, 28, 64, "url(#blaud)"), (176, 66, 40, 124, "url(#blau)"))) + glanz("M54 84 V126") + glanz("M190 84 V126"), -28)
staerke = hantel
auto = (p("M128 24 A104 104 0 0 1 226 94", "none", 40) + p("M128 232 A104 104 0 0 1 30 162", "none", 40)
    + '<path d="M128 24 A104 104 0 0 1 226 94 M128 232 A104 104 0 0 1 30 162" fill="none" stroke="#5fd6ff" stroke-width="18" stroke-linecap="round"/>'
    + p("M196 90 H250 L226 130 Z", "#5fd6ff", 11) + p("M60 166 H6 L30 126 Z", "#5fd6ff", 11) + ort(hantel, 45, 45, .65))
rucksack = (p("M92 62 C92 18 164 18 164 62", "none", 30) + '<path d="M92 62 C92 18 164 18 164 62" fill="none" stroke="#d98d4c" stroke-width="10"/>'
    + r(28, 128, 40, 76, 14, "url(#braun)", 12) + r(188, 128, 40, 76, 14, "url(#braun)", 12)
    + p("M50 116 C50 70 82 52 128 52 C174 52 206 70 206 116 V206 Q206 230 182 230 H74 Q50 230 50 206 Z", "url(#braun)", 12)
    + r(76, 150, 104, 66, 14, "#a55c2b", 10) + p("M50 112 C50 74 82 56 128 56 C174 56 206 74 206 112 C206 134 170 142 128 142 C86 142 50 134 50 112 Z", "#d08a4e", 10) + r(114, 126, 28, 38, 8, "url(#gold)", 9) + glanz("M70 104 C74 84 92 74 112 72")
    + p("M182 150 H210 V176 H236 V204 H210 V230 H182 V204 H156 V176 H182 Z", "url(#gruen)", 12))
stern = "M0 -40 L11 -13 L40 -11 L18 8 L26 37 L0 21 L-26 37 L-18 8 L-40 -11 L-11 -13 Z"
superblase = (c(122, 136, 92, "url(#kugel)", 12) + f'<g transform="translate(122 140) scale(1.25)">{p(stern, "#ffffff", 9)}</g>' + glanz("M58 118 C64 92 82 74 104 66", .95, 14) + c(214, 54, 24, "url(#kugel)", 10) + c(228, 112, 13, "url(#kugel)", 8))
muskel_klee = "".join(drehen(p("M128 126 C70 100 66 40 100 40 C118 40 128 56 128 66 C128 56 138 40 156 40 C190 40 186 100 128 126 Z", "url(#gruen)", 12), a) for a in (0, 90, 180, 270)) + "".join(drehen(glanz("M100 62 C96 72 100 86 108 94", .5, 7), a) for a in (0, 90, 180, 270))
info = c(128, 128, 98, "url(#blau)", 12) + "".join(r(70 + i * 42, 180 - h, 32, h, 6, "#fff", 8) for i, h in enumerate((46, 78, 112)))
kreuz = p("M66 34 L128 96 L190 34 L222 66 L160 128 L222 190 L190 222 L128 160 L66 222 L34 190 L96 128 L34 66 Z", "#fff", 14)
ICONS = [("Geschenk", geschenk), ("Korb", korb), ("Zahnrad", zahnrad), ("Glueckstrank", glueck), ("Glueckstrank3", drei), ("Trainingstrank", training), ("Geld1", geld1), ("Geld2", geld2),
    ("Geld3", geld3), ("Staerke", staerke), ("AutoTraining", auto), ("RucksackPlus", rucksack), ("SuperBlase", superblase), ("Klee4", muskel_klee), ("Chancen", info), ("Schliessen", kreuz)]

def rendern(svg, w, h, ziel):
    import time
    ziel.unlink(missing_ok=True)
    f = T / "r.html"; f.write_text(f'<body style="margin:0;background:transparent">{svg}</body>', encoding="utf-8")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={T/'edge'}", "--hide-scrollbars", "--default-background-color=00000000", f"--window-size={w},{h}", f"--screenshot={ziel}", f.as_uri()], check=True, capture_output=True, timeout=90)
    for _ in range(60):  # Edge schreibt das Bild manchmal erst nach dem Beenden
        if ziel.exists() and ziel.stat().st_size > 5000: break
        time.sleep(.5)
    time.sleep(1)
zellen = "".join(f'<g transform="translate({(i%4)*256+8} {(i//4)*256+8}) scale(.9375)">{s}</g>' for i, (n, s) in enumerate(ICONS))
rendern(f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" style="display:block"><defs>{DEFS}</defs>{zellen}</svg>', 1024, 1200, T / "a.png")
im = Image.open(T / "a.png").convert("RGBA").crop((0, 0, 1024, 1024)); im.save("neu_icons.png")
# Kachel: weisses Raster mit schwacher Deckkraft, wird in Studio eingefaerbt
k = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
from PIL import ImageDraw
d = ImageDraw.Draw(k); d.rectangle((0, 0, 63, 63), outline=(0, 0, 0, 70)); d.rounded_rectangle((14, 14, 49, 49), 7, fill=(255, 255, 255, 26), outline=(255, 255, 255, 44), width=2)
k.save("neu_kachel.png")
v = Image.new("RGB", (1024, 1024), (52, 62, 92)); v.paste(im, (0, 0), im); v.save("neu_icons_vorschau.jpg", quality=88)
print([n for n, _ in ICONS])
