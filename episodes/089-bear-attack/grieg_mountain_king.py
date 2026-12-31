"""Arrangement ORIGINAL sur « Dans l'antre du roi de la montagne » (In the Hall of the Mountain King, Peer Gynt,
op. 23 / suite n° 1 op. 46 n° 4) d'Edvard Grieg (1875 ; Grieg est mort en 1907 : domaine public). Ép. 089 (que faire face
à un ours), musique choisie le 2026-12-31 (règle de Nazik : « Toujours garder de la musique classique en fond »).
Notes de Grieg reprises : le thème en si mineur (4 mesures) et sa réponse sur fa dièse, la cadence finale.
Écrits ici : la coupe (le thème passe 2 fois au grave, 1 fois à l'aigu, puis au tutti), l'orchestration (bassons, cordes en
pizzicato puis archet, cors, trombones, timbales, grosse caisse), les pédales de basse, l'accélération continue calculée pour
tomber sur la voix, les nuances et l'accord final. Aucun enregistrement existant, aucun fichier de partition repris : les
hauteurs sont écrites à la main ci-dessous.
Joué avec FluidSynth + banque libre FluidR3_GM (licence MIT ; apt install fluidsynth fluid-soundfont-gm ; pip install mido).
Usage : python3 episodes/089-bear-attack/grieg_mountain_king.py <sortie.wav> [T_FINAL en s, instant de l'accord final]"""
import os, re, subprocess, sys, tempfile
import mido

TPB = 480
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(s):
    m = re.fullmatch(r"([A-G])(#|b)?(-?\d)", s)
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + {"#": 1, "b": -1, None: 0}[m.group(2)]


def up(notes, k):
    return [(None if n is None else midi(n) + 12 * k, d) for n, d in notes]


# --- Grieg : le thème (croches), octave grave ; E# = F --------------------------------------------------------------------
A1 = [("B2", .5), ("C#3", .5), ("D3", .5), ("E3", .5), ("F#3", .5), ("D3", .5), ("F#3", 1.0)]
A2 = [("E#3", .5), ("C#3", .5), ("E#3", 1.0), ("E3", .5), ("C3", .5), ("E3", 1.0)]
A3 = [("B2", .5), ("C#3", .5), ("D3", .5), ("E3", .5), ("F#3", .5), ("D3", .5), ("F#3", .5), ("B3", .5)]
A4 = [("A3", .5), ("F#3", .5), ("D3", .5), ("F#3", .5), ("A3", 2.0)]
B1 = [("F#3", .5), ("G#3", .5), ("A#3", .5), ("B3", .5), ("C#4", .5), ("A#3", .5), ("C#4", 1.0)]
B2 = [("D4", .5), ("A#3", .5), ("D4", 1.0), ("C#4", .5), ("A#3", .5), ("C#4", 1.0)]
B4 = [("D4", .5), ("A#3", .5), ("D4", 1.0), ("C#4", 2.0)]
CAD1 = [("B3", .5), ("C#4", .5), ("D4", .5), ("E4", .5), ("F#4", .5), ("D4", .5), ("F#4", .5), ("B4", .5)]
CAD2 = [("A#4", .5), ("F#4", .5), ("A#4", .5), ("C#5", .5), ("B4", 2.0)]
THEME_A = [A1, A2, A3, A4]
THEME_B = [B1, B2, B1, B4]

# --- notre coupe : (motif, octave, nuance 0–1, section) mesure par mesure --------------------------------------------------
PLAN = []
for i, m in enumerate(THEME_A): PLAN.append((m, 0, 0.42 + 0.03 * i, "low"))          # 1–4  : bassons + pizz, pianissimo
for i, m in enumerate(THEME_B): PLAN.append((m, -1, 0.52 + 0.03 * i, "low"))         # 5–8  : la réponse en fa dièse
for i, m in enumerate(THEME_A): PLAN.append((m, 1, 0.64 + 0.03 * i, "mid"))          # 9–12 : violons, plus fort
for i, m in enumerate(THEME_B): PLAN.append((m, 0, 0.74 + 0.03 * i, "mid"))          # 13–16
for i, m in enumerate(THEME_A): PLAN.append((m, 2, 0.88 + 0.03 * i, "tutti"))        # 17–20 : tutti fortissimo
PLAN.append((CAD1, 1, 1.0, "tutti")); PLAN.append((CAD2, 1, 1.0, "tutti"))           # 21–22 : la cadence
NB = len(PLAN)
ACC = 1.85                              # rapport tempo final / tempo initial (accélération continue)


def bar_bpm(b0, i):
    return b0 * (1 + (ACC - 1) * i / max(1, NB - 1))


def solve_b0(t_final):
    lo, hi = 40.0, 400.0
    for _ in range(60):
        mid_ = (lo + hi) / 2
        t = sum(4 * 60.0 / bar_bpm(mid_, i) for i in range(NB))
        lo, hi = (mid_, hi) if t > t_final else (lo, mid_)
    return (lo + hi) / 2


