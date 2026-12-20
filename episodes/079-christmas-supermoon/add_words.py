#!/usr/bin/env python3
"""Ép. 079 — horodatage de chaque mot (build/words_raw.json, transcription faster-whisper de build/voice.wav) ajouté aux phrases
de build/timeline.json, pour des sous-titres calés mot à mot. Les chiffres (2018, 23rd, 24th) sont gardés tels quels. À relancer après tts.py."""
import json, os, re
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
tl = json.load(open(f"{B}/timeline.json")); raw = json.load(open(f"{B}/words_raw.json"))
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
ws = [[norm(w), a, b] for w, a, b in raw]; i = 0
for sg in tl:
    for se in sg["sents"]:
        out = []
        for tk in se["text"].split():
            assert norm(tk) == ws[i][0], (tk, ws[i]); out.append([tk, ws[i][1], ws[i][2]]); i += 1
        se["words"] = out
assert i == len(ws), (i, len(ws))
json.dump(ws, open(f"{B}/words.json", "w"))
json.dump(tl, open(f"{B}/timeline.json", "w"), ensure_ascii=False)
print("OK", i, "mots")
