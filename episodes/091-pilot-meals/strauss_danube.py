"""Arrangement ORIGINAL sur la première valse de « Le Beau Danube bleu » (An der schönen blauen Donau, op. 314) de
Johann Strauss II (1867 ; Strauss est mort en 1899 : domaine public). Ép. 091 (pourquoi les pilotes ne mangent pas le même
repas), musique choisie le 2026-12-31 (règle de Nazik : « Toujours garder de la musique classique en fond »).
Notes de Strauss reprises : la mélodie de la valse n° 1 (levée + 33 mesures, en ré majeur) et ses basses.
Écrits ici : l'orchestration (violons, flûte à l'octave dans la partie haute, altos et cors aux contretemps, violoncelles et
contrebasses, harpe), le léger « temps viennois » (2e temps un peu anticipé), les nuances et l'accord final.
Aucun enregistrement existant, aucun fichier de partition repris : les hauteurs sont écrites à la main ci-dessous (vérifiées
seulement sur une édition de la partition).
Joué avec FluidSynth + banque libre FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm ; pip install mido).
Usage : python3 episodes/091-pilot-meals/strauss_danube.py <sortie.wav> [T_FINAL en s, instant de l'accord final]"""
import os, re, subprocess, sys, tempfile
import mido

TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(s):
    m = re.fullmatch(r"([A-G])(#|b)?(-?\d)", s)
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + {"#": 1, "b": -1, None: 0}[m.group(2)]


# --- Strauss : la mélodie, mesure par mesure (mesure 1 = la levée) ; une note = (hauteurs, durée en noires) ---------------
def M(*items): return [((x,) if isinstance(x, str) else x, d) for x, d in items]
MEL = {
 1: M(("D4", 1)),
 2: M(("D4", 1), ("F#4", 1), ("A4", 1)),       3: M(("A4", 2), (("F#5", "A5"), 1)),  4: M((("F#5", "A5"), 2), (("D5", "F#5"), 1)),
 5: M((("D5", "F#5"), 2), ("D4", 1)),          6: M(("D4", 1), ("F#4", 1), ("A4", 1)), 7: M(("A4", 2), (("G5", "A5"), 1)),
 8: M((("G5", "A5"), 2), (("C#5", "G5"), 1)),  9: M((("C#5", "G5"), 2), ("C#4", 1)),
 10: M(("C#4", 1), ("E4", 1), ("B4", 1)),      11: M(("B4", 2), (("G5", "B5"), 1)),   12: M((("G5", "B5"), 2), (("C#5", "G5"), 1)),
 13: M((("C#5", "G5"), 2), ("C#4", 1)),        14: M(("C#4", 1), ("E4", 1), ("B4", 1)), 15: M(("B4", 2), (("F#5", "B5"), 1)),
 16: M((("F#5", "B5"), 2), (("D5", "F#5"), 1)), 17: M((("D5", "F#5"), 2), ("D4", 1)),
 18: M(("D4", 1), ("F#4", 1), ("A4", 1)),      19: M(("D5", 2), (("A5", "D6"), 1)),   20: M((("A5", "D6"), 2), (("F#5", "A5"), 1)),
 21: M((("F#5", "A5"), 2), ("D4", 1)),         22: M(("D4", 1), ("F#4", 1), ("A4", 1)), 23: M(("D5", 2), (("B5", "D6"), 1)),
 24: M((("B5", "D6"), 2), (("G5", "B5"), 1)),  25: M((("G5", "B5"), 2), ("E4", 1)),
 26: M(("E4", 1), ("G4", 1), ("B4", 1)),       27: M(("B4", 3)),                      28: M(("B4", 1), ("G#4", 1), ("A4", 1)),
 29: M(("F#5", 3)),                            30: M(("F#5", 1), ("D5", 1), ("F#4", 1)),
 31: M(("F#4", 2), ("E4", 1)),                 32: M(("B4", 2), ("A4", 1)),
 33: M(("D4", 1.5), ("D5", .5), ("D5", 1)),
}
# --- les basses (temps 1) et les accords des contretemps (temps 2 et 3) -------------------------------------------------------
D_, A7, Fs, Em, E7b = ("D3", ("F#3", "A3")), ("E3", ("G3", "A3")), ("F#3", ("A3", "D4")), ("G3", ("B3", "E4")), ("C#3", ("G3", "A3"))
BASS = {}
for b in range(3, 7): BASS[b] = D_
for b in range(7, 15): BASS[b] = A7
for b in range(15, 19): BASS[b] = D_
for b in range(19, 23): BASS[b] = Fs
for b in (23, 24): BASS[b] = Em
BASS.update({27: A7, 28: E7b, 29: D_, 30: Fs})
HELD = {25: ("G3", "B3", "E4"), 31: ("G3", "B3", "D4"), 32: ("E3", "A3", "C#4")}
WALK26 = ["B3", "G3", "E3"]
FLUTE = set(range(18, 27))                     # la flûte double à l'octave la partie haute
DYN = {b: (0.55 if b < 10 else 0.62 if b < 18 else 0.8 if b < 27 else 0.7) for b in range(1, 34)}
Q_FINAL = 1.0 + 32 * 3.0                       # l'accord final tombe au début de la mesure 34


