"""Musique ORIGINALE du Short 077 (« Rudolph Is Probably a Girl! ») : air de fête composé pour Factora (aucune mélodie existante).
Même habillage que la version A « féerique » choisie par Nazik pour l'ép. 076 (célesta, glockenspiel, harpe, cordes, pizzicati,
flûte, grelots), même tempo (150 bpm) ; partition MIDI jouée avec la banque libre FluidR3_GM (FluidSynth, licence MIT).
Do majeur : 1 mesure d'intro (grelots), 4 phrases de 4 mesures (A A' B A''), une petite coda et l'accord final (écran de fin).
Usage : python3 episodes/077-rudolph-girl/music.py magic <sortie.wav>"""
import os
import subprocess
import sys
import tempfile

import mido

BPM = 150                      # Nazik, 2026-12-19 : « A mais un peu plus rapide le rythme » (130 → 150)
TPB = 480                      # ticks par noire
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
NOTE = {"G4": 67, "A4": 69, "B4": 71, "C5": 72, "D5": 74, "E5": 76, "F5": 77, "F#5": 78, "G5": 79, "A5": 81, "B5": 83, "C6": 84}

M1 = [("E5", 1), ("G5", 1), ("G5", 1), ("E5", 1)]          # le motif : il revient au début des phrases A, A' et A''
MEL = [[("R", 4)],                                           # intro : grelots et arpège de harpe
       M1, [("A5", 1), ("G5", 1), ("E5", 1.5), ("D5", 0.5)], [("C5", 1), ("D5", 1), ("E5", 1), ("F5", 1)], [("D5", 3), ("G4", 1)],
       M1, [("A5", 1), ("C6", 1), ("A5", 1), ("G5", 1)], [("F5", 1), ("E5", 1), ("D5", 1), ("E5", 0.5), ("D5", 0.5)], [("C5", 4)],
       [("A5", 1), ("A5", 1), ("A5", 1), ("G5", 1)], [("G5", 1), ("E5", 1), ("C5", 2)], [("A5", 1), ("F#5", 1), ("D5", 1), ("F#5", 1)], [("G5", 2), ("B4", 1), ("D5", 1)],
       M1, [("A5", 1), ("C6", 1), ("A5", 1), ("G5", 1)], [("F5", 1), ("A5", 1), ("G5", 1), ("B4", 1)], [("C5", 2), ("E5", 1), ("G5", 1)],
       [("C6", 1.5), ("B5", 0.5), ("A5", 1), ("G5", 1)], [("F5", 1), ("E5", 1), ("D5", 1), ("B4", 1)], [("C5", 6)]]
# harmonie par demi-mesure (accords enrichis)
HARM = [("C6", "C6"),
        ("C6", "C6"), ("Am7", "Am7"), ("Fmaj7", "Fmaj7"), ("G7", "G7"),
        ("C6", "C6"), ("Am7", "Am7"), ("Dm7", "G7"), ("C6", "C7"),
        ("F6", "F6"), ("C6", "C6"), ("D7", "D7"), ("G7", "G7"),
        ("C6", "Cmaj9"), ("Am7", "Am7"), ("Dm7", "G7"), ("C6", "C6"),
        ("Fmaj7", "Fm6"), ("Dm7", "G7"), ("C69", "C69")]
VOIC = {"C6": [55, 60, 64, 69], "Cmaj9": [55, 59, 62, 64], "C7": [55, 58, 64, 67], "F6": [57, 60, 62, 65], "Fm6": [56, 60, 62, 65],
        "Fmaj7": [57, 60, 64, 65], "Am7": [57, 60, 64, 67], "D7": [54, 57, 60, 62], "Dm7": [53, 57, 60, 62], "G7": [53, 59, 62, 67],
        "C69": [55, 60, 62, 64, 69]}
