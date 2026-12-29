"""Macht aus den ungleichmaessigen Studio-Aufnahmen (Bildabstand 13-67 ms) gleichmaessige 60 Bilder/s: Zwischenbilder per optischem Fluss anhand der echten Zeitstempel.
Aufruf (Python aus HighlightCutter/.venv, braucht OpenCV): python glaetten.py Aufnahmen [Szene ...]  -> Aufnahmen/glatt/<Szene>.mp4 (1440x2560, 124 Bilder)"""
import subprocess, sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
NAMEN = ["Wiese", "Pilzwald", "Sumpf", "Wueste", "Schnee", "Kristall", "Vulkan", "Gruselwald", "Gewitter", "Tiefsee", "Ruinen", "Void", "Start", "Tor", "Seifen", "Index", "Trainer", "Kessel"]
B, H = 1440, 2560
def szene(arg):
    q, name = arg; cv2.setNumThreads(2); i = NAMEN.index(name); v, i = 7 + i // 6, i % 6; f = f"{q}/t{v}.mp4"
    p = np.array(sorted(float(x.strip(", \r")) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split("\n") if x.strip(", \r")))
    p -= p[0]; t0 = (15 + 102 * i + 39) / 30; a = np.searchsorted(p, t0) - 1; e = min(np.searchsorted(p, t0 + 62.5 / 30) + 1, len(p))
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "3", "-i", f, "-vf", f"trim=start_frame={a}:end_frame={e},scale={B}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={B}:{H}", "-fps_mode", "passthrough", "-enc_time_base", "1:90000", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{B}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-threads", "3", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p", f"{q}/glatt/{name}.mp4"], stdin=subprocess.PIPE)
    lies = lambda: np.frombuffer(r.stdout.read(B * H * 3), np.uint8).reshape(H, B, 3)
    klein = lambda x: cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (B // 2, H // 2), interpolation=cv2.INTER_AREA)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); xx, yy = np.meshgrid(np.arange(B // 2, dtype=np.float32), np.arange(H // 2, dtype=np.float32))
    k, x0, x1 = a, lies(), lies(); g0, g1 = klein(x0), klein(x1); F = None
    def zieh(im, fl):
        m = np.dstack([(xx + fl[..., 0]) * 2 + .5, (yy + fl[..., 1]) * 2 + .5]).astype(np.float32); m = cv2.resize(m, (B, H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    harte = 0
    for n in range(124):
        t = t0 + n / 60
        while t > p[k + 1] and k + 2 < e: k += 1; x0, g0 = x1, g1; x1 = lies(); g1 = klein(x1); F = None
        s = float(np.clip((t - p[k]) / max(p[k + 1] - p[k], 1e-4), 0, 1))
        if np.abs(g0.astype(np.int16) - g1).mean() > 45: out = x0; harte += 1  # Schnitt in der Aufnahme
        elif s < .02: out = x0
        elif s > .98: out = x1
        else:
            if F is None: F = [cv2.GaussianBlur(dis.calc(*z, None), (0, 0), 1.5) for z in ((g0, g1), (g1, g0))]
            f01, f10 = F
            out = np.clip((1 - s) * zieh(x0, -s * (1 - s) * f01 + s * s * f10) + s * zieh(x1, (1 - s) ** 2 * f01 - s * (1 - s) * f10) + .5, 0, 255).astype(np.uint8)
        w.stdin.write(out.tobytes())
    w.stdin.close(); w.wait(); r.kill(); return name, int(e - a), harte
if __name__ == "__main__":
    os.makedirs(sys.argv[1] + "/glatt", exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        for x in ex.map(szene, [(sys.argv[1], n) for n in (sys.argv[2:] or NAMEN)]): print(*x, flush=True)
