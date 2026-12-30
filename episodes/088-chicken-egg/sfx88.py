#!/usr/bin/env python3
"""Ép. 088 — bruitages ORIGINAUX synthétisés (numpy/scipy) : gloussement de poule (cluck : « bok bok bok-AAK »),
petit pschitt de couleur (spray). Écrit build/rw/sfx/*.wav et reprend pop et plunk (synthétisés pour l'ép. 086/087)."""
import os, shutil
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
EP = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(EP, "build", "rw", "sfx")
os.makedirs(OUT, exist_ok=True)
SR = 44100; rng = np.random.default_rng(88)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def norm(x, db): return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
def t_(d): return np.arange(int(d * SR)) / SR
def save(name, x, db): sf.write(os.path.join(OUT, name + ".wav"), norm(x, db).astype(np.float32), SR)

def bok(f0, f1, d, bright=1.0):
    """Un « bok » : train d'impulsions nasal (formants 900 Hz et 2,3 kHz), hauteur qui descend, attaque sèche."""
    tt = t_(d); f = np.linspace(f0, f1, len(tt)); ph = 2 * np.pi * np.cumsum(f) / SR
    src = sum((1.0 / k) * np.sin(k * ph) for k in range(1, 14))
    v = 0.9 * bp(src, 650, 1250) + 0.6 * bright * bp(src, 1900, 2900) + 0.25 * src
    env = np.minimum(1, tt / 0.006) * np.exp(-tt / (d * 0.45))
    return v * env

seq = [(0.00, 520, 430, 0.075, 0.8), (0.17, 540, 440, 0.075, 0.8), (0.34, 530, 430, 0.07, 0.8), (0.50, 620, 900, 0.22, 1.3)]
x = np.zeros(int(0.85 * SR))
for t0, f0, f1, d, br in seq:
    b = bok(f0, f1, d, br); n0 = int(t0 * SR); x[n0:n0 + len(b)] += b
save("cluck", x, -3)

d = 0.45; tt = t_(d)                                             # pschitt de couleur : souffle doux filtré
s = bp(rng.normal(0, 1, len(tt)), 2500, 7000) * np.minimum(1, tt / 0.03) * np.exp(-tt / 0.16)
save("spray", s, -8)

for name in ("pop", "plunk"):
    shutil.copy(os.path.join(EP, "..", "087-thin-ice", "build", "rw", "sfx", name + ".wav"), os.path.join(OUT, name + ".wav"))
print("ok", sorted(os.listdir(OUT)))
