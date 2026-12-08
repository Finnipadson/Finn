"""pet_glieder_lua.py - schreibt BubbleSafari/Scripts/Bauen/PetGlieder.lua aus den Glieder-Manifesten.
Quelle: Blender/BubbleSafari/Pets/<Ordner>/roblox/<Ordner>_manifest.json (pet_roblox_export.py --glieder)
        + Blender/BubbleSafari/Pets/glieder_ids.json {Ordner: AssetId}.
Achsen Blender -> Roblox: (x, y, z) -> (-x, z, y); Drehpunkte relativ zur Bounding-Box-Mitte, geteilt durch die Hoehe."""
import json, os, glob
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Scripts", "Bauen", "PetGlieder.lua")
ART = {"Loewenzahnfuchs": "Pusteblumenfuchs", "Pilzkroete": "Fliegenpilzkroete", "Seehund": "Robbe", "Gluehfledermaus": "Leuchtfledermaus"}
ids = json.load(open(os.path.join(BASE, "glieder_ids.json"), encoding="utf-8"))
rows = []
for ordner, aid in sorted(ids.items()):
    man = json.load(open(os.path.join(BASE, ordner, "roblox", f"{ordner}_manifest.json"), encoding="utf-8"))
    H = man["height_studs"]; js = []
    for k, j in sorted(man["joints"].items()):
        x, y, z = j["pivot"]
        js.append(f'{k} = {{ "{j["parent"] or ""}", {round(-x / H, 4)}, {round(z / H, 4)}, {round(y / H, 4)} }}')
    rows.append(f'\t{ART.get(ordner, ordner)} = {{ id = {aid}, j = {{ {", ".join(js)} }} }},')
lua = open(OUT.replace("PetGlieder.lua", "PetGlieder_vorlage.lua"), encoding="utf-8").read().replace("--@DATEN@", "\n".join(rows))
open(OUT, "w", encoding="utf-8").write(lua); print("geschrieben", OUT, len(rows), "Pets")