def build(t_final):
    b0 = solve_b0(t_final)
    ev = []
    tk = lambda q: int(round(q * TPB))

    def note(ch, n, q0, dur, vel, gap=0.05):
        if isinstance(n, str): n = midi(n)
        ev.append((tk(q0), 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        ev.append((max(tk(q0) + 10, tk(q0 + dur) - int(gap * TPB)), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def prog(ch, p, vol=100, rev=60, pan=64):
        ev.append((0, -2, mido.Message("program_change", channel=ch, program=p)))
        for c, v in ((7, vol), (91, rev), (10, pan)):
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=c, value=v)))

    prog(0, 70, 112, 50, 58)     # bassons
    prog(1, 45, 110, 55, 70)     # cordes en pizzicato
    prog(2, 48, 108, 70, 46)     # violons (archet)
    prog(3, 42, 100, 60, 80)     # violoncelles
    prog(4, 43, 96, 60, 72)      # contrebasses
    prog(5, 60, 92, 70, 56)      # cors
    prog(6, 57, 98, 65, 66)      # trombones
    prog(7, 47, 112, 50, 64)     # timbales
    for i, (m, oc, dyn, sec) in enumerate(PLAN):
        q0 = 4.0 * i
        ev.append((tk(q0), -3, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bar_bpm(b0, i)))))
        v = 46 + 70 * dyn
        q = q0
        for n, d in up(m, oc):
            if n is not None:
                acc = 1.10 if (q - q0) in (2.0,) else 1.0
                st = 0.28 if d <= .5 else 0.15           # staccato
                if sec == "low":
                    note(0, n, q, d, v * acc, st); note(1, n, q, d, v * 0.9 * acc, st)
                elif sec == "mid":
                    note(2, n, q, d, v * acc, st); note(1, n, q, d, v * 0.8, st); note(0, n - 12, q, d, v * 0.85, st)
                else:
                    note(2, n, q, d, v * acc, st); note(2, n - 12, q, d, v * acc, st)
                    note(6, n - 24, q, d, v * 0.9, st); note(0, n - 24, q, d, v * 0.8, st); note(3, n - 24, q, d, v * 0.8, st)
            q += d
        # pédales : si (thème) ou fa dièse (réponse), aux temps 1 et 3, puis à chaque temps au tutti
        ped = "F#" if m in (B1, B2, B4) or m is CAD2 else "B"
        beats = (0, 2) if sec != "tutti" else (0, 1, 2, 3)
        for bt in beats:
            note(4, ped + ("1" if ped == "B" else "2"), q0 + bt, 0.5, v * 0.85, 0.2)
            if sec != "low": note(3, ped + "2", q0 + bt, 0.5, v * 0.75, 0.2)
            if i >= 4: note(7, ped + "2", q0 + bt, 0.4, v * (0.55 if sec == "low" else 0.8), 0.1)
        if sec == "low" and i < 8:                       # les cors tiennent la quinte, très doux
            note(5, ped + "3", q0, 4.0, 34 + 20 * dyn, 0.05); note(5, ("F#3" if ped == "B" else "C#4"), q0, 4.0, 30 + 20 * dyn, 0.05)
        if sec == "tutti":
            for bt in (0, 2):
                for n in (("B2", "D3", "F#3") if ped == "B" else ("F#2", "A#2", "C#3")): note(5, n, q0 + bt, 0.5, v * 0.8, 0.2)
            ev.append((tk(q0), 1, mido.Message("note_on", channel=9, note=36, velocity=int(min(127, v)))))
            ev.append((tk(q0 + 0.5), 0, mido.Message("note_off", channel=9, note=36, velocity=0)))
    # l'accord final : si mineur, tenu, avec une cymbale douce (sous la dernière phrase)
    qf = 4.0 * NB
    for ch, ns in ((2, ["B4", "D5", "F#5", "B5"]), (5, ["B3", "D4", "F#4"]), (6, ["B2", "F#3"]), (3, ["B2"]), (4, ["B1"]), (0, ["B2"])):
        for n in ns: note(ch, n, qf, 8.0, 96)
    note(7, "B2", qf, 0.5, 100); note(7, "F#2", qf + 0.25, 0.5, 86)
    for n in (49,):
        ev.append((tk(qf), 1, mido.Message("note_on", channel=9, note=n, velocity=72)))
        ev.append((tk(qf + 2), 0, mido.Message("note_off", channel=9, note=n, velocity=0)))
    ev.sort(key=lambda e: (e[0], e[1]))
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    lt = 0
    for t_, _, msg in ev:
        tr.append(msg.copy(time=t_ - lt)); lt = t_
    return mid, b0


def main(out_wav, t_final):
    import numpy as np
    import soundfile as sf
    mid, b0 = build(t_final)
    with tempfile.TemporaryDirectory() as d:
        mp = os.path.join(d, "grieg.mid"); mid.save(mp)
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
    print("OK", out_wav, round(len(x) / sr, 1), "s ; noire de", round(b0, 1), "à", round(b0 * ACC, 1), "bpm ; accord final à", t_final, "s")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 32.7)
