"""Bruitages ORIGINAUX de l'ép. 090 v2, synthétisés ici (aucun enregistrement existant) :
rumble.wav (grondement de l'avalanche), airbag.wav (déclenchement de l'airbag), beacon.wav (bips du DVA qui accélèrent),
dig.wav (coups de pelle dans la neige). Usage : python3 episodes/090-avalanche/sfx90.py episodes/090-avalanche/build/rw/sfx"""
import os, sys
import numpy as np
import soundfile as sf

SR = 44100
rng = np.random.default_rng(90)

def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))

def bp(x, f0, f1):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (f / f1) ** 4)) * (1 - 1 / (1 + (f / f0) ** 4)); return np.fft.irfft(X, len(x))

def norm(x, pk=0.9): return (x / (np.abs(x).max() + 1e-9) * pk).astype(np.float32)

def rumble(d=3.6):
    n = int(d * SR); t = np.arange(n) / SR
    low = lp(np.cumsum(rng.standard_normal(n)), 140); low -= lp(low, 25)
    crk = bp(rng.standard_normal(n), 300, 1400) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * t + np.sin(2 * np.pi * 0.7 * t))))
    env = np.clip(t / 0.35, 0, 1) * np.clip((d - t) / 1.4, 0, 1)
    return norm((norm(low) + 0.35 * norm(crk)) * env)

def airbag(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    hiss = bp(rng.standard_normal(n), 700, 6000) * np.exp(-t / 0.22) * np.clip(t / 0.012, 0, 1)
    thump = np.sin(2 * np.pi * 85 * t) * np.exp(-t / 0.07)
    return norm(hiss + 0.6 * thump)

def beacon(d=1.3):
    n = int(d * SR); out = np.zeros(n); tt = np.arange(int(0.07 * SR)) / SR
    bip = (np.sin(2 * np.pi * 1950 * tt) + 0.3 * np.sin(2 * np.pi * 3900 * tt)) * np.minimum(1, tt / 0.004) * np.clip((0.07 - tt) / 0.01, 0, 1)
    for t0 in (0.0, 0.30, 0.54, 0.73, 0.88, 1.00, 1.10, 1.19):
        i = int(t0 * SR); out[i:i + len(bip)] += bip[: max(0, n - i)]
    return norm(out, 0.8)

def dig(d=1.0):
    n = int(d * SR); out = np.zeros(n)
    for t0 in (0.0, 0.42):
        m = int(0.30 * SR); tl = np.arange(m) / SR
        seg = bp(rng.standard_normal(m), 250, 3000) * np.exp(-tl / 0.08) * np.clip(tl / 0.004, 0, 1)
        i = int(t0 * SR); out[i:i + m] += seg[: max(0, n - i)]
    return norm(out, 0.85)

if __name__ == "__main__":
    d = sys.argv[1]; os.makedirs(d, exist_ok=True)
    for name, fn in (("rumble", rumble), ("airbag", airbag), ("beacon", beacon), ("dig", dig)):
        sf.write(os.path.join(d, name + ".wav"), fn(), SR); print("OK", name)
