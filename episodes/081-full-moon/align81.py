#!/usr/bin/env python3
"""Ép. 081 — horodatage des mots du script à partir de la transcription faster-whisper (alignement difflib ; les mots non
reconnus, ex. nombres écrits en lettres que whisper note en chiffres, sont interpolés entre leurs voisins).

  python3 align81.py split   → découpe les 4 prises (build/rw/voice_take/partN.wav) en un fichier par phrase du script
                                (build/rw/voice/<scène>_<n>.mp3), aux silences entre deux phrases
  python3 align81.py words   → après tts.py et la transcription de build/voice.wav (build/words_raw.json) : ajoute les mots
                                horodatés aux phrases de build/timeline.json et écrit build/words.json
"""
import json, os, re, sys, difflib, subprocess
D = os.path.dirname(os.path.abspath(__file__)); B = D + "/build"; VT = B + "/rw/voice_take"
GROUPS = [["hook", "opposite", "instant", "tilt", "dark", "surge"], ["supermoon", "illusion", "lunatic", "births", "memory"],
          ["sleep_lab", "sleep_field"], ["tides", "corals", "lions", "outro"]]
script = json.load(open(D + "/script_en.json"))
SC = {s["scene"]: s for s in script}

def norm(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
def toks(text): return [t for t in text.split() if norm(t)]

def align(stoks, wwords):
    """stoks : mots du script ; wwords : [[mot, début, fin]…] (whisper) → [[mot du script, début, fin]…]."""
    a = [norm(t) for t in stoks]; b = [w[0].replace("-", "") for w in wwords]
    a2 = [x.replace("-", "") for x in a]
    sm = difflib.SequenceMatcher(None, a2, b, autojunk=False)
    out = [None] * len(a)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): out[blk.a + k] = (wwords[blk.b + k][1], wwords[blk.b + k][2])
    # trous : interpolation entre les voisins reconnus (proportionnelle au nombre de lettres)
    i = 0; n = len(a)
    while i < n:
        if out[i] is not None: i += 1; continue
        j = i
        while j < n and out[j] is None: j += 1
        t0 = out[i - 1][1] if i > 0 else (wwords[0][1] if wwords else 0.0)
        t1 = out[j][0] if j < n else (wwords[-1][2] if wwords else t0 + 0.5)
        if t1 < t0: t1 = t0 + 0.05
        L = [max(1, len(a[k])) for k in range(i, j)]; tot = sum(L); acc = 0
        for k in range(i, j):
            s_ = t0 + (t1 - t0) * acc / tot; acc += L[k - i]; e_ = t0 + (t1 - t0) * acc / tot
            out[k] = (s_, e_)
        i = j
    return [[stoks[k], round(out[k][0], 3), round(out[k][1], 3)] for k in range(n)]

if sys.argv[1] == "split":
    os.makedirs(B + "/rw/voice", exist_ok=True)
    for gi, g in enumerate(GROUPS, 1):
        items = [(sc, j, txt) for sc in g for j, txt in enumerate(SC[sc]["text"])]
        st = []; owner = []
        for ii, (sc, j, txt) in enumerate(items):
            for t in toks(txt): st.append(t); owner.append(ii)
        ww = json.load(open(f"{VT}/words{gi}.json"))
        al = align(st, ww)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{VT}/part{gi}.wav"], capture_output=True, text=True).stdout)
        first = {}; last = {}
        for (w, s_, e_), o in zip(al, owner):
            first.setdefault(o, s_); last[o] = e_
        cuts = [0.0]
        for ii in range(1, len(items)):
            cuts.append(round((last[ii - 1] + first[ii]) / 2, 3))
        cuts.append(dur)
        for ii, (sc, j, txt) in enumerate(items):
            a, b = cuts[ii], cuts[ii + 1]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", f"{VT}/part{gi}.wav", "-c:a", "libmp3lame", "-q:a", "2",
                            f"{B}/rw/voice/{sc}_{j}.mp3"], check=True)
            print(f"part{gi} {sc}_{j}: {a:7.2f} → {b:7.2f}  ({b - a:5.2f} s)  gap avant {first[ii] - (last[ii - 1] if ii else 0):.2f}")
elif sys.argv[1] == "words":
    tl = json.load(open(B + "/timeline.json")); raw = json.load(open(B + "/words_raw.json"))
    st = []; where = []
    for si, sg in enumerate(tl):
        for ei, se in enumerate(sg["sents"]):
            for t in toks(se["text"]): st.append(t); where.append((si, ei))
    al = align(st, raw)
    for sg in tl:
        for se in sg["sents"]: se["words"] = []
    for (w, s_, e_), (si, ei) in zip(al, where):
        se = tl[si]["sents"][ei]
        s_ = max(s_, se["start"] - 0.05); e_ = min(max(e_, s_ + 0.04), se["end"] + 0.10)
        se["words"].append([w, round(s_, 3), round(e_, 3)])
    json.dump([[norm(w), s_, e_] for w, s_, e_ in al], open(B + "/words.json", "w"))
    json.dump(tl, open(B + "/timeline.json", "w"), ensure_ascii=False)
    miss = sum(1 for k in range(len(st)) if True)
    print("OK", len(al), "mots alignés")
