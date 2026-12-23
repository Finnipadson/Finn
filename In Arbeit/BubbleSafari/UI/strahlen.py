"""Weisse Lichtstrahlen hinter Produktbildern im Shop -> UI/strahlen.png (512, durchsichtig). Aufruf in UI: python strahlen.py"""
import math
from PIL import Image
N, S = 512, 2
b = Image.new("L", (N * S, N * S)); px = b.load(); m = N * S / 2
for y in range(N * S):
    for x in range(N * S):
        r = math.hypot(x - m, y - m) / m
        if r < 1 and int((math.atan2(y - m, x - m) / math.tau * 12) % 12 * 2) % 2 == 0: px[x, y] = int(255 * (1 - r) ** .8)
b = b.resize((N, N), Image.LANCZOS); o = Image.new("RGBA", (N, N), (255, 255, 255, 0)); o.putalpha(b); o.save("strahlen.png")
