"""Arrangement ORIGINAL sur le début du 1er mouvement (Allegro) du « Printemps » (La primavera, Concerto en mi majeur,
op. 8 n° 1, RV 269) d'Antonio Vivaldi (publié en 1725, domaine public). Ép. 088 (comment une poule fabrique un œuf),
musique demandée par Nazik le 2026-12-30 (« 4 saisons de Vivaldi »).
Notes de Vivaldi reprises : le ritornello (mesures 1 à 13, avec ses échos piano), le « chant des oiseaux » du violon solo
(mesures 15 à 27 : notes répétées, trilles, appels) et le retour du tutti (mesures 28 à 30), la basse de mi répétée.
Écrits ici : l'orchestration (violon solo, deux pupitres de violons, altos, violoncelles, contrebasses, clavecin), la
deuxième voix des violons en tierces, les altos, la nappe des cordes sous les oiseaux, la réalisation du continuo, les
nuances, la coupure (mesure 14 sautée) et l'accord final. Aucun enregistrement existant, aucun fichier de partition repris :
les hauteurs sont écrites à la main ci-dessous.
Joué avec FluidSynth + banque libre FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm ; pip install mido).
Usage : python3 episodes/088-chicken-egg/vivaldi_spring.py <sortie.wav> [T_FINAL en s, instant de l'accord final]"""
import os
import re
import subprocess
import sys
import tempfile

import mido

TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SCALE = ["E", "F#", "G#", "A", "B", "C#", "D#"]          # mi majeur
UP = {"B5": "C#6", "E6": "F#6", "E5": "F#5", "G#5": "A5", "F#5": "G#5", "C#6": "D#6"}   # note supérieure des trilles


def midi(s):
    m = re.fullmatch(r"([A-G])(#|b)?(-?\d)", s)
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + {"#": 1, "b": -1, None: 0}[m.group(2)]


def third_below(s):
    """Tierce diatonique inférieure en mi majeur (deuxième voix des violons)."""
    m = re.fullmatch(r"([A-G]#?)(-?\d)", s)
    name, octv = m.group(1), int(m.group(2))
    i = SCALE.index(name); j = (i - 2) % 7
    n = SCALE[j] + str(octv)
    return n if midi(n) < midi(s) else SCALE[j] + str(octv - 1)


def bq(bar, beat=0.0):
    """Mesure de Vivaldi → temps (en noires) de notre arrangement : levée d'une croche, mesure 14 sautée."""
    return 0.5 + ((bar - 1) if bar <= 13 else (bar - 2)) * 4.0 + beat


Q_FINAL = bq(31)                       # l'accord final tombe au début de la mesure 31

# --- Vivaldi : le ritornello (violons I), notes (hauteur, durée en noires) mesure par mesure -----------------------------
M1 = [("G#5", .5), ("G#5", .5), ("G#5", .5), ("F#5", .25), ("E5", .25), ("B5", 1.5), ("B5", .25), ("A5", .25)]
M3 = [("G#5", .5), ("A5", .25), ("B5", .25), ("A5", .5), ("G#5", .5), ("F#5", .5), ("D#5", .5), ("B4", .5), ("E5", .5)]
M6 = [("G#5", .5), ("A5", .25), ("B5", .25), ("A5", .5), ("G#5", .5), ("F#5", 1.0), (None, .5), ("E5", .5)]
M7 = [("B5", .5), ("A5", .25), ("G#5", .25), ("A5", .5), ("B5", .5), ("C#6", .5), ("B5", 1.0), ("E5", .5)]
M9 = [("C#6", .5), ("B5", 1.0), ("A5", .5), ("G#5", .5), ("F#5", .25), ("E5", .25), ("F#5", 1.0, "tr")]
M10 = [("E5", 1.0), (None, .5), ("E5", .5), ("B5", .5), ("A5", .25), ("G#5", .25), ("A5", .5), ("B5", .5)]
M11 = [("C#6", .5), ("B5", 1.0), ("E5", .5), ("B5", .5), ("A5", .25), ("G#5", .25), ("A5", .5), ("B5", .5)]
M12 = [("C#6", .5), ("B5", 1.0), ("E5", .5), ("C#6", .5), ("B5", 1.0), ("A5", .5)]
M13 = [("G#5", .5), ("F#5", .25), ("E5", .25), ("F#5", 1.0, "tr"), ("E5", 1.0)]
TUTTI = {1: M1, 2: M1, 3: M3, 4: M1, 5: M1, 6: M6, 7: M7, 8: M7, 9: M9, 10: M10, 11: M11, 12: M12, 13: M13,
         28: M7, 29: M7, 30: M9}
