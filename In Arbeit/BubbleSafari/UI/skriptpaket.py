# Packt Skripte als StringValues (Text, kann nicht laufen) in ein privates Roblox-Model skriptpaket.rbxm, um sie nach Studio zu bringen.
# Aufruf im Ordner UI: python skriptpaket.py <pfad relativ zu Scripts> ...   Einspielen: siehe CLAUDE-NOTIZEN.md
import sys, pathlib, struct
B = pathlib.Path(__file__).parent.parent / "Scripts"
s = lambda b: struct.pack("<I", len(b)) + b
def ints(v):  # Delta, Zickzack, Bytes verschraenkt
    d = [x - (v[i - 1] if i else 0) for i, x in enumerate(v)]
    z = [struct.pack(">I", ((x << 1) ^ (x >> 31)) & 0xFFFFFFFF) for x in d]
    return b"".join(bytes(q[k] for q in z) for k in range(4))
def chunk(n, d): return n + struct.pack("<III", 0, len(d), 0) + d
namen, werte = [], []
for f in sys.argv[1:]:
    q = (B / f).read_text(encoding="utf-8").replace("\r\n", "\n").encode()
    h = 5381
    for b in q: h = (h * 33 + b) % 4294967296
    n = pathlib.Path(f).name.split(".")[0]
    namen.append(n.encode()); werte.append(q); print(n, len(q), h)
k = len(namen); ids = list(range(1, k + 1))
d = b"<roblox!\x89\xff\r\n\x1a\n" + struct.pack("<HiiQ", 0, 2, k + 1, 0)
d += chunk(b"INST", struct.pack("<I", 0) + s(b"Folder") + b"\0" + struct.pack("<I", 1) + ints([0]))
d += chunk(b"INST", struct.pack("<I", 1) + s(b"StringValue") + b"\0" + struct.pack("<I", k) + ints(ids))
d += chunk(b"PROP", struct.pack("<I", 0) + s(b"Name") + b"\1" + s(b"SkriptPaket"))
d += chunk(b"PROP", struct.pack("<I", 1) + s(b"Name") + b"\1" + b"".join(map(s, namen)))
d += chunk(b"PROP", struct.pack("<I", 1) + s(b"Value") + b"\1" + b"".join(map(s, werte)))
d += chunk(b"PRNT", b"\0" + struct.pack("<I", k + 1) + ints([0] + ids) + ints([-1] + [0] * k))
d += chunk(b"END\0", b"</roblox>")
(pathlib.Path(__file__).parent / "skriptpaket.rbxm").write_bytes(d)
