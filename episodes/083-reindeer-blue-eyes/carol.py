"""Arrangement ORIGINAL de « We Wish You a Merry Christmas » (chant de Noël traditionnel anglais, mélodie du domaine public).
Choix de Nazik, 2026-12-24 : « Chant traditionnel ». Même méthode que la 076 (jingle.py) : la partition est écrite ici en MIDI
(mélodie, harmonies, contre-chants, valse douce) et jouée avec de vrais échantillons d'instruments : FluidSynth + banque libre
FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm). Aucun enregistrement ni arrangement existant n'est repris.
Sol majeur, 3/4, 129 bpm : levée + 2 couplets (16 mesures), une coda « happy New… » en écho, puis l'accord final (≈ 24 s,
sous « Merry Christmas from Factora! ») tenu sous l'écran de fin.
Instruments : célesta (mélodie), glockenspiel (doublure au 2e couplet), harpe (arpèges), pizzicati (basse de valse),
cordes (nappe), flûte (contre-chants), grelots et triangle.
Usage : python3 episodes/083-reindeer-blue-eyes/carol.py <sortie.wav>"""
import os
import subprocess
import sys
import tempfile

import mido

BPM = 129
TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
N = {"D5": 74, "E5": 76, "F#5": 78, "G5": 79, "A5": 81, "B5": 83, "C6": 84}

VERSE = [[("G5", 1), ("G5", .5), ("A5", .5), ("G5", .5), ("F#5", .5)],
         [("E5", 1), ("E5", 1), ("E5", 1)],
         [("A5", 1), ("A5", .5), ("B5", .5), ("A5", .5), ("G5", .5)],
         [("F#5", 1), ("D5", 1), ("D5", 1)],
         [("B5", 1), ("B5", .5), ("C6", .5), ("B5", .5), ("A5", .5)],
         [("G5", 1), ("E5", 1), ("D5", .5), ("D5", .5)],
         [("E5", 1), ("A5", 1), ("F#5", 1)]]
# levée « We », couplet 1, « Year » + levée, couplet 2, « Year », coda en écho « happy New… », accord final
MEL = VERSE + [[("G5", 2), ("D5", 1)]] + VERSE + [[("G5", 3)], [("E5", 1), ("A5", 1), ("F#5", 1)], [("G5", 3)]]
HARM = ["G", "C", "A7", "D", "B7", "Em", ("C", "D7"), "G"] * 2 + [("C", "D7"), "G69"]
VOIC = {"G": [55, 59, 62, 67], "C": [55, 60, 64, 67], "A7": [55, 57, 61, 64], "D": [54, 57, 62, 66], "B7": [54, 57, 59, 63],
        "Em": [55, 59, 62, 64], "D7": [54, 57, 60, 62], "G69": [55, 57, 59, 62, 64, 67]}
ROOT = {"G": 43, "C": 36, "A7": 45, "D": 38, "B7": 35, "Em": 40, "D7": 38, "G69": 43}
FIFTH = {"G": 50, "C": 43, "A7": 40, "D": 45, "B7": 42, "Em": 47, "D7": 45, "G69": 50}
FILLS = {7: [(71, 1, .5), (72, 1.5, .5), (74, 2, 1)], 15: [(74, 0.5, .5), (76, 1, .5), (78, 1.5, .5), (79, 2, 1)]}
NB = len(MEL)


