import sys
f=sys.argv[1]; s=open(f,encoding="utf8").read()
def rep(a,b):
    global s
    assert a in s, a[:70]; s=s.replace(a,b)
rep('sand="#E8B060", sand_l="#F2C67E", sand_d="#CC9446", edge="#FFE8C4", cream="#FBEBD2", cream2="#EED8B6", paw="#6B3A1E", paw_l="#874C28"',
    'sand="#EC9A4C", sand_l="#F6B062", sand_d="#D6843C", edge="#FFE0B8", cream="#FCDCB8", cream2="#F0CCA8", paw="#603C30", paw_l="#7A4E3C"')
rep('dark="#6B3A1E", dtip="#5A321C"','dark="#603C30", dtip="#4E2E24"')
rep("BT = ((-84, 48, 100, 22), (-70, 36, 110, 34), (-44, 32, 112, 40), (-10, 34, 108, 39), (24, 36, 104, 37), (48, 40, 98, 32), (62, 50, 90, 22))",
    "BT = ((-82, 54, 104, 24), (-68, 46, 112, 34), (-40, 44, 112, 38), (-4, 46, 106, 37), (30, 48, 102, 36), (56, 52, 98, 30), (72, 60, 92, 20))")
i0=s.index("TT = (("); i1=s.index("EYE_X, EYE_Z")
s=s[:i0]+'''def _tail():
    """Bushy plume rising backwards, orange with a big cream tip (details-wueste row 1)."""
    q, d = part("Tail", (0, 60, 80), "Body")
    C = [(0, 56, 84, 12, 12), (0, 74, 90, 19, 19), (0, 94, 102, 25, 25), (0, 108, 118, 26, 26), (0, 114, 132, 21, 21), (0, 112, 144, 10, 10)]
    pk.tube(q, C, lambda i, j: M["cream" if (i + j) % 3 else "cream2"] if i >= 6 else fur(i, j, j in (3, 4, 5, 6)), n=16, ex=0.7, seed=5)
    rnd = random.Random(4)
    for k in range(10):                                                           # fluffy fur tufts sticking out
        t = 1 + k * 0.4; i = int(t); f = t - i; a = V(C[i][:3]).lerp(V(C[i + 1][:3]), f); r = C[i][3] * (1 - f) + C[i + 1][3] * f
        ang = math.radians(k * 137); n = V((math.cos(ang), 0.3 * math.sin(ang), math.sin(ang))).normalized()
        pk.pillow(q, tuple(a + n * (r - 2)), (7, 5, 8), M[("cream", "cream2") [k % 2] if t >= 3.6 else ("sand", "sand_l")[k % 2]], tuple(n), (0, 1, 0.3), 0.38)

'''+s[i1:]
i0=s.index("def _ears():"); i1=s.index("STEPS = ")
s=s[:i0]+'''def _ears():
    """HUGE thick ears: orange back, cream rim, pink inside, dark-brown outer edge + tip (details-wueste row 1 DETAIL A)."""
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 26, -54, 148), "Head")
        A, B = p3(s * 26, -60, 142), p3(s * 70, -32, 226); n = V((s * 0.62, -0.78, 0.1)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        if (sd.x * s) < 0: sd = -sd                                                # sd points to the OUTER edge
        W, T = 0.36, 0.14
        sec = lambda k, w, t0, t1, o=0.0: [A + u * k + sd * (x * w + o) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        R = ((0.0, 0.78), (0.2, 1.0), (0.5, 0.86), (0.74, 0.56), (0.9, 0.3), (1.0, 0.06))
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in R], lambda j: M["sand_l" if j in (3, 4) else "sand"])
        pk.bp.loft(q, [sec(k, W * f * 0.92, T / 2 - 0.02, T / 2 + 0.02) for k, f in R[:-1]], lambda j: M["cream" if j % 2 else "cream2"])     # cream rim
        pk.bp.loft(q, [sec(k, W * f, T / 2 + 0.01, T / 2 + 0.04, -0.03) for k, f in ((0.08, 0.5), (0.3, 0.64), (0.55, 0.5), (0.76, 0.24))], lambda j: M["pink" if j in (3, 4) else "pink2"])
        for k0, k1 in ((0.38, 0.62), (0.62, 0.84), (0.84, 1.0)):                    # dark outer edge + tip
            w0, w1 = W * pk.lerp([(k, f) for k, f in R], k0)[0], W * pk.lerp([(k, f) for k, f in R], k1)[0]
            pk.bp.bar(q, A + u * k0 + sd * (w0 * 0.98), A + u * k1 + sd * (w1 * 0.98), n, 0.07, T + 0.07, M["dark" if k0 < 0.8 else "dtip"])
        pk.bp.loft(q, [sec(k, W * f * 1.04, -T / 2 - 0.01, T / 2 + 0.03) for k, f in ((0.84, 0.36), (0.92, 0.24), (1.0, 0.08))], lambda j: M["dtip" if j % 2 else "dark"])

'''+s[i1:]
open(f,"w",encoding="utf8").write(s)
