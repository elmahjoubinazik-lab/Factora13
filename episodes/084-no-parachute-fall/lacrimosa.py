"""Arrangement ORIGINAL du « Lacrimosa » du Requiem en ré mineur K. 626 de Mozart (1791, domaine public).
Demande de Nazik, 2026-12-26 : « Reprends la musique de Mozart » (la vidéo de référence utilisait un enregistrement protégé,
Apollo's Fire : on ne le reprend pas). Seules les notes que Mozart a laissées sont reprises : le chœur SATB et la basse des
mesures 1 à 8, et les cordes des mesures 1 et 2 (ce qui survit de sa main). Tout le reste est écrit ici : les cordes des
mesures 3 à 8 (soupirs, pizzicati, doublures), l'orchestration, les nuances, l'accord final. Aucun enregistrement existant.
Joué avec FluidSynth + banque libre FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm).
12/8, deux passages des 8 mesures (le 2e plus fort, crescendo final pendant l'histoire d'Alkemade), puis un accord de
ré mineur calé sur « snow » (76,3 s depuis l’accroche v2) et tenu sous l'écran de fin.
Usage : python3 episodes/084-no-parachute-fall/lacrimosa.py <sortie.wav>"""
import os
import re
import subprocess
import sys
import tempfile

import mido

T_FINAL = 76.34                      # « …slope, trees, snow » : l'accord final tombe sur « snow »
NBARS = 16                           # 2 × 8 mesures avant l'accord final
BAR_Q = 6.0                          # une mesure de 12/8 = 6 noires
QBPM = 60.0 * NBARS * BAR_Q / T_FINAL
TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(s):
    m = re.fullmatch(r"([A-G])(#|b)?(-?\d)", s)
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + {"#": 1, "b": -1, None: 0}[m.group(2)]


def seq(txt):
    """« A4:1.5 r:.5 … » → [(note ou None, durée en noires)] ; une mesure par ligne."""
    out = []
    for line in txt.strip().splitlines():
        bar = [(None if t.split(":")[0] == "r" else midi(t.split(":")[0]), float(t.split(":")[1])) for t in line.split()]
        assert abs(sum(d for _, d in bar) - BAR_Q) < 1e-6, line
        out.append(bar)
    return out


