"""Arrangement ORIGINAL sur le début du 1er mouvement (Allegro non molto) de « L'Hiver » (L'inverno, Concerto en fa mineur,
op. 8 n° 4, RV 297) d'Antonio Vivaldi (publié en 1725, domaine public). Ép. 087 (survivre à une chute dans la glace).
Notes de Vivaldi reprises (mesures 1 à 22) : les croches répétées qui « grelottent » et s'empilent une voix après l'autre
(fa, puis sol, ré bémol, si bémol…), les trilles du violon solo, les traits rapides de l'« Orrido vento » et le tutti qui
martèle le fa. Écrits ici : l'orchestration (violon solo, deux pupitres de violons, altos, violoncelles, contrebasses,
clavecin), la réalisation du continuo, les nuances, la cadence ut 7 → fa mineur et l'accord final. Aucun enregistrement
existant, aucune partition éditée copiée : les hauteurs sont écrites à la main ci-dessous.
Joué avec FluidSynth + banque libre FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm ; pip install mido).
Usage : python3 episodes/087-thin-ice/vivaldi_winter.py <sortie.wav> [T_FINAL en s, instant de l'accord final]"""
import os
import re
import subprocess
import sys
import tempfile

import mido

TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
NQ_FINAL = 22 * 4.0                    # l'accord final tombe au début de la mesure 23 (88 noires)
UPPER = {"Bb5": "C6", "Ab5": "Bb5", "Db5": "Eb5", "Eb5": "F5", "D5": "Eb5", "C4": "Db4", "Eb4": "F4", "C5": "Db5"}


def midi(s):
    m = re.fullmatch(r"([A-G])(#|b)?(-?\d)", s)
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + {"#": 1, "b": -1, None: 0}[m.group(2)]


def bq(bar, beat=0.0):
    return (bar - 1) * 4.0 + beat


# --- Vivaldi, mesures 1 à 11 : croches répétées (une hauteur par demi-mesure : [1re moitié, 2e moitié]) -----------------
CELLO = {1: "F3", 2: "F3", 3: "F3", 4: "F3", 5: "E3", 6: "F3", 7: "F3", 8: "F3", 9: "F3", 10: "F#3", 11: ("G3", "G2")}
VIOLA = {2: "G4", 3: "G4", 4: "G4", 5: "G4", 6: ("Ab4", "F4"), 7: "F4", 8: "A4",
         9: ["B4", "G4", "G4", "G4", "G4", "G4", "B4", "B4"], 10: "A4", 11: "G4"}
VLN2 = {3: "Db5", 4: "Db5", 5: "Db5", 6: "C5", 7: "Bb4", 8: "C5", 9: "B4", 10: "C5", 11: ("C5", "B4")}
VLN1 = {4: "Bb5", 5: "Bb5", 6: "Ab5", 7: "Db5", 8: "Eb5", 9: "D5", 10: "Eb5", 11: "D5"}


def eighths(spec):
    if isinstance(spec, list): return spec
    if isinstance(spec, tuple): return [spec[0]] * 4 + [spec[1]] * 4
    return [spec] * 8


# --- Vivaldi, violon solo, mesures 12 à 18 (« Orrido vento ») : triples croches, notées par temps (8 notes = 1 noire) --------
ARP_C = "C5 C6 C6 G5 G5 Eb5 Eb5 C5"
SCL_C = "C5 C6 Bb5 Ab5 G5 F5 Eb5 D5"
ARP_EB = "Eb5 Eb6 Eb6 C6 C6 G5 G5 Eb5"
SCL_EB = "Eb5 Eb6 D6 C6 B5 A5 G5 F5"
ARP_G = "G5 G6 G6 Eb6 Eb6 C6 C6 G5"
SCL_G = "G5 G6 F6 Eb6 D6 C6 B5 A5"
SOLO_RUNS = [   # (mesure, temps de départ, motif de 8 triples croches)
    (12, 0, ARP_C), (12, 1, ARP_C), (12, 2, SCL_C), (12, 3, SCL_C),
    (13, 0, "C5 G4 C5 Eb5 C5 G4 C5 Eb5"), (13, 1, "C5 G4 C5 Eb5 C5 G4 C5 Eb5"),
    (14, 2, ARP_EB), (14, 3, ARP_EB),
    (15, 0, SCL_EB), (15, 1, SCL_EB), (15, 2, "Eb5 C5 Eb5 G5 Eb5 C5 Eb5 G5"), (15, 3, "Eb5 C5 Eb5 G5 Eb5 C5 Eb5 G5"),
    (17, 0, ARP_G), (17, 1, ARP_G), (17, 2, SCL_G), (17, 3, SCL_G),
    (18, 0, "G5 Eb5 G5 C6 G5 Eb5 G5 C6"), (18, 1, "G5 Eb5 G5 C6 G5 Eb5 G5 C6"),
]
SOLO_TRILLS = [(13, 2, 2.0, "C4"), (16, 0, 2.0, "Eb4"), (18, 2, 1.0, "C5")]   # (mesure, temps, durée en noires, note)

