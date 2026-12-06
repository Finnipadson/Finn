# go_pet.sh <Ordnername> [sheet|still|all]  - baut ein Bubble-Safari-Pet headless, zeigt Scores/Fehler
D="C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/BubbleSafari/Pets/$1"; cd "$D" || exit 1
f=$(ls *_build.py | head -1)
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python "$f" -- "$(pwd -W)/Renders" ${2:-sheet} 2>&1 | grep -E "Error|SCORE|SCAN|SIDE measured|Traceback|line [0-9]+|BLEND" | sed 's/best-fit size x1.00  //'
python "C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/_Skripte/pet_vergleich.py" "$D/Renders"
python "C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/_Skripte/pet_check.py" "$D/Renders" 2>/dev/null
