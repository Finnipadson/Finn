"""Selbst erzeugte Teaser-Musik (120 BPM, Schluss-Akkord 1,5 s vor Ende)"""
import wave
import numpy as np

def musik(ziel, GES, schnitte, FPS=30, beat=0.5, auftakt=0, letzter=None):
    """schnitte = Bildnummern, an denen es ploppt; auftakt = Schlaege vor dem ersten Akkordwechsel; letzter = Sekunde des Schluss-Akkords"""
    sr = 44100; n = int(sr * GES / FPS); out = np.zeros((n + sr * 2, 2)); rng = np.random.default_rng(5)
    def dazu(t, s, pan=0.0):
        i = int(t * sr); out[i:i + len(s), 0] += s * (1 - max(pan, 0)); out[i:i + len(s), 1] += s * (1 + min(pan, 0))
    def zeit(d): return np.arange(int(d * sr)) / sr
    def kick():
        t = zeit(0.28); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 26)))) * np.exp(-t * 13) * 0.75
    def rausch(d, ab, hoch):
        t = zeit(d); r = rng.standard_normal(len(t)); r = np.diff(r, prepend=0) if hoch else r; return r * np.exp(-t * ab)
    def zupf(f, d=0.5, l=0.2):
        t = zeit(d); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 28)) * np.exp(-t * 8) * np.minimum(t / 0.003, 1) * l
    def plopp(f):
        t = zeit(0.13); return np.sin(2 * np.pi * (f * t + f * 4 * t * t)) * np.exp(-t * 26) * 0.4
    def ton(m): return 440 * 2 ** ((m - 69) / 12)
    AKK = [(60, 64, 67, 72), (57, 60, 64, 69), (65, 69, 72, 77), (67, 71, 74, 79)]
    letzter = letzter or (GES - 45) / FPS
    for k in range(int(letzter / beat + 1e-6)):
        t, a = k * beat, AKK[(k - auftakt) // 4 % 4]
        if k >= 1: dazu(t, kick())
        if k % 2 == 1: dazu(t, rausch(0.16, 26, False) * 0.12)
        if k >= 4:
            for h in (0, 0.25): dazu(t + h * beat * 2, rausch(0.05, 90, True) * (0.05 if h else 0.03), 0.3)
        bt = zeit(0.42); fb = ton(a[0] - 24)
        dazu(t, np.tanh(2 * np.sin(2 * np.pi * fb * bt)) * np.exp(-bt * 5) * np.minimum(bt / 0.005, 1) * 0.2)
        for h, i in ((0, 0), (0.125, 2), (0.25, 3), (0.375, 1 if k % 2 else 2)): dazu(t + h * beat * 2, zupf(ton(a[i] + 12), 0.45, 0.13), -0.35 if h in (0, 0.25) else 0.35)
    for s in schnitte: dazu(s / FPS, plopp(420 + (s * 7) % 260))
    st = zeit(1.0); r = rng.standard_normal(len(st)); r = np.convolve(r, np.ones(12) / 12, "same"); dazu(letzter - 1.0, r * (st ** 2) * 0.25)
    dazu(letzter, kick() * 1.2)
    for i, m in enumerate((60, 64, 67, 72, 76, 84)): dazu(letzter + i * 0.03, zupf(ton(m + 12), 1.4, 0.16), (i - 2.5) / 6)
    out = np.tanh(out[:n] * 1.1); e = int(sr * 0.25); out[-e:] *= np.linspace(1, 0, e)[:, None]; out *= 0.8 / np.abs(out).max()
    with wave.open(ziel, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype("<i2").tobytes())
