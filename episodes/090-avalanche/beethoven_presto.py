"""Arrangement ORIGINAL sur le début du 3e mouvement (Presto agitato) de la Sonate pour piano n° 14 en ut dièse mineur,
op. 27 n° 2, « Clair de lune », de Ludwig van Beethoven (publiée en 1802 ; Beethoven est mort en 1827 : domaine public).
Ép. 090 (survivre à une avalanche), musique choisie le 2026-12-31 (règle de Nazik : « Toujours garder de la musique
classique en fond »).
Notes de Beethoven reprises : les arpèges montants des mesures 1 à 8 avec leurs accords sforzando, le passage sur la pédale
de sol dièse (mesures 9 à 14) et le retour du début. Écrits ici : la coupe (mesures 1–14, puis 1–4, puis notre cadence sur
la dominante et l'accord final d'ut dièse mineur), le pupitre de cordes qui tient les basses sous le piano, les timbales sur
les accents, les nuances. Aucun enregistrement existant, aucun fichier de partition repris : les hauteurs sont écrites à la
main ci-dessous (vérifiées seulement sur une édition de la partition).
Joué avec FluidSynth + banque libre FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm ; pip install mido).
Usage : python3 episodes/090-avalanche/beethoven_presto.py <sortie.wav> [T_FINAL en s, instant de l'accord final]"""
import os, re, subprocess, sys, tempfile
import mido

TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(s):
    m = re.fullmatch(r"([A-G])(##|#|b)?(-?\d)", s)
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + {"##": 2, "#": 1, "b": -1, None: 0}[m.group(2)]


L_CM = ["G#2", "C#3", "E3", "G#3", "C#4", "E4", "G#4", "C#5", "E5", "G#5"]            # ut dièse mineur
L_G7 = ["G#2", "B#2", "D#3", "G#3", "B#3", "D#4", "G#4", "B#4", "D#5", "G#5"]          # sol dièse 7 / si dièse
L_C7 = ["C#3", "E#3", "G#3", "C#4", "E#4", "G#4", "C#5", "E#5", "G#5", "C#6"]          # ut dièse 7 / si
SWEEP = {"cm": (L_CM, ["G#4", "C#5", "E5", "G#5"], ("C#2", "G#2"), "C#3"),
         "g7": (L_G7, ["G#4", "B#4", "D#5", "G#5"], ("B#1", "G#2"), "B#2"),
         "c7": (L_C7, ["C#5", "E#5", "G#5", "C#6"], ("B1", "G#2"), "B2")}
# mesures 7 et 8 : trois petits arpèges puis l'accord
SHORT = {"fm": (["C#", "F#", "A"], ["C#5", "F#5", "C#6"]), "dim": (["C#", "E", "F##"], ["C#5", "F##5", "C#6"])}
PED9 = ["G#4", "G#4", "A#4", "B#4", "C#5", "D#5", "B#4"]                    # mes. 9 et 11 : voix grave de la main droite
UP9 = ["B#3", "B#3", "C#4", "D#4", "E4", "F#4", "D#4"]                      # mes. 9 : main gauche, une tierce au-dessus
LO10 = ["D#5", "C#5", "F#5", "E5", "D#5", "C#5", "B#4", "A4"]               # mes. 10 et 12
UP10 = ["F#4", "E4", "A4", "G#4", "F#4", "E4", "D#4", "C#4"]
PED11 = ["G#4", "G#4", "G#4", "A#4", "B#4", "C#5", "D#5", "B#4"]
UP11 = ["B#3", "B#3", "B#3", "C#4", "D#4", "E4", "F#4", "D#4"]
# notre coupe : mesures de Beethoven jouées dans cet ordre
PLAN = [("cm", 1), ("cm", 2), ("g7", 1), ("g7", 2), ("c7", 1), ("c7", 2), ("fm",), ("dim",),
        ("p9",), ("p10",), ("p11",), ("p10",), ("p13",), ("p14",),
        ("cm", 1), ("cm", 2), ("g7", 1), ("g7", 2), ("p13",), ("p13b",)]
