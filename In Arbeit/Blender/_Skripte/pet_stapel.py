# python pet_stapel.py <ziel.jpg> <Pet> <Pet> ... : paar.png mehrerer Pets untereinander, zum schnellen Durchsehen
import sys, os
from PIL import Image
D = os.path.join(os.environ["LOCALAPPDATA"], "Temp", "bubblepets"); I = [Image.open(os.path.join(D, p, "paar.png")).convert("RGB") for p in sys.argv[2:]]; W = 1500
I = [i.resize((W, round(i.height * W / i.width)), Image.LANCZOS) for i in I]; o = Image.new("RGB", (W, sum(i.height for i in I) + 8 * len(I)), "black"); y = 0
for i in I: o.paste(i, (0, y)); y += i.height + 8
o.save(sys.argv[1], quality=90)
