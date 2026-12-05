#!/usr/bin/env python3
"""Ép. 062 (UGC IA) — recadre la vidéo parlante (paysage, sortie de l'animation de visage) en 9:16 qui suit le visage.
Usage : python3 episodes/062-tickle-ugc/prep_talk.py <vidéo> <suivi_visage.json> <nom> <durée_s> [largeur_crop_rel]
→ build/clips/<nom>/0001.jpg… (1440×2560, 30 i/s, temps = temps de la voix) + face.json ([fx, fy, largeur visage] par image,
relatifs à l'image recadrée) pour centrer les zooms sur le visage."""
import sys, os, json, shutil, cv2, numpy as np
src, trk, name, dur = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
EP = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(EP, "build", "clips", name)
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
tr = json.load(open(trk)); T = np.array(tr["track"]); fps_t = tr["fps"]
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
Hs, Ws = frames[0].shape[:2]; cw = int(round(Hs * 9 / 16)); faces = []
for i in range(int(dur * 30) + 1):
    t = i / 30; f = frames[min(len(frames) - 1, int(round(t * fps)))]
    cx, cy, fw = T[min(len(T) - 1, int(round(t * fps_t)))]
    x0 = int(np.clip(cx * Ws - cw / 2, 0, Ws - cw))
    img = cv2.resize(f[:, x0:x0 + cw], (1440, 2560), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(f"{out}/{i + 1:04d}.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    faces.append([round((cx * Ws - x0) / cw, 4), round(float(cy), 4), round(fw * Ws / cw, 4)])
json.dump(faces, open(f"{out}/face.json", "w"))
print(name, len(faces), "images", f"source {Ws}x{Hs} @{fps:.0f}, crop {cw}px")
