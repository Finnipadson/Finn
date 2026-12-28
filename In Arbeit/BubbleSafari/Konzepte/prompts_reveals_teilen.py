# Teilt die Reveal-Prompts in kurze Stuecke zum Einfuegen (die andere KI schneidet lange Texte ab): prompts-reveals/teile/<n>-teil<k>.txt
import pathlib, re
O = pathlib.Path(__file__).parent / "prompts-reveals"
Z = O / "teile"
Z.mkdir(exist_ok=True)
for alt in Z.glob("*-teil*.txt"): alt.unlink()
MAX = 2080
for f in sorted(O.glob("*.txt")):
    text = f.read_text(encoding="utf-8").strip()
    stuecke, jetzt = [], ""
    for zeile in text.split("\n"):  # nur zwischen Zeilen trennen
        if jetzt and len(jetzt) + len(zeile) > MAX:
            stuecke.append(jetzt.strip("\n")); jetzt = ""
        jetzt += zeile + "\n"
    stuecke.append(jetzt.strip("\n"))
    assert re.sub(r"\s", "", "".join(stuecke)) == re.sub(r"\s", "", text)
    n = len(stuecke)
    for i, s in enumerate(stuecke, 1):
        kopf = f"PART {i} OF {n} of my instructions."
        ende = "This was the last part. You now have all parts. Start building now." if i == n else f"Do not start yet. Only answer: OK, waiting for part {i + 1}."
        t = f"{kopf}\n\n{s}\n\n{ende}\n"
        (Z / f"{f.stem}-teil{i}.txt").write_text(t, encoding="utf-8")
        print(f.stem, i, len(t))
