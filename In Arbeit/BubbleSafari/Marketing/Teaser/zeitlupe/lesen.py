"""Liest aus einer Zeitlupen-Aufnahme je Bild die Spielzeit (Streifen am unteren Rand, 20 Bit, halbe Millisekunden). python lesen.py x.mp4 -> x.npy (pts, Spielzeit)"""
import subprocess, sys, numpy as np
for f in sys.argv[1:]:
    p = np.array(sorted(float(x.strip(", \r")) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split("\n") if x.strip(", \r")))
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v:0", "-vf", "crop=1536:4:0:2742,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 4, 1536).astype(float)
    b = a[:, :, :].reshape(len(a), 4, 20, -1)[..., :] if 1536 % 20 == 0 else np.stack([a[:, :, int(1536 * (i + .25) / 20):int(1536 * (i + .75) / 20)].mean((1, 2)) for i in range(20)], 1)
    n = (b > 128) @ (1 << np.arange(19, -1, -1)); t = n / 2000
    print(f, len(p), len(t), "Spielzeit", t[0], t[-1], "unsicher", int(((b > 60) & (b < 195)).any(1).sum()), "rueckwaerts", int((np.diff(t) < 0).sum())); np.save(f[:-4] + ".npy", np.stack([p[:len(t)], t]))
