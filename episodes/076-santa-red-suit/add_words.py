#!/usr/bin/env python3
"""Ép. 076 — ajoute l'horodatage de chaque mot (build/words.json, transcription faster-whisper de build/voice.wav) aux phrases
de build/timeline.json, pour des sous-titres calés mot à mot (la voix « files » n'en fournit pas). À relancer après tts.py."""
import json, os, re
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
tl = json.load(open(f"{B}/timeline.json")); ws = json.load(open(f"{B}/words.json")); i = 0
# corrections manuelles du calage (mots collés par la transcription automatique)
FIX = {12: (5.25, 5.58), 13: (5.58, 5.88), 44: (17.40, 17.46), 45: (17.46, 17.74), 52: (19.62, 20.00), 53: (20.34, 21.02), 54: (21.02, 21.35), 55: (21.35, 21.70), 65: (25.78, 25.95), 66: (25.95, 26.20)}
for k_, (a_, b_) in FIX.items(): ws[k_][1], ws[k_][2] = a_, b_
json.dump(ws, open(f"{B}/words.json", "w"))
norm = lambda s: re.sub(r"[^a-z']", "", s.lower().replace("’", "'"))
for sg in tl:
    for se in sg["sents"]:
        toks = se["text"].split(); out = []
        for tk in toks:
            assert norm(tk) == ws[i][0], (tk, ws[i]); out.append([tk, ws[i][1], ws[i][2]]); i += 1
        se["words"] = out
assert i == len(ws), (i, len(ws))
json.dump(tl, open(f"{B}/timeline.json", "w"), ensure_ascii=False)
print("OK", i, "mots")