# --- Mozart : chœur (mesures 3 à 8 ; il entre à la mesure 3) -------------------------------------------------------------
SOP = seq("""
r:6
r:6
A4:1.5 A4:.5 F5:.5 D5:.5 D5:1.5 C#5:.5 r:.5 r:.5
A4:1.5 A4:.5 F5:.5 D5:.5 D5:1.5 C#5:.5 r:.5 r:.5
D4:.5 r:1 E4:.5 r:1 F4:.5 r:1 G4:.5 r:1
A4:.5 r:1 B4:.5 r:1 C5:.5 r:1 D5:.5 r:1
Eb5:1.5 E5:1.5 F5:1.5 F#5:1.5
G5:1.5 G#5:1.5 A5:1.5 A4:.5 r:1
""")
ALT = seq("""
r:6
r:6
F4:1.5 F4:.5 D4:.5 A4:.5 G4:1.5 G4:.5 r:.5 r:.5
F4:1.5 F4:.5 D4:.5 A4:.5 G4:1.5 G4:.5 r:.5 r:.5
A3:.5 r:1 C#4:.5 r:1 D4:.5 r:1 E4:.5 r:1
F4:.5 r:1 B3:.5 r:1 E4:.5 r:1 G4:.5 r:1
G4:1.5 G4:1.5 F4:1.5 A4:1.5
G4:1.5 D5:1.5 D5:1.5 C#5:.5 r:1
""")
TEN = seq("""
r:6
r:6
D4:1.5 D4:.5 A3:.5 F3:.5 Bb3:1.5 A3:.5 r:.5 r:.5
A3:1.5 A3:1 F3:.5 Bb3:1.5 A3:.5 r:.5 r:.5
F3:.5 r:1 A3:.5 r:1 A3:.5 r:1 C4:.5 r:1
C4:.5 r:1 G#3:.5 r:1 A3:.5 r:1 B3:.5 r:1
C4:1.5 C4:1.5 C4:1.5 Eb4:1.5
D4:1.5 F4:1.5 F4:1.5 E4:.5 r:1
""")
BAS = seq("""
r:6
r:6
D3:1.5 D3:1 D3:.5 E3:1.5 A2:.5 r:.5 r:.5
D3:1.5 D3:1 D3:.5 E3:1.5 A2:.5 r:.5 r:.5
D3:.5 r:1 A2:.5 r:1 D3:.5 r:1 C3:.5 r:1
F3:.5 r:1 E3:.5 r:1 A2:.5 r:1 G2:.5 r:1
C3:1.5 Bb3:1.5 A3:1.5 C4:1.5
B3:1.5 Bb3:1.5 A3:1.5 A3:.5 r:1
""")
# --- Mozart : basse continue (mesures 3 à 8) et cordes des mesures 1–2 --------------------------------------------------------
BASSI = seq("""
r:6
r:6
D3:1 r:.5 F3:1 r:.5 E3:1 r:.5 A2:1 r:.5
D3:1 r:.5 F3:1 r:.5 E3:1 r:.5 A2:1 r:.5
D3:1 r:.5 A2:1 r:.5 D3:1 r:.5 C3:1 r:.5
F3:1 r:.5 E3:1 r:.5 A2:1 r:.5 G2:1 r:.5
C3:1 r:.5 Bb3:1 r:.5 A3:1 r:.5 C4:1 r:.5
B3:1 r:.5 Bb3:1 r:.5 A3:1 r:.5 A2:1 r:.5
""")
VLN1_M = seq("""
r:.5 C#5:.5 D5:.5 r:.5 A5:.5 Bb5:.5 r:.5 D5:.5 C#5:.5 r:.5 C6:.5 Bb5:.5
r:.5 A5:.5 D6:.5 r:.5 Bb5:.5 G5:.5 r:.5 E5:.5 F5:.5 r:.5 A5:.5 C#5:.5
""")
VLN2_M = seq("""
F4:1 r:.5 A4:1 r:.5 G4:1 r:.5 C#5:1 r:.5
D5:1 r:.5 E4:1 r:.5 D4:1 r:.5 G4:1 r:.5
""")
VLA_M = seq("""
D4:1 r:.5 F4:1 r:.5 E4:1 r:.5 G4:1 r:.5
F4:1 r:.5 G3:1 r:.5 A3:1 r:.5 A3:1 r:.5
""")
# --- Notre écriture : violons I des mesures 3–4 (soupirs sur l'harmonie de Mozart), pizzicati des mesures 5–6 ----------------
VLN1_SIGH = seq("""
r:.5 G5:.5 F5:.5 r:.5 E5:.5 D5:.5 r:.5 C6:.5 Bb5:.5 r:.5 F5:.5 E5:.5
r:.5 A5:.5 F5:.5 r:.5 F5:.5 D5:.5 r:.5 D6:.5 Bb5:.5 r:.5 G5:.5 E5:.5
""")
PIZZ = {5: ["D4 F4 A4", "C#4 E4 A4", "D4 F4 A4", "C4 E4 G4"],     # accords de Mozart (mesures 5–6), un par temps
        6: ["C4 F4 A4", "G#3 B3 E4", "A3 C4 E4", "G3 B3 D4"]}