# --- Vivaldi, tutti des mesures 12 à 17 : accord d'ut mineur en croches (violons I, II, altos, violoncelles) -------------
TUTTI_C = ["G4", "Eb4", "C4", "C3"]
TUTTI_12_17 = [  # (mesure, temps, nombre de croches, ou "q" pour une noire)
    (12, 0, "q", ["C5", "C5", "G4", "C3"]),
    (13, 2, 4, TUTTI_C), (14, 0, 4, TUTTI_C), (14, 2, "q", TUTTI_C), (16, 0, 8, TUTTI_C), (17, 0, "q", TUTTI_C),
]

# --- notre continuo (clavecin) : un accord par demi-mesure, mesures 4 à 11 et 19 à 22 --------------------------------------
HARPS = {4: ["F3", "G3", "Db4", "Bb4"], 5: ["E3", "G3", "Db4", "Bb4"], 6: ["F3", "Ab3", "C4", "Ab4"], 7: ["F3", "Bb3", "Db4", "F4"],
         8: ["F3", "A3", "C4", "Eb4"], 9: ["F3", "G3", "B3", "D4"], 10: ["F#3", "A3", "C4", "Eb4"], 11: ["G3", "B3", "D4", "G4"],
         19: ["Bb3", "Db4", "G4"], 20: ["F3", "Ab3", "C4", "F4"], 21: ["Eb3", "A3", "C4", "F4"], 22: ["Db3", "F3", "B3", "F4"]}


