"""Symbole der Welten 7-12 (Vulkan, Gruselwald, Gewitterberge, Tiefsee, Ruinen, Void) als SVG -> UI/biom_icons.png (4 x 2 Zellen a 256 px). Aufruf in UI: python biom_icons.py <temp-ordner>"""
import subprocess, sys, pathlib
from PIL import Image
T = pathlib.Path(sys.argv[1]).resolve(); T.mkdir(exist_ok=True)
EDGE = next(e for e in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if pathlib.Path(e).exists())
DK = "#1a1426"
g = lambda i, a, b: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
DEFS = g("void", "#d07bff", "#5a1fb0") + g("ring", "#ff9df8", "#a02ff0") + g("stein", "#e6cd98", "#9c7f52") + g("fels", "#8a6a78", "#43303f") + g("lava", "#ffe95a", "#ff4a14") + g("kue", "#ffb347", "#e8600c") + g("gruen", "#8ee65a", "#2b8f35") + g("glut", "#fff7a0", "#ffc21a") + g("wolke", "#b9c8ee", "#5a6ba8") + g("blitz", "#fff59a", "#ffb400") + g("krake", "#4fb4ff", "#2438b8") + g("note", "#ff8fd0", "#d81f7e")
p = lambda d, f, w=0: f'<path d="{d}" fill="{f}" ' + (f'stroke="{DK}" stroke-width="{w}" stroke-linejoin="round"' if w else "") + "/>"
gl = lambda d, o=.5, w=9: f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
vulkan = (p("M98 74 L78 38 L104 48 L122 12 L140 46 L170 26 L158 74 Z", "url(#lava)", 12) + p("M14 226 L50 160 L62 150 L88 76 H168 L194 150 L208 162 L242 226 Z", "url(#fels)", 12)
    + p("M88 76 H168 L176 100 L162 126 L150 108 L146 178 Q134 200 124 176 L118 116 L104 142 L82 96 Z", "url(#lava)", 9) + p("M44 226 L70 190 L98 226 Z M164 226 L186 186 L214 226 Z", "#5f4655") + gl("M70 156 L78 132", .35))
grusel = (p("M116 74 C108 50 118 28 146 22 L156 44 C142 48 138 58 142 74 Z", "url(#gruen)", 12) + p("M128 70 C176 48 240 76 240 146 C240 202 196 232 128 232 C60 232 16 202 16 146 C16 76 80 48 128 70 Z", "url(#kue)", 12)
    + "".join(f'<path d="{d}" fill="none" stroke="#b8460a" stroke-width="8" stroke-linecap="round" opacity=".7"/>' for d in ("M84 82 C60 110 60 190 86 218", "M172 82 C196 110 196 190 170 218", "M128 84 V100"))
    + p("M58 116 L112 144 L66 156 Z M198 116 L144 144 L190 156 Z", "url(#glut)", 9) + p("M50 172 L78 180 L92 170 L108 186 L128 174 L148 186 L164 170 L178 180 L206 172 C194 206 164 216 128 216 C92 216 62 206 50 172 Z", "url(#glut)", 9) + gl("M40 124 C44 106 56 94 70 88"))
gewitter = (p("M148 128 L84 192 H118 L98 246 L180 170 H142 L172 128 Z", "url(#blitz)", 12) + p("M60 160 C6 160 4 92 54 88 C54 36 126 14 156 58 C196 40 232 72 218 104 C262 118 250 160 206 160 Z", "url(#wolke)", 12)
    + gl("M44 112 C48 102 58 100 68 102 M78 72 C88 50 112 44 130 54", .65, 11))
