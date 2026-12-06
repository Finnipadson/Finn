f = "C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/BubbleSafari/Pets/_petkit.py"
s = open(f, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
# thicker flowers (concept: chunky raised petal blocks)
rep('''def flower(q, c, n, r, kind="petal", seed=0.0, centre=("yolk", "yolk2")):
    """5 chunky petal blocks + raised centre, facing n (c, r in px). kind and kind+'2' must be colours."""
    n, u, s = frame(n); C = p3(*c); r /= 100; k2 = kind + "2" if kind + "2" in M else kind
    for i in range(5):
        a = math.pi / 2 + seed + 2 * math.pi * i / 5; pc = C + (s * math.cos(a) + u * math.sin(a)) * r * 0.55; ps, pu = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)
        bp.loft(q, [oct_pts(pc - n * 0.012, pu, ps, r * 0.36, r * 0.44, 0.4), oct_pts(pc + n * 0.012, pu, ps, r * 0.33, r * 0.41, 0.4)], M[kind if i % 2 else k2])
    bp.loft(q, [oct_pts(C, s, u, r * 0.3, r * 0.3, 0.35), oct_pts(C + n * 0.035, s, u, r * 0.24, r * 0.24, 0.35)], lambda j: M[centre[j % 2]])''',
'''def flower(q, c, n, r, kind="petal", seed=0.0, centre=("yolk", "yolk2"), th=None, leaves=False):
    """5 chunky petal blocks (thickness th px, default r * 0.3, min 3) + raised centre block, facing n (c, r in px).
    kind and kind+'2' must be colours; each petal is two-tone (light tip, darker base). leaves=True: 2 green leaves under it."""
    n, u, s = frame(n); C = p3(*c); r /= 100; k2 = kind + "2" if kind + "2" in M else kind; T = max(3.0, r * 30 if th is None else th) / 200
    for i in range(5):
        a = math.pi / 2 + seed + 2 * math.pi * i / 5; ps, pu = s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)
        pc = C + ps * r * 0.58; pb = C + ps * r * 0.3
        bp.loft(q, [oct_pts(pc - n * T, pu, ps, r * 0.36, r * 0.42, 0.4), oct_pts(pc + n * T, pu, ps, r * 0.33, r * 0.39, 0.4)], M[kind])
        bp.loft(q, [oct_pts(pb - n * T * 0.6, pu, ps, r * 0.26, r * 0.2, 0.35), oct_pts(pb + n * T * 1.25, pu, ps, r * 0.24, r * 0.18, 0.35)], M[k2])
    bp.loft(q, [oct_pts(C, s, u, r * 0.28, r * 0.28, 0.3), oct_pts(C + n * (T * 2.6), s, u, r * 0.22, r * 0.22, 0.3)], lambda j: M[centre[j % 2]])
    if leaves:
        for k in (-1, 1):
            d = (s * k * 0.9 - u * 0.5).normalized(); leaf(q, C - n * T + d * r * 0.3, C - n * T + d * r * 1.45, n, r * 55, LF[(k > 0) + int(seed * 3) % 2], 3.5, 2.0)''')
# toadstool: flatter dome, raised dots in 2 sizes, more dots
rep('''    rings = [(-0.12, 0.7), (-0.02, 1.0), (0.2, 1.02), (0.42, 0.86), (0.58, 0.58), (0.66, 0.2)]''',
    '''    rings = [(-0.12, 0.72), (-0.02, 1.0), (0.16, 1.02), (0.34, 0.88), (0.48, 0.6), (0.55, 0.2)]''')
rep('''def toadstool(q, base, n, h, r, seed=0, cap=("red", "red_d"), dot="dot", stem=("stem", "stem_l"), dots=5):''',
    '''def toadstool(q, base, n, h, r, seed=0, cap=("red", "red_d"), dot="dot", stem=("stem", "stem_l"), dots=7):''')
rep('''    for i in range(dots):                                                           # dots on the dome
        t = 2 * math.pi * i / dots + rnd.uniform(-0.3, 0.3); k = 0.35 + 0.1 * (i % 2)
        p = C + nn * (R * (0.5 + 0.08 * (i % 2))) + (s * math.cos(t) + u * math.sin(t)) * R * 0.62; dn = (nn * 0.8 + (s * math.cos(t) + u * math.sin(t))).normalized()
        pillow(q, tuple(p * 100), (r * 0.17, r * 0.06, r * 0.17), M[dot], tuple(dn), tuple(nn), 0.35, 0.9)
    pillow(q, tuple((C + nn * (R * 0.66)) * 100), (r * 0.16, r * 0.05, r * 0.16), M[dot], tuple(nn), tuple(u), 0.35, 0.9)''',
'''    for i in range(dots):                                                           # raised dot blocks, 2 sizes, on the dome side
        t = 2 * math.pi * i / dots + rnd.uniform(-0.3, 0.3); big = i % 2 == 0; rad = R * (0.74 if big else 0.6)
        p = C + nn * (R * (0.3 if big else 0.42)) + (s * math.cos(t) + u * math.sin(t)) * rad; dn = (nn * 0.9 + (s * math.cos(t) + u * math.sin(t))).normalized()
        pillow(q, tuple(p * 100), (r * (0.17 if big else 0.12), r * 0.09, r * (0.17 if big else 0.12)), M[dot], tuple(dn), tuple(nn), 0.3, 0.88)
    pillow(q, tuple((C + nn * (R * 0.55)) * 100), (r * 0.17, r * 0.08, r * 0.17), M[dot], tuple(nn), tuple(u), 0.3, 0.88)''')

s += r'''

# ================================================================ Runde 3 (DETAILPLAN.md Phase 1): neue Bausteine
def box(q, c, s, u, n, hs, hu, hn, mat, taper=1.0):
    """Block centred at c (world) with half sizes along side s, up u, normal n (BU); taper < 1 shrinks the +n face."""
    lo = [c - n * hn + s * (x * hs) + u * (z * hu) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [c + n * hn + s * (x * hs * taper) + u * (z * hu * taper) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bp.hexa(q, lo, hi, mat)

EAR_SHAPE = ((0.0, 0.62), (0.15, 0.9), (0.35, 1.0), (0.55, 0.97), (0.72, 0.84), (0.86, 0.62), (0.95, 0.38), (1.0, 0.18))
def ohr(q, base, tip, n, w, th, rim, inner=None, rows=9, shape=EAR_SHAPE, step=3.0, tip_key=None, tip_from=0.8, tufts=None, seed=1, rimw=0.22):
    """Ear from stacked block rows with a stepped outline (concept pixel edges, NOT a smooth card):
    base/tip px, n = direction the inner side faces, w = max width px, th = thickness px (>= 8: never a stick in 3/4).
    rim = (key, key2) outer colours; inner = (dark edge, mid, light centre) keys of the inner side (gradient, light in the middle);
    tip_key = dark tip colour from tip_from (0..1); tufts = key: cream fur tufts along the inner edge (fennec)."""
    rnd = random.Random(seed); A, B = p3(*base), p3(*tip); L = (B - A).length; ua = (B - A) / L; nn = V(n) - ua * V(n).dot(ua); nn.normalize(); sd = ua.cross(nn)
    wf = lambda t: next((a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]) for a, b in zip(shape, shape[1:]) if t <= b[0]), shape[-1][1])
    hl = L / rows / 2; T = th / 200
    for i in range(rows):
        t = (i + 0.5) / rows; hw = round(w * wf(t) / 2 / step) * step / 100 + rnd.choice((0, 0, step / 200)); c = A + ua * (L * t) + sd * rnd.uniform(-0.004, 0.004)
        rk = tip_key if tip_key and t >= tip_from else rim[i % len(rim)]
        box(q, c, sd, ua, nn, hw, hl * 1.02, T, M[rk])
        if inner and t < 0.9 and not (tip_key and t >= tip_from):
            iw = hw * (1 - rimw * 2) * (0.9 if t > 0.75 else 1.0)
            if iw > 0.01:
                box(q, c + nn * (T + 0.006), sd, ua, nn, iw, hl * 0.98, 0.008, M[inner[0]])                              # dark inner edge
                box(q, c + nn * (T + 0.014), sd, ua, nn, iw * 0.72, hl * 0.98, 0.006, M[inner[1]])                        # mid
                if 0.12 < t < 0.75: box(q, c + nn * (T + 0.02), sd, ua, nn, iw * 0.4, hl * 0.98, 0.005, M[inner[2]])     # light centre
        if tufts and 0.1 < t < 0.7 and i % 2 == 0:
            for k in (-1, 1):
                box(q, c + nn * (T + 0.01) + sd * (k * hw * 0.62), sd, ua, nn, hw * 0.22, hl * 0.9, 0.012, M[tufts], 0.85)

def pfote(q, c, w, d, h, keys, toes=3, toe=None, claw=None, claw_len=0.0, fwd=(0, -1, 0)):
    """Paw: chunky pad block (c px, half sizes w, d, h px) + `toes` separate toe blocks in front (lighter `keys[1]`) +
    optional claws (key) sticking out claw_len px. keys = (paw, toe)."""
    f = V(fwd).normalized(); up = V((0, 0, 1)); sd = f.cross(up).normalized(); C = p3(*c)
    pillow(q, c, (w, d, h), lambda j: M[keys[0]], tuple(f), (0, 0, 1), 0.3)
    tw = toe or (w * 2 / toes * 0.42)
    for k in range(toes):
        x = (k - (toes - 1) / 2) * (w * 2 / toes) * 0.98 / 100; p = C + sd * x + f * (d / 100) - up * (h * 0.25 / 100)
        box(q, p + f * (tw * 0.6 / 100), sd, up, f, tw / 100, h * 0.62 / 100, tw * 0.75 / 100, M[keys[1]], 0.85)
        if claw: bp.chunk(q, p + f * (tw * 1.2 / 100) - up * (h * 0.3 / 100), p + f * ((tw * 1.2 + claw_len) / 100) - up * (h * 0.55 / 100), up, tw * 0.55 / 100, tw * 0.45 / 100, 0.02, 0.012, M[claw], 0.3)

def auge_gelb(q, c, n, rx=10.0, rz=10.0, cols=("ink", "yel", "eye", "shine"), pupil=(0.42, 0.62), e0=-0.06):
    """Concept 'yellow eye' (toads, frogs, ducks, owls, desert): THIN dark rim, yellow iris, black square pupil, one white
    highlight top image-left. Not a thick goggle ring. Returns E like eye()."""
    n, u, sd = frame(n); C = p3(*c); E = lambda a, b, e: C + sd * (a / 100) + u * (b / 100) + n * e
    sq = lambda ax, az, e, dx=0.0, dz=0.0, ch=0.28: [E(dx + x * ax, dz + z * az, e) for x, z in ((-1 + ch, -1), (1 - ch, -1), (1, -1 + ch), (1, 1 - ch), (1 - ch, 1), (-1 + ch, 1), (-1, 1 - ch), (-1, -1 + ch))]
    rim, iris, pup, sh = cols
    bp.loft(q, [sq(rx + 1.2, rz + 1.2, e0), sq(rx + 1.2, rz + 1.2, 0.01)], M[rim])
    bp.loft(q, [sq(rx, rz, 0.0), sq(rx - 0.4, rz - 0.4, 0.02)], M[iris])
    bp.loft(q, [sq(rx * pupil[0], rz * pupil[1], 0.0, 0, -rz * 0.05, 0.15), sq(rx * pupil[0] * 0.95, rz * pupil[1] * 0.95, 0.03, 0, -rz * 0.05, 0.15)], M[pup])
    bp.loft(q, [sq(rx * 0.24, rz * 0.24, 0.02, -rx * 0.42, rz * 0.4, 0.3), sq(rx * 0.21, rz * 0.21, 0.04, -rx * 0.42, rz * 0.4, 0.3)], M[sh])
    return E

def braue(q, E, rx, rz, key, s, w=None, th=4.5, lift=3.0, drop=7.0, depth=0.06):
    """Stern wedge brow above an eye (E from eye()/auge_gelb()): high and thin outside, low and thick at the nose.
    s = +1 for its LEFT eye, -1 for its right eye. Colour = dark tone of the fur (owl / arctic fox: light!)."""
    w = w or rx * 1.25; i = -s; z0 = rz + lift
    pts = [(i * w, z0 - drop * 0.35), (-i * w, z0 + drop * 0.65), (-i * w, z0 + drop * 0.65 + th * 0.6), (i * w, z0 - drop * 0.35 + th * 1.35)]
    lo = [E(a, b, -0.03) for a, b in pts]; nn = (E(0, 0, 1) - E(0, 0, 0)).normalized(); hi = [x + nn * depth for x in lo]
    bp.hexa(q, lo, hi, M[key])

def kristall(q, p, d, r, h, keys, sides=6, turn=0.5):
    """Long hexagonal crystal prism with a point (concept crystals): p px base, d direction, r/h px. keys = (light, mid, dark)
    facets alternate - only `mid` should glow (see LIGHT_GLOW), so the facets stay readable."""
    b, dd = p3(*p), V(d).normalized(); sd = dd.cross(V((0, 1, 0)) if abs(dd.y) < 0.9 else V((1, 0, 0))).normalized(); u = dd.cross(sd)
    ring = lambda t, k: [b + dd * (h / 100 * t) + (sd * math.cos(a) + u * math.sin(a)) * (r / 100 * k) for a in [2 * math.pi * (i + turn) / sides for i in range(sides)]]
    bp.loft(q, [ring(-0.05, 0.8), ring(0.15, 1.0), ring(0.62, 1.0), ring(0.78, 0.72), ring(1.0, 0.04)], lambda j: M[keys[j % len(keys)]])
def kristalle(q, p, n, count, r, h, keys_list, spread=0.45, seed=1, ring=8.0):
    """Cluster: count crystals around p (px) leaning out from n; keys_list = [(light, mid, dark), ...] used in turn."""
    rnd = random.Random(seed); nn = V(n).normalized(); _, u, sd = frame(nn)
    for i in range(count):
        a = 2 * math.pi * i / max(count, 1) + rnd.uniform(-0.3, 0.3); o = (sd * math.cos(a) + u * math.sin(a)) * (0 if i == 0 else 1)
        f = 1.0 if i == 0 else rnd.uniform(0.55, 0.8)
        kristall(q, tuple(V(p) + o * ring), tuple(nn + o * spread), r * f, h * f, keys_list[i % len(keys_list)])

def moos2(q, pts, seed=1, size=(6, 10), keys=("moss_l", "moss", "moss_d"), height=(1, 3), sprouts=0, sprout_key=("leafl", "leaf")):
    """Moss cushions (concept: irregular block heaps in 3 greens, NOT a regular carpet or key caps).
    pts = [(p px, normal)]; per point a heap of 2-4 blocks of different size, stacked 1-3 high, random tone.
    sprouts = share of points that get a two-leaf sprout."""
    rnd = random.Random(seed)
    for p, n in pts:
        n = V(n).normalized(); _, u, sd = frame(n); up = (0, 0, 1) if abs(n.z) < 0.85 else (0, 1, 0); P = V(p)
        for k in range(rnd.randint(2, 4)):
            r = rnd.uniform(*size) * (1 - 0.18 * k); o = (sd * rnd.uniform(-1, 1) + u * rnd.uniform(-1, 1)) * r * 0.7
            lift = r * (0.35 + 0.55 * min(k, rnd.randint(*height) - 1))
            pillow(q, tuple(P + o + n * lift), (r, r * rnd.uniform(0.55, 0.8), r * rnd.uniform(0.8, 1.1)), M[keys[rnd.randrange(len(keys))]], tuple(n), up, 0.18, 0.9)
        if rnd.random() < sprouts: sprout(q, tuple(P + n * (size[1] * 1.1)), tuple(n), rnd.uniform(9, 13), sprout_key, rnd.random())
def moss_drip(q, top, down, n, length, w=6.0, keys=("moss", "moss_d", "moss_l"), seed=1):
    """Moss strand dripping down a side: top px, down = direction along the surface, n = outward normal; blocks shrink downward."""
    rnd = random.Random(seed); d, n = V(down).normalized(), V(n).normalized(); k = 0.0
    while k < length:
        r = w * (1 - 0.5 * k / length); pillow(q, tuple(V(top) + d * k + n * (r * 0.4)), (r, r * 0.6, r * 0.9), M[keys[rnd.randrange(len(keys))]], tuple(n), tuple(-d), 0.2, 0.9); k += r * 1.5
def sprout(q, p, n, h, keys=("leafl", "leaf"), seed=0.0):
    """Two-leaf sprout: short stem + 2 small leaves (moss turtle, otter)."""
    n = V(n).normalized(); _, u, sd = frame(n); P = p3(*p); T = P + n * (h * 0.55 / 100)
    bp.chunk(q, P, T, u, 0.018, 0.018, 0.014, 0.014, M[keys[1]], 0.3)
    a = seed * math.pi
    for k in (-1, 1):
        d = (sd * math.cos(a) + u * math.sin(a)) * k + n * 0.5; leaf(q, T, T + d.normalized() * (h * 0.6 / 100), n, h * 0.45, (keys[0], keys[1]), 3.0, 1.5)
'''
open(f, "w", encoding="utf-8").write(s); print("ok")
