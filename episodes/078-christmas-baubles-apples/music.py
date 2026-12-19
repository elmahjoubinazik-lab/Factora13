"""Musique du Short 078 (« Christmas Baubles Began as Apples ») : arrangement NEUF de « O Tannenbaum », air populaire allemand
(DOMAINE PUBLIC ; paroles d'Ernst Anschütz, 1824, non chantées ici), à la demande de Nazik (2026-12-19).
Partition MIDI écrite pour Factora (aucun enregistrement existant), même habillage « féerique » que la version A de l'ép. 076
(célesta, glockenspiel, harpe, cordes, pizzicati, grelots), en valse 3/4, jouée avec la banque libre FluidR3_GM (FluidSynth, MIT).
Mélodie vérifiée sur deux transcriptions ABC concordantes de l'air traditionnel (sol majeur, transposée ici en do majeur).
Forme : 1 mesure d'intro, l'air entier (A A B A), puis la dernière phrase reprise en ritardando ; l'accord final porte l'écran de fin.
Usage : python3 episodes/078-christmas-baubles-apples/music.py <sortie.wav>"""
import os
import subprocess
import sys
import tempfile

import mido
import numpy as np
import soundfile as sf

BPM = 116
TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
N = {"G4": 67, "A4": 69, "B4": 71, "C5": 72, "D5": 74, "E5": 76, "F5": 77, "G5": 79, "A5": 81}

# l'air, mesure par mesure (temps de noire) ; « R » = silence
A = [[("C5", .75), ("C5", .25), ("C5", 1), ("D5", 1)],
     [("E5", .75), ("E5", .25), ("E5", 1.5), ("E5", .5)],
     [("D5", .5), ("E5", .5), ("F5", 1), ("B4", 1)]]
A_END_PICKUP = [("D5", 1), ("C5", 1), ("G4", 1)]          # fin de phrase + levée de la phrase suivante
A_END_TO_B = [("D5", 1), ("C5", 1), ("R", .5), ("G5", .5)]
B = [[("G5", .5), ("E5", .5), ("A5", 1.5), ("G5", .5)],
     [("G5", .5), ("F5", .5), ("F5", 1.5), ("F5", .5)],
     [("F5", .5), ("D5", .5), ("G5", 1.5), ("F5", .5)],
     [("F5", .5), ("E5", .5), ("E5", 1), ("G4", 1)]]
FINAL = [("D5", 1), ("C5", 2)]
MEL = ([[("R", 2), ("G4", 1)]]                                   # intro (harpe, grelots) + levée « O »
       + A + [A_END_PICKUP] + A + [A_END_TO_B] + B + A + [A_END_PICKUP]
       + A + [FINAL] + [[("R", 3)]])                             # dernière phrase reprise, puis l'accord tenu
# harmonie : liste (temps dans la mesure, accord)
HA = [[(0, "C")], [(0, "C"), (1, "Am")], [(0, "Dm"), (2, "G7")], [(0, "G7"), (1, "C")]]
HB = [[(0, "C"), (1, "F")], [(0, "G7")], [(0, "Dm"), (1, "G7")], [(0, "C"), (2, "G7")]]
HARM = ([[(0, "C")]] + HA + HA + HB + HA + HA[:3] + [[(0, "G7"), (1, "C")]] + [[(0, "C69")]])
VOIC = {"C": [60, 64, 67, 72], "Am": [57, 60, 64, 69], "Dm": [57, 62, 65, 69], "G7": [59, 62, 65, 67], "F": [57, 60, 65, 69],
        "C69": [55, 60, 62, 64, 69]}
ROOT = {"C": 36, "Am": 45, "Dm": 38, "G7": 43, "F": 41, "C69": 36}
NB = len(MEL)
assert len(HARM) == NB, (len(HARM), NB)
for b_, bar in enumerate(MEL): assert abs(sum(d for _, d in bar) - 3) < 1e-6, (b_, bar)
# tempo : léger ritardando sur les deux dernières mesures chantées
TEMPO = {NB - 3: 104, NB - 2: 92}


