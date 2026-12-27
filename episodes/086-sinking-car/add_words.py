#!/usr/bin/env python3
"""Ép. 086 — horodatage de chaque mot (build/words_raw.json, transcription faster-whisper de build/voice.wav) ajouté aux phrases
de build/timeline.json, pour des sous-titres calés mot à mot. Alignement souple (difflib) : les nombres que Whisper écrit en
chiffres (« 35,000 », « 180 », « 18,000 ») et les noms propres mal transcrits reprennent les mots du script, avec un temps réparti
sur la durée du passage. À relancer après tts.py."""
import json, os, re, difflib
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
tl = json.load(open(f"{B}/timeline.json")); raw = json.load(open(f"{B}/words_raw.json"))
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
toks = [(si, ei, tk) for si, sg in enumerate(tl) for ei, se in enumerate(sg["sents"]) for tk in se["text"].split()]
A = [norm(t[2]) for t in toks]; Bw = [norm(w[0]) for w in raw]
out = [None] * len(toks)
sm = difflib.SequenceMatcher(a=A, b=Bw, autojunk=False)
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op == "equal":
        for k in range(a1 - a0): out[a0 + k] = (raw[b0 + k][1], raw[b0 + k][2])
    elif a1 > a0:
        if b1 > b0: t0, t1 = raw[b0][1], raw[b1 - 1][2]
        else:
            t0 = raw[b0 - 1][2] if b0 > 0 else 0.0; t1 = raw[b0][1] if b0 < len(raw) else t0 + 0.3
            if t1 <= t0: t1 = t0 + 0.05 * (a1 - a0)
        n = a1 - a0
        for k in range(n): out[a0 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
        print("aligné :", " ".join(t[2] for t in toks[a0:a1]), "<-", " ".join(w[0] for w in raw[b0:b1]))
# corrections manuelles (Whisper a mal placé ce mot ; début réel lu sur l'énergie de build/voice.wav, 2026-12-27)
FIX = {164: (55.30, 55.85)}          # « Remember, » (dernière scène)
for i_, ab in FIX.items():
    if i_ < len(out): out[i_] = ab
for sg in tl:
    for se in sg["sents"]: se["words"] = []
for (si, ei, tk), (a, b) in zip(toks, out): tl[si]["sents"][ei]["words"].append([tk, round(a, 3), round(b, 3)])
ws = [[norm(tk), a, b] for (_, _, tk), (a, b) in zip(toks, out)]
json.dump(ws, open(f"{B}/words.json", "w"))
json.dump(tl, open(f"{B}/timeline.json", "w"), ensure_ascii=False)
print("OK", len(ws), "mots")
