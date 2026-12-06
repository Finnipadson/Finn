import sys
f=sys.argv[1]; s=open(f,encoding="utf8").read()
def rep(a,b):
    global s
    assert a in s, a[:70]; s=s.replace(a,b)
# tail straight back, flat on the ground, tapering (tube)
i0=s.index("def _tail():"); i1=s.index("EYE_X, EYE_Z")
s=s[:i0]+'''def _tail():
    """Long tapering tail lying straight back on the ground (details-sumpf row 4 DETAIL B)."""
    q, d = part("Tail", (0, 92, 40), "Body")
    C = [(0, 76, 46, 30, 22), (0, 104, 36, 26, 18), (0, 132, 28, 21, 14), (0, 158, 22, 16, 11), (0, 180, 18, 11, 8), (0, 196, 16, 6, 5)]
    pk.tube(q, C, lambda i, j: brown(i % 3, j, j in (3, 4, 5, 6)), n=14, ex=0.7, seed=4)

'''+s[i1:]
# moss drape: dense cube moss on shoulders + back with drips down the sides
i0=s.index("    rnd = random.Random(5)                                                       # moss"); i1=s.index("    for y, a in ((-40, 80)")
s=s[:i0]+'''    rnd = random.Random(5); pts = []                                             # moss drape over shoulders + back, dripping down
    for y in range(-84, 40, 9):
        for a in range(20, 165, 13):
            top = math.sin(math.radians(a)); lim = 0.25 + 0.55 * (1 - abs(y + 40) / 90)
            drip = (a + y // 9 * 7) % 39 < 10 and top > 0.0
            if top > 1 - lim or (drip and y < 20):
                p, n = pk.ysurf(BT, y + rnd.uniform(-2, 2), a, 1.5, 0.74); pts.append((tuple(p), tuple(n)))
    pk.moss(q, pts, 5, (8, 12), ("lime", "lime_l", "lime_d"), 0.5)
'''+s[i1:]
rep('pk.limb(q, [tuple(p) + (2.4, 2.4), tuple(top) + (2.2, 2.2)]','pk.limb(q, [tuple(V(p) + V((0, 0, 6))) + (2.4, 2.4), tuple(top + V((0, 0, 6))) + (2.2, 2.2)]')
rep('for k in (-1, 1): pk.pillow(q, tuple(top + V((k * 6, 0, 2)))','for k in (-1, 1): pk.pillow(q, tuple(top + V((k * 6, 0, 8)))')
# boxy wide head
rep("HT = ((146, -128, -50, 40), (158, -136, -40, 50), (174, -138, -36, 54), (190, -132, -38, 52), (204, -116, -46, 42), (214, -96, -58, 26))",
    "HT = ((142, -130, -48, 44), (154, -138, -38, 56), (172, -140, -36, 60), (190, -136, -38, 60), (204, -126, -44, 56), (214, -114, -54, 46), (220, -100, -66, 30))")
rep("pk.zbody(q, HT, mat, ex=0.6, seed=8, top=\"brown\")","pk.zbody(q, HT, mat, ex=0.46, seed=8, top=\"brown\")")
rep("pk.pillow(q, (0, -140, 164), (26, 10, 13)","pk.pillow(q, (0, -144, 162), (32, 12, 16)")
rep("pk.pillow(q, (0, -150, 172), (9, 4, 6), M[\"nose\"], ch=0.45)","pk.pillow(q, (0, -157, 174), (13, 5, 7), M[\"nose\"], ch=0.35)")
rep("pk.line(d, [(-16, -149, 156), (-8, -151, 155), (0, -151.5, 155), (8, -151, 155), (16, -149, 156)], 2.0, 1.4, key=\"dark\")",
    "pk.line(d, [(-20, -155, 152), (-8, -157, 150), (0, -157.5, 150), (8, -157, 150), (20, -155, 152)], 2.0, 1.4, key=\"dark\")")
rep("pk.pillow(q, (s * 4, -150, 151), (3, 1.5, 4), M[\"tooth\"], ch=0.4)","pk.pillow(q, (s * 6, -156.5, 145), (4.5, 2, 5.5), M[\"tooth\"], ch=0.35)")
rep("pk.bp.bar(q, p3(s * 22, -144, 162 + dz), p3(s * (70 - k * 6), -138, 160 + dz * 2), V((0, -1, 0)), 0.02, 0.02, M[\"whisk\"])",
    "pk.bp.bar(q, p3(s * 28, -150, 162 + dz), p3(s * (78 - k * 6), -144, 162 + dz * 3), V((0, -1, 0)), 0.03, 0.03, M[\"whisk\"])")
rep("pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 11, 9,","pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 12, 7.5,")
rep("pk.bp.bar(q, E(-s * 8, 8, -0.045), E(s * 10, 13, -0.045), V((s * 0.35, -1, 0.3)), 0.07, 0.07, M[\"dark\"])",
    "pk.bp.bar(q, E(-s * 12, 6, -0.02), E(s * 12, 15, -0.02), V((s * 0.35, -1, 0.3)), 0.09, 0.08, M[\"brown_d\"])")
rep("pk.pillow(e, (s * 44, -64, 202), (9, 6, 8)","pk.pillow(e, (s * 54, -70, 210), (10, 7, 9)")
rep('''    pk.pillow(q, (0, -96, 216), (20, 18, 5), lambda j: lime(0, j, True), (0, 0, 1), (0, 1, 0), 0.4)                        # moss tuft on the head
    pk.pillow(q, (10, -100, 220), (10, 8, 4), M["lime_l"], (0, 0, 1), (0, 1, 0), 0.4)''',
'''    pk.moss(q, [((x, y, 219), (0, 0, 1)) for x, y in ((-14, -110), (0, -114), (14, -108), (-6, -98), (8, -96))], 4, (6, 8), ("lime", "lime_l", "lime_d"), 0.2)   # small moss tuft''')
rep('brown="#8A5A44", brown_l="#A6705A", brown_d="#6E4434"','brown="#965E46", brown_l="#B07658", brown_d="#76483A"')
open(f,"w",encoding="utf8").write(s)
