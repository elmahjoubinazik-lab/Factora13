#!/usr/bin/env python3
"""Ép. 085 — bruitages ORIGINAUX synthétisés (numpy/scipy) : croquer (crunch), coup de ciseaux (snip), « ça pique » (zap),
grésillement de la poêle (sizzle), tranche qui tombe (splat), petit craquement (crack). Écrit build/rw/sfx/*.wav
(+ pop.wav et stamp.wav repris de l'ép. 084, eux aussi synthétisés)."""
import os, shutil
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
EP = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(EP, "build", "rw", "sfx")
os.makedirs(OUT, exist_ok=True)
SR = 44100; rng = np.random.default_rng(85)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)
def norm(x, db): return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
def t_(d): return np.arange(int(d * SR)) / SR

# croquer : salve de petits craquements secs + jus (bruit filtré)
d = 0.42; t = t_(d); x = np.zeros_like(t)
for k in range(14):
    t0 = rng.uniform(0, 0.22); n0 = int(t0 * SR); L = int(rng.uniform(0.006, 0.02) * SR)
    x[n0:n0 + L] += rng.normal(0, 1, L)[:len(x[n0:n0 + L])] * np.exp(-np.arange(min(L, len(x) - n0)) / (0.004 * SR)) * rng.uniform(0.4, 1.0)
x = bp(x, 900, 6500) + 0.25 * bp(rng.normal(0, 1, len(t)), 2000, 7000) * np.exp(-t / 0.10)
sf.write(os.path.join(OUT, "crunch.wav"), norm(x, -3), SR)

# ciseaux : deux clics métalliques rapprochés
d = 0.16; t = t_(d); x = np.zeros_like(t)
for t0, g in ((0.0, 0.7), (0.045, 1.0)):
    n0 = int(t0 * SR); tt = t[: len(t) - n0]
    x[n0:] += g * (np.sin(2 * np.pi * 4200 * tt) + 0.6 * np.sin(2 * np.pi * 6900 * tt)) * np.exp(-tt / 0.008)
    x[n0:] += g * 0.5 * hp(rng.normal(0, 1, len(tt)), 3000) * np.exp(-tt / 0.004)
sf.write(os.path.join(OUT, "snip.wav"), norm(x, -5), SR)

# « ça pique » : petit bourdonnement électrique qui grésille
d = 0.34; t = t_(d)
saw = 2 * ((t * 118) % 1.0) - 1
x = (saw + 0.5 * np.sign(np.sin(2 * np.pi * 236 * t))) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 31 * t)))
x = bp(x, 300, 5000) * np.minimum(1, t / 0.01) * np.exp(-t / 0.14)
sf.write(os.path.join(OUT, "zap.wav"), norm(x, -6), SR)

# grésillement de la poêle : bruit filtré + crépitements (≈ 3 s, fondu)
d = 3.2; t = t_(d)
x = 0.5 * bp(rng.normal(0, 1, len(t)), 2500, 9000)
for k in range(220):
    n0 = int(rng.uniform(0, d - 0.01) * SR); L = int(0.003 * SR)
    x[n0:n0 + L] += rng.normal(0, 1, L) * rng.uniform(0.5, 2.0)
x = hp(x, 1800) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.8)
sf.write(os.path.join(OUT, "sizzle.wav"), norm(x, -8), SR)

# tranche qui tombe : « floc » mouillé
d = 0.30; t = t_(d)
x = lp(rng.normal(0, 1, len(t)), 1400) * np.exp(-t / 0.05) + 0.6 * np.sin(2 * np.pi * (180 - 260 * t) * t) * np.exp(-t / 0.06)
sf.write(os.path.join(OUT, "splat.wav"), norm(x, -4), SR)

# petit craquement (l'enzyme se casse)
d = 0.20; t = t_(d)
x = bp(rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t / 0.018) + 0.4 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.03)
sf.write(os.path.join(OUT, "crack.wav"), norm(x, -5), SR)

# picotement : crépitement aigu (petits clics serrés) avec un léger tremolo, ≈ 1,3 s
d = 1.3; t = t_(d); x = np.zeros_like(t)
for k in range(520):
    n0 = int(rng.uniform(0, d - 0.004) * SR); L = int(rng.uniform(0.0006, 0.002) * SR)
    x[n0:n0 + L] += rng.normal(0, 1, L) * rng.uniform(0.3, 1.0)
x = bp(x, 2500, 9500) * (0.75 + 0.25 * np.sin(2 * np.pi * 17 * t)) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.45)
sf.write(os.path.join(OUT, "fizz.wav"), norm(x, -7), SR)

for f in ("pop.wav", "stamp.wav"):
    src = os.path.join(EP, "..", "084-no-parachute-fall", "build", "rw", "sfx", f)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT, f))
print("OK", sorted(os.listdir(OUT)))
