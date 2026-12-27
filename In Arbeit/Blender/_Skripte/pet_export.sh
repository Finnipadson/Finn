# pet_export.sh <Ordner> ... - FBX + Gelenke + Augenwerte + Rueckseiten-Bild je Pet (hoechstens 4 gleichzeitig), Ergebnis %TEMP%/fbx_alle.png
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; S="$(cygpath -m "$(dirname "$(readlink -f "$0")")")"; W="$(cygpath -m "$S/../BubbleSafari/Pets")"; T="$(cygpath -m "$TEMP")"
eine() { n=$1; k=$(echo $n | tr 'A-Z' 'a-z')
"$B" -b "$W/$n/$k.blend" --python "$S/pet_roblox_export.py" -- "$W/$n/roblox" $n 4 --glieder 2>&1 | grep -iE "error|traceback|INNEN|RUNDUM" | tail -5
"$B" -b "$W/$n/$k.blend" --python "$S/pet_augen.py" -- $n 2>&1 | grep -E "AUGE|Error"
"$B" -b --factory-startup --python "$S/pet_loecher.py" -- "$W/$n/roblox/$n.fbx" "$T/loch_$n.png" 2>&1 | grep -E "LOCH|Error"
for a in 30 205; do "$B" -b --factory-startup --python "$S/pet_fbx_ansicht.py" -- "$W/$n/roblox/$n.fbx" "$T/fx_${n}_$a.png" $a 2>&1 | grep -iE "error"; done; }
i=0; for n in "$@"; do eine $n & i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
python - "$T" "$W" "$@" <<'P'
import sys,json
from PIL import Image
T,W,*N=sys.argv[1:]; g=Image.new("RGB",(260*len(N),520),"white")
for i,n in enumerate(N):
    for j,a in enumerate((30,205)): g.paste(Image.open(f"{T}/fx_{n}_{a}.png").convert("RGB").resize((260,260)),(260*i,260*j))
    m=json.load(open(f"{W}/{n}/roblox/{n}_manifest.json",encoding="utf-8")); print(n,m["size_studs"],sum(p["tris"] for p in m["parts"]),len(m["parts"]),sorted(m["joints"]))
g.save(f"{T}/fbx_alle.png")
P
