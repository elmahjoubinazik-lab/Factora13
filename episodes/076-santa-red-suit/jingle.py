"""Arrangement ORIGINAL du refrain de « Jingle Bells » (James Lord Pierpont, 1857 — mélodie du domaine public).
Demande de Nazik, 2026-12-19 : « part sur la musique Jingle Bells ». Historique : la version Runway ne rendait pas l'air
reconnaissable ; une 1re version synthétisée par formules était reconnaissable mais « pas jolie » (timbre de jouet).
Cette version écrit la partition en MIDI (mélodie, harmonies enrichies, contre-chants) et la joue avec de vrais
échantillons d'instruments : FluidSynth + banque libre FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm).
Do majeur, 150 bpm : 16 mesures de refrain, puis « jingle bells, jingle bells, jingle all the way » et l'accord final (écran de fin).
Variantes : "magic" (célesta, glockenspiel, cordes, harpe, pizzicati, grelots) ; "swing" (piano, vibraphone,
contrebasse en walking, balais, grelots, croches swinguées).
Usage : python3 episodes/076-santa-red-suit/jingle.py magic|swing <sortie.wav>"""
import os
import subprocess
import sys
import tempfile

import mido

BPM = 150                      # Nazik, 2026-12-19 : « A mais un peu plus rapide le rythme » (130 → 150)
TPB = 480                      # ticks par noire
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
NOTE = {"C5": 72, "D5": 74, "E5": 76, "F5": 77, "G5": 79}

JB1 = [("E5", 1), ("E5", 1), ("E5", 2)]
JB3 = [("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5)]
F5x = [("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5)]
F6x = [("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5)]
MEL = [JB1, JB1, JB3, [("E5", 4)], F5x, F6x, [("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1)], [("D5", 2), ("G5", 2)],
       JB1, JB1, JB3, [("E5", 4)], F5x, F6x, [("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1)], [("C5", 4)],
       JB1, JB1, JB3, [("C5", 6)]]
# harmonie par demi-mesure (accords enrichis : sixtes, septièmes, neuvièmes)
HARM = [("C6", "C6"), ("C6", "C6"), ("C6", "Cmaj9"), ("C6", "C7"), ("F6", "F6"), ("C6", "C6"), ("D9", "D9"), ("Dm7", "G7"),
        ("C6", "C6"), ("C6", "C6"), ("C6", "Cmaj9"), ("C6", "C7"), ("F6", "Fm6"), ("C6", "A7"), ("Dm7", "G7"), ("C6", "C6"),
        ("C6", "C6"), ("C6", "C6"), ("C6", "Cmaj9"), ("C69", "C69")]
VOIC = {"C6": [55, 60, 64, 69], "Cmaj9": [55, 59, 62, 64], "C7": [55, 58, 64, 67], "F6": [57, 60, 62, 65], "Fm6": [56, 60, 62, 65],
        "D9": [54, 60, 64, 69], "Dm7": [53, 57, 60, 62], "G7": [53, 59, 62, 67], "A7": [55, 61, 64, 67], "C69": [55, 60, 62, 64, 69]}
ROOT = {"C6": 36, "Cmaj9": 36, "C7": 36, "F6": 41, "Fm6": 41, "D9": 38, "Dm7": 38, "G7": 43, "A7": 45, "C69": 36}
FIFTH = {"C6": 43, "Cmaj9": 43, "C7": 43, "F6": 36, "Fm6": 36, "D9": 45, "Dm7": 45, "G7": 38, "A7": 40, "C69": 43}
# petits contre-chants pendant les notes longues (mesures 4, 8, 12, 16) : (mesure, [(note, temps, durée)])
FILLS = {3: [(67, 1, 1), (69, 2, 1), (70, 3, 1)], 7: [(71, 2, 0.5), (72, 2.5, 0.5), (74, 3, 1)],
         11: [(67, 1, 1), (69, 2, 1), (70, 3, 1)], 15: [(76, 1, 0.5), (74, 1.5, 0.5), (72, 2, 0.5), (71, 2.5, 0.5), (69, 3, 0.5), (67, 3.5, 0.5)]}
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