PIANO = {4, 5, 6, 10, 11, 12, 13}      # les échos de Vivaldi

# --- Vivaldi : le chant des oiseaux (violon solo), mesures 15 à 27 ---------------------------------------------------------
BIRDS = {
    15: [(None, 2.0), ("B5", 1.0), ("B5", 1.0)],
    16: [("B5", 1.0)] * 4,
    17: [("B5", .5)] * 8,
    18: [("B5", .5)] * 7 + [("C#6", .25), ("D#6", .25)],
    19: [("E6", .25), ("D#6", .25), ("C#6", .25), ("B5", .25), ("A5", .25), ("G#5", .25), ("F#5", .25), ("E5", .25), (None, 1.5), ("E6", .5)],
    20: [("E6", .5)] * 4 + [("E5", 1.5, "tr"), ("E6", .5)],
    21: [("E6", .5)] * 4 + [("E5", 1.0, "tr"), ("G#5", 1.0, "tr")],
    22: [(None, 1.0), ("G#5", 1.0, "tr"), (None, 1.0), ("G#5", 1.0, "tr")],
    23: [(None, 1.0), ("G#5", 1.0, "tr"), ("B5", 1.25), ("E6", .25), ("B5", .25), ("C#6", .25)],
    24: [("B5", 1.25), ("E6", .25), ("B5", .25), ("C#6", .25)] + [("B5", .25), ("E6", .25), ("B5", .25), ("C#6", .25)] * 2,
    25: [("B5", .25), ("E6", .25), ("B5", .25), ("C#6", .25)] * 2 + [("B5", .5), ("E5", .5), (None, 1.0)],
    26: [("E6", 1.0), ("E6", 1.0), ("E6", 2.0, "tr")],
    27: [("E6", 1.0), ("E6", 1.0), ("E6", 1.0, "tr"), (None, .5), ("E5", .5)],
}

# --- Vivaldi : la basse (violoncelles ; contrebasses à l'octave inférieure) ------------------------------------------------
B_PED = [("E3", 1.0)] * 4
B_3 = [("E3", .5), ("E3", .5), ("A2", .5), ("A#2", .5), ("B2", 1.0), (None, .5), ("E3", .5)]
B_9 = [("E3", 1.0), ("E3", .5), ("B2", .5), ("E3", .5), ("E2", .5), ("B3", .5), ("B2", .5)]
B_13 = [("E3", .5), ("E2", .5), ("B3", .5), ("B2", .5), ("E2", 1.0)]
BASS = {1: B_PED, 2: B_PED, 3: B_3, 4: B_PED, 5: B_PED, 6: B_3, 7: B_PED, 8: B_PED, 9: B_9, 10: B_PED, 11: B_PED, 12: B_PED,
        13: B_13, 28: B_PED, 29: B_PED, 30: B_9}

# --- notre continuo (clavecin) et nos altos : un accord par demi-mesure ----------------------------------------------------
E_ = ["E3", "G#3", "B3", "E4"]; A_E = ["E3", "A3", "C#4", "E4"]; B7 = ["F#3", "A3", "B3", "D#4"]
HARM = {1: (E_, E_), 2: (E_, E_), 3: (E_, B7), 4: (E_, E_), 5: (E_, E_), 6: (E_, B7), 7: (E_, E_), 8: (E_, E_), 9: (A_E, B7),
        10: (E_, E_), 11: (E_, E_), 12: (A_E, A_E), 13: (B7, E_), 28: (E_, E_), 29: (E_, E_), 30: (A_E, B7)}
VIOLA = {"E": "B3", "A": "C#4", "B": "A3"}