def bq(bar): return 0.0 if bar == 1 else 1.0 + (bar - 2) * 3.0


def build(t_final):
    qbpm = 60.0 * Q_FINAL / t_final
    ev = []
    tk = lambda q: int(round(q * TPB))

    def note(ch, n, q0, dur, vel, gap=0.06):
        if isinstance(n, str): n = midi(n)
        ev.append((tk(q0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(q0) + 10, tk(q0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=70, pan=64):
        ev.append((0, -2, mido.Message("program_change", channel=ch, program=p)))
        for c, v in ((7, vol), (91, rev), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=c, value=v)))

    prog(0, 48, 112, 80, 48)     # violons
    prog(1, 73, 84, 80, 70)      # flûte
    prog(2, 41, 86, 75, 76)      # altos (contretemps)
    prog(3, 60, 70, 75, 60)      # cors (contretemps)
    prog(4, 42, 96, 70, 82)      # violoncelles
    prog(5, 43, 84, 70, 70)      # contrebasses
    prog(6, 46, 80, 70, 40)      # harpe
    VIE = 0.07                    # 2e temps viennois, un peu en avance
    for bar in range(1, 34):
        q0 = bq(bar); dyn = DYN[bar]; v = 52 + 62 * dyn
        q = q0
        for ns, d in MEL[bar]:
            for n in ns:
                note(0, n, q, d, v + (6 if len(ns) > 1 else 0), 0.08)
                if bar in FLUTE and n == ns[-1]: note(1, midi(n) + 12 if midi(n) < 84 else n, q, d, v - 8, 0.08)
            q += d
        if bar in BASS:
            b, ch_ = BASS[bar]
            note(4, b, q0, 1.0, v - 4, 0.25); note(5, midi(b) - 12, q0, 1.0, v - 10, 0.25)
            for bt in (1, 2):
                qb = q0 + bt - (VIE if bt == 1 else 0)
                for n in ch_: note(2, n, qb, 0.8, v - 12, 0.2); note(3, n, qb, 0.8, v - 20, 0.2)
            if bar % 2 == 1:
                for j, n in enumerate((b,) + ch_): note(6, midi(n) + 12, q0 + 0.12 * j, 1.2, v - 14, 0.05)
        elif bar in HELD:
            ns = HELD[bar]
            for n in ns: note(2, n, q0, 3.0, v - 10, 0.1); note(3, n, q0, 3.0, v - 18, 0.1)
            note(4, ns[0], q0, 3.0, v - 6, 0.1); note(5, midi(ns[0]) - 12, q0, 3.0, v - 12, 0.1)
            for j, n in enumerate(ns): note(6, midi(n) + 12, q0 + 0.1 * j, 2.0, v - 10, 0.05)
        elif bar == 26:
            for j, n in enumerate(WALK26): note(4, n, q0 + j, 1.0, v - 4, 0.2); note(5, midi(n) - 12, q0 + j, 1.0, v - 10, 0.2)
        elif bar == 33:
            for n in ("D3", "F#3", "A3"): note(2, n, q0, 2.0, v - 8, 0.1); note(3, n, q0, 2.0, v - 16, 0.1)
            note(4, "D3", q0, 2.0, v - 4, 0.1); note(5, "D2", q0, 2.0, v - 10, 0.1)
            for n in ("D3", "F#3", "A3"): note(2, n, q0 + 2, 1.0, v, 0.2)
            note(4, "A2", q0 + 2, 1.0, v, 0.2)
    # notre accord final : ré majeur (cordes, cors, harpe en arpège)
    qf = Q_FINAL
    for ch, ns in ((0, ["D5", "F#5", "A5", "D6"]), (1, ["D6"]), (2, ["D4", "F#4", "A4"]), (3, ["D4", "F#4"]), (4, ["D3"]), (5, ["D2"])):
        for n in ns: note(ch, n, qf, 6.0, 92)
    for j, n in enumerate(("D3", "A3", "D4", "F#4", "A4", "D5", "F#5", "A5", "D6")): note(6, n, qf + 0.08 * j, 4.0, 84, 0.05)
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
        mp = os.path.join(d, "danube.mid"); mid.save(mp)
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
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 31.25)
