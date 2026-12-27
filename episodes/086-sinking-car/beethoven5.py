"""Arrangement ORIGINAL sur le début de la Symphonie n° 5 en ut mineur, op. 67, de Beethoven (1808, domaine public).
Demande de Nazik, 2026-12-27 : « en musique de fond utilise une musique dramatique de Beethoven, Vivaldi ou Mozart ».
Seules les notes de Beethoven des mesures 1 à 5 sont reprises (sol-sol-sol-mi bémol, fa-fa-fa-ré, avec les points d'orgue).
Tout le reste est écrit ici : l'ostinato du motif « brève-brève-brève-longue » qui bat comme un compte à rebours, l'harmonie
(do mineur, la bémol, fa mineur, sol 7), la ligne des violons, les cors, les timbales, les nuances et l'accord final.
Aucun enregistrement existant. Joué avec FluidSynth + banque libre FluidR3_GM (licence MIT ;
apt install fluidsynth fluid-soundfont-gm ; pip install mido).
Usage : python3 episodes/086-sinking-car/beethoven5.py <sortie.wav> [T_FINAL en s, instant de l'accord final]"""
import os
import re
import subprocess
import sys
import tempfile

import mido

TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
BAR_Q = 2.0                                   # 2/4 : une mesure = 2 noires


def midi(s):
    m = re.fullmatch(r"([A-G])(#|b)?(-?\d)", s)
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + {"#": 1, "b": -1, None: 0}[m.group(2)]


# Une « unité » = 2 mesures : motif (soupir + 3 croches) puis note longue. Harmonie, notes du motif (grave), accord des
# cordes du milieu, note tenue des violons I (deux variantes), timbale (do ou sol).
UNITS = [
    ("Cm", "G3 G3 G3 Eb3", "C4 Eb4 G4", ("G5", "Eb6"), "C3"),
    ("Ab", "C4 C4 C4 Ab3", "C4 Eb4 Ab4", ("Ab5", "C6"), "C3"),
    ("Fm", "Ab3 Ab3 Ab3 F3", "C4 F4 Ab4", ("C6", "Ab5"), "C3"),
    ("G7", "F3 F3 F3 D3", "B3 D4 F4 G4", ("B5", "D6"), "G2"),
]


