"""Bubble Safari: goldene Pustlinie vorne am Wurfdeck (Decal, 22 x 4.5 Einheiten, 1 Pixel = 0.125). Ausgabe pustlinie.png"""
import os, math
from PIL import Image
W, H = 176, 36
im = Image.new("RGBA", (W, H), (255, 214, 74, 95)); px = im.load()
for y in range(H):
    for x in range(W):
        r = min(x, y, W - 1 - x, H - 1 - y)
        if min(x, W - 1 - x) + min(y, H - 1 - y) < 3: px[x, y] = (0, 0, 0, 0)          # Ecken abgeschraegt
        elif r < 3: px[x, y] = (255, 200, 60, 255)
        elif r < 5: px[x, y] = (255, 240, 160, 255)
        elif 8 <= y <= 9 or H - 10 <= y <= H - 9:
            if 10 <= x < W - 10 and (x // 6) % 2 == 0: px[x, y] = (255, 222, 100, 235)
for bx, by, br in [(W / 2 + s * dx - .5, 17.5 + dy, r) for s in (-1, 1) for dx, dy, r in ((0, 0, 6.5), (13, -2.5, 3.5), (21, 2, 2.4), (42, 0, 5.2), (52, -2.5, 2.8), (68, 0, 4.2))]:
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - bx, y - by)
            if br - 1.3 <= d <= br: px[x, y] = (255, 252, 230, 255)
            elif d < br - 1.3: px[x, y] = (255, 236, 150, 150)
    px[int(bx - br * .4), int(by - br * .4)] = (255, 255, 255, 255)
im.resize((W * 5, H * 5), 0).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pustlinie.png"))
