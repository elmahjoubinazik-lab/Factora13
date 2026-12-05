#!/usr/bin/env python3
"""Métadonnées neutres sur les fichiers livrés (demande de Nazik, 2026-12-05).
Usage : python3 engine/clean_meta.py fichier [fichier …]   (mp4/mov, jpg, png ; modifie les fichiers sur place)

Ce qui est retiré, sans réencodage ni perte de qualité :
- MP4 : balises globales et de piste (encoder « Lavf… », « Lavc… libx264 », handler_name, titre, date, chapitres)
  et les unités SEI du flux H.264 (chaîne « x264 - core … » écrite dans la 1re image) ;
- JPEG : segments APP1–APP15 (EXIF, XMP, C2PA/JUMBF…) et commentaires COM (ffmpeg écrit « Lavc… ») ;
  le profil de couleur ICC (APP2 « ICC_PROFILE ») est gardé ;
- PNG : blocs de texte et de date (tEXt, zTXt, iTXt, eXIf, tIME) et blocs C2PA (caBX).
Ne touche ni à l'image ni au son. Rien n'est inventé (pas de fausse caméra ni de faux logiciel)."""
import os, struct, subprocess, sys


def clean_mp4(p):
    tmp = p + ".clean" + os.path.splitext(p)[1]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-map", "0", "-c", "copy",
                    "-map_metadata", "-1", "-map_metadata:s", "-1", "-map_chapters", "-1",
                    "-bsf:v", "filter_units=remove_types=6",
                    "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
                    "-metadata:s:v", "handler_name=", "-metadata:s:a", "handler_name=",
                    "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, p)


def clean_jpg(p):
    b = open(p, "rb").read()
    if b[:2] != b"\xff\xd8":
        raise ValueError(p + " : pas un JPEG")
    out, i = bytearray(b[:2]), 2
    while i < len(b):
        if b[i] != 0xFF:
            raise ValueError(p + " : JPEG mal formé")
        m = b[i + 1]
        if m == 0xDA or m == 0xD9:          # début des données d'image : tout le reste est copié tel quel
            out += b[i:]; break
        n = struct.unpack(">H", b[i + 2:i + 4])[0]
        seg = b[i:i + 2 + n]
        drop = m == 0xFE or (0xE1 <= m <= 0xEF and not (m == 0xE2 and seg[4:16] == b"ICC_PROFILE\x00"))
        if not drop:
            out += seg
        i += 2 + n
    open(p, "wb").write(bytes(out))


def clean_png(p):
    b = open(p, "rb").read()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(p + " : pas un PNG")
    out, i = bytearray(b[:8]), 8
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]
        typ = b[i + 4:i + 8]
        if typ not in (b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME", b"caBX"):
            out += b[i:i + 12 + n]
        i += 12 + n
    open(p, "wb").write(bytes(out))


def clean(p):
    ext = os.path.splitext(p)[1].lower()
    if ext in (".mp4", ".mov", ".m4v"):
        clean_mp4(p)
    elif ext in (".jpg", ".jpeg"):
        clean_jpg(p)
    elif ext == ".png":
        clean_png(p)
    else:
        raise ValueError("type non pris en charge : " + p)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        clean(f); print("métadonnées nettoyées :", f)
