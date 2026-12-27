#!/usr/bin/env python3
"""Ép. 084 — bruitages ORIGINAUX synthétisés (numpy/scipy) : vent de chute (plus fort pendant les plans dans le ciel),
craquement de branche, choc sourd, « pouf » de neige. Écrit build/rw/sfx/{wind,crack,thud,poof}.wav. À relancer après add_words.py."""
import json, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
EP = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(EP, "build"); OUT = os.path.join(B, "rw", "sfx")
os.makedirs(OUT, exist_ok=True)
W_ = json.load(open(os.path.join(B, "words.json"))); A = lambda i: W_[i][1] - 0.05
SR = 44100; rng = np.random.default_rng(84)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def norm(x, db): return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)

# vent : bruit filtré, rafales lentes ; enveloppe = plans dans le ciel (fort), autres plans (faible)
dur = A(234) + 8.0; n = int(dur * SR); t = np.arange(n) / SR
wind = bp(rng.standard_normal(n), 180, 1400) * 0.7 + bp(rng.standard_normal(n), 1800, 4200) * 0.25
gust = 0.65 + 0.35 * np.sin(2 * np.pi * 0.23 * t) * np.sin(2 * np.pi * 0.071 * t + 1.0)
sky = [(0.0, A(22)), (A(51), A(59)), (A(72), A(91)), (A(97), A(101)), (A(154), A(190)), (A(211), A(219)), (A(225), dur)]
env = np.full(n, 0.18)
for a, b in sky: env[(t >= a) & (t < b)] = 1.0
env = np.convolve(env, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
fade = np.clip(t / 0.15, 0, 1) * np.clip((dur - t) / 2.0, 0, 1)
sf.write(os.path.join(OUT, "wind.wav"), norm(wind * gust * env * fade, -14), SR)

# craquement de branche : claquement sec + fibres qui cèdent
n = int(0.45 * SR); t = np.arange(n) / SR; x = np.zeros(n)
for k, (t0, a_) in enumerate(((0.0, 1.0), (0.018, 0.6), (0.041, 0.45), (0.075, 0.3), (0.12, 0.2))):
    i0 = int(t0 * SR); m = int(0.012 * SR); x[i0:i0 + m] += a_ * rng.standard_normal(m) * np.exp(-np.arange(m) / (0.003 * SR))
x = bp(x, 900, 7000) + 0.5 * lp(rng.standard_normal(n), 600) * np.exp(-t / 0.05)
sf.write(os.path.join(OUT, "crack.wav"), norm(x, -3), SR)

# choc sourd : sinus grave qui descend + petit claquement
n = int(0.7 * SR); t = np.arange(n) / SR
f = 90 * np.exp(-t / 0.25) + 42; ph = 2 * np.pi * np.cumsum(f) / SR
x = np.sin(ph) * np.exp(-t / 0.18) + 0.35 * lp(rng.standard_normal(n), 1500) * np.exp(-t / 0.03)
sf.write(os.path.join(OUT, "thud.wav"), norm(x, -2), SR)

# « pouf » de neige : souffle étouffé
n = int(1.0 * SR); t = np.arange(n) / SR
x = lp(rng.standard_normal(n), 900) * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.22) + 0.4 * np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.12)
sf.write(os.path.join(OUT, "poof.wav"), norm(x, -3), SR)
print("OK", OUT)
