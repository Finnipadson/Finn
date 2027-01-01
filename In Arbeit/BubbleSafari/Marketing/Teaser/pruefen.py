"""Prueft ein fertiges Video: Groesse, Bildzahl, Lautstaerke, Standbilder (fast gleiche Nachbarbilder). python pruefen.py x.mp4 [y.mp4 ...]"""
import subprocess, sys, re
import numpy as np
for f in sys.argv[1:]:
    i = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,avg_frame_rate:format=duration,size", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split()
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "6", "-i", f, "-map", "0:v:0", "-vf", "scale=180:320,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 320, 180).astype(np.int16); d = np.abs(np.diff(a, axis=0)).mean((1, 2)); still = np.flatnonzero(d < .05) + 1; g = np.split(still, np.flatnonzero(np.diff(still) > 1) + 1)
    laut = re.findall(r"(m\w+_volume: \S+)", subprocess.run(["ffmpeg", "-i", f, "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr)
    print(f, i, len(a), "Bilder", laut, "Standbilder", len(still), [(round(x[0] / 60, 2), len(x)) for x in g if len(x)][:25])
