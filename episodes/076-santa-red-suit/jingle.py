"""Arrangement ORIGINAL du refrain de « Jingle Bells » (James Lord Pierpont, 1857 — mélodie du domaine public),
synthétisé note par note (aucun enregistrement existant). Demande de Nazik, 2026-12-19 : « part sur la musique
Jingle Bells » ; la version générée par Runway ne rendait pas l'air reconnaissable.
Do majeur, 130 bpm : mélodie (cloches + bois chantant), basse polka sur 1 et 3, accords sur 2 et 4,
grelots de traîneau en croches. 16 mesures de refrain puis « jingle bells, jingle all the way » pour l'écran de fin.
Usage : python3 episodes/076-santa-red-suit/jingle.py <sortie.wav> [durée_s]"""
import sys
import numpy as np
import soundfile as sf

SR = 44100
BPM = 130
BEAT = 60.0 / BPM
BAR = 4 * BEAT
N = {"C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "B3": 246.94,
     "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "Fs4": 369.99, "G4": 392.00, "A4": 440.00, "B4": 493.88,
     "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99}

JB1 = [("E5", 1), ("E5", 1), ("E5", 2)]
JB3 = [("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5)]
MEL = [JB1, JB1, JB3, [("E5", 4)],
       [("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5)], [("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5)],
       [("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1)], [("D5", 2), ("G5", 2)],
       JB1, JB1, JB3, [("E5", 4)],
       [("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5)], [("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5)],
       [("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1)], [("C5", 4)],
       JB1, [("E5", 1), ("G5", 1), ("C5", 3.5)]]          # fin : « jingle bells… jingle all the way »
CH = {"C": (["C4", "E4", "G4"], "C3", "G3"), "F": (["F4", "A4", "C5"], "F3", "C3"),
      "D7": (["Fs4", "A4", "C5"], "D3", "A3"), "G7": (["F4", "G4", "B4"], "G3", "D3")}
CHORDS = ["C", "C", "C", "C", "F", "C", "D7", "G7", "C", "C", "C", "C", "F", "C", "G7", "C", "C", "C"]


def main(out_path, total):
    n = int(total * SR); out = np.zeros(n); rng = np.random.default_rng(76)

    def add(t0, sig, g):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if 0 <= i < n: out[i:j] += g * sig[:j - i]

    def bell(f, dur):           # glockenspiel : partiels inharmoniques, attaque nette
        L = int(min(dur + 0.6, 2.2) * SR); t = np.arange(L) / SR
        s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 3.2), (2.76, 0.35, 9), (5.4, 0.15, 16)))
        return s * np.clip(t / 0.002, 0, 1)

    def reed(f, dur):           # voix chantante (harmoniques impaires + vibrato) tenue pendant la note
        L = int(dur * SR); t = np.arange(L) / SR
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.15) / 0.2, 0, 1)
        ph = 2 * np.pi * f * np.cumsum(vib) / SR
        s = np.sin(ph) + 0.30 * np.sin(3 * ph) + 0.14 * np.sin(5 * ph) + 0.18 * np.sin(2 * ph)
        env = np.clip(t / 0.012, 0, 1) * np.clip((dur * 0.88 - t) / 0.05, 0, 1) * (0.8 + 0.2 * np.exp(-t * 6))
        return s * env

    def pluck(fs, dur):         # accord « pah » court (piano / pizzicato)
        L = int(dur * SR); t = np.arange(L) / SR
        s = sum(np.sin(2 * np.pi * N[x] * h * t) * a * np.exp(-t * (7 + 4 * h)) for x in fs for h, a in ((1, 1), (2, 0.4), (3, 0.15)))
        return s * np.clip(t / 0.003, 0, 1) / len(fs)

    def tuba(f, dur):           # basse « oom » avec harmoniques (audible sur un téléphone)
        L = int(dur * SR); t = np.arange(L) / SR
        s = np.tanh(1.4 * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)))
        return s * np.clip(t / 0.01, 0, 1) * np.exp(-t * 3.5)

    def jingle(L=0.16):         # grelot de traîneau : quelques partiels aigus désaccordés + souffle
        Ls = int(L * SR); t = np.arange(Ls) / SR
        s = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in rng.uniform(4200, 9500, 7)) / 7
        s = s + 0.6 * np.diff(rng.standard_normal(Ls + 1))
        return s * np.exp(-t / 0.045) * np.clip(t / 0.004, 0, 1)

    t = 0.0
    for b, bar in enumerate(MEL):
        t0 = b * BAR
        for name, beats in bar:
            d = beats * BEAT
            add(t, reed(N[name], d), 0.55)
            add(t, bell(N[name] * 2, d), 0.42)
            t += d
        tri, root, fifth = CH[CHORDS[b]]
        last = b == len(MEL) - 1
        add(t0, tuba(N[root], 1.5 * BEAT), 0.55)
        add(t0 + BEAT, pluck(tri, 0.5 * BEAT), 0.55)
        if not last:
            add(t0 + 2 * BEAT, tuba(N[fifth], 1.5 * BEAT), 0.50)
            add(t0 + 3 * BEAT, pluck(tri, 0.5 * BEAT), 0.55)
        else:                                                # accord final tenu sur « way »
            add(t0 + 2 * BEAT, tuba(N["C3"], 2.0), 0.6)
            add(t0 + 2 * BEAT, pluck(["C4", "E4", "G4", "C5"], 2.0), 0.8)
            for x in ("C5", "E5", "G5"): add(t0 + 2 * BEAT, bell(N[x] * 2, 1.2), 0.18)
        for e in range(8):                                   # grelots en croches, accent sur 2 et 4
            if last and e > 4: break
            add(t0 + e * BEAT / 2 + rng.uniform(0, 0.008), jingle(0.22 if e in (2, 6) else 0.14), 0.16 if e in (2, 6) else 0.09)
    # réverbération légère (réponse impulsionnelle de bruit décroissant)
    Lr = int(0.9 * SR); ir = rng.standard_normal(Lr) * np.exp(-np.arange(Lr) / (0.22 * SR)); ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.convolve(out, ir)[:n]
    out = out + 0.22 * wet
    tt = np.arange(n) / SR
    out *= np.clip(tt / 0.02, 0, 1) * np.clip((total - tt) / 0.8, 0, 1)
    out /= np.max(np.abs(out)) + 1e-9
    sf.write(out_path, (0.89 * out).astype(np.float32), SR)
    print("OK", out_path, round(total, 2), "s ; refrain 16 mesures =", round(16 * BAR, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 36.0)