def build(t_final):
    # nombre de mesures : intro de Beethoven (6 mesures, points d'orgue écrits en valeurs longues) + k demi-boucles de 8
    k = max(1, round((t_final / 1.0 - 6) / 8))     # mesure ≈ 1 s : croches ≈ 0,24 s, comme un tic-tac
    nbars = 6 + 8 * k
    qbpm = 60.0 * nbars * BAR_Q / t_final
    ev = []
    tk = lambda q: int(round(q * TPB))

    def note(ch, n, q0, dur, vel, gap=0.05):
        if n is None:
            return
        ev.append((tk(q0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(q0) + 10, tk(q0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=70, pan=64):
        ev.append((0, -2, mido.Message("program_change", channel=ch, program=p)))
        for c, v in ((7, vol), (91, rev), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=c, value=v)))

    prog(0, 48, 100, 90, 50)      # violons I
    prog(1, 48, 88, 80, 78)       # violons II + altos (ostinato de croches)
    prog(2, 44, 74, 95, 64)       # cordes en trémolo (nappe)
    prog(3, 42, 104, 70, 70)      # violoncelles (le motif)
    prog(4, 43, 100, 70, 60)      # contrebasses
    prog(5, 60, 82, 80, 40)       # cors (le motif, à partir de la 2e demi-boucle)
    prog(6, 71, 80, 80, 88)       # clarinette (doublure de l'intro, comme chez Beethoven)
    prog(7, 47, 112, 60, 64)      # timbales

    # --- Beethoven, mesures 1 à 5 : tutti à l'unisson (cordes + clarinettes), deux points d'orgue -----------------------
    intro = [(0.0, ["r", "G4", "G4", "G4"]), (2.0, ["Eb4:4"]), (6.0, ["r", "F4", "F4", "F4"]), (8.0, ["D4:4"])]
    for q0, notes in intro:
        q = q0
        for s in notes:
            name, dur = (s.split(":") + ["0.5"])[:2]
            dur = float(dur)
            if name != "r":
                n = midi(name)
                for ch, off, v in ((0, 12, 112), (0, 0, 108), (3, -12, 112), (4, -24, 108), (6, 0, 96)):
                    note(ch, n + off, q, dur, v, gap=0.08 if dur <= 0.5 else 0.15)
            q += dur
    note(7, midi("C3"), 2.0, 0.5, 100, gap=0.01)
    note(7, midi("G2"), 8.0, 0.5, 96, gap=0.01)

    # --- notre écriture : l'ostinato « compte à rebours » ---------------------------------------------------------------
    q = 6 * BAR_Q
    for h in range(k):                                   # demi-boucle h = 4 unités = 8 mesures
        lvl = 0.98 + 0.30 * h / max(1, k - 1)            # crescendo d'ensemble
        for u, (_, motif, chord, top, timp) in enumerate(UNITS):
            m = [midi(x) for x in motif.split()]
            # violoncelles + contrebasses : le motif
            for i in range(3):
                note(3, m[i], q + 0.5 + 0.5 * i, 0.5, 92 * lvl, gap=0.10)
                note(4, m[i] - 12, q + 0.5 + 0.5 * i, 0.5, 88 * lvl, gap=0.10)
            note(3, m[3], q + 2.0, 2.0, 90 * lvl)
            note(4, m[3] - 12, q + 2.0, 2.0, 86 * lvl)
            # cors : le motif une octave plus haut, à partir de la 2e demi-boucle
            if h >= 1:
                for i in range(3):
                    note(5, m[i] + 12, q + 0.5 + 0.5 * i, 0.5, 78 * lvl, gap=0.10)
                note(5, m[3] + 12, q + 2.0, 1.8, 80 * lvl)
            # cordes du milieu : croches répétées sur l'accord (pulsation), accent sur la note longue
            ch_notes = [midi(x) for x in chord.split()]
            for e in range(8):
                acc = 1.15 if e == 4 else (0.85 if e % 2 else 1.0)
                for n in ch_notes:
                    note(1, n, q + 0.5 * e, 0.5, 52 * lvl * acc, gap=0.18)
            # nappe de trémolo
            for n in ch_notes:
                note(2, n + 12, q, 4.0, 46 * lvl, gap=0.02)
            # violons I : note tenue (variante selon la demi-boucle), doublée à l'octave sur la fin
            t_note = midi(top[h % 2])
            note(0, t_note, q, 4.0, 64 * lvl, gap=0.04)
            if h >= k - 2:
                note(0, t_note - 12, q, 4.0, 58 * lvl, gap=0.04)
            # timbale sur la note longue
            note(7, midi(timp), q + 2.0, 0.5, 84 * lvl, gap=0.01)
            q += 2 * BAR_Q
    # roulement de timbale sur sol pendant la dernière mesure, puis accord final d'ut mineur
    qf = nbars * BAR_Q
    for j in range(16):
        note(7, midi("G2"), qf - 2.0 + j * 0.125, 0.12, 50 + 4 * j, gap=0.01)
    for n, v in (("C2", 96), ("C3", 96), ("G3", 92), ("C4", 96), ("Eb4", 98), ("G4", 98), ("C5", 102), ("Eb5", 100), ("G5", 100)):
        for ch in (0, 1, 2):
            note(ch, midi(n), qf, 6.0, v * (1.0 if ch == 0 else 0.8))
    note(3, midi("C3"), qf, 6.0, 100); note(4, midi("C2"), qf, 6.0, 100)
    for n in ("C4", "Eb4", "G4"):
        note(5, midi(n), qf, 5.0, 92)
    note(7, midi("C3"), qf, 0.6, 120, gap=0.01)
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(qbpm)))
    lt = 0
    for t_, _, msg in ev:
        tr.append(msg.copy(time=t_ - lt))
        lt = t_
    return mid, qbpm, nbars


def main(out_wav, t_final):
    import numpy as np
    import soundfile as sf
    mid, qbpm, nbars = build(t_final)
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "beethoven5.mid")
        mid.save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", "44100", "-o", "synth.reverb.room-size=0.8",
                        "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.level=0.7", "-o", "synth.reverb.damp=0.3",
                        "-F", out_wav, SF2, mp], check=True, capture_output=True)
    x, sr = sf.read(out_wav)
    t_end = t_final + 6.0
    x = x[: int(t_end * sr)]
    tt = np.arange(len(x)) / sr
    fade = np.clip((t_end - tt) / 2.5, 0, 1)
    x *= fade[:, None] if x.ndim > 1 else fade
    sf.write(out_wav, x / max(1.0, np.abs(x).max() / 0.98), sr)
    print("OK", out_wav, round(len(x) / sr, 1), "s ; noire =", round(qbpm, 1), "bpm ; mesures :", nbars,
          "; accord final à", t_final, "s")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 52.0)
