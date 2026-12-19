#!/usr/bin/env python3
"""Affiche de couverture d'un Short (demande de Nazik, 2026-11-10 : couverture soignée qui attrape l'œil).
Usage : python3 engine/cover.py episodes/NNN-x
Le scenes.py de l'épisode doit définir cover(ctx) (dessin 1440×2560 avec les helpers du moteur).
Sorties : build/short_cover.jpg (1080×1920, finition couleurs) et build/short_cover_small.png (270×480, pour vérifier
la lisibilité à la taille d'une vignette dans le fil Shorts / TikTok).
Variante : python3 engine/cover.py episodes/NNN-x cover_yt <nom> → dessine cover_yt(ctx) dans build/<nom>.jpg (1080×1920)
+ build/<nom>_small.png, sans toucher à short_cover.jpg (miniature YouTube verticale du Short, Nazik 2026-12-19)."""
import sys, os, subprocess
EP = sys.argv[1].rstrip("/")
FN = sys.argv[2] if len(sys.argv) > 2 else "cover"
OUT = sys.argv[3] if len(sys.argv) > 3 else None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.argv = ["render.py", "short", EP]
src = open("engine/render.py", encoding="utf-8").read()
src = src[:src.index("# ---------- scènes de l'épisode")]
__file__ = os.path.join(ROOT, "engine/render.py")
exec(src)
SFX_TIMES = []; TNOW = 0.0
exec(open(EP + "/scenes.py", encoding="utf-8").read())
if FN not in globals():
    sys.exit(f"scenes.py ne définit pas {FN}(ctx)")
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
globals()[FN](ctx)
if FN != "cover":   # variante : un seul fichier vertical, l'affiche short_cover.jpg reste telle quelle
    import json as _json
    out = EP + "/build/" + (OUT or FN); raw = out + "_raw.png"; surf.write_to_png(raw)
    _photo = os.path.exists(EP + "/meta_en.json") and _json.load(open(EP + "/meta_en.json", encoding="utf-8")).get("finish") == "photo"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-vf",
                    ("eq=saturation=1.1:contrast=1.04" if _photo else "eq=saturation=1.4:contrast=1.08") + ",unsharp=5:5:0.4,scale=1080:1920:flags=lanczos", "-q:v", "2", out + ".jpg"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + ".jpg", "-vf", "scale=270:480", out + "_small.png"], check=True)
    subprocess.run([sys.executable, os.path.join(ROOT, "engine", "clean_meta.py"), out + ".jpg", out + "_small.png"], check=True)
    os.remove(raw); print("OK", out + ".jpg"); sys.exit(0)
raw = EP + "/build/short_cover_raw.png"; os.makedirs(EP + "/build", exist_ok=True); surf.write_to_png(raw)
import json as _json
_photo = os.path.exists(EP + "/meta_en.json") and _json.load(open(EP + "/meta_en.json", encoding="utf-8")).get("finish") == "photo"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-vf",
                ("eq=saturation=1.1:contrast=1.04" if _photo else "eq=saturation=1.4:contrast=1.08") + ",unsharp=5:5:0.4,scale=1080:1920:flags=lanczos", "-q:v", "2", EP + "/build/short_cover.jpg"], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", EP + "/build/short_cover.jpg", "-vf", "scale=270:480", EP + "/build/short_cover_small.png"], check=True)
# Miniature YouTube du Short (leçon du 2026-11-11 : une affiche 9:16 envoyée telle quelle est recadrée par YouTube, titre et
# bandeau coupés) : image 16:9 (1920×1080) avec l'affiche entière au centre et un fond flouté sur les côtés. Le recadrage
# vertical des étagères Shorts (9:16 ou 3:4 au centre) montre alors l'affiche complète.
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", EP + "/build/short_cover.jpg", "-filter_complex",
                "[0]scale=1920:-1,crop=1920:1080,gblur=sigma=32,eq=brightness=-0.20:saturation=1.2[bg];[0]scale=-1:1080[fg];[bg][fg]overlay=(W-w)/2:0",
                "-q:v", "2", EP + "/build/short_cover_yt.jpg"], check=True)
# métadonnées neutres (demande de Nazik, 2026-12-05) : ffmpeg écrit un commentaire « Lavc… » dans chaque JPEG
subprocess.run([sys.executable, os.path.join(ROOT, "engine", "clean_meta.py")] + [EP + "/build/" + f for f in ("short_cover.jpg", "short_cover_yt.jpg", "short_cover_small.png")], check=True)
print("OK", EP + "/build/short_cover.jpg", "+ short_cover_yt.jpg (miniature YouTube 16:9)")
