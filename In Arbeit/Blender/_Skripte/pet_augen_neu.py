"""pet_augen_neu.py <augen.txt> [Art ...] - ersetzt in PetRevealConfig.lua nur die Augenpunkte, die sichtbar abweichen (Fellfarbe bleibt); von Hand angepasste Arten (FEST) bleiben."""
import re, sys, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "BubbleSafari", "Scripts", "ReplicatedStorage", "PetRevealConfig.lua")
ART = {"Loewenzahnfuchs": "Pusteblumenfuchs", "Pilzkroete": "Fliegenpilzkroete", "Seehund": "Robbe", "Gluehfledermaus": "Leuchtfledermaus"}
FEST = {"Vielaugenspinne", "Geistereule", "Donnerdrache"}
zahlen = lambda s: [[float(x) for x in t.split(",")] for t in re.findall(r"\{ ([^{}]*) \}", s)]
neu, n = {}, []
for l in open(sys.argv[1], encoding="utf-8"):
    m = re.search(r"AUGE (\w+) (\{.*\}), fell", l)
    if m: neu[ART.get(m[1], m[1])] = zahlen(m[2])
q = neu["Nebelschlange"]; r = q[0]; q[1] = [-r[0], *r[1:5], -r[5], *r[6:]]  # Leuchtstreifen am Kopf stoeren die Messung: Auge spiegeln
def zeile(m):
    a, b = zahlen(m[3]), neu.get(m[2])
    if not b or m[2] in FEST or (sys.argv[2:] and m[2] not in sys.argv[2:]) or len(a) != len(b) or max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q)) < .004: return m[0]
    n.append(m[2]); return f"{m[1]}{m[2]} = {{ " + ", ".join("{ %s }" % ", ".join(f"{x:g}" for x in p) for p in b) + m[4]
t = open(F, encoding="utf-8", newline="").read(); i = t.index("K.AUGEN = {")
t = t[:i] + re.sub(r"(?m)^(\t)(\w+) = \{ (\{ .*?\}(?:, \{[^{}]*\})*)(, fell = )", zeile, t[i:])
open(F, "w", encoding="utf-8", newline="").write(t); print(len(n), "Arten neu:", " ".join(n))
