"""pet_augen_lua.py <augen.txt> - traegt die Zeilen aus pet_augen.py als K.AUGEN in PetRevealConfig.lua ein."""
import sys, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Scripts", "ReplicatedStorage", "PetRevealConfig.lua")
ART = {"Loewenzahnfuchs": "Pusteblumenfuchs", "Pilzkroete": "Fliegenpilzkroete", "Seehund": "Robbe", "Gluehfledermaus": "Leuchtfledermaus"}; Z = []
for l in sorted(open(sys.argv[1], encoding="utf-8")):
    _, n, r = l.split("|")[0].strip().split(" ", 2); a, b, f = r.split(" }, ")[0] + " }", r.split(" }, ")[1] + " }", r.split("fell = ")[1]
    if n == "Nebelschlange": w = a.strip("{} ").split(", "); g = lambda s: s[1:] if s[0] == "-" else "-" + s; w[0], w[5] = g(w[0]), g(w[5]); b = "{ " + ", ".join(w) + " }"      # Leuchtstreifen am Kopf stoeren die Messung: Auge spiegeln
    Z.append(f"\t{ART.get(n, n)} = {{ {a}, {b}, fell = {f} }},\n")
t = open(F, encoding="utf-8").read(); i = t.index("K.AUGEN = {\n") + 12; j = t.index("\n}", i) + 1
open(F, "w", encoding="utf-8", newline="\n").write(t[:i] + "".join(sorted(Z)) + t[j:]); print(len(Z), "Augenpaare")
