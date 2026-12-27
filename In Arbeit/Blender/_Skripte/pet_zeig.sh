# pet_zeig.sh <Ordner> ... - baut mehrere Pets gleichzeitig (alle Bilder), zeigt Werte/Fehler und legt schau.jpg nach %TEMP%/r/s_<Ordner>.jpg
S="$(dirname "$(readlink -f "$0")")"; mkdir -p "$TEMP/r"
for n in "$@"; do (bash "$S/go_pet.sh" $n all > "$TEMP/$n.log" 2>&1; python "$S/pet_schau.py" "$S/../BubbleSafari/Pets/$n" 2>/dev/null; cp "$S/../BubbleSafari/Pets/$n/Renders/schau.jpg" "$TEMP/r/s_$n.jpg"; echo "== $n"; grep -E "Error|line|PASSFORM [A-Z][a-z]*[ ]|fein|PAAR" "$TEMP/$n.log" | grep -v "Paar" | cut -c1-200) & done; wait
