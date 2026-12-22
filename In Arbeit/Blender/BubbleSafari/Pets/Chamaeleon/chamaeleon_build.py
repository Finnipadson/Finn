"""Chamaeleon - Bubble-Safari-Pet nach Konzepte/ansichten-wueste.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(gr="#86BE4C", gr_l="#A0D462", gr_d="#6AA03E", te="#3C8A72", te_l="#4C9E80", te_d="#2E6E66", tu="#2FA08A", cream="#D8DC98", cream2="#C2C880", bau="#55785A", bau_d="#456650", kr="#F2E2C2", rimm="#1A2620", yel="#FFD21E", yel_h="#FF9E0E", eye="#140C08", shine="#FFFFFF", brow="#2C5C5A", nas="#24401E", mund="#4A5A34")
FUR = ("gr", "gr_l", "gr_d", "te", "te_l", "te_d", "tu", "cream", "cream2", "bau", "bau_d"); fur = pk.ton(("gr", 4), ("gr_l", 3), ("gr_d", 2)); te = pk.ton(("te", 3), ("te_l", 2), ("te_d", 2)); cr = pk.ton(("cream", 2), ("cream2", 1)); ba = pk.ton(("bau", 2), ("bau_d", 1), ("te", 1))
BT = pk.dicht(((-40, 36, 106, 38), (-24, 26, 122, 44), (4, 24, 128, 47), (32, 30, 122, 44), (54, 44, 106, 34), (72, 56, 92, 22)))
def _body():
    q, d = part("Body", (0, 0, 70)); ks = ("te", "gr", "te", "gr", "gr", "te", "gr", "te", "te")
    def mat(i, j): sn = math.sin(math.radians(pk.ang(j, 24))); y = BT[min(i, len(BT) - 1)][0]; return ba(i, j) if sn < -.62 else (te if int((y + 40 + 5 * sn) // 11) % 2 == 0 else fur)(i, j)
    pk.ybody(q, BT, mat, n=24, ex=.72, front="bau", back="te")
    for y, z0, h in ((-30, 120, 24), (-14, 124, 30), (0, 126, 32), (12, 124, 12), (26, 120, 9), (40, 112, 8)): pk.quader(q, -9, 9, y - 8, y + 7, z0 - 8, z0 + h, ("gr_l", "gr", "gr", "te", "gr_l", "te")[(y + 30) // 14])
    for s in (1, -1):
        for y, z, w, h, k in ((-22, 114, 15, 14, "te_l"), (-6, 112, 14, 16, "gr_l"), (10, 110, 13, 15, "te"), (24, 104, 13, 16, "gr"), (-18, 92, 14, 18, "gr_l"), (4, 88, 14, 18, "te_l"), (20, 82, 13, 18, "gr_l"), (36, 90, 12, 16, "te")): pk.fleck(q, "left" if s > 0 else "right", y, z, w, h, k, 4)
        for vv, H_, K_, F_ in ((True, (40, -18, 52), (68, -14, 50), (64, -32, 14)), (False, (32, 44, 60), (62, 42, 62), (62, 64, 14))):
            l, _ = part(f"Leg{'F' if vv else 'B'}{LR(s)}", (s * H_[0], H_[1], H_[2]), "Body"); pk.tube(l, [(s * (H_[0] - 8), H_[1], H_[2], 13, 14), (s * H_[0], H_[1], H_[2] + 2, 15, 16), (s * K_[0], K_[1], K_[2], 15, 16)], lambda i, j: fur(i, j) if i % 3 else te(i, j), 14, seed=4, cap1="gr", ex=.75); pk.tube(l, [(s * K_[0], K_[1], K_[2] + 6, 14, 14), (s * (K_[0] + 2), (K_[1] + F_[1]) / 2, (K_[2] + F_[2]) / 2, 12, 12), (s * F_[0], F_[1], F_[2] - 4, 12, 12)], lambda i, j: te(i, j) if i % 3 == 1 else fur(i, j), 14, seed=5, cap1="gr_d", ex=.75)
            with grp(l): pk._pillow0(l, (s * F_[0], F_[1] - 3, 9), (19, 14, 8.5), M["gr"], ch=.25); pk.zehen(l, s * F_[0], F_[1] - 12, 8.5, 3, 12.5, 13, 16, ("gr", "gr_l"), "kr", 9, .25)
HT = pk.dicht(((-128, 56, 92, 20), (-120, 50, 98, 34), (-104, 46, 104, 46), (-80, 44, 112, 51), (-54, 44, 118, 50), (-34, 48, 116, 44)))
def _head():
    q, d = part("Head", (0, -36, 76), "Body"); pk.ybody(q, HT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.4 else fur(i, j), n=24, ex=.58, front="gr", back="te")
    with grp(q):
        pk.quader(q, -17, 17, -136, -112, 70, 94, "gr_l"); pk.quader(q, -10, 10, -138, -110, 88, 99, "gr"); [pk.quader(q, s * 8, s * 13, -138, -132, 80, 85, "nas") for s in (1, -1)]; pk.quader(q, -30, 30, -132, -104, 62, 71, "cream"); pk.quader(q, -29, 29, -130, -104, 52, 60, "cream2"); pk.quader(q, -30, 30, -129, -104, 59, 63, "mund")
        for s in (1, -1): pk.quader(q, s * 28, s * 46, -120, -84, 62, 72, "cream"); pk.quader(q, s * 28, s * 45, -118, -84, 53, 60, "cream2"); pk.quader(q, s * 28, s * 45.5, -118, -84, 59.5, 62.5, "mund")
    for s in (1, -1):
        blick(q, s, 34, 86, 12, 11.5, 5, .6, ("rimm", "yel", "eye", "shine"), "brow", 8, 9, (-.74, .1), hoch=1, rand=2.4, yel2="yel_h"); pk.quader(q, s * 44, s * 54, -92, -56, 68, 80, "te"); pk.quader(q, s * 46, s * 55, -70, -44, 80, 100, "gr"); pk.quader(q, s * 44, s * 53, -58, -34, 100, 114, "gr_l")
        # Stirnfaecher: Platten steigen nach hinten an
        for k, (x, y0, y1, z0, z1, key) in enumerate(((22, -112, -86, 100, 112, "te"), (24, -96, -68, 106, 122, "gr"), (26, -80, -50, 112, 131, "te_l"), (27, -62, -32, 114, 138, "gr_l"), (28, -46, -18, 114, 140, "te"), (40, -84, -56, 104, 120, "gr_l"), (42, -64, -36, 108, 128, "te_d"), (42, -46, -22, 108, 130, "gr"))): 
            w = 8; pk.bp.hexa(q, [p3(s * (x - w), y0, z0 - 8), p3(s * (x - w), y1, z0 - 4), p3(s * (x - w), y1, z1), p3(s * (x - w), y0, z0 + (z1 - z0) * .35)], [p3(s * (x + w), y0, z0 - 8), p3(s * (x + w), y1, z0 - 4), p3(s * (x + w), y1, z1 - 3), p3(s * (x + w), y0, z0 + (z1 - z0) * .3)], M[key])
    for k, (y0, y1, z0, z1) in enumerate(((-126, -104, 96, 106), (-108, -84, 104, 118), (-88, -62, 112, 131), (-66, -40, 120, 145), (-44, -16, 124, 158))): pk.bp.hexa(q, [p3(-10, y0, z0 - 6), p3(-10, y1, z0 - 6), p3(-10, y1, z1), p3(-10, y0, z0 + 5)], [p3(10, y0, z0 - 6), p3(10, y1, z0 - 6), p3(10, y1, z1), p3(10, y0, z0 + 5)], M[("gr_l", "gr", "gr_l", "gr", "gr_l")[k]])
def _tail():
    q, d = part("Tail", (0, 62, 74), "Body"); C = [(0, 58, 74, 19, 18), (0, 84, 66, 16, 15), (0, 108, 74, 14, 13), (0, 122, 94, 13, 12), (0, 125, 118, 12, 11.5), (0, 116, 142, 11.5, 11), (0, 94, 156, 11, 10.5), (0, 70, 152, 10.5, 10), (0, 54, 134, 10, 9.5), (0, 56, 114, 9, 9), (0, 72, 104, 8.5, 8.5), (0, 88, 110, 8, 8), (0, 90, 124, 7, 7), (0, 78, 128, 6.5, 6.5)]
    pk.tube(q, C, lambda i, j: (te if (i // 2) % 3 == 1 else fur if (i // 2) % 3 == 0 else pk.ton(("tu", 2), ("te_l", 1)))(i, j), 12, seed=3, cap1="gr_l", sub=2, ex=.75)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Chamaeleon", "wueste", 2, COL, FUR, STEPS, HERE, side_az=75, gaps=.14, passform=dict(runden=2, far=24, keep=[("Head", .6), ("Tail", .2)]), shots=[((0, -90, 90), 15, 8, 240), ((0, 80, 110), 80, 6, 230)])
