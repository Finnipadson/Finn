# Wege am Spawn (29.12.2026): pflaster 16x16 Studs, rand 8x8 (1-Stud-Steine, dunkler), bord_x / bord_z 8x8 (2 Studs lange Bordsteine, Fugen quer zur Laufrichtung).
# 4 px = 1 Stud, nahtlos. Aufruf: python wege_neu.py
import os, random
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wege")
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
hell = lambda c, d: tuple(max(0, min(255, k + d)) for k in c)
def stein(px, W, x, y, w, h, c, rnd):
    for dy in range(h):
        for dx in range(w):
            v = rnd.random(); cc = c
            if v < .12: cc = hell(c, -9)
            if dy == 0 or dx == 0: cc = hell(c, 9)
            if dy == h - 1 or dx == w - 1: cc = hell(c, -11)
            px[(x + dx) % W, (y + dy) % W] = cc
def speichern(img, name): img.resize((512, 512), Image.NEAREST).save(os.path.join(OUT, name))
def pflaster():
    W = 64; rnd = random.Random(5); fuge = hx("#8f7b5f"); img = Image.new("RGB", (W, W), fuge); px = img.load()
    farben = ["#c4b08c", "#bba681", "#cbb893", "#b39d78", "#c0ab87"]
    for i in range(8): # 8 Reihen zu 2 Studs
        x = rnd.randrange(8); rest = W
        while rest > 0:
            w = rnd.choice([8, 10, 12]); w = rest if rest - w < 8 and rest <= 14 else min(w, rest)
            stein(px, W, x, i * 8, w - 1, 7, hx(rnd.choice(farben)), rnd); x += w; rest -= w
    for _ in range(60):
        x, y = rnd.randrange(W), rnd.randrange(W)
        if px[x, y] == fuge and rnd.random() < .6: px[x, y] = hx(rnd.choice(["#7fa552", "#75994a"]))
    speichern(img, "pflaster.png")
def rand():
    W = 32; rnd = random.Random(9); img = Image.new("RGB", (W, W), hx("#75634a")); px = img.load()
    for y in range(0, W, 4):
        for x in range(0, W, 4): stein(px, W, x, y, 3, 3, hx(rnd.choice(["#a08a67", "#96805e", "#a9936f"])), rnd)
    speichern(img, "rand.png")
def bord():
    W = 32; rnd = random.Random(4); img = Image.new("RGB", (W, W), hx("#7d776d")); px = img.load()
    for x in range(0, W, 8):
        c = hx(rnd.choice(["#b9b3a7", "#aea89b", "#c2bcb0"]))
        for y in range(W):
            for dx in range(7):
                v = rnd.random(); px[x + dx, y] = hell(c, 8) if dx == 0 else hell(c, -10) if dx == 6 or v < .1 else c
    speichern(img, "bord_x.png"); speichern(img.rotate(90), "bord_z.png")
pflaster(); rand(); bord()
