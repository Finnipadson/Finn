# pet_los.sh <score|still|all> <Ordner> ...  - mehrere Pets gleichzeitig bauen und nur die Kernzeilen zeigen
m=$1; shift; H="$(dirname "$(readlink -f "$0")")"
for n in "$@"; do (bash "$H/go_pet.sh" $n $m > "$TEMP/$n.log" 2>&1; echo "== $n"; grep -E "Error|line|PASSFORM [A-Z]|fein|BLEND|MIX" "$TEMP/$n.log" | cut -c1-300) & done; wait
