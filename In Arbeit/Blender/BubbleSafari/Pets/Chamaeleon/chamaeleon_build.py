"""Chamaeleon - Bubble-Safari-Pet (Wueste), Blockfiguren-Bauweise, nach ansichten-wueste.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python chamaeleon_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px, measured): lime chameleon with dark teal ring stripes, faces -Y. low body y -76..74 z 34..150 +-52, back highest at y -48..4;
#   head y -134..-62 z 54..140 with cream-yellow jaw, big yellow eyes x +-40 z 110 with stern teal lids; helmet casque rising from the
#   forehead back to z 162; SHORT bent legs: elbows out to +-70 at z 30..48, feet +-88 at z 0..12 with cream toes (2 front, 2 back);
#   tail spiral centre (y 86, z 112) outer r 48, rolled up over the back; small ridge spikes along the spine.
COL = dict(green="#A0CC48", green_l="#B4DC5C", green_d="#88B83C", edge="#E0F6B8", teal="#2D5A3E", teal_l="#5A9A64", jaw="#E2CE7C", jaw2="#CCB662",
           toe="#F0E4C4", yel="#FFD21E", dark="#1E4A3A", mouth="#2E5A2E")
FUR = ("green", "green_l", "green_d", "teal", "teal_l", "jaw", "jaw2")
green = pk.mix("green", "green_l", "green_d"); teal = pk.mix("teal", "teal_l", "teal")
BT = ((-78, 48, 120, 30), (-62, 32, 136, 44), (-38, 24, 148, 50), (-10, 22, 150, 52), (18, 24, 138, 50), (42, 30, 122, 44), (62, 42, 106, 32), (76, 56, 92, 18))

def stripe(i, j, lit=False):
    return teal(i, j) if i % 3 == 1 else green(i, j, lit)

def _body():
    q, d = part("Body", (0, 0, 80))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.75 and i < 3: return M["jaw" if (i + j) % 3 else "jaw2"]
        return stripe(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=0.62, front="green", back="teal")
    for k, y in enumerate(range(-30, 64, 13)):                                    # small ridge spikes along the spine
        z = pk.lerp(BT, y)[1]
        pk.bp.chunk(q, p3(0, y, z - 4), p3(0, y + 3, z + 9), V((0, 1, 0)), 0.08, 0.09, 0.04, 0.04, M["green_l" if k % 2 else "teal_l"], 0.3)
    for s in (1, -1):
        for y, x0 in ((-46, 40), (44, 42)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x0, y, 64), "Body")
            e = -1 if y < 0 else 1; ye, yf = y + e * 18, y + e * 40                  # SHORT bent legs: elbow out + forward/back, foot below it
            pk.limb(L, [(s * x0, y, 70, 17, 18), (s * 62, ye, 44, 15, 16)], lambda j: green(1, j, j in (2, 3, 4)), up=(0, 0, 1))
            pk.limb(L, [(s * 62, ye, 46, 14.5, 15.5), (s * 68, yf, 12, 13, 14)], lambda j: M["teal" if j % 2 else "teal_l"])
            pk.pillow(L, (s * 70, yf, 6), (15, 16, 6.5), lambda j: M["green_l" if j in (4, 5) else "green"], ch=0.3)
            for dx, dy in ((-6, -17), (6, -17), (-6, 16), (6, 16)):                  # 2 toes front, 2 back
                pk.pillow(ld, (s * (70 + dx), yf + dy, 5), (4.5, 6, 4.5), M["toe"], (0, -1 if dy < 0 else 1, 0), ch=0.4)

def _tail():
    q, d = part("Tail", (0, 60, 60), "Body")
    cy, cz = 86, 112; pts = [(0, 60, 74, 20, 20)]
    N = 42
    for k in range(N + 1):
        t = k / N; th = math.radians(-110 + 760 * t); r = 48 - 42 * t ** 0.75; w = 17 - 12 * t
        pts.append((0, cy + math.cos(th) * r, cz + math.sin(th) * r, w, w))
    for k in range(len(pts) - 1):
        pk.limb(q, [pts[k], pts[k + 1]], lambda j, k=k: M[("teal", "teal_l")[j % 2] if (k // 2) % 2 else ("green", "green_l")[j % 2]], up=(1, 0, 0))

HT = ((-136, 72, 96, 14), (-128, 62, 106, 26), (-114, 56, 118, 38), (-98, 54, 128, 46), (-80, 56, 136, 48), (-64, 62, 140, 44))
def _head():
    q, d = part("Head", (0, -96, 96), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.3: return M["jaw" if (i + j) % 3 else "jaw2"]
        return stripe(i, j, sn > 0.6)
    pk.ybody(q, HT, mat, n=18, ex=0.46, front="green_l", back="green")
    pk.pillow(q, (0, -130, 72), (30, 6, 6), lambda j: M["jaw" if j % 2 else "jaw2"], ch=0.32)                                # cream lower lip
    C = [(0, -118, 110, 20, 6), (0, -98, 126, 34, 12), (0, -74, 142, 38, 14), (0, -50, 152, 30, 12), (0, -28, 148, 16, 8)]   # helmet casque
    pk.tube(q, C, lambda i, j: M[("green_l", "green")[j % 2]] if (i // 2) % 2 == 0 else M[("teal", "teal_l")[j % 2]], n=14, ex=0.55, seed=3, cap0="green_l", cap1="teal")
    for k, (y, z) in enumerate(((-96, 140), (-74, 158), (-52, 166))):          # stepped crest blocks on top
        pk.pillow(q, (0, y, z), (6, 9, 5), M["green_l" if k % 2 else "green"], (0, 0, 1), (0, 1, 0), 0.3)
    for s in (1, -1):
        pk.line(d, [(s * 6, -138.5, 82), (s * 22, -130, 80), (s * 38, -114, 82), (s * 46, -98, 86)], 2.2, 1.4, (s, -0.3, 0), "mouth")
        pk.pillow(q, (s * 7, -136.6, 90), (2.5, 1.2, 1.6), M["mouth"], ch=0.45)
        n = (s * 0.55, -0.83, 0.05)
        for k, (rr, kk) in enumerate(((20, "green"), (18, "teal"), (16, "green_l"))):                                       # turret eye: cone of 3 rings
            pk.pillow(q, tuple(V((s * 38, -100, 104)) + V(n).normalized() * (k * 4.5)), (rr, 6, rr), M[kk], n, ch=0.3)
        E = pk.eye(q, tuple(V((s * 38, -100, 104)) + V(n).normalized() * 12.5), n, 15, 14, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(-s * 2, -1, 0.025) * 100), (4.5, 0.8, 7), M["eye"], n, ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 14, 9, -0.01), E(s * 14, 17, -0.01), V((s * 0.55, -0.83, 0.3)), 0.09, 0.09, M["teal"])        # stern lid

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Chamaeleon", "wueste", 2, COL, FUR, STEPS, HERE, passform=True, light=1.15,
        shots=[((0, -96, 112), 90, 5, 150), ((0, 86, 112), 90, 5, 150)])     # A: Kopf mit Turm-Auge von der Seite, B: Rollschwanz von der Seite