def build(t_final):
    qbpm = 60.0 * Q_FINAL / t_final
    ev = []
    tk = lambda q: int(round(q * TPB))

    def note(ch, n, q0, dur, vel, gap=0.05):
        if isinstance(n, str): n = midi(n)
        ev.append((tk(q0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(q0) + 10, tk(q0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def trill(ch, n, q0, dur, vel):
        k = int(round(dur / 0.125))
        for j in range(k):
            note(ch, n if j % 2 else UP[n], q0 + 0.125 * j, 0.125, vel + (8 if j == 0 else 0), gap=0.01)   # trille par la note supérieure

    def line(ch, notes, bar, vel, harm2=False, ch2=None, vel2=0):
        q = bq(bar)
        for it in notes:
            n, d = it[0], it[1]
            if n is not None:
                if len(it) > 2: trill(ch, n, q, d, vel)
                else: note(ch, n, q, d, vel * (1.06 if (q * 2) % 2 == 0 else 0.96), gap=0.12 if d <= .5 else 0.08)
                if harm2 and ch2 is not None:
                    note(ch2, third_below(n), q, d, vel2, gap=0.12 if d <= .5 else 0.08)
            q += d

    def prog(ch, p, vol=100, rev=70, pan=64):
        ev.append((0, -2, mido.Message("program_change", channel=ch, program=p)))
        for c, v in ((7, vol), (91, rev), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=c, value=v)))

    prog(0, 40, 106, 70, 64)      # violon solo
    prog(1, 48, 104, 85, 44)      # violons I
    prog(2, 48, 92, 85, 56)       # violons II
    prog(3, 41, 92, 80, 76)       # altos
    prog(4, 42, 86, 75, 84)       # violoncelles
    prog(5, 43, 76, 75, 70)       # contrebasses
    prog(6, 6, 72, 60, 52)        # clavecin (continuo)

    note(1, "E5", 0.0, 0.5, 92); note(0, "E5", 0.0, 0.5, 92); note(4, "E3", 0.0, 0.5, 84); note(5, "E2", 0.0, 0.5, 78)   # la levée
    for bar, notes in TUTTI.items():
        dyn = 0.62 if bar in PIANO else 1.0
        line(1, notes, bar, 96 * dyn, harm2=True, ch2=2, vel2=84 * dyn)
        if bar not in PIANO: line(0, notes, bar, 90)                 # le solo double le tutti forte
        line(4, BASS[bar], bar, 90 * dyn)
        q = bq(bar)
        for n, d in BASS[bar]:
            if n is not None: note(5, midi(n) - 12, q, d, 80 * dyn, gap=0.1)
            q += d
        for half, chord in enumerate(HARM[bar]):
            for n in chord: note(6, n, bq(bar, 2 * half), 2.0, 70 * dyn, gap=0.3)
            root = "A" if chord is A_E else ("B" if chord is B7 else "E")
            for i in range(4): note(3, VIOLA[root], bq(bar, 2 * half + 0.5 * i), 0.5, 80 * dyn * (1.06 if i % 2 == 0 else 0.94), gap=0.2)
    # les oiseaux : le solo, et notre écho en tierces aux premiers violons, très doux
    for bar, notes in BIRDS.items():
        line(0, notes, bar, 92)
        if bar in (15, 16, 17, 18, 26, 27):
            q = bq(bar)
            for it in notes:
                if it[0] is not None and len(it) == 2: note(1, third_below(it[0]), q, it[1], 58, gap=0.12)
                q += it[1]
    # notre nappe sous les oiseaux : mi majeur tenu, pianissimo (altos, violoncelles, contrebasses, clavecin)
    for bar in range(15, 28):
        q = bq(bar)
        for ch, n, v in ((3, "B3", 46), (3, "G#3", 42), (4, "E3", 50), (5, "E2", 44)):
            note(ch, n, q, 4.0, v, gap=0.02)
        note(6, "E3", q, 1.0, 40); note(6, "B3", q, 1.0, 40); note(6, "G#4", q + 2, 1.0, 36)
    # notre accord final : mi majeur, tenu
    for ch, ns in ((0, ["E5", "B5"]), (1, ["G#5", "E6"]), (2, ["B4", "E5"]), (3, ["G#3", "B3"]), (4, ["E2", "E3"]), (5, ["E1"]),
                   (6, ["E2", "B2", "E3", "G#3", "B3", "E4"])):
        for n in ns: note(ch, n, Q_FINAL, 10.0, 84)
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
        mp = os.path.join(d, "spring.mid")
        mid.save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", "44100", "-o", "synth.reverb.room-size=0.7",
                        "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.level=0.6", "-o", "synth.reverb.damp=0.3",
                        "-F", out_wav, SF2, mp], check=True, capture_output=True)
    x, sr = sf.read(out_wav)
    t_end = t_final + 4.5
    x = x[: int(t_end * sr)]
    tt = np.arange(len(x)) / sr
    fade = np.clip((t_end - tt) / 2.5, 0, 1)
    x *= fade[:, None] if x.ndim > 1 else fade
    sf.write(out_wav, x / max(1.0, np.abs(x).max() / 0.98), sr)
    print("OK", out_wav, round(len(x) / sr, 1), "s ; noire =", round(qbpm, 1), "bpm ; accord final à", t_final, "s")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 57.6)