def build():
    ev = []
    tk = lambda b: int(round(b * TPB))

    def note(ch, n, b0, dur, vel, gap=0.05):
        ev.append((tk(b0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(b0) + 10, tk(b0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=70, cho=0, pan=64):
        ev.append((0, -1, mido.Message("program_change", channel=ch, program=p)))
        for cc, v in ((7, vol), (91, rev), (93, cho), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=cc, value=v)))

    prog(0, 8, 120, 82, 20)          # célesta : la mélodie
    prog(1, 9, 66, 90, 0, 74)        # glockenspiel : doublure (2e couplet)
    prog(2, 48, 74, 92, 40, 54)      # cordes : nappe
    prog(3, 46, 94, 80, 0, 82)       # harpe : arpèges
    prog(4, 45, 100, 50, 0)          # pizzicati : basse de valse
    prog(5, 73, 70, 92, 30, 44)      # flûte : contre-chants
    note(0, 74, 0, 1, 100)           # levée « We »
    note(3, 62, 0, 1, 50); note(3, 66, 0.5, .5, 44)
    t = 1.0
    for b, bar in enumerate(MEL):
        b0 = 1 + 3 * b
        last = b == NB - 1
        v2 = 8 <= b < 16             # 2e couplet : plus plein
        coda = b >= 16
        for name, beats in bar:
            n = N[name]
            note(0, n, t, beats if not last else 6, (100 if not coda else 84) + (6 if v2 else 0))
            if v2 or last: note(1, n, t, beats, 50)
            t += beats
        hs = HARM[b] if isinstance(HARM[b], tuple) else (HARM[b],)
        for h, c in enumerate(hs):
            hb = b0 + (0 if h == 0 else 1); hl = 3 if len(hs) == 1 else (1 if h == 0 else 2)
            vo = VOIC[c]
            if last:                                   # accord final tenu ≈ 5 s, arpège de harpe et pluie d'étoiles au célesta
                for n in vo: note(2, n, hb, 10, 60, gap=0)
                for k, n in enumerate([ROOT[c] + 12] + vo + [n + 12 for n in vo] + [n + 24 for n in vo[:4]]):
                    note(3, n, hb + k * 0.11, 6, 66 + k)
                note(4, ROOT[c], hb, 6, 100)
                for k, n in enumerate((86, 91, 93, 98, 93, 91, 86, 83)):
                    note(0, n, hb + 1 + 0.5 * k, 1.5, 64 - 4 * k)
                note(9, 81, hb, 4, 70)                  # triangle
                continue
            for n in vo: note(2, n, hb, hl, 40 if not v2 else 48, gap=0.0)
            # valse : basse sur 1, accord de harpe sur 2 et 3 (en croches arpégées)
            note(4, ROOT[c] + 12, hb, 1, 98)
            arp = vo + [vo[1] + 12]
            for k in range(int(hl * 2) - (2 if h == 0 and len(hs) == 1 else 0)):
                st = hb + (1 if h == 0 and len(hs) == 1 else 0) + 0.5 * k
                note(3, arp[k % len(arp)], st, 0.5, 56 if k % 2 else 64)
            if len(hs) == 1: note(4, FIFTH[c] + 12, hb + 2, 1, 76)
        if b in FILLS:
            for n, bb, d in FILLS[b]: note(5, n, b0 + bb, d, 64)
        if coda and not last:
            for k, n in enumerate((86, 83, 79)): note(5, n, b0 + 1.5 + 0.5 * k, 0.5, 50)
        # grelots : croches, accent sur le 1er temps (valse) ; s'éloignent sur l'accord final
        for e in range(6 if not last else 10):
            v = (74 if e == 0 else 44 if e % 2 else 54) if not last else max(16, 66 - 5 * e)
            if not v2 and b < 8: v *= 0.85
            note(9, 83, b0 + e * 0.5, 0.4, v)
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))
    lt = 0
    for t_, _, m in ev:
        tr.append(m.copy(time=t_ - lt)); lt = t_
    return mid


def main(out_wav):
    import numpy as np
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "carol.mid"); build().save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", "44100", "-o", "synth.reverb.room-size=0.62",
                        "-o", "synth.reverb.width=0.9", "-o", "synth.reverb.level=0.55", "-F", out_wav, SF2, mp],
                       check=True, capture_output=True)
    x, sr = sf.read(out_wav)
    t_end = (1 + 3 * (NB - 1)) * 60.0 / BPM          # début de l'accord final
    tt = np.arange(len(x)) / sr
    g = 1 + 1.2 * np.clip((tt - (t_end + 0.6)) / 0.8, 0, 1)   # résonance remontée : l'écran de fin, sans voix, garde sa musique
    x = x * (g[:, None] if x.ndim > 1 else g)
    x = x[: int((t_end + 6.0) * sr)]
    fade = np.clip((t_end + 6.0 - tt[: len(x)]) / 1.5, 0, 1)
    x *= fade[:, None] if x.ndim > 1 else fade
    sf.write(out_wav, x / max(1.0, np.abs(x).max() / 0.98), sr)
    print("OK", out_wav, round(len(x) / sr, 1), "s ; accord final à", round(t_end, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
