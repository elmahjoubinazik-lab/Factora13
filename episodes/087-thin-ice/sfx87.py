#!/usr/bin/env python3
"""Ép. 087 — bruitages ORIGINAUX synthétisés (numpy/scipy) : glace qui craque sous les pieds (crack), glace qui chante
(« pew » descendant des lacs gelés, sing), glace qui cède (break), petits clapotis (slosh), glissade sur la glace (scrape),
respiration de froid (breath). Écrit build/rw/sfx/*.wav, et reprend les bruitages synthétisés de l'ép. 086
(splash, glug, pop, stamp, plunk)."""
import os, shutil
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
EP = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(EP, "build", "rw", "sfx")
os.makedirs(OUT, exist_ok=True)
SR = 44100; rng = np.random.default_rng(87)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)
def norm(x, db): return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
def t_(d): return np.arange(int(d * SR)) / SR
def save(name, x, db): sf.write(os.path.join(OUT, name + ".wav"), norm(x, db).astype(np.float32), SR)

def chirp(f0, f1, d, tau):
    tt = t_(d); ph = 2 * np.pi * (f0 * tt + (f1 - f0) * tt * tt / (2 * d))
    return np.sin(ph) * np.exp(-tt / tau)

# craquement de la glace sous les pieds : salves de claquements secs + petits « pew » descendants
d = 1.3; t = t_(d); x = np.zeros_like(t)
for k in range(26):
    n0 = int((rng.uniform(0, 1.0) ** 1.6) * SR); L = int(0.012 * SR)
    if n0 + L >= len(t): continue
    x[n0:n0 + L] += rng.uniform(0.4, 1.0) * hp(rng.normal(0, 1, L), 1500) * np.exp(-np.arange(L) / (0.0025 * SR))
for k in range(5):
    n0 = int(rng.uniform(0.05, 0.9) * SR); c = chirp(rng.uniform(2600, 4200), rng.uniform(500, 900), 0.18, 0.06) * 0.35
    x[n0:n0 + len(c)] += c[: len(t) - n0]
x += 0.25 * np.sin(2 * np.pi * 120 * t) * np.exp(-t / 0.05)
save("crack", x * np.minimum(1, (d - t) / 0.2), -4)

# la glace « chante » (onde qui se propage dans la glace : sifflement descendant, un peu métallique)
d = 1.2; t = t_(d)
x = chirp(5200, 380, d, 0.45) + 0.5 * chirp(7800, 600, d, 0.25)
x = bp(x, 250, 9000) + 0.15 * bp(rng.normal(0, 1, len(t)), 2000, 6000) * np.exp(-t / 0.05)
save("sing", x * np.minimum(1, (d - t) / 0.2), -8)

# la glace cède : gros craquement + chute de blocs
d = 1.0; t = t_(d)
x = 0.9 * hp(rng.normal(0, 1, len(t)), 900) * np.exp(-t / 0.06) + 0.8 * np.sin(2 * np.pi * (90 - 30 * t) * t) * np.exp(-t / 0.12)
for k in range(18):
    n0 = int(rng.uniform(0.02, 0.6) * SR); L = int(0.03 * SR)
    x[n0:n0 + L] += rng.uniform(0.2, 0.5) * bp(rng.normal(0, 1, L), 1200, 5000) * np.exp(-np.arange(L) / (0.006 * SR))
save("break", x * np.minimum(1, (d - t) / 0.3), -3)

# petits clapotis (jambes qui battent dans l'eau)
d = 0.45; t = t_(d)
x = lp(rng.normal(0, 1, len(t)), 2200) * np.exp(-t / 0.08) * np.minimum(1, t / 0.005)
for k in range(5):
    n0 = int(rng.uniform(0.03, 0.3) * SR); L = int(0.03 * SR); tt = np.arange(L) / SR
    x[n0:n0 + L] += 0.3 * np.sin(2 * np.pi * (rng.uniform(600, 1300) + 2500 * tt) * tt) * np.exp(-tt / 0.008)
save("slosh", x, -6)

# glissade sur la glace (frottement doux)
d = 0.70; t = t_(d)
x = bp(rng.normal(0, 1, len(t)), 900, 4200) * np.sin(np.pi * t / d) ** 1.2
save("scrape", x, -10)

# souffle froid (expiration)
d = 0.9; t = t_(d)
x = bp(rng.normal(0, 1, len(t)), 400, 2600) * np.sin(np.pi * t / d) ** 2
save("breath", x, -12)

for f in ("splash.wav", "glug.wav", "pop.wav", "stamp.wav", "plunk.wav"):
    src = os.path.join(EP, "..", "086-sinking-car", "build", "rw", "sfx", f)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT, f))
print("OK", sorted(os.listdir(OUT)))