def build(t_final):
    qbpm = 60.0 * NQ_FINAL / t_final
    ev = []
    tk = lambda q: int(round(q * TPB))

    def note(ch, n, q0, dur, vel, gap=0.05):
        if isinstance(n, str): n = midi(n)
        ev.append((tk(q0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(q0) + 10, tk(q0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=70, pan=64):
        ev.append((0, -2, mido.Message("program_change", channel=ch, program=p)))
        for c, v in ((7, vol), (91, rev), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=c, value=v)))

    prog(0, 40, 104, 70, 64)      # violon solo
    prog(1, 48, 96, 85, 44)       # violons I
    prog(2, 48, 92, 85, 56)       # violons II
    prog(3, 41, 98, 80, 76)       # altos
    prog(4, 42, 104, 75, 84)      # violoncelles
    prog(5, 43, 96, 75, 70)       # contrebasses
    prog(6, 6, 70, 60, 52)        # clavecin (continuo)

    def cresc(bar):               # nuance d'ensemble : pp au début, crescendo jusqu'à la mesure 11, forte ensuite
        return 0.80 + 0.20 * min(1.0, (bar - 1) / 10.0)

    # mesures 1 à 11 : les croches qui grelottent
    for ch, part, base, bass in ((4, CELLO, 82, True), (3, VIOLA, 78, False), (2, VLN2, 76, False), (1, VLN1, 78, False)):
        for bar, spec in part.items():
            for i, p in enumerate(eighths(spec)):
                acc = 1.08 if i % 2 == 0 else 0.92
                note(ch, p, bq(bar, 0.5 * i), 0.5, base * cresc(bar) * acc, gap=0.22)
                if bass: note(5, midi(p) - 12, bq(bar, 0.5 * i), 0.5, 74 * cresc(bar) * acc, gap=0.22)
    # violon solo, mesures 4 à 11 : la partie des premiers violons, trillée (4 triples croches par croche)
    for bar, p in VLN1.items():
        up = UPPER[p]
        for i in range(8):
            for j in range(4):
                note(0, p if j % 2 == 0 else up, bq(bar, 0.5 * i + 0.125 * j), 0.125, (84 + (8 if j == 0 else 0)) * cresc(bar), gap=0.01)
    # continuo
    for bar, chord in HARPS.items():
        for half in (0, 2):
            if bar == 22 and half == 2: continue
            for n in chord: note(6, n, bq(bar, half), 2.0, 64, gap=0.3)
    # mesures 12 à 18 : l'« Orrido vento » du solo
    for bar, beat, motif in SOLO_RUNS:
        for j, p in enumerate(motif.split()):
            note(0, p, bq(bar, beat + 0.125 * j), 0.125, 92 + (10 if j == 0 else 0), gap=0.01)
    for bar, beat, dur, p in SOLO_TRILLS:
        n = int(dur / 0.0625)
        for j in range(n):
            note(0, p if j % 2 == 0 else UPPER[p], bq(bar, beat + 0.0625 * j), 0.0625, 88, gap=0.005)
    for bar, beat, n, chord in TUTTI_12_17:
        for ch, p in zip((1, 2, 3, 4), chord):
            if n == "q":
                note(ch, p, bq(bar, beat), 1.0, 96, gap=0.15)
                if ch == 4: note(5, midi(p) - 12, bq(bar, beat), 1.0, 90, gap=0.15)
            else:
                for i in range(n):
                    note(ch, p, bq(bar, beat + 0.5 * i), 0.5, 86 * (1.08 if i % 2 == 0 else 0.92), gap=0.22)
                    if ch == 4: note(5, midi(p) - 12, bq(bar, beat + 0.5 * i), 0.5, 80, gap=0.22)
    for i in range(4): note(2, "C5", bq(18, 2 + 0.5 * i), 0.5, 84, gap=0.22)            # violons II, fin de la mesure 18
    # mesures 19 à 22 : le tutti
    for i in range(8):
        note(1, "Db5" if i < 4 else "E5", bq(19, 0.5 * i), 0.5, 96, gap=0.22)
        note(0, "Db5" if i < 4 else "E5", bq(19, 0.5 * i), 0.5, 100, gap=0.22)
        note(2, "C5" if i < 4 else "Bb4", bq(19, 0.5 * i), 0.5, 90, gap=0.22)
    for bar, n16 in ((20, 16), (21, 16), (22, 8)):
        for i in range(n16):
            p = "F5" if (bar == 20 and i == 0) else "F4"
            for ch in (0, 1): note(ch, p, bq(bar, 0.25 * i), 0.25, (104 if i % 4 == 0 else 90), gap=0.08)
    V2 = {20: ("Ab4", "Bb4"), 21: ("C5", "Db5"), 22: ("Db5", None)}
    VA = {20: (None, "Gb4"), 21: ("A4", "Bb4"), 22: ("B4", None)}
    VC = {20: ("F3", "F3"), 21: ("Eb3", "Db3"), 22: ("Db3", None)}
    for ch, tab in ((2, V2), (3, VA), (4, VC)):
        for bar, (h1, h2) in tab.items():
            for half, p in ((0, h1), (2, h2)):
                if p is None: continue
                for i in range(4):
                    note(ch, p, bq(bar, half + 0.5 * i), 0.5, 92 * (1.08 if i % 2 == 0 else 0.92), gap=0.22)
                    if ch == 4: note(5, midi(p) - 12, bq(bar, half + 0.5 * i), 0.5, 86, gap=0.22)
    # notre cadence : ut 7 (temps 3 de la mesure 22), puis l'accord de fa mineur
    for ch, ns in ((0, ["E5", "Bb5"]), (1, ["C5", "G5"]), (2, ["E4", "Bb4"]), (3, ["G3", "C4"]), (4, ["C3"]), (5, ["C2"]), (6, ["C3", "E3", "G3", "Bb3"])):
        for n in ns: note(ch, n, bq(22, 2), 1.5, 84, gap=0.1)
    qf = NQ_FINAL
    for ch, ns in ((0, ["F5"]), (1, ["Ab4", "F5"]), (2, ["C4", "C5"]), (3, ["F3", "Ab3"]), (4, ["F2", "C3"]), (5, ["F1"]), (6, ["F2", "C3", "F3", "Ab3", "C4"])):
        for n in ns: note(ch, n, qf, 10.0, 70)
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(qbpm)))
    lt = 0
    for t_, _, msg in ev:
        tr.append(msg.copy(time=t_ - lt))
        lt = t_
    return mid, qbpm


def main(out_wav, t_final):
    import numpy as np
    import soundfile as sf
    mid, qbpm = build(t_final)
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "winter.mid")
        mid.save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", "44100", "-o", "synth.reverb.room-size=0.7",
                        "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.level=0.6", "-o", "synth.reverb.damp=0.3",
                        "-F", out_wav, SF2, mp], check=True, capture_output=True)
    x, sr = sf.read(out_wav)
    t_end = t_final + 5.0
    x = x[: int(t_end * sr)]
    tt = np.arange(len(x)) / sr
    fade = np.clip((t_end - tt) / 2.5, 0, 1)
    x *= fade[:, None] if x.ndim > 1 else fade
    sf.write(out_wav, x / max(1.0, np.abs(x).max() / 0.98), sr)
    print("OK", out_wav, round(len(x) / sr, 1), "s ; noire =", round(qbpm, 1), "bpm ; accord final à", t_final, "s")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 42.0)
