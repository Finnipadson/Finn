# Baut aus den WAVs einer Reveal-Szene eine Datei: je Ton ein Platz von 5 s (wie enthuellungston.py), auf gleiche Lautheit gebracht.
# Aufruf in UI: python szenenton.py <ordner mit wavs> <ziel.ogg> <ton1> <ton2> ...
import sys, wave, subprocess, numpy as np
S, P = 44100, 5
ordner, ziel, namen = sys.argv[1], sys.argv[2], sys.argv[3:]
raus = np.zeros((len(namen) * P * S, 2))
for i, n in enumerate(namen):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ordner}/{n}.wav", "-ac", "2", "-ar", str(S), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, "<f4").reshape(-1, 2).astype(float)
    fen = int(0.08 * S)
    laut = max(np.sqrt((x[k:k + fen] ** 2).mean()) for k in range(0, max(1, len(x) - fen), fen // 2))  # lautestes Stueck zaehlt
    x = np.tanh(x * 0.24 / laut)
    k = int(0.02 * S); x[-k:] *= np.linspace(1, 0, k)[:, None]
    raus[i * P * S:i * P * S + len(x)] = x
    print(n, round(len(x) / S, 2), "s, Spitze", round(abs(x).max(), 2))
with wave.open("_t.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((raus * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "_t.wav", "-c:a", "libvorbis", "-q:a", "5", ziel], check=True)
import os; os.remove("_t.wav")
