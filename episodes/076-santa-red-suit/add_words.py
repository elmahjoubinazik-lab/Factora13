#!/usr/bin/env python3
"""Ép. 076 — ajoute l'horodatage de chaque mot (build/words.json, transcription faster-whisper de build/voice.wav) aux phrases
de build/timeline.json, pour des sous-titres calés mot à mot (la voix « files » n'en fournit pas). À relancer après tts.py."""
import json, os, re
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
tl = json.load(open(f"{B}/timeline.json")); ws = json.load(open(f"{B}/words.json")); i = 0
# corrections manuelles du calage (mots collés par la transcription automatique)
FIX = {58: (21.02, 21.70), 59: (21.70, 21.98), 60: (21.98, 22.32), 76: (28.30, 28.55), 77: (28.55, 28.92), 78: (29.15, 29.31)}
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