def build():
    ev = []

    def tk(b): return int(round(b * TPB))

    def note(ch, n, b0, dur, vel, gap=0.06):
        ev.append((tk(b0), 1, mido.Message("note_on", channel=ch, note=n, velocity=vel)))
        ev.append((max(tk(b0) + 10, tk(b0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=70, cho=0, pan=64):
        ev.append((0, -1, mido.Message("program_change", channel=ch, program=p)))
        for cc, v in ((7, vol), (91, rev), (93, cho), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=cc, value=v)))

    prog(0, 8, 120, 80, 20)          # célesta : la mélodie
    prog(1, 9, 74, 90, 0, 72)        # glockenspiel : doublure
    prog(2, 48, 74, 90, 40, 54)      # cordes : nappe
    prog(3, 46, 92, 80, 0, 80)       # harpe : arpèges de valse
    prog(4, 45, 100, 50, 0)          # pizzicati : basse sur le 1er temps
    t = 0.0
    for b, bar in enumerate(MEL):
        b0 = 3 * b
        last = b == NB - 1
        for name, beats in bar:
            if name != "R":
                note(0, N[name], t, beats, 106); note(1, N[name], t, beats, 60)
            t += beats
        segs = HARM[b]
        for k, (st, ch_) in enumerate(segs):
            en = segs[k + 1][0] if k + 1 < len(segs) else 3
            vo = VOIC[ch_]
            hold = 8 if last else en - st
            for n in vo: note(2, n, b0 + st, hold, 56 if last else 42, gap=0.0)
            if last:
                for j, n in enumerate([ROOT[ch_] + 12] + vo + [n + 12 for n in vo] + [n + 24 for n in vo[:3]]):
                    note(3, n, b0 + j * 0.11, 5, 66 + j)
                note(4, ROOT[ch_], b0, 5, 100)
                for j, n in enumerate((84, 88, 91, 96, 91, 88, 84)):
                    note(0, n, b0 + 0.6 + 0.4 * j, 1.5, 66 - 4 * j)
                continue
            # harpe : croches montantes dans l'accord ; pizz : la fondamentale sur le temps fort
            arp = [ROOT[ch_] + 24] + vo + [vo[1] + 12]
            for j in range(int(round((en - st) * 2))):
                note(3, arp[j % len(arp)], b0 + st + 0.5 * j, 0.5, 60 if j else 70)
            if st == 0: note(4, ROOT[ch_] + 12, b0, 1, 98)
            else: note(4, ROOT[ch_] + 12, b0 + st, 0.8, 84)
        # grelots : croches, accent sur le 1er temps ; ils s'éloignent sur l'accord final
        for e in range(6 if not last else 10):
            v = (80 if e == 0 else 46 if e % 2 else 58)
            if last: v = max(16, 70 - 6 * e)
            note(9, 83, b0 + e * 0.5, 0.4, v)
        if last: note(9, 81, b0, 3, 70)
    ev.sort(key=lambda e: (e[0], e[1]))
    tempos = [(0, BPM)] + [(tk(3 * b), v) for b, v in sorted(TEMPO.items())]
    for tt, v in tempos: ev.append((tt, -2, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(v))))
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    last_t = 0
    for t_, _, m in ev:
        tr.append(m.copy(time=t_ - last_t)); last_t = t_
    return mid, tempos


def sec_at(beat, tempos):
    s, prev_b, prev_v = 0.0, 0.0, tempos[0][1]
    for tt, v in tempos[1:]:
        bb = tt / TPB
        if bb >= beat: break
        s += (bb - prev_b) * 60 / prev_v; prev_b, prev_v = bb, v
    return s + (beat - prev_b) * 60 / prev_v


def main(out_wav):
    mid, tempos = build()
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "ot.mid"); mid.save(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", "44100", "-o", "synth.reverb.room-size=0.62",
                        "-o", "synth.reverb.width=0.9", "-o", "synth.reverb.level=0.55", "-F", out_wav, SF2, mp],
                       check=True, capture_output=True)
    x, sr = sf.read(out_wav)
    t_fin = sec_at(3 * (NB - 1), tempos)                    # début de l'accord final tenu
    t_last_note = sec_at(3 * (NB - 2) + 1, tempos)          # dernière note de l'air (« do »)
    tt = np.arange(len(x)) / sr
    g = 1 + 1.5 * np.clip((tt - (t_fin + 0.5)) / 0.8, 0, 1)   # la résonance finale remontée : l'écran de fin garde sa musique
    x = x * (g[:, None] if x.ndim > 1 else g)
    x = x[: int((t_fin + 5.0) * sr)]
    fade = np.clip((t_fin + 5.0 - tt[: len(x)]) / 1.5, 0, 1)
    x = x * (fade[:, None] if x.ndim > 1 else fade)
    sf.write(out_wav, x / max(1.0, np.abs(x).max() / 0.98), sr)
    print("OK", out_wav, round(len(x) / sr, 1), "s ; dernière note de l'air à", round(t_last_note, 2), "s ; accord final à", round(t_fin, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
