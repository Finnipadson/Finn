"""Testbild der neuen _petkit-Bausteine (ohr, flower, pfote, auge_gelb, braue, kristalle, moos2, moss_drip, sprout, toadstool).
blender -b --factory-startup --python kittest.py -- <out.png>"""
import sys, os, importlib
sys.path.insert(0, r"C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/BubbleSafari/Pets")
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
COL = dict(fur="#E39A55", fur_l="#F2AE6C", fur_d="#C47E3E", edge="#FFFFFF", pk1="#EE86A6", pk2="#FF9EB9", pk3="#FFC4D4", cream="#FBE8D2",
           dark="#2A1408", yel="#FFD21E", moss="#7CC23C", moss_l="#A6DA4E", moss_d="#4E9A2E", red="#E8352A", red_d="#C02418", dot="#FFFFFF",
           stem="#F4E6D0", stem_l="#FFF6E8", cy="#4FD8F0", cy_l="#B8F4FF", cy_d="#2398C8", pu="#A060E8", pu_l="#D2A8FA", pu_d="#6A36B8", grey="#8A8A7A")
pk.GLOW.update({"cy": 1.2, "cy_l": 1.2, "pu": 1.0, "pu_l": 1.0})
def steps():
    q, d = part("Body", (0, 0, 0))
    pk.pillow(q, (0, 0, 40), (60, 40, 40), lambda j: M["fur"], ch=0.3)                        # head block
    for s in (1, -1):
        pk.ohr(q, (s * 30, 0, 75), (s * 52, 10, 190), (s * 0.3, -1, 0.1), 64, 10, ("fur", "fur_l"), ("pk1", "pk2", "pk3"), tip_key="dark", tufts="cream", seed=2 + s)
        E = pk.auge_gelb(q, (s * 26, -41, 52), (s * 0.2, -1, 0), 11, 11, ("dark", "yel", "dark", "dot"))
        pk.braue(q, E, 11, 11, "fur_d", s)
    pk.flower(q, (0, -41, 22), (0, -1, 0.2), 16, "fpink", 0.3, leaves=True)
    q2, _ = part("Props", (0, 0, 0))
    pk.pfote(q2, (-150, -20, 10), 24, 20, 10, ("fur_d", "cream"), toes=4, claw="cream", claw_len=12)
    pk.pillow(q2, (150, 0, 15), (55, 15, 45), M["grey"], (0, 0, 1), (0, 1, 0), 0.25)
    pk.moos2(q2, [((150 + x, y, 30), (0, 0, 1)) for x in (-38, -20, -2, 16, 34) for y in (-28, -10, 8, 26)], seed=3, sprouts=0.3)
    pk.moss_drip(q2, (150, -45, 28), (0, -0.2, -1), (0, -1, 0), 26)
    pk.toadstool(q2, (-150, 60, 0), (0, 0, 1), 34, 26, 1)
    pk.kristalle(q2, (0, -90, 0), (0, 0, 1), 5, 9, 60, [("cy_l", "cy", "cy_d"), ("pu_l", "pu", "pu_d")])
pk.NAME = "Kittest"
import bpy, blocky_kit as bk
pk.build([("all", steps)], COL, ("fur", "fur_l", "fur_d"))
bk.isolate("Kittest"); bk.setup_stage("Kittest", "studio", azimuth=25, elevation=24, lens=70, res=900, margin=0.95)
bpy.context.scene.view_settings.exposure = pk.EXPOSURE
bk.render_still(os.path.abspath(sys.argv[sys.argv.index("--") + 1]))
