"""Passform: zieht ein fertig gebautes Pet weich auf die gemessenen Umrisse des Blatts (FRONT: x/z, SIDE: y/z).
Randpunkte Modell <-> Vorlage werden paarweise verglichen, die Verschiebung wird mit einer Gauss-Glocke geglaettet und auf ALLE Punkte
(und Gelenk-Drehpunkte) angewendet - Bloecke bleiben Bloecke, nur Proportionen aendern sich. Aufruf aus _petkit.main(passform=...)."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
C = 2.0                                                                         # Rasterweite px
def _objs(name): return [o for o in bpy.data.collections[f"BK_{name}"].all_objects if o.type == "MESH"]
def _tris(objs, W):
    T, k = [], 0
    for o in objs:
        me = o.data; me.calc_loop_triangles(); a = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", a); T.append(a.reshape(-1, 3) + k); k += len(me.vertices)
    return np.concatenate(T)
def _sil(P2, T, lo, shape):
    """Silhouette (bool) aus Dreiecken durch dichte Punktproben."""
    A = (P2[T] - lo) / C; m = np.zeros(shape, bool)
    L = np.maximum.reduce([np.abs(A[:, 0] - A[:, 1]).max(1), np.abs(A[:, 1] - A[:, 2]).max(1), np.abs(A[:, 2] - A[:, 0]).max(1)]); n = np.clip(np.ceil(L / 0.8).astype(int), 1, 80)
    for k in np.unique(n):
        S = A[n == k]; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij"); q = i + j <= k; u, v = i[q] / k, j[q] / k
        for s in range(0, len(S), 4000):
            B = S[s:s + 4000]; p = B[:, None, 0] * (1 - u - v)[None, :, None] + B[:, None, 1] * u[None, :, None] + B[:, None, 2] * v[None, :, None]
            x, z = p[..., 0].astype(int).ravel(), p[..., 1].astype(int).ravel(); g = (x >= 0) & (z >= 0) & (x < shape[1]) & (z < shape[0]); m[z[g], x[g]] = True
    return m
def _edge(m):
    p = np.pad(m, 1); inn = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]; z, x = np.nonzero(m & ~inn); nx = p[1:-1, :-2].astype(float) - p[1:-1, 2:]; nz = p[:-2, 1:-1].astype(float) - p[2:, 1:-1]
    N = np.stack([nx[z, x], nz[z, x]], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); return np.stack([x, z], 1).astype(float) + 0.5, N
def _match(a, na, b, nb, far):
    """fuer jeden Randpunkt a der naechste Randpunkt b mit aehnlicher Richtung; zu weit weg -> kein Paar."""
    D = np.sqrt(((a[:, None] - b[None]) ** 2).sum(-1)) + 14 / C * (1 - (na @ nb.T)); i = D.argmin(1); ok = D[np.arange(len(a)), i] < far; return i, ok
def _inseln(objs):
    """Nummer des zusammenhaengenden Blocks (lose Schale) je Punkt."""
    E, k = [], 0
    for o in objs:
        me = o.data; a = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", a); E.append(a.reshape(-1, 2) + k); k += len(me.vertices)
    E = np.concatenate(E); L = np.arange(k)
    while True:
        m = np.minimum(L[E[:, 0]], L[E[:, 1]]); N = L.copy(); np.minimum.at(N, E[:, 0], m); np.minimum.at(N, E[:, 1], m); N = N[N]
        if (N == L).all(): break
        L = N
    G = []                                                                      # Gruppen (Blume, Ohr, Auge ...) bleiben als Ganzes zusammen
    for o in objs:
        a = np.zeros(len(o.data.vertices), np.int32); t = o.data.attributes.get("gruppe"); t and t.data.foreach_get("value", a); G.append(a)
    G = np.concatenate(G); L = np.where(G > 0, k + G, L)
    return np.unique(L, return_inverse=True)[1]
def _bloecke(A, B, L, lam=50.0, smax=1.2, dreh=0.3, scher=0.07):
    """Jeder Block behaelt seine Form: Verschiebung + Drehung + begrenzte Streckung statt freier Verformung (A Ausgang, B Ziel)."""
    n = np.bincount(L).astype(float); mean = lambda q: np.stack([np.bincount(L, q[:, t]) for t in range(3)], 1) / n[:, None]
    ca, cb = mean(A), mean(B); a, b = A - ca[L], B - cb[L]; dot = lambda u, v: np.stack([np.bincount(L, u[:, i] * v[:, j]) for i in range(3) for j in range(3)], 1).reshape(-1, 3, 3) / n[:, None, None]
    R = np.eye(3) * lam; X = np.linalg.solve(dot(a, a) + R, dot(a, b) + R); sy, an = (X + X.transpose(0, 2, 1)) / 2, (X - X.transpose(0, 2, 1)) / 2; D = np.clip(np.einsum("kii->ki", sy), 1 / smax, smax)
    X = np.clip(sy, -scher, scher) * (1 - np.eye(3)) + np.einsum("ki,ij->kij", D, np.eye(3)) + np.clip(an, -dreh, dreh)
    return np.einsum("ki,kij->kj", a, X[L]) + cb[L]
def iou(a, b): return (a & b).sum() / max((a | b).sum(), 1)
def fit(name, sheet, side_az=90, front_az=0, sigmas=(46, 34, 26, 20, 16, 13, 11, 10), far=34.0, sym=True, step=0.8, maxmove=None, views=("front", "side"), keep=None, starr=0.35, frei=("Body", "Cape", "Laub"), smax=1.16, grob=(), weich=False, fein=11.0, fein_s=(16, 14, 12, 11, 10), runden=4, mix=0.0, paare=False):
    """grob = Teile (Geweih, Krallen), die nur grossraeumig mitgehen; keep = Liste von (Teil, Faktor): diese Teile nur anteilig verformen (z. B. Gesicht)."""
    bpy.context.view_layer.update(); objs = _objs(name); P = []
    for o in objs:
        a = np.empty(len(o.data.vertices) * 3, np.float64); o.data.vertices.foreach_get("co", a); M = np.array(o.matrix_world); P.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    ct = np.cumsum([0] + [len(p) for p in P]); P = np.concatenate(P) * 100; T = _tris(objs, None); T = T[np.ptp(P[T], axis=1).max(1) > 0.05]
    piv = np.array([o.matrix_world.translation for o in objs]) * 100; P0, piv0 = P.copy(), piv.copy(); Hm = P[:, 2].max() - P[:, 2].min(); P[:, 2] -= P0[:, 2].min(); piv[:, 2] -= P0[:, 2].min()
    th = math.radians(side_az); fa = math.radians(front_az); U = {"front": np.array([math.cos(fa), math.sin(fa)]), "side": np.array([math.cos(th), math.sin(th)])}          # Bild-x aus (x, y)
    K = {}
    def raster(m, W=None):                                                     # Maske auf das Messraster, Mitte = Bildmitte
        s = Hm / m.shape[0]; h, w = m.shape; pad = 60; W = W or w * s; gh, gw = int((h * s + 2 * pad) / C), int((W + 2 * pad) / C)
        zi = ((np.arange(gh) + .5) * C - pad) / s; xi = ((np.arange(gw) + .5) * C - pad - (W - w * s) / 2) / s; zz, xx = zi.astype(int), xi.astype(int); ok = (zi >= 0) & (zi < h); ox = (xi >= 0) & (xi < w)
        g = np.zeros((gh, gw), bool); g[np.ix_(ok, ox)] = m[np.ix_(zz[ok], xx[ox])]; return g
    for v in views:
        if v not in sheet: continue
        m = sheet[v]["mask"][::-1]; s = Hm / m.shape[0]; h, w = m.shape; pad = 60; g = raster(m)
        if v == "front" and mix and "back" in sheet:                             # Blatt widerspricht sich vorne/hinten: Ziel = Mittelweg der beiden Umrisse
            r = raster(sheet["back"]["mask"][::-1][:, ::-1], w * s); r = max((np.roll(r, d, 1) for d in range(-12, 13)), key=lambda q: iou(g, q))
            def weich_(q, n=9):
                q = q.astype(float)
                for _ in range(2):
                    for ax in (0, 1): q = sum(np.roll(q, d, ax) for d in range(-n, n + 1)) / (2 * n + 1)
                return q
            z = weich_(g) * (1 - mix) + weich_(r) * mix > .5; z = np.where(g == r, g, z); print(f"MIX {name}: Blatt vorne/hinten {iou(g, r):.0%}, Ziel zu vorne {iou(g, z):.0%}, zu hinten {iou(r, z):.0%}"); g = z
        K[v] = {"m": g, "e": _edge(g), "lo": np.array([-w * s / 2 - pad, -pad])}
    def proj(Q, v): return np.stack([Q[:, :2] @ U[v], Q[:, 2]], 1)
    # Startlage: Modell je Ansicht waagrecht auf die Vorlage schieben (nur Messung, front bleibt mittig)
    for v, k in K.items():
        b = _sil(proj(P, v), T, k["lo"], k["m"].shape); best = max(range(-30, 31), key=lambda d: iou(k["m"], np.roll(b, d, 1))) if v == "side" or not sym or front_az else 0
        k["lo"][0] -= best * C; k["iou0"] = iou(k["m"], np.roll(b, best, 1))
    def smooth(q, a, d, sg):                                                   # Gauss-Mittel der Verschiebungen auf Raster, dann bilinear
        G = 6.0; lo = np.minimum(q.min(0), a.min(0)) - G; n = np.ceil((np.maximum(q.max(0), a.max(0)) - lo) / G).astype(int) + 2
        gx = lo[0] + np.arange(n[0]) * G; gz = lo[1] + np.arange(n[1]) * G; wx = np.exp(-((gx[:, None] - a[None, :, 0]) ** 2) / (2 * sg * sg)); wz = np.exp(-((gz[:, None] - a[None, :, 1]) ** 2) / (2 * sg * sg))
        W = np.einsum("ik,jk->ij", wx, wz) + 0.6; F = np.stack([np.einsum("ik,jk,k->ij", wx, wz, d[:, t]) / W for t in (0, 1)], -1)
        r = (q - lo) / G; i = r.astype(int); f = r - i; g = lambda a_, b_: F[i[:, 0] + a_, i[:, 1] + b_]
        return (g(0, 0) * ((1 - f[:, 0]) * (1 - f[:, 1]))[:, None] + g(1, 0) * (f[:, 0] * (1 - f[:, 1]))[:, None] + g(0, 1) * ((1 - f[:, 0]) * f[:, 1])[:, None] + g(1, 1) * (f[:, 0] * f[:, 1])[:, None])
    Q = np.concatenate([P, piv]); n0 = len(P); hist = []
    wt = np.ones(len(Q))
    for kk, f in (keep or ()):
        for i, o in enumerate(objs):
            if o.name.startswith(f"{name}_{kk}"): wt[ct[i]:ct[i + 1]] = f; wt[n0 + i] = f
    INS = _inseln(objs); P_ur = P.copy(); H_ = []
    for o in objs:
        a = np.zeros(len(o.data.vertices), np.int32); t = o.data.attributes.get("haut"); t and t.data.foreach_get("value", a); H_.append(a)
    HAUT = np.concatenate(H_) > 0; GR = np.zeros(len(Q), bool)
    for i, o in enumerate(objs):
        if any(o.name.startswith(f"{name}_{k}") for k in grob): GR[ct[i]:ct[i + 1]] = True; GR[n0 + i] = True
    if weich: starr = 0
    def fest(B): return B if weich else np.where(HAUT[:, None], B, _bloecke(P_ur, B, INS))
    for sigmas, far, steif in ((sigmas, far, True), ((26, 20, 16, 13, 12), far * 0.6, True), ((20, 16, 13, 12, 11), far * 0.45, True), (tuple(fein_s), fein, False))[:runden]:
        P_start = Q.copy(); bestQ, bestS = Q.copy(), -1
        for it in range(len(sigmas) + 1):
            dx, dy, dz, r = np.zeros(len(Q)), np.zeros(len(Q)), [], {}
            for v, k in K.items():
                q = proj(Q, v); b = _sil(q[:n0], T, k["lo"], k["m"].shape); r[v] = iou(k["m"], b)
                if it == len(sigmas): continue
                sg = sigmas[it]; (ce, cn), (me, mn) = k["e"], _edge(b); i, ok = _match(me, mn, ce, cn, far / C); j, ok2 = _match(ce, cn, me, mn, far / C)
                a = np.concatenate([me[ok], me[j[ok2]]]); d = np.concatenate([ce[i[ok]] - me[ok], ce[ok2] - me[j[ok2]]]) * C; a = a * C + k["lo"]
                if v == "front" and sym and not front_az: a = np.concatenate([a, a * [-1, 1]]); d = np.concatenate([d, d * [-1, 1]])
                if len(a) > 5000: s_ = np.linspace(0, len(a) - 1, 5000).astype(int); a, d = a[s_], d[s_]
                F = smooth(q, a, d, sg) * step
                if v == "front" and sym and front_az: F2 = smooth(proj(Q * [-1, 1, 1], v), a, d, sg) * step; F = np.stack([(F[:, 0] - F2[:, 0]) / 2, (F[:, 1] + F2[:, 1]) / 2], 1)
                if v == "front": dx += F[:, 0] / U["front"][0]
                else: dy += F[:, 0] / U["side"][1]
                dz.append(F[:, 1])
            hist.append(r); sc = sum(r.values()) + min(r.values())
            if sc > bestS: bestS, bestQ = sc, Q.copy()
            if it == len(sigmas): break
            w = np.where(GR & (sigmas[it] < 24), 0, wt); Q[:, 0] += dx * w; Q[:, 1] += dy * w; Q[:, 2] += np.mean(dz, 0) * w
        if not steif: bestQ[:n0] = fest(bestQ[:n0]); Q = bestQ; continue
        # Steifigkeit: jedes Teil ausser `frei` folgt zu `starr` nur einer affinen Streckung (0.86..1.16, wenig Scherung) - Details zerfliessen nicht
        part_of = lambda o: o.name[len(name) + 1:].split("_")[0]
        for key in {part_of(o) for o in objs} - set(frei):
            I = [i for i, o in enumerate(objs) if part_of(o) == key]; ix = np.concatenate([np.arange(ct[i], ct[i + 1]) for i in I]); A = P_start[ix]; B = bestQ[ix]
            ca, cb = A.mean(0), B.mean(0); X = np.linalg.lstsq((A - ca).T @ (A - ca) + np.eye(3) * len(A) * 4, (A - ca).T @ (B - cb) + np.eye(3) * len(A) * 4, rcond=None)[0]
            S_ = np.clip(np.diag(X), 1 / smax, smax); X = np.clip(X, -0.12, 0.12) * (1 - np.eye(3)) + np.diag(S_)
            bestQ[ix] = B * (1 - starr) + ((A - ca) @ X + cb) * starr
            for i in I: bestQ[n0 + i] = bestQ[n0 + i] * (1 - starr) + ((P_start[n0 + i] - ca) @ X + cb) * starr
        bestQ[:n0] = fest(bestQ[:n0]); Q = bestQ.copy()
    rend = {v: iou(k["m"], _sil(proj(bestQ[:n0], v), T, k["lo"], k["m"].shape)) for v, k in K.items()}
    if paare:                                                                   # linke/rechte Teile (Ohren, Fluegel, Geweih) spiegelgleich halten: Verschiebung mitteln
        ix = {o.name: i for i, o in enumerate(objs)}
        for nm, i in ix.items():
            b = nm[len(name) + 1:].split("_")[0]
            if not b.endswith("L"): continue
            j = ix.get(nm.replace(f"_{b}", f"_{b[:-1]}R", 1))
            if j is None or ct[i + 1] - ct[i] != ct[j + 1] - ct[j] or ct[i + 1] == ct[i]: continue
            S_ = np.array([-1.0, 1, 1]); a = np.arange(ct[i], ct[i + 1]); q = P_ur[a] * S_; w = P_ur[ct[j]:ct[j + 1]]; m = [np.linalg.norm(q[k:k + 500, None] - w[None], axis=2) for k in range(0, len(q), 500)]; dd = np.concatenate([x.min(1) for x in m]); c = ct[j] + np.concatenate([x.argmin(1) for x in m])
            if (dd > 1.5).mean() > .02: print("PAAR ungleich:", nm); continue
            print("PASSFORM Paar", b)
            D = (bestQ[a] - P_ur[a] + (bestQ[c] - P_ur[c]) * S_) / 2; bestQ[a] = P_ur[a] + D; back = np.concatenate([np.linalg.norm(w[k:k + 500, None] - q[None], axis=2).argmin(1) for k in range(0, len(w), 500)]); cc = np.arange(ct[j], ct[j + 1]); bestQ[cc] = P_ur[cc] + D[back] * S_
            D = (bestQ[n0 + i] - piv[i] + (bestQ[n0 + j] - piv[j]) * S_) / 2; bestQ[n0 + i] = piv[i] + D; bestQ[n0 + j] = piv[j] + D * S_
    P1, piv1 = bestQ[:n0], bestQ[n0:]; zmin = P1[:, 2].min(); P1[:, 2] -= zmin - P0[:, 2].min(); piv1[:, 2] -= zmin - P0[:, 2].min()
    mv = np.linalg.norm(P1 - P0, axis=1); print(f"PASSFORM {name} " + "  ".join(f"{v} {hist[0][v]:.0%} -> {max(hist, key=lambda r: sum(r.values()) + min(r.values()))[v]:.0%} (Ende {rend[v]:.0%})" for v in K) + f"  Weg mittel {mv.mean():.1f} px, max {mv.max():.0f} px")
    order = sorted(range(len(objs)), key=lambda i: len(_chain(objs[i]))); idx = {o.name: i for i, o in enumerate(objs)}
    for i in order:
        o = objs[i]; mw = o.matrix_world.copy(); mw.translation = Vector(piv1[i] / 100); o.matrix_world = mw; bpy.context.view_layer.update()
        Mi = np.array(o.matrix_world.inverted()); a = P1[ct[i]:ct[i + 1]] / 100; o.data.vertices.foreach_set("co", (a @ Mi[:3, :3].T + Mi[:3, 3]).ravel()); o.data.update()
def _chain(o):
    c = []
    while o.parent: o = o.parent; c.append(o)
    return c
