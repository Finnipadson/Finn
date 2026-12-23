# pet_var.sh <Ordner> "RU=4 MIX=.4" "RU=4 MIX=.6" ... - misst mehrere Einstellungen gleichzeitig (nur Umriss-Werte vorne/hinten/Seite)
B="C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender"; cd "$B/BubbleSafari/Pets/$1" || exit 1; n=$1; shift; i=0
for v in "$@"; do i=$((i+1)); T="$(cygpath -m "${LOCALAPPDATA:-$TEMP}")/Temp/bubblepets/${n}_v$i"; mkdir -p "$T"
 ( r=$(env $v "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python *_build.py -- "$T" score 2>&1 | grep -E "Error|fein" | sed 's/.*fein //' | tr '\n' ' '); echo "$n [$v] $r" ) & done; wait
