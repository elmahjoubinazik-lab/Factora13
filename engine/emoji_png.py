#!/usr/bin/env python3
"""Émojis en PNG transparents (police Noto Color Emoji) pour les titres des Shorts (ép. 058, 059).
Usage : python3 engine/emoji_png.py <dossier> nom=🐶 nom2=✅ …  → <dossier>/emo_<nom>.png"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
for arg in sys.argv[2:]:
    name, ch = arg.split("=", 1)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox()); im.save(os.path.join(out, f"emo_{name}.png"))
    print(name, im.size)