ROOT = {"C6": 36, "Cmaj9": 36, "C7": 36, "F6": 41, "Fm6": 41, "Fmaj7": 41, "Am7": 45, "D7": 38, "Dm7": 38, "G7": 43, "C69": 36}
FIFTH = {"C6": 43, "Cmaj9": 43, "C7": 43, "F6": 36, "Fm6": 36, "Fmaj7": 36, "Am7": 40, "D7": 45, "Dm7": 45, "G7": 38, "C69": 43}
# petits contre-chants de flûte pendant les notes longues : (mesure, [(note, temps, durée)])
FILLS = {4: [(71, 1, 1), (74, 2, 1), (77, 3, 1)], 8: [(76, 1, 0.5), (79, 1.5, 0.5), (84, 2, 1), (82, 3, 1)],
         10: [(67, 2.5, 0.5), (69, 3, 0.5), (71, 3.5, 0.5)]}
NBARS = len(MEL)


def build(variant):
    ev = []                                                 # (tick, ordre, message)
    swing = variant == "swing"

    def tk(beats):
        b = beats
        if swing:                                           # croches swinguées : le « et » tombe aux 2/3 du temps
            fl = int(b); fr = b - fl
            if abs(fr - 0.5) < 1e-6: b = fl + 2 / 3
        return int(round(b * TPB))

    def note(ch, n, b0, dur, vel, gap=0.06):
        ev.append((tk(b0), 1, mido.Message("note_on", channel=ch, note=n, velocity=vel)))
        ev.append((max(tk(b0) + 10, tk(b0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=70, cho=0, pan=64):
        ev.append((0, -1, mido.Message("program_change", channel=ch, program=p)))
        for cc, v in ((7, vol), (91, rev), (93, cho), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=cc, value=v)))

    if variant == "magic":
        prog(0, 8, 118, 80, 20)          # célesta : la mélodie
        prog(1, 9, 70, 90, 0, 72)        # glockenspiel : doublure légère
        prog(2, 48, 78, 90, 40, 54)      # cordes : nappe
        prog(3, 46, 92, 80, 0, 80)       # harpe : arpèges
        prog(4, 45, 100, 50, 0)          # pizzicati : basse
        prog(5, 73, 70, 90, 30, 44)      # flûte : contre-chants
    else:
        prog(0, 0, 112, 60, 0)           # piano : la mélodie en octaves
        prog(1, 11, 80, 80, 30, 76)      # vibraphone : doublure
        prog(2, 49, 60, 90, 30, 54)      # cordes lentes : nappe discrète
        prog(3, 0, 70, 60, 0, 52)        # piano : accords sur 2 et 4
        prog(4, 32, 112, 40, 0)          # contrebasse : walking bass
        prog(5, 11, 70, 80, 30, 80)      # vibraphone : contre-chants

    t = 0.0
    for b, bar in enumerate(MEL):
        b0 = 4 * b
        for name, beats in bar:                              # mélodie
            if name == "R": t += beats; continue
            n = NOTE[name]
            if variant == "magic":
                note(0, n, t, beats, 104); note(1, n, t, beats, 58)
            else:
                note(0, n, t, beats, 96); note(0, n - 12, t, beats, 70); note(1, n, t, beats, 54)
            t += beats
        last = b == NBARS - 1
        for h, ch_ in enumerate(HARM[b]):                    # harmonie, par demi-mesure
            if last and h == 1: break                        # dernière mesure : un seul accord, tenu
            hb = b0 + 2 * h; vo = VOIC[ch_]
            hold = 10 if last else 2                         # accord final tenu ≈ 4 s : il porte l'écran de fin
            for n in vo: note(2, n, hb, hold, (58 if last else 44) if variant == "magic" else 36, gap=0.0)
            if variant == "magic":                           # harpe : arpège montant en croches
                arp = [ROOT[ch_] + 12] + vo + [vo[1] + 12, vo[2] + 12]
                if last:
                    for k, n in enumerate([ROOT[ch_] + 12] + vo + [n + 12 for n in vo] + [n + 24 for n in vo[:3]]):
                        note(3, n, hb + k * 0.12, 4, 70 + k)
                else:
                    for k in range(4): note(3, arp[(k * 2 + h) % len(arp)], hb + 0.5 * k, 0.5, 58 if k else 66)
                note(4, ROOT[ch_] + 12, hb, 1, 96)
                if not last: note(4, FIFTH[ch_] + 12, hb + 1, 1, 80)
                else:
                    note(4, ROOT[ch_], hb, 4, 100)
                    for k, n in enumerate((84, 88, 91, 96, 91, 88, 84)):   # célesta : petite pluie d'étoiles
                        note(0, n, hb + 1 + 0.5 * k, 1.5, 66 - 4 * k)
            else:                                            # piano : accords sur 2 et 4 ; walking bass
                if not last:
                    for n in vo: note(3, n, hb + 1, 0.6, 62)
                    r, f = ROOT[ch_], FIFTH[ch_]
                    nxt = ROOT[HARM[b][1]] if h == 0 else (ROOT[HARM[b + 1][0]] if b + 1 < NBARS else 36)
                    app = nxt + (1 if nxt < r else -1)       # note d'approche chromatique vers l'accord suivant
                    note(4, r, hb, 1, 100); note(4, app if abs(app - r) <= 7 else f, hb + 1, 1, 86)
                else:
                    for n in vo + [72, 76]: note(3, n, hb, 4, 70)
                    note(4, 36, hb, 4, 100)
        if b in FILLS:                                       # contre-chants
            for n, bb, d in FILLS[b]: note(5, n, b0 + bb, d, 62 if variant == "magic" else 66)
        # percussions (canal 10) : grelots en croches, accent sur 2 et 4
        steps = range(8) if not last else range(12)
        for e in steps:
            acc = e in (2, 6)
            v = (78 if acc else 46) if variant == "magic" else (70 if acc else 38)
            if last: v = max(18, 72 - 5 * e)                 # fin : les grelots s'éloignent
            note(9, 83, b0 + e * 0.5, 0.4, v)
        if variant == "swing":
            for q in range(4 if not last else 1):
                note(9, 51, b0 + q, 0.5, 52 if q % 2 else 40)            # cymbale ride
                if q % 2: note(9, 44, b0 + q, 0.3, 46); note(9, 38, b0 + q, 0.3, 24)   # charleston au pied + caisse claire douce
                note(9, 51, b0 + q + 0.5, 0.3, 34)
        if last:
            note(9, 81, b0, 3, 70)                           # triangle sur l'accord final
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))
    last_t = 0
    for t_, _, m in ev:
        tr.append(m.copy(time=t_ - last_t)); last_t = t_
    return mid


def main(variant, out_wav):
    mid = build(variant)
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "jb.mid"); mid.save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", "44100", "-o", "synth.reverb.room-size=0.62",
                        "-o", "synth.reverb.width=0.9", "-o", "synth.reverb.level=0.55", "-F", out_wav, SF2, mp],
                       check=True, capture_output=True)
    # la résonance de l'accord final est remontée (+8 dB) pour que l'écran de fin, sans voix, garde sa musique
    import numpy as np
    import soundfile as sf
    x, sr = sf.read(out_wav)
    t_end = (NBARS - 1) * 4 * 60.0 / BPM
    tt = np.arange(len(x)) / sr
    g = 1 + 1.5 * np.clip((tt - (t_end + 0.5)) / 0.8, 0, 1)
    x = x * (g[:, None] if x.ndim > 1 else g)
    x = x[: int((t_end + 6.0) * sr)]
    x *= np.clip((t_end + 6.0 - tt[: len(x)]) / 1.5, 0, 1)[:, None] if x.ndim > 1 else 1
    sf.write(out_wav, x / max(1.0, np.abs(x).max() / 0.98), sr)
    print("OK", variant, out_wav, round(len(x) / sr, 1), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
