# go_pet.sh <Ordnername> [sheet|still|all]  - baut ein Bubble-Safari-Pet headless, zeigt Scores/Fehler
# Bilder entstehen erst ausserhalb von OneDrive (sonst sperrt der Abgleich Dateien: "Could not write image") und werden am Ende kopiert.
B="C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender"; D="$B/BubbleSafari/Pets/$1"; cd "$D" || exit 1
T="$(cygpath -m "${LOCALAPPDATA:-$TEMP}")/Temp/bubblepets/$1"; mkdir -p "$T"; f=$(ls *_build.py | head -1)
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python "$f" -- "$T" ${2:-sheet} 2>&1 | grep -E "Error|PASSFORM|SCORE|SCAN|SIDE measured|Traceback|line [0-9]+|BLEND" | sed 's/best-fit size x1.00  //'
for s in pet_vergleich pet_check pet_paar; do python "$B/_Skripte/$s.py" "$T" 2>/dev/null; done
mkdir -p Renders; cp -f "$T"/* Renders/ 2>/dev/null