tiefsee = (p("M64 150 C20 150 10 190 26 220 C34 236 58 232 54 214 C50 200 40 204 40 214 C34 196 48 178 74 184 Z M192 150 C236 150 246 190 230 220 C222 236 198 232 202 214 C206 200 216 204 216 214 C222 196 208 178 182 184 Z", "url(#krake)", 12)
    + p("M84 168 C70 196 72 226 96 240 C112 246 120 226 106 220 C100 206 106 190 116 180 Z M172 168 C186 196 184 226 160 240 C144 246 136 226 150 220 C156 206 150 190 140 180 Z", "url(#krake)", 12)
    + p("M128 14 C190 14 214 62 206 108 C202 134 194 150 196 172 C176 190 80 190 60 172 C62 150 54 134 50 108 C42 62 66 14 128 14 Z", "url(#krake)", 12)
    + p("M70 104 L116 124 C114 146 78 146 70 104 Z M186 104 L140 124 C142 146 178 146 186 104 Z", "url(#glut)", 9)
    + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#7df3ff"/>' for x, y, r in ((128, 48, 9), (102, 62, 6), (154, 62, 6), (128, 74, 6))) + gl("M66 84 C68 60 80 44 98 34"))
ruinen = (p("M20 236 V214 H236 V236 Z", "url(#stein)", 12) + p("M38 214 V84 H90 V214 Z M166 214 V132 L182 118 L196 130 L218 112 V214 Z", "url(#stein)", 12)
    + "".join(f'<path d="M{x} {y} V204" stroke="#6b5c45" stroke-width="8" stroke-linecap="round"/>' for x, y in ((56, 98), (73, 98), (184, 142), (202, 142)))
    + p("M22 84 V58 H176 L190 34 L206 58 H214 V84 L196 92 L178 82 L162 90 L144 84 Z", "url(#stein)", 12) + p("M60 58 L118 16 L160 58 Z", "url(#stein)", 12)
    + p("M112 214 V156 C112 132 150 132 150 156 V214 Z", "#2a2030", 9) + p("M118 56 L104 42 L118 28 L132 42 Z", "url(#glut)", 7)
    + p("M20 62 C30 44 58 48 62 64 C76 66 74 86 60 84 C54 100 36 98 34 84 C16 84 12 70 20 62 Z", "url(#gruen)", 9) + p("M196 214 C190 196 210 188 218 198 C234 194 246 212 234 224 H200 Z", "url(#gruen)", 9) + gl("M50 112 V150", .4, 7))
void = ('<ellipse cx="128" cy="140" rx="112" ry="46" transform="rotate(-18 128 140)" fill="url(#ring)" stroke="#1b1030" stroke-width="12"/><ellipse cx="128" cy="140" rx="84" ry="25" transform="rotate(-18 128 140)" fill="#2a1250" stroke="#1b1030" stroke-width="7"/><circle cx="128" cy="140" r="56" fill="#0b0514" stroke="#1b1030" stroke-width="12"/><circle cx="128" cy="140" r="52" fill="none" stroke="#ff8cf5" stroke-width="7"/>'
    + '<path d="M28 172 C74 196 178 168 224 114" fill="none" stroke="#ffc4fb" stroke-width="13" stroke-linecap="round"/>' + p("M128 14 L144 48 L128 78 L112 48 Z M52 38 L64 62 L52 86 L40 62 Z M206 190 L218 214 L206 238 L194 214 Z", "url(#void)", 10) + gl("M104 116 C110 104 122 100 134 102", .6, 8))
note = (p("M84 44 L212 18 V176 A34 27 0 1 1 184 150 V84 L112 98 V200 A34 27 0 1 1 84 174 Z", "url(#note)", 12) + gl("M98 58 L198 38", .6, 9) + gl("M58 192 C62 186 68 184 74 184 M158 168 C162 162 168 160 174 160", .55, 8)) # Musik-Schalter
html = f'<html><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="1024" height="512"><defs>{DEFS}</defs>' + "".join(f'<g transform="translate({i % 4 * 256} {i // 4 * 256})">{s}</g>' for i, s in enumerate((vulkan, grusel, gewitter, tiefsee, ruinen, void, note))) + "</svg></body></html>"
(T / "b.html").write_text(html, encoding="utf-8")
subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", "--window-size=1024,512", f"--user-data-dir={T / 'edge'}", f"--screenshot={T / 'b.png'}", (T / "b.html").as_uri()], check=True, capture_output=True, timeout=50)
Image.open(T / "b.png").convert("RGBA").crop((0, 0, 1024, 512)).save("biom_icons.png")
