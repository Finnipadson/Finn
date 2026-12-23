"""Symbole der Welten 7-9 (Vulkan, Gruselwald, Gewitterberge) als SVG -> UI/biom_icons.png (3 Zellen a 256 px). Aufruf in UI: python biom_icons.py <temp-ordner>"""
import subprocess, sys, pathlib
from PIL import Image
T = pathlib.Path(sys.argv[1]).resolve(); T.mkdir(exist_ok=True)
EDGE = next(e for e in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if pathlib.Path(e).exists())
DK = "#1a1426"
g = lambda i, a, b: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
DEFS = g("fels", "#8a6a78", "#43303f") + g("lava", "#ffe95a", "#ff4a14") + g("kue", "#ffb347", "#e8600c") + g("gruen", "#8ee65a", "#2b8f35") + g("glut", "#fff7a0", "#ffc21a") + g("wolke", "#b9c8ee", "#5a6ba8") + g("blitz", "#fff59a", "#ffb400")
p = lambda d, f, w=0: f'<path d="{d}" fill="{f}" ' + (f'stroke="{DK}" stroke-width="{w}" stroke-linejoin="round"' if w else "") + "/>"
gl = lambda d, o=.5, w=9: f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
vulkan = (p("M98 74 L78 38 L104 48 L122 12 L140 46 L170 26 L158 74 Z", "url(#lava)", 12) + p("M14 226 L50 160 L62 150 L88 76 H168 L194 150 L208 162 L242 226 Z", "url(#fels)", 12)
    + p("M88 76 H168 L176 100 L162 126 L150 108 L146 178 Q134 200 124 176 L118 116 L104 142 L82 96 Z", "url(#lava)", 9) + p("M44 226 L70 190 L98 226 Z M164 226 L186 186 L214 226 Z", "#5f4655") + gl("M70 156 L78 132", .35))
grusel = (p("M116 74 C108 50 118 28 146 22 L156 44 C142 48 138 58 142 74 Z", "url(#gruen)", 12) + p("M128 70 C176 48 240 76 240 146 C240 202 196 232 128 232 C60 232 16 202 16 146 C16 76 80 48 128 70 Z", "url(#kue)", 12)
    + "".join(f'<path d="{d}" fill="none" stroke="#b8460a" stroke-width="8" stroke-linecap="round" opacity=".7"/>' for d in ("M84 82 C60 110 60 190 86 218", "M172 82 C196 110 196 190 170 218", "M128 84 V100"))
    + p("M58 116 L112 144 L66 156 Z M198 116 L144 144 L190 156 Z", "url(#glut)", 9) + p("M50 172 L78 180 L92 170 L108 186 L128 174 L148 186 L164 170 L178 180 L206 172 C194 206 164 216 128 216 C92 216 62 206 50 172 Z", "url(#glut)", 9) + gl("M40 124 C44 106 56 94 70 88"))
gewitter = (p("M148 128 L84 192 H118 L98 246 L180 170 H142 L172 128 Z", "url(#blitz)", 12) + p("M60 160 C6 160 4 92 54 88 C54 36 126 14 156 58 C196 40 232 72 218 104 C262 118 250 160 206 160 Z", "url(#wolke)", 12)
    + gl("M44 112 C48 102 58 100 68 102 M78 72 C88 50 112 44 130 54", .65, 11))
html = f'<html><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="768" height="256"><defs>{DEFS}</defs>' + "".join(f'<g transform="translate({i * 256} 0)">{s}</g>' for i, s in enumerate((vulkan, grusel, gewitter))) + "</svg></body></html>"
(T / "b.html").write_text(html, encoding="utf-8")
subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", "--window-size=768,256", f"--user-data-dir={T / 'edge'}", f"--screenshot={T / 'b.png'}", (T / "b.html").as_uri()], check=True, capture_output=True, timeout=50)
Image.open(T / "b.png").convert("RGBA").crop((0, 0, 768, 256)).save("biom_icons.png")
