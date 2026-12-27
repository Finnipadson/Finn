# pet_export_alle.sh <Ordner> ... - nur FBX neu + Lochpruefung, 7 gleichzeitig (Modelle unveraendert, darum ohne Augenwerte). Ausgabe je Pet eine Zeile.
export B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" S="$(cygpath -m "$(dirname "$(readlink -f "$0")")")" T="$(cygpath -m "$TEMP")/lochneu"; export W="$(cygpath -m "$S/../BubbleSafari/Pets")"; mkdir -p "$T"
eins() { n=$1; k=$(echo $n | tr 'A-Z' 'a-z'); f="$W/$n/roblox/$n.fbx"; v=$(stat -c %Y "$f")
a=$("$B" -b "$W/$n/$k.blend" --python "$S/pet_roblox_export.py" -- "$W/$n/roblox" $n 4 --glieder 2>&1 | grep -iE "error|traceback|RUNDUM|FARBE NEU" | tr -d '\r' | tr '\n' ' ')
[ "$(stat -c %Y "$f")" = "$v" ] && a="FBX NICHT NEU $a"
l=$("$B" -b --factory-startup --python "$S/pet_loecher.py" -- "$f" "$T/$n.png" 2>&1 | grep -E "LOCH|Error" | tr -d '\r'); echo "$l | $a"; }
export -f eins; printf '%s\n' "$@" | xargs -P7 -I{} bash -c 'eins {}'