def build():
    ev = []
    tk = lambda q: int(round(q * TPB))

    def note(ch, n, q0, dur, vel, gap=0.06):
        if n is None:
            return
        ev.append((tk(q0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(q0) + 10, tk(q0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def cc(ch, c, v, q=0.0):
        ev.append((tk(q), -1, mido.Message("control_change", channel=ch, control=c, value=max(0, min(127, int(v))))))

    def prog(ch, p, vol=100, rev=80, cho=0, pan=64):
        ev.append((0, -2, mido.Message("program_change", channel=ch, program=p)))
        for c, v in ((7, vol), (91, rev), (93, cho), (10, pan)):
            cc(ch, c, v)

    prog(0, 48, 104, 96, 30, 50)     # violons I (cordes)
    prog(1, 48, 84, 96, 30, 76)      # violons II + altos
    prog(2, 52, 120, 110, 20, 64)    # chœur « ah » (SATB de Mozart)
    prog(3, 42, 100, 80, 0, 70)      # violoncelles (basse continue)
    prog(4, 43, 96, 80, 0, 64)       # contrebasses (octave inférieure)
    prog(5, 45, 88, 70, 0, 58)       # pizzicati (mesures 5–6)
    prog(6, 57, 70, 90, 0, 60)       # trombones : doublure du chœur, mesures 7–8 (usage de l'époque)
    prog(7, 47, 110, 70, 0, 64)      # timbales en ré–la

    for pas in range(2):
        q0 = pas * 8 * BAR_Q
        lvl = 1.0 if pas == 0 else 1.18
        for b in range(8):
            qb = q0 + b * BAR_Q
            cres = 1.0 + (0.12 * (b - 6) if b >= 6 else 0.0) + (0.10 * (b - 5) if (pas == 1 and b >= 6) else 0.0)
            # chœur
            for part, base in ((SOP, 74), (ALT, 66), (TEN, 64), (BAS, 70)):
                q = qb
                for n, d in part[b]:
                    note(2, n, q, d, base * lvl * cres, gap=0.10 if d <= 0.5 else 0.05); q += d
            # basse continue (violoncelles) + contrebasses à l'octave inférieure
            q = qb
            for n, d in BASSI[b]:
                note(3, n, q, d, 72 * lvl * cres); note(4, None if n is None else n - 12, q, d, 70 * lvl * cres); q += d
            # cordes
            if b < 2:
                for part, ch, v in ((VLN1_M, 0, 70), (VLN2_M, 1, 60), (VLA_M, 1, 56)):
                    q = qb
                    for n, d in part[b]:
                        note(ch, n, q, d, v * lvl, gap=0.04); q += d
            elif b < 4:
                q = qb
                for n, d in VLN1_SIGH[b - 2]:
                    note(0, n, q, d, 58 * lvl, gap=0.04); q += d
            elif b < 6:
                for k, ch_ in enumerate(PIZZ[b + 1]):
                    for nn in ch_.split():
                        note(5, midi(nn) + 12, qb + 1.5 * k, 0.4, 74 * lvl)
                        note(5, midi(nn) + 12, qb + 1.5 * k + 1.0, 0.4, 52 * lvl)
            else:
                # violons : le chant chromatique de Mozart doublé (octave haute en mesure 7, unisson en mesure 8), altos sur l'alto
                q = qb
                for n, d in SOP[b]:
                    note(0, None if n is None else n + (12 if b == 6 else 0), q, d, 66 * lvl * cres, gap=0.02)
                    q += d
                q = qb
                for n, d in ALT[b]:
                    note(1, n, q, d, 60 * lvl * cres, gap=0.02); q += d
                for part in (ALT, TEN, BAS):
                    q = qb
                    for n, d in part[b]:
                        note(6, n, q, d, 50 * lvl * cres, gap=0.05); q += d
                if pas == 1 and b == 7:      # roulement de timbale sur la dominante (la), crescendo
                    for k in range(int(4.5 / 0.125)):
                        note(7, 45, qb + k * 0.125, 0.12, 40 + 60 * k / 36, gap=0.01)
    # accord final de ré mineur (mesure 17)
    qf = NBARS * BAR_Q
    for n, v in ((50, 80), (57, 78), (62, 82), (65, 84), (69, 86), (74, 90)):
        note(2, n, qf, 6.0, v)
    for n, v in ((62, 70), (65, 70), (69, 72), (74, 76)):
        note(0, n + 12, qf, 6.0, v * 0.85); note(1, n, qf, 6.0, v * 0.8)
    note(3, 38, qf, 6.0, 86); note(4, 26, qf, 6.0, 86)
    for n in (50, 57, 62, 65):
        note(6, n, qf, 4.0, 70)
    note(7, 50, qf, 0.6, 118)
    for k in range(1, 16):                 # résonance de timbale qui s'éteint
        note(7, 50, qf + 0.5 + k * 0.125, 0.12, max(20, 80 - 4 * k), gap=0.01)

    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(QBPM)))
    lt = 0
    for t_, _, m in ev:
        tr.append(m.copy(time=t_ - lt)); lt = t_
    return mid


def main(out_wav):
    import numpy as np
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "lacrimosa.mid"); build().save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", "44100", "-o", "synth.reverb.room-size=0.85",
                        "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.level=0.75", "-o", "synth.reverb.damp=0.25",
                        "-F", out_wav, SF2, mp], check=True, capture_output=True)
    x, sr = sf.read(out_wav)
    t_end = T_FINAL + 6.5
    x = x[: int(t_end * sr)]
    tt = np.arange(len(x)) / sr
    fade = np.clip((t_end - tt) / 2.0, 0, 1)
    x *= fade[:, None] if x.ndim > 1 else fade
    sf.write(out_wav, x / max(1.0, np.abs(x).max() / 0.98), sr)
    print("OK", out_wav, round(len(x) / sr, 1), "s ; noire =", round(QBPM, 2), "bpm ; mesure =", round(BAR_Q * 60 / QBPM, 2),
          "s ; accord final à", T_FINAL, "s")


if __name__ == "__main__":
    main(sys.argv[1])
