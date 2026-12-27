#!/usr/bin/env python3
"""Ép. 086 — bruitages ORIGINAUX synthétisés (numpy/scipy) : plongeon de la voiture (splash), glouglou (glug), coup sourd dans la
portière (thud), clic de la ceinture (click), sangle qui file (zip), moteur de la vitre (motor), vitre trempée qui éclate (shatter),
choc sur une vitre feuilletée (knock), petite voiture qui tombe dans le bassin (plunk). Écrit build/rw/sfx/*.wav
(+ pop.wav et stamp.wav repris de l'ép. 084, eux aussi synthétisés)."""
import os, shutil
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
EP = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(EP, "build", "rw", "sfx")
os.makedirs(OUT, exist_ok=True)
SR = 44100; rng = np.random.default_rng(86)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)
def norm(x, db): return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
def t_(d): return np.arange(int(d * SR)) / SR
def save(name, x, db): sf.write(os.path.join(OUT, name + ".wav"), norm(x, db).astype(np.float32), SR)

# plongeon : impact grave + gerbe (bruit large qui retombe) + gouttes
d = 2.2; t = t_(d)
x = 0.9 * np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t / 0.18)
x += lp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t / 0.45) * np.minimum(1, t / 0.01)
x += 0.5 * bp(rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t / 0.30)
for k in range(30):
    n0 = int(rng.uniform(0.25, 1.9) * SR); L = int(0.03 * SR); tt = np.arange(L) / SR
    f = rng.uniform(700, 1600)
    x[n0:n0 + L] += 0.25 * np.sin(2 * np.pi * (f + 3000 * tt) * tt) * np.exp(-tt / 0.008)
save("splash", x * np.minimum(1, (d - t) / 0.5), -3)

# glouglou : bulles (sinus qui montent vite), en salve
d = 1.2; t = t_(d); x = np.zeros_like(t)
for k in range(16):
    n0 = int(rng.uniform(0, 1.0) * SR); L = int(rng.uniform(0.03, 0.07) * SR); tt = np.arange(min(L, len(t) - n0)) / SR
    f0 = rng.uniform(250, 600)
    x[n0:n0 + len(tt)] += np.sin(2 * np.pi * (f0 * tt + 4000 * tt * tt)) * np.sin(np.pi * tt / tt[-1]) * rng.uniform(0.5, 1.0)
save("glug", lp(x, 3000) * np.minimum(1, (d - t) / 0.3), -6)

# coup sourd dans la portière (l'épaule qui pousse)
d = 0.40; t = t_(d)
x = np.sin(2 * np.pi * (95 - 40 * t) * t) * np.exp(-t / 0.07) + 0.35 * lp(rng.normal(0, 1, len(t)), 700) * np.exp(-t / 0.04)
save("thud", x, -4)

# clic de la boucle de ceinture : deux clics métalliques secs
d = 0.20; t = t_(d); x = np.zeros_like(t)
for t0, g in ((0.0, 1.0), (0.035, 0.7)):
    n0 = int(t0 * SR); tt = t[: len(t) - n0]
    x[n0:] += g * (np.sin(2 * np.pi * 3200 * tt) + 0.7 * np.sin(2 * np.pi * 5300 * tt)) * np.exp(-tt / 0.006)
    x[n0:] += g * 0.6 * hp(rng.normal(0, 1, len(tt)), 2500) * np.exp(-tt / 0.003)
save("click", x, -4)

# la sangle qui file (frottement qui monte)
d = 0.45; t = t_(d)
x = bp(rng.normal(0, 1, len(t)), 1800, 6000) * np.sin(np.pi * t / d) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 60 * t))
save("zip", x, -8)

# moteur de la vitre électrique (bourdonnement ≈ 1 s)
d = 1.1; t = t_(d)
saw = 2 * ((t * (140 + 20 * t)) % 1.0) - 1
x = bp(saw + 0.3 * rng.normal(0, 1, len(t)), 150, 2200) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.12)
save("motor", x, -9)

# vitre trempée qui éclate : choc + pluie de petits morceaux (tintements aigus)
d = 1.6; t = t_(d)
x = 0.9 * bp(rng.normal(0, 1, len(t)), 2000, 9000) * np.exp(-t / 0.05)
x += 0.5 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.05)
for k in range(140):
    n0 = int((0.02 + rng.exponential(0.30)) * SR)
    if n0 >= len(t) - 2000: continue
    L = int(0.025 * SR); tt = np.arange(L) / SR
    x[n0:n0 + L] += rng.uniform(0.1, 0.45) * np.sin(2 * np.pi * rng.uniform(3500, 9000) * tt) * np.exp(-tt / 0.006)
save("shatter", x * np.minimum(1, (d - t) / 0.4), -3)

# choc sur une vitre feuilletée : coup sec + craquement, sans éclats
d = 0.55; t = t_(d)
x = 0.8 * np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.03) + 0.6 * bp(rng.normal(0, 1, len(t)), 1200, 6000) * np.exp(-t / 0.02)
for k in range(10):
    n0 = int(rng.uniform(0.02, 0.25) * SR); L = int(0.01 * SR)
    x[n0:n0 + L] += 0.3 * rng.normal(0, 1, L) * np.exp(-np.arange(L) / (0.002 * SR))
save("knock", x, -4)

# petite voiture qui tombe dans le bassin d'essais
d = 0.35; t = t_(d)
x = np.sin(2 * np.pi * (300 + 900 * t) * t) * np.exp(-t / 0.06) + 0.4 * lp(rng.normal(0, 1, len(t)), 2000) * np.exp(-t / 0.05)
save("plunk", x, -6)

for f in ("pop.wav", "stamp.wav"):
    src = os.path.join(EP, "..", "084-no-parachute-fall", "build", "rw", "sfx", f)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT, f))
print("OK", sorted(os.listdir(OUT)))