DYN = [0.55, 0.6, 0.6, 0.64, 0.66, 0.7, 0.68, 0.72, 0.9, 0.86, 0.9, 0.88, 0.84, 0.95,
       0.6, 0.66, 0.7, 0.76, 0.86, 0.95]
Q_FINAL = 4.0 * len(PLAN)


def build(t_final):
    qbpm = 60.0 * Q_FINAL / t_final
    ev = []
    tk = lambda q: int(round(q * TPB))

    def note(ch, n, q0, dur, vel, gap=0.02):
        if isinstance(n, str): n = midi(n)
        ev.append((tk(q0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(q0) + 10, tk(q0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=60, pan=64):
        ev.append((0, -2, mido.Message("program_change", channel=ch, program=p)))
        for c, v in ((7, vol), (91, rev), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=c, value=v)))

    prog(0, 0, 118, 55, 64)      # piano
    prog(1, 48, 78, 75, 50)      # cordes (basses tenues)
    prog(2, 47, 96, 55, 70)      # timbales
    S = 0.25
    for i, (item, dyn) in enumerate(zip(PLAN, DYN)):
        q0 = 4.0 * i; v = 50 + 64 * dyn; kind = item[0]
        if kind in SWEEP:
            L, chord, (b1, b2), held = SWEEP[kind]
            half = item[1]
            for bt in range(4):
                b = bt + (4 if half == 2 else 0)
                if half == 2 and bt == 3:
                    for k in range(2):
                        for n in chord: note(0, n, q0 + 3 + 0.5 * k, 0.5, v + 22, 0.15)
                    note(2, "C#2" if kind == "cm" else "G#2", q0 + 3, 0.25, v + 10); note(2, "C#2" if kind == "cm" else "G#2", q0 + 3.5, 0.25, v + 4)
                    continue
                grp = ([None] if b == 0 else [L[b + 2]]) + [L[b], L[b + 1], L[b + 2]]
                for j, n in enumerate(grp):
                    if n is not None: note(0, n, q0 + bt + S * j, S, v + (14 if j == 0 else 0) - 6 * (j == 1))
            for e in range(8):                                                   # main gauche : basse en croches
                if half == 2 and e == 6:
                    note(0, b1, q0 + 3, 0.5, v); note(0, midi(b1) + 12, q0 + 3, 0.5, v); continue
                note(0, b1 if e % 2 == 0 else b2, q0 + 0.5 * e, 0.5, v - 10, 0.12)
            note(1, held, q0, 4.0, 40 + 34 * dyn, 0.05); note(1, midi(held) + 7, q0, 4.0, 34 + 30 * dyn, 0.05)
        elif kind in SHORT:
            names, chord = SHORT[kind]
            for bt in range(3):
                oc = 3 + bt
                grp = ([None] if bt == 0 else [names[0] + str(oc)]) + [names[0] + str(oc), names[1] + str(oc), names[2] + str(oc)]
                if bt == 0: grp = [None, "C#3", names[1] + "3", names[2] + "3"]
                for j, n in enumerate(grp):
                    if n is not None: note(0, n, q0 + bt + S * j, S, v + (14 if j == 0 else 0))
            for k in range(2):
                for n in chord: note(0, n, q0 + 3 + 0.5 * k, 0.5, v + 22, 0.15)
            for e in range(8): note(0, "A1" if e % 2 == 0 else "A2", q0 + 0.5 * e, 0.5, v - 10, 0.12)
            note(2, "C#2", q0 + 3, 0.25, v + 6)
            note(1, "A2", q0, 4.0, 40 + 34 * dyn, 0.05); note(1, "C#3", q0, 4.0, 34 + 30 * dyn, 0.05)
        elif kind in ("p9", "p11"):
            lo, upl = (PED9, UP9) if kind == "p9" else (PED11, UP11)
            start = 0.5 if kind == "p9" else 0.0
            if kind == "p9":
                for n in ("B#5", "G#5", "B#4"): note(0, n, q0, 0.5, v + 20, 0.15)
                note(0, "G#2", q0, 0.5, v + 10); note(0, "G#1", q0, 0.5, v + 10); note(2, "G#2", q0, 0.25, v + 14)
            for j, n in enumerate(lo):
                note(0, n, q0 + start + 0.5 * j, 0.25, v); note(0, "G#5", q0 + start + 0.5 * j + 0.25, 0.25, v - 12)
            for j, n in enumerate(upl): note(0, n, q0 + start + 0.5 * j, 0.5, v - 6, 0.1)
            note(0, "G#2", q0 + start, 4.0 - start, v - 14, 0.05)
            note(1, "G#2", q0, 4.0, 46 + 34 * dyn, 0.05); note(1, "D#3", q0, 4.0, 40 + 30 * dyn, 0.05)
        elif kind == "p10":
            for j, n in enumerate(LO10):
                note(0, n, q0 + 0.5 * j, 0.25, v); note(0, "G#5" if j < 7 else "F##5", q0 + 0.5 * j + 0.25, 0.25, v - 12)
            for j, n in enumerate(UP10): note(0, n, q0 + 0.5 * j, 0.5, v - 6, 0.1)
            note(0, "G#2", q0, 4.0, v - 14, 0.05)
            note(1, "G#2", q0, 4.0, 46 + 34 * dyn, 0.05); note(1, "B#2", q0, 4.0, 40 + 30 * dyn, 0.05)
        elif kind in ("p13", "p13b"):
            for j in range(8):
                note(0, "G#4" if j % 2 == 0 else "A4", q0 + 0.5 * j, 0.25, v - (0 if j % 2 == 0 else 4))
                note(0, "G#5" if j % 2 == 0 else "F##5", q0 + 0.5 * j + 0.25, 0.25, v - 10)
                for n in (("G#3", "B#3") if j % 2 == 0 else ("G#3", "C#4")): note(0, n, q0 + 0.5 * j, 0.5, v - 8, 0.12)
            note(1, "G#2", q0, 4.0, 46 + 34 * dyn, 0.05); note(1, "D#3", q0, 4.0, 40 + 30 * dyn, 0.05)
            if kind == "p13b":
                for bt in range(4): note(2, "G#2", q0 + bt, 0.25, v - 10 + 8 * bt)
        elif kind == "p14":
            for n in ("G#5", "G#4", "B#3", "G#3"): note(0, n, q0, 1.0, v + 10, 0.2)
            for n in ("G#3", "G#2", "G#1"): note(0, n, q0 + 1, 3.0, v + 20, 0.05)
            note(2, "G#2", q0 + 1, 0.5, v + 16)
            note(1, "G#2", q0, 4.0, 52 + 34 * dyn, 0.05); note(1, "G#3", q0, 4.0, 46 + 30 * dyn, 0.05)
    # notre accord final : ut dièse mineur
    qf = Q_FINAL
    for n in ("C#2", "C#3", "G#3", "C#4", "E4", "G#4", "C#5", "E5", "G#5", "C#6"): note(0, n, qf, 6.0, 108)
    for n in ("C#3", "G#3", "E4"): note(1, n, qf, 6.0, 84)
    note(2, "C#2", qf, 0.5, 112)
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(qbpm)))
    lt = 0
    for t_, _, msg in ev:
        tr.append(msg.copy(time=t_ - lt)); lt = t_
    return mid, qbpm


def main(out_wav, t_final):
    import numpy as np
    import soundfile as sf
    mid, qbpm = build(t_final)
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "presto.mid"); mid.save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", "44100", "-o", "synth.reverb.room-size=0.6",
                        "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.level=0.5", "-o", "synth.reverb.damp=0.3",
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
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 33.7)
