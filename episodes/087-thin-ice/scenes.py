exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 087 (Short seul, 9:16, ≈ 44 s) — « How to Survive Falling Through Ice 🧊 », en DESSINS MAISON (aucune image d'IA), style des ép. 080 / 084 / 085 / 086.
# Sujet validé par la vidéo de référence envoyée par Nazik (2026-12-29) : même sujet, notre texte, nos dessins ; accroche = la question dès la 1re phrase.
# Voix Jessica (Runway eleven_v4) en une seule prise ; mots horodatés = build/words.json (faster-whisper ; add_words.py).
# Musique : arrangement original sur le début de « L'Hiver » de Vivaldi (domaine public), vivaldi_winter.py. Bibliothèque de dessin reprise des ép. 076–086 ; dessins de l'épisode : fin du fichier.
import json as _json
import random as _rnd

_W = _json.load(open(EP + "/build/words.json", encoding="utf-8"))
def WT(word, n=0, end=False):
    hits = [(a, b) for w, a, b in _W if w == word.lower()]
    if n >= len(hits): return 1e9
    return hits[n][1] if end else hits[n][0]
_TLL = _json.load(open(EP + "/build/timeline.json", encoding="utf-8"))
_TL = {sg["scene"]: sg for sg in _TLL}
def S0(sc): return 0.0 if sc == _TLL[0]["scene"] else _TL[sc]["start"]
def S1(sc): return _TL[sc]["end"]
def lerp(a, b, k): return a + (b - a) * k
def pk(T, a, dur=0.30): return prog(T, a, a + dur)

DARK = (0.02, 0.03, 0.08)
YEL, ORANGE = (1.0, 0.84, 0.08), (1.0, 0.50, 0.04)
SKIN, SKIN_D, HAIR, LINE = (1.0, 0.84, 0.70), (0.93, 0.66, 0.52), (0.40, 0.22, 0.12), (0.28, 0.14, 0.12)
SKIN2, SKIN2_D, HAIR2 = (0.86, 0.62, 0.46), (0.72, 0.47, 0.34), (0.12, 0.08, 0.16)
SHIRT, SHIRT_D = (1.0, 0.62, 0.12), (0.92, 0.36, 0.08)       # sweat orange (personnage principal)
SHIRT2, SHIRT2_D = (0.12, 0.82, 0.74), (0.04, 0.52, 0.55)     # sweat turquoise (l'ami chatouilleux)
COAT, COAT_D = (0.97, 0.98, 1.0), (0.74, 0.78, 0.90)          # blouse de laboratoire
BRAIN, BRAIN_D = (1.0, 0.58, 0.72), (0.86, 0.32, 0.50)
IMG = os.path.join(RW, "img")

# ---------------------------------------------------------------- émojis + gros titres (repris de l'ép. 061)
_EC = {}
def emo(n):
    if n not in _EC: _EC[n] = cairo.ImageSurface.create_from_png(os.path.join(IMG, f"emo_{n}.png"))
    return _EC[n]

def draw_emoji(ctx, n, x, y, h, a=1.0):
    """Émoji (Noto Color, transparent) centré en (x, y), hauteur h, contour blanc « autocollant »."""
    if a <= 0 or h < 2: return
    s_ = emo(n); k = h / s_.get_height()
    ctx.save(); ctx.translate(x - s_.get_width() * k / 2, y - h / 2); ctx.scale(k, k)
    ctx.set_source_rgba(1, 1, 1, 0.95 * a)
    for i in range(12):
        ang = 2 * math.pi * i / 12; ctx.mask_surface(s_, 5 * math.cos(ang), 5 * math.sin(ang))
    ctx.set_source_surface(s_, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(a)
    ctx.restore()

def title(ctx, s, y, size, col, k, emoji=None, maxw=None, halo=False):
    """Gros titre d'affiche qui « claque » (zoom avec rebond), émoji éventuel à droite ; centré à 0,46 W (interface Shorts à droite)."""
    if k <= 0: return
    maxw = maxw or W * 0.80
    font(ctx, size * U); tw = ctx.text_extents(s).width
    eh = size * U * 0.92; ew = 0
    if emoji: ew = emo(emoji).get_width() * eh / emo(emoji).get_height() + size * U * 0.30
    sz = size
    if tw + ew > maxw:
        f = maxw / (tw + ew); sz = size * f; tw *= f; ew *= f; eh *= f
    x0 = W * 0.46 - (tw + ew) / 2
    sc_ = 0.55 + 0.45 * ease(k) + 0.10 * math.sin(math.pi * clamp(k))
    ctx.push_group()
    ctx.translate(W * 0.46, y); ctx.scale(sc_, sc_); ctx.translate(-W * 0.46, -y)
    if halo:   # contour blanc extérieur, autour du contour noir
        font(ctx, sz * U); e_ = ctx.text_extents(s)
        ctx.new_path(); ctx.move_to(x0 + tw / 2 - e_.width / 2 - e_.x_bearing, y + sz * U * 0.35); ctx.text_path(s)
        ctx.set_line_width(sz * U * 0.36); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, WHITE, 0.96); ctx.stroke(); ctx.new_path()
    poster_text(ctx, s, x0 + tw / 2, y, sz * U, col)
    if emoji: draw_emoji(ctx, emoji, x0 + tw + ew - (ew - sz * U * 0.30) / 2, y - sz * U * 0.02, eh)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(clamp(k * 1.6))

def pill(ctx, s, x, y, col, size=46, a=1.0, fg=DARK, emoji=None):
    if a <= 0: return
    font(ctx, size * U); tw = ctx.text_extents(s).width; ew = size * U * 1.25 if emoji else 0
    w_ = tw + ew + 64 * U; h_ = size * 1.75 * U
    rrect(ctx, x - w_ / 2, y - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0, 0, 0), 0.35 * a); ctx.set_line_width(10 * U); ctx.stroke_preserve()
    rgba(ctx, col, 0.97 * a); ctx.fill()
    text(ctx, s, x - ew / 2, y, size * U, fg, a)
    if emoji: draw_emoji(ctx, emoji, x + tw / 2 - ew / 2 + size * U * 0.75, y, size * U * 1.05, a)

def tag(ctx, s, a=1.0):
    """Petite mention discrète (« Simplified illustration »), sous les sous-titres."""
    if a <= 0: return
    font(ctx, 30 * U); w_ = ctx.text_extents(s).width + 40 * U
    x0, y0 = W * 0.055, H * 0.785
    rrect(ctx, x0, y0 - 24 * U, w_, 48 * U, 24 * U); rgba(ctx, (0.0, 0.0, 0.0), 0.55 * a); ctx.fill()
    text(ctx, s, x0 + 20 * U, y0, 30 * U, (0.94, 0.95, 1.0), 0.95 * a, align="l")

def ell(ctx, x, y, rx, ry, rot=0.0):
    if abs(rx) < 1e-3 or abs(ry) < 1e-3: return   # taille nulle (apparition animée) : rien à dessiner
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

def star_path(ctx, x, y, r, n=5, inner=0.45, rot=-math.pi / 2):
    ctx.new_path()
    for k in range(2 * n):
        rr = r if k % 2 == 0 else r * inner; an = rot + k * math.pi / n
        ctx.line_to(x + rr * math.cos(an), y + rr * math.sin(an))
    ctx.close_path()

def heart_path(ctx, x, y, s):
    ctx.new_path(); ctx.move_to(x, y + s * 0.9)
    ctx.curve_to(x - s * 1.6, y - s * 0.1, x - s * 0.8, y - s * 1.2, x, y - s * 0.45)
    ctx.curve_to(x + s * 0.8, y - s * 1.2, x + s * 1.6, y - s * 0.1, x, y + s * 0.9); ctx.close_path()

def _blink(T, ph=0.0):
    u = (T + ph) % 3.4
    return math.sin(math.pi * u / 0.18) if u < 0.18 else 0.0

# ---------------------------------------------------------------- décors (fonds vifs, bokeh, étincelles)
_r = _rnd.Random(63)
BOKEH = [(_r.random(), _r.random(), _r.uniform(0.04, 0.11), _r.random() * 6.28) for _ in range(16)]
SPK = [(_r.random(), _r.random(), _r.uniform(0.5, 1.2), _r.random() * 6.28) for _ in range(26)]

def bg(ctx, T, c0, c1, cx=0.46, cy=0.40, rays=False):
    g = cairo.RadialGradient(W * cx, H * cy, 10, W * cx, H * cy, H * 0.62)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); ctx.set_source(g); ctx.paint()
    if rays:
        for i in range(16):
            an = i * math.pi / 8 + T * 0.35
            ctx.new_path(); ctx.move_to(W * cx, H * cy); ctx.arc(W * cx, H * cy, H, an, an + math.pi / 16); ctx.close_path(); rgba(ctx, WHITE, 0.07); ctx.fill()
    for (fx, fy, r, ph) in BOKEH:
        y = (fy - T * 0.02) % 1.0
        circle(ctx, W * fx, H * y, W * r, WHITE, 0.07 + 0.04 * math.sin(T * 1.3 + ph))
    for (fx, fy, s, ph) in SPK:
        a = 0.30 + 0.30 * math.sin(T * 2.6 + ph)
        star_path(ctx, W * fx, H * fy, 10 * U * s); rgba(ctx, WHITE, a); ctx.fill()

def sparkles(ctx, x, y, rx, ry, T, n=6, a=1.0, size=70):
    for i in range(n):
        an = T * 1.1 + i * 2 * math.pi / n
        draw_emoji(ctx, "sparkles", x + math.cos(an) * rx, y + math.sin(an) * ry, size * U, a * (0.6 + 0.4 * math.sin(T * 3 + i)))

def motion_lines(ctx, x, y, r, T, a=1.0, col=WHITE, n=10):
    for i in range(n):
        an = i * 2 * math.pi / n + 0.15
        ph = (T * 3 + i * 0.37) % 1
        r0, r1 = r * (1.0 + 0.25 * ph), r * (1.25 + 0.25 * ph)
        ctx.new_path(); ctx.move_to(x + r0 * math.cos(an), y + r0 * math.sin(an)); ctx.line_to(x + r1 * math.cos(an), y + r1 * math.sin(an))
        ctx.set_line_width(12 * U); rgba(ctx, col, a * (1 - ph)); ctx.stroke()

def wiggles(ctx, x, y, r, T, ang, a=1.0, col=WHITE):
    """Petits arcs « ça gigote » autour d'une main (vers l'extérieur, angle ang)."""
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        ph = (T * 2.4 + i / 3) % 1
        rr = r * (1.05 + 0.55 * ph)
        ctx.new_path(); ctx.arc(x, y, rr, ang - 0.55, ang + 0.55); ctx.set_line_width(11 * U); rgba(ctx, col, a * (1 - ph)); ctx.stroke()

# ---------------------------------------------------------------- personnages (inventés)
def eye(ctx, ex, ey, s, mode, T, look=(0, 0), lid=0.0, skin=SKIN):
    if mode == "joy":   # yeux plissés de rire « ^ ^ »
        ctx.new_path(); ctx.arc(ex, ey + 0.10 * s, 0.17 * s, 1.12 * math.pi, 1.88 * math.pi)
        ctx.set_line_width(0.065 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
        return
    if mode == "shock":
        jx = 0.012 * s * math.sin(T * 55)
        ctx.new_path(); ell(ctx, ex, ey, 0.25 * s, 0.30 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
        circle(ctx, ex + jx + look[0] * 0.05 * s, ey + look[1] * 0.05 * s, 0.085 * s, (0.05, 0.03, 0.03), 1)
        circle(ctx, ex + jx - 0.03 * s, ey - 0.035 * s, 0.025 * s, WHITE, 1)
        return
    rx, ry = 0.22 * s, 0.27 * s
    ctx.new_path(); ell(ctx, ex, ey, rx * 1.10, ry * 1.08); rgba(ctx, LINE, 1); ctx.fill()
    ctx.new_path(); ell(ctx, ex, ey, rx, ry)
    gi = cairo.RadialGradient(ex, ey + 0.08 * s, 0.02 * s, ex, ey, ry)
    gi.add_color_stop_rgb(0, 0.42, 0.62, 0.95); gi.add_color_stop_rgb(0.55, 0.18, 0.30, 0.65); gi.add_color_stop_rgb(1, 0.05, 0.06, 0.20)
    ctx.set_source(gi); ctx.fill()
    px_, py_ = ex + look[0] * 0.05 * s, ey + look[1] * 0.05 * s
    ctx.new_path(); ell(ctx, px_, py_, rx * 0.52, ry * 0.52); rgba(ctx, (0.02, 0.02, 0.06), 1); ctx.fill()
    circle(ctx, px_ - 0.07 * s, py_ - 0.10 * s, 0.080 * s, WHITE, 1)
    circle(ctx, px_ + 0.075 * s, py_ + 0.085 * s, 0.038 * s, WHITE, 0.95)
    lid = max(lid, _blink(T, 1.7))
    if lid > 0:
        ctx.save(); ctx.new_path(); ell(ctx, ex, ey, rx * 1.12, ry * 1.10); ctx.clip()
        yl = ey - ry * 1.1 + 2.2 * ry * lid
        ctx.new_path(); ctx.move_to(ex - rx * 1.3, ey - ry * 1.4); ctx.line_to(ex + rx * 1.3, ey - ry * 1.4); ctx.line_to(ex + rx * 1.3, yl)
        ctx.line_to(ex - rx * 1.3, yl); ctx.close_path(); ctx.set_source_rgb(*skin); ctx.fill()
        ctx.new_path(); ctx.move_to(ex + rx * 1.1, yl); ctx.line_to(ex - rx * 1.1, yl); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.restore()

def _eye2(ctx, ex, ey, s, mode, T, look, lid, skin, expr, sgn):
    """Yeux spéciaux : « gross » = > < plissés ; « sleep » = fermés (arcs)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if expr == "yawn":   # bâillement : les paupières tombent, puis les yeux se plissent fort
        e_ = YAWN["e"]
        if e_ < 0.55: eye(ctx, ex, ey, s, "open", T, look, max(lid, e_ * 1.55), skin)
        else: squeeze_eye(ctx, ex, ey, s, sgn, e_)
        return
    if expr == "hold":   # bâillement retenu : yeux plissés qui pleurent
        squeeze_eye(ctx, ex, ey, s, sgn, 0.88); return
    if expr == "gross":
        ctx.new_path(); ctx.move_to(ex + sgn * 0.14 * s, ey - 0.13 * s); ctx.line_to(ex - sgn * 0.12 * s, ey); ctx.line_to(ex + sgn * 0.14 * s, ey + 0.13 * s)
        ctx.set_line_width(0.065 * s); rgba(ctx, LINE, 1); ctx.stroke(); return
    if expr == "sleep":
        ctx.new_path(); ctx.arc(ex, ey - 0.04 * s, 0.14 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.055 * s); rgba(ctx, LINE, 1); ctx.stroke(); return
    eye(ctx, ex, ey, s, mode, T, look, lid, skin)

def head(ctx, x, y, s, T, expr="smile", look=(0, 0), lid=0.0, hair=HAIR, skin=SKIN, skin_d=SKIN_D, style="bun", goggles=False, tilt=0.0):
    """Tête (x, y = centre, s = rayon). expr : smile | happy | joy | focus | flat | shock. style : bun (chignon) | puffs (2 macarons)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    lw = 0.035 * s
    _ym, _ye = (YAWN["m"], YAWN["e"]) if expr == "yawn" else (0.0, 0.0)
    hg = cairo.LinearGradient(0, y - 1.4 * s, 0, y); hg.add_color_stop_rgb(0, *mix(hair, WHITE, 0.18)); hg.add_color_stop_rgb(1, *mix(hair, (0, 0, 0), 0.2))
    if style == "bun":   # chignon (derrière la tête)
        ctx.new_path(); ctx.arc(x + 0.08 * s, y - 1.02 * s, 0.36 * s, 0, 2 * math.pi); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.arc(x + 0.08 * s, y - 1.02 * s, 0.22 * s, 3.6, 5.4); ctx.set_line_width(0.03 * s); rgba(ctx, WHITE, 0.30); ctx.stroke()
        heart_path(ctx, x + 0.40 * s, y - 0.98 * s, 0.11 * s); rgba(ctx, PINK, 1); ctx.fill()   # petite barrette cœur
    elif style == "short":   # cheveux courts : petite mèche relevée sur le dessus
        ctx.new_path(); ctx.move_to(x - 0.20 * s, y - 0.86 * s); ctx.curve_to(x - 0.10 * s, y - 1.30 * s, x + 0.35 * s, y - 1.28 * s, x + 0.42 * s, y - 1.02 * s)
        ctx.curve_to(x + 0.25 * s, y - 1.08 * s, x + 0.10 * s, y - 0.98 * s, x + 0.05 * s, y - 0.84 * s); ctx.close_path(); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    elif style == "long":   # ép. 073 : longs cheveux jusqu'aux épaules (derrière la tête), le col reste visible sous le menton
        ctx.new_path(); ctx.move_to(x - 1.02 * s, y - 0.10 * s)
        ctx.curve_to(x - 1.12 * s, y - 1.24 * s, x + 1.12 * s, y - 1.24 * s, x + 1.02 * s, y - 0.10 * s)
        ctx.curve_to(x + 1.16 * s, y + 0.55 * s, x + 1.30 * s, y + 1.20 * s, x + 1.10 * s, y + 1.58 * s)
        ctx.curve_to(x + 0.92 * s, y + 1.68 * s, x + 0.66 * s, y + 1.62 * s, x + 0.58 * s, y + 1.48 * s)
        ctx.curve_to(x + 0.52 * s, y + 1.20 * s, x + 0.50 * s, y + 0.95 * s, x + 0.40 * s, y + 0.80 * s)
        ctx.line_to(x - 0.40 * s, y + 0.80 * s)
        ctx.curve_to(x - 0.50 * s, y + 0.95 * s, x - 0.52 * s, y + 1.20 * s, x - 0.58 * s, y + 1.48 * s)
        ctx.curve_to(x - 0.66 * s, y + 1.62 * s, x - 0.92 * s, y + 1.68 * s, x - 1.10 * s, y + 1.58 * s)
        ctx.curve_to(x - 1.30 * s, y + 1.20 * s, x - 1.16 * s, y + 0.55 * s, x - 1.02 * s, y - 0.10 * s)
        ctx.close_path(); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        for sgn in (-1, 1):   # mèches (reflets)
            ctx.new_path(); ctx.move_to(x + sgn * 1.04 * s, y + 0.30 * s); ctx.curve_to(x + sgn * 1.14 * s, y + 0.80 * s, x + sgn * 1.16 * s, y + 1.10 * s, x + sgn * 1.00 * s, y + 1.45 * s)
            ctx.set_line_width(0.05 * s); rgba(ctx, WHITE, 0.22); ctx.stroke()
            ctx.new_path(); ctx.move_to(x + sgn * 0.72 * s, y + 0.95 * s); ctx.curve_to(x + sgn * 0.70 * s, y + 1.20 * s, x + sgn * 0.74 * s, y + 1.40 * s, x + sgn * 0.80 * s, y + 1.55 * s)
            ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 0.35); ctx.stroke()
    elif style == "puffs":   # deux macarons sur les côtés
        for sgn in (-1, 1):
            ctx.new_path(); ctx.arc(x + sgn * 0.88 * s, y - 0.62 * s, 0.32 * s, 0, 2 * math.pi); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in (-1, 1):   # oreilles
        circle(ctx, x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, skin_d, 1)
        ctx.new_path(); ctx.arc(x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, 0, 2 * math.pi); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        circle(ctx, x + sgn * 0.95 * s, y + 0.12 * s, 0.09 * s, mix(skin_d, (1.0, 0.45, 0.45), 0.4), 1)
    ctx.new_path(); ell(ctx, x, y + 0.05 * _ym * s, (1.0 - 0.03 * _ym) * s, (0.94 + 0.09 * _ym) * s)   # la mâchoire descend (bâillement)
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.3 * s, 0.1 * s, x, y, 1.05 * s)
    g.add_color_stop_rgb(0, *mix(skin, WHITE, 0.30)); g.add_color_stop_rgb(0.75, *skin); g.add_color_stop_rgb(1, *skin_d)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    # cheveux : frange
    ctx.new_path(); ctx.move_to(x - 0.99 * s, y - 0.02 * s)
    _fh = 1.27 if style == "long" else 0.95
    ctx.curve_to(x - 1.02 * s, y - _fh * s, x + 1.02 * s, y - _fh * s, x + 0.99 * s, y - 0.02 * s)
    xs = [0.92, 0.62, 0.30, -0.02, -0.34, -0.66, -0.92]
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        ctx.curve_to(x + xa * s, y - 0.30 * s, x + (xa * 0.6 + xb * 0.4) * s, y - 0.50 * s, x + xb * s, y - (0.30 if i < len(xs) - 2 else 0.05) * s)
    ctx.close_path(); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.35 * s, y - 0.62 * s, 0.22 * s, 0.07 * s, -0.3); rgba(ctx, WHITE, 0.25); ctx.fill()
    if goggles:   # lunettes de labo relevées sur le front
        ctx.new_path(); ctx.move_to(x - 0.98 * s, y - 0.45 * s); ctx.curve_to(x - 0.5 * s, y - 0.62 * s, x + 0.5 * s, y - 0.62 * s, x + 0.98 * s, y - 0.45 * s)
        ctx.set_line_width(0.10 * s); rgba(ctx, (0.25, 0.30, 0.45), 1); ctx.stroke()
        for sgn in (-1, 1):
            circle(ctx, x + sgn * 0.30 * s, y - 0.55 * s, 0.24 * s, LINE, 1); circle(ctx, x + sgn * 0.30 * s, y - 0.55 * s, 0.19 * s, (0.55, 0.92, 1.0), 1)
            circle(ctx, x + sgn * 0.30 * s - 0.06 * s, y - 0.61 * s, 0.05 * s, WHITE, 0.9)
    # yeux
    mode = {"joy": "joy", "shock": "shock"}.get(expr, "open")
    if expr == "flat": lid = max(lid, 0.48)
    if expr == "focus": look = (0.2, 0.8)
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.40 * s, y + 0.12 * s
        _eye2(ctx, ex, ey, s, mode, T, look, lid, skin, expr, sgn)
        if expr == "shock": a0, dy_ = 0.25, -0.30
        elif expr == "focus": a0, dy_ = 0.38, -0.16
        elif expr == "flat": a0, dy_ = 0.0, -0.17
        elif expr == "joy": a0, dy_ = -0.15, -0.30
        elif expr == "yawn": a0, dy_ = 0.10 + 0.14 * _ye, -0.22 - 0.15 * _ym   # sourcils qui montent
        elif expr == "hold": a0, dy_ = -0.28, -0.30   # sourcils inquiets (on lutte)
        else: a0, dy_ = 0.10, -0.22
        bx_, by_ = ex, ey + (dy_ - 0.20) * s
        ctx.save(); ctx.translate(bx_, by_); ctx.rotate(sgn * a0)
        ctx.new_path(); ctx.move_to(-0.12 * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s, 0.04 * s, -0.04 * s, 0.12 * s, 0.02 * s)
        ctx.set_line_width(0.05 * s); rgba(ctx, hair, 1); ctx.stroke(); ctx.restore()
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + (0.46 - 0.08 * _ym) * s, 0.15 * s, 0.085 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.75 if expr in ("joy", "hold") else 0.50); ctx.fill()
    # nez
    ctx.new_path(); ctx.arc(x, y + 0.36 * s, 0.06 * s, 0.1 * math.pi, 0.9 * math.pi); ctx.set_line_width(0.035 * s); rgba(ctx, skin_d, 1); ctx.stroke()
    _fl = 0.9 if expr == "hold" else _ym
    if _fl > 0.05:   # narines qui s'ouvrent
        for sgn in (-1, 1):
            ctx.new_path(); ell(ctx, x + sgn * 0.055 * s, y + 0.40 * s, (0.015 + 0.018 * _fl) * s, (0.010 + 0.012 * _fl) * s, sgn * 0.5); rgba(ctx, mix(skin_d, LINE, 0.55), 0.9 * clamp(_fl * 3)); ctx.fill()
    # bouche
    my = y + 0.58 * s
    if expr == "yawn": yawn_mouth(ctx, x, my, s, _ym, T)
    elif expr == "hold":   # joues gonflées, lèvres serrées qui tremblent
        for sgn in (-1, 1):
            ctx.new_path(); ell(ctx, x + sgn * 0.34 * s, my - 0.02 * s, 0.20 * s, 0.15 * s); rgba(ctx, mix(skin, WHITE, 0.35), 0.75); ctx.fill()
        ctx.new_path(); ctx.move_to(x - 0.17 * s, my)
        for i in range(1, 9): ctx.line_to(x - 0.17 * s + i * 0.0425 * s, my + 0.025 * s * math.sin(i * 1.7 + T * 30))
        ctx.set_line_width(0.075 * s); rgba(ctx, LIP, 1); ctx.stroke_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    elif expr == "shock":
        ctx.new_path(); ell(ctx, x, my + 0.04 * s, 0.15 * s, 0.19 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    elif expr in ("happy", "joy"):
        wq = 0.30 if expr == "joy" else 0.20; dq = 0.40 if expr == "joy" else 0.24
        ctx.new_path(); ctx.move_to(x - wq * s, my - 0.05 * s); ctx.curve_to(x - wq * 0.7 * s, my + dq * s, x + wq * 0.7 * s, my + dq * s, x + wq * s, my - 0.05 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        if expr == "joy":
            ctx.save(); ctx.new_path(); ctx.move_to(x - wq * s, my - 0.05 * s); ctx.curve_to(x - wq * 0.7 * s, my + dq * s, x + wq * 0.7 * s, my + dq * s, x + wq * s, my - 0.05 * s); ctx.close_path(); ctx.clip()
            ctx.rectangle(x - wq * s, my - 0.06 * s, 2 * wq * s, 0.07 * s); rgba(ctx, WHITE, 1); ctx.fill(); ctx.restore()
        ctx.new_path(); ell(ctx, x, my + (0.22 if expr == "joy" else 0.13) * s, 0.10 * s, 0.06 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    elif expr == "gross":   # bouche ondulée + langue tirée (dégoût)
        ctx.new_path(); ctx.move_to(x - 0.22 * s, my)
        for i in range(1, 9): ctx.line_to(x - 0.22 * s + i * 0.055 * s, my + (0.05 * s if i % 2 else -0.03 * s))
        ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x + 0.07 * s, my + 0.10 * s, 0.08 * s, 0.10 * s, 0.2); rgba(ctx, (1.0, 0.45, 0.55), 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
    elif expr == "sleep":
        ctx.new_path(); ell(ctx, x, my - 0.02 * s, 0.07 * s, 0.08 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill()
    elif expr == "flat":
        ctx.new_path(); ctx.move_to(x - 0.15 * s, my - 0.02 * s); ctx.line_to(x + 0.15 * s, my - 0.02 * s); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1); ctx.stroke()
    elif expr == "focus":   # concentration : petite langue au coin des lèvres
        ctx.new_path(); ctx.arc(x - 0.02 * s, my - 0.10 * s, 0.11 * s, 0.25 * math.pi, 0.75 * math.pi); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x + 0.09 * s, my + 0.01 * s, 0.065 * s, 0.075 * s, 0.4); rgba(ctx, (1.0, 0.45, 0.55), 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.08 * s, 0.12 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1); ctx.stroke()
    if expr in ("focus", "shock"):   # goutte de sueur
        dx_, dy_ = x + 0.82 * s, y - 0.35 * s
        ctx.new_path(); ctx.move_to(dx_, dy_ - 0.14 * s); ctx.curve_to(dx_ + 0.10 * s, dy_, dx_ + 0.08 * s, dy_ + 0.10 * s, dx_, dy_ + 0.10 * s)
        ctx.curve_to(dx_ - 0.08 * s, dy_ + 0.10 * s, dx_ - 0.10 * s, dy_, dx_, dy_ - 0.14 * s); rgba(ctx, (0.55, 0.85, 1.0), 0.95); ctx.fill()
    if expr == "joy":   # larmes de rire
        for sgn in (-1, 1):
            ph = (T * 2.2 + (0.5 if sgn > 0 else 0)) % 1
            dx_, dy_ = x + sgn * (0.66 + 0.25 * ph) * s, y + (0.05 + 0.35 * ph) * s
            ctx.new_path(); ell(ctx, dx_, dy_, 0.07 * s, 0.10 * s); rgba(ctx, (0.55, 0.85, 1.0), 0.95 * (1 - ph)); ctx.fill()
    if (expr == "yawn" and YAWN["tear"] > 0.02) or expr == "hold":   # petite larme au coin de l'œil (réflexe du bâillement)
        tr = 1.0 if expr == "hold" else YAWN["tear"]
        for sgn in (-1, 1):
            tx_, ty_ = x + sgn * 0.62 * s, y + (0.18 + 0.08 * tr) * s
            ctx.new_path(); ell(ctx, tx_, ty_, 0.045 * s * tr, 0.065 * s * tr); rgba(ctx, (0.62, 0.88, 1.0), 0.95); ctx.fill()
            circle(ctx, tx_ - 0.012 * s, ty_ - 0.02 * s, 0.014 * s * tr, WHITE, 0.9)
    ctx.restore()

def limb(ctx, pts, w, col):
    ctx.new_path(); ctx.move_to(*pts[0])
    if len(pts) == 3: ctx.curve_to(pts[1][0], pts[1][1], pts[1][0], pts[1][1], pts[2][0], pts[2][1])
    else: ctx.line_to(*pts[1])
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(w + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    ctx.set_line_width(w); rgba(ctx, col, 1); ctx.stroke()

def hand(ctx, x, y, r, skin=SKIN):
    circle(ctx, x, y, r * 1.12, LINE, 1); circle(ctx, x, y, r, skin, 1)

def tickle_hand(ctx, x, y, r, T, ang, skin=SKIN, wig=1.0, ph=0.0):
    """Main qui chatouille : paume + 4 doigts qui gigotent, tournés vers `ang`."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    tips = []
    for i in range(4):
        a = ang + (i - 1.5) * 0.42
        b = wig * 0.38 * math.sin(T * 26 + i * 1.7 + ph)
        L = r * (1.05 if i in (1, 2) else 0.88)
        mx, my = x + r * 0.80 * math.cos(a), y + r * 0.80 * math.sin(a)
        tips.append((mx, my, mx + L * math.cos(a + b), my + L * math.sin(a + b)))
    for (mx, my, tx, ty) in tips:
        ctx.new_path(); ctx.move_to(mx, my); ctx.line_to(tx, ty); ctx.set_line_width(r * 0.52 + 7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, r * 1.12, LINE, 1)
    for (mx, my, tx, ty) in tips:
        ctx.new_path(); ctx.move_to(mx, my); ctx.line_to(tx, ty); ctx.set_line_width(r * 0.52); rgba(ctx, skin, 1); ctx.stroke()
    circle(ctx, x, y, r, skin, 1)

def torso(ctx, x, y, s, shirt=SHIRT, shirt_d=SHIRT_D, bottom=None, coat=False):
    """Sweat à capuche (ou blouse) ; y = centre de la tête ; bottom = bas du corps (sinon buste court)."""
    t0 = y + 0.78 * s; t1 = bottom if bottom else y + 2.25 * s
    ctx.new_path(); ctx.move_to(x - 0.45 * s, t0)
    ctx.curve_to(x - 0.80 * s, t0 + 0.02 * s, x - 1.12 * s, t0 + 0.20 * s, x - 1.18 * s, t0 + 0.62 * s)
    ctx.line_to(x - 1.28 * s, t1); ctx.line_to(x + 1.28 * s, t1)
    ctx.line_to(x + 1.18 * s, t0 + 0.62 * s); ctx.curve_to(x + 1.12 * s, t0 + 0.20 * s, x + 0.80 * s, t0 + 0.02 * s, x + 0.45 * s, t0); ctx.close_path()
    g = cairo.LinearGradient(x - 1.3 * s, 0, x + 1.3 * s, 0); g.add_color_stop_rgb(0, *shirt_d); g.add_color_stop_rgb(0.5, *shirt); g.add_color_stop_rgb(1, *shirt_d)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    if coat:   # revers de la blouse + poche + stylo
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(x + sgn * 0.42 * s, t0); ctx.line_to(x + sgn * 0.08 * s, t0 + 0.75 * s); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 0.6); ctx.stroke()
        rrect(ctx, x + 0.30 * s, t0 + 0.75 * s, 0.38 * s, 0.30 * s, 0.05 * s); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 0.5); ctx.stroke()
        ctx.rectangle(x + 0.40 * s, t0 + 0.60 * s, 0.06 * s, 0.22 * s); rgba(ctx, CORAL, 1); ctx.fill()
    else:      # col de capuche + petite étoile
        ctx.new_path(); ell(ctx, x, t0 + 0.05 * s, 0.62 * s, 0.16 * s); rgba(ctx, shirt_d, 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 0.8); ctx.stroke()
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(x + sgn * 0.18 * s, t0 + 0.15 * s); ctx.line_to(x + sgn * 0.20 * s, t0 + 0.60 * s); ctx.set_line_width(0.035 * s); rgba(ctx, WHITE, 0.9); ctx.stroke()
        star_path(ctx, x, t0 + 0.85 * s, 0.20 * s); rgba(ctx, WHITE, 0.92); ctx.fill()

# ---------------------------------------------------------------- ép. 064 : couleurs propres
SKIN3, SKIN3_D, HAIR3 = (0.99, 0.80, 0.64), (0.90, 0.62, 0.48), (0.24, 0.15, 0.10)
SHIRT3, SHIRT3_D = (0.22, 0.58, 1.0), (0.10, 0.34, 0.82)      # t-shirt bleu (l'homme)
SHIRT4, SHIRT4_D = (0.55, 0.85, 0.20), (0.30, 0.60, 0.10)     # l'ami (vert)
PANTS, PANTS_D = (0.25, 0.28, 0.48), (0.13, 0.15, 0.30)
PEE, PEE_D = (1.0, 0.86, 0.22), (0.92, 0.62, 0.05)
WATER = (0.62, 0.90, 1.0)
PORC, PORC_D = (0.99, 0.99, 1.0), (0.76, 0.80, 0.90)
BLAD, BLAD_D = (1.0, 0.64, 0.62), (0.88, 0.38, 0.42)
PROST = (0.62, 0.42, 0.95)

# fonds vifs : un fond de couleur différente à chaque plan (rythme de la vidéo de référence)
PAL = {
    "sky": ((0.55, 0.90, 1.0), (0.10, 0.45, 0.95)), "sun": ((1.0, 0.93, 0.45), (1.0, 0.58, 0.10)),
    "pink": ((1.0, 0.70, 0.88), (0.86, 0.22, 0.60)), "mint": ((0.62, 1.0, 0.78), (0.08, 0.62, 0.48)),
    "lav": ((0.82, 0.70, 1.0), (0.40, 0.22, 0.86)), "peach": ((1.0, 0.80, 0.60), (1.0, 0.38, 0.30)),
    "cyan": ((0.55, 1.0, 1.0), (0.04, 0.58, 0.82)), "coral": ((1.0, 0.62, 0.55), (0.88, 0.14, 0.36)),
    "lime": ((0.88, 1.0, 0.50), (0.35, 0.75, 0.12)),
}
def pbg(ctx, T, name, cx=0.46, cy=0.42, rays=False):
    c0, c1 = PAL[name]; bg(ctx, T, c0, c1, cx, cy, rays)

def floor(ctx, y0, T, c1=(0.97, 0.98, 1.0), c2=(0.80, 0.88, 0.98)):
    """Carrelage en damier du sol (bande du bas)."""
    ctx.rectangle(0, y0, W, H - y0); rgba(ctx, c1, 1); ctx.fill()
    n = 7; tw = W / n
    for j in range(8):
        for i in range(n + 1):
            if (i + j) % 2: ctx.rectangle(i * tw, y0 + j * tw * 0.55, tw, tw * 0.55); rgba(ctx, c2, 1); ctx.fill()
    ctx.rectangle(0, y0 - 10 * U, W, 20 * U); rgba(ctx, LINE, 0.85); ctx.fill()


def big_counter(ctx, x, y, val, size, col, suffix="%", prefix="+"):
    poster_text(ctx, f"{prefix}{int(round(val))}{suffix}", x, y, size, col, W * 0.86)

def burst(ctx, x, y, r, T, col=YEL, col2=CORAL):
    star_path(ctx, x, y, r * (1.0 + 0.03 * math.sin(T * 20)), n=14, inner=0.72, rot=T * 0.4); rgba(ctx, col2, 1); ctx.fill()
    star_path(ctx, x, y, r * 0.86, n=14, inner=0.72, rot=T * 0.4 + 0.1); rgba(ctx, col, 1); ctx.fill()


def A(i): return _W[i][1] - 0.05            # début du i-ème mot (liste build/words.json), un peu avant

def sphere(ctx, x, y, r, c0, c1, lw=None):
    circle(ctx, x, y, r + (lw or 0.07 * r), LINE, 1)
    g = cairo.RadialGradient(x - 0.35 * r, y - 0.40 * r, 0.05 * r, x, y, r)
    g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.50)); g.add_color_stop_rgb(0.55, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

def _focus(fn, z, p, t=(0.46, 0.48), off=0.0):
    """Zoom z (de z[0] à z[1]) sur le point p (pixels), amené vers t (fractions de W, H) sans laisser de bord vide."""
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        tx = clamp(W * t[0], W - zz * (W - p[0]), zz * p[0]); ty = clamp(H * t[1], H - zz * (H - p[1]), zz * p[1])
        ctx.save(); ctx.translate(tx, ty); ctx.scale(zz, zz); ctx.translate(-p[0], -p[1])
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

def tick_mark(ctx, x, y, r, a=1.0):
    draw_emoji(ctx, "check", x, y, r, a)

def halo(ctx, x, y, r, T):
    ctx.new_path(); ell(ctx, x, y + 0.05 * r * math.sin(T * 3), r, 0.28 * r); ctx.set_line_width(0.16 * r); rgba(ctx, GOLD, 1); ctx.stroke()
    glow(ctx, x, y, r * 1.6, YEL, 0.35)


# ================================================================ ép. 071 : le BÂILLEMENT réaliste
YAWN = {"m": 0.0, "e": 0.0, "tear": 0.0, "arm": 0.0}
THROAT, THROAT_D = (0.66, 0.14, 0.22), (0.18, 0.02, 0.05)
LIP = (0.84, 0.34, 0.40)
TONGUE, TONGUE_D = (1.0, 0.52, 0.62), (0.86, 0.30, 0.42)
def _sm(x): x = clamp(x); return x * x * (3 - 2 * x)

def yv(u, D=2.6):
    """Bâillement réaliste, u = temps depuis son début, D = durée → (bouche, yeux, larme, bras), chacun de 0 à 1.
    Inspiration lente (la bouche s'ouvre de plus en plus, les paupières tombent puis se plissent fort), sommet tenu avec un léger
    tremblement de la mâchoire, expiration rapide (la bouche se referme), puis les yeux se rouvrent ; une larme vient au sommet ;
    les bras s'étirent pendant l'inspiration et redescendent lentement."""
    p = u / D
    if p <= 0 or p >= 1.25: return 0.0, 0.0, 0.0, 0.0
    if p < 0.42: m = _sm(p / 0.42) ** 1.25
    elif p < 0.68: m = 1.0 + 0.025 * math.sin(u * 31)
    elif p < 0.84: m = 1.0 - _sm((p - 0.68) / 0.16)
    else: m = 0.0
    e = _sm((p - 0.10) / 0.30) if p < 0.84 else 1.0 - _sm((p - 0.84) / 0.12)
    tear = _sm((p - 0.50) / 0.20) * (1.0 - _sm((p - 1.0) / 0.22))
    arm = _sm((p - 0.06) / 0.36) * (1.0 - _sm((p - 0.76) / 0.32))
    return clamp(m, 0.0, 1.03), clamp(e), tear, arm

def squeeze_eye(ctx, ex, ey, s, sgn, e):
    """Œil fermé et plissé (sommet du bâillement) : paupière en arc écrasé, cils, plis de la peau au coin externe."""
    k = clamp((e - 0.55) / 0.45)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    hb = (0.05 + 0.05 * k) * s
    ctx.new_path(); ctx.move_to(ex - 0.18 * s, ey + 0.03 * s)
    ctx.curve_to(ex - 0.07 * s, ey - hb, ex + 0.07 * s, ey - hb, ex + 0.18 * s, ey + 0.03 * s)
    ctx.set_line_width(0.085 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for i in (-1, 0, 1):   # cils
        bx = ex + i * 0.09 * s; by = ey + 0.0 * s - (0.025 if i == 0 else 0.0) * s
        ctx.new_path(); ctx.move_to(bx, by); ctx.line_to(bx + i * 0.03 * s, by + 0.06 * s); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 0.9); ctx.stroke()
    for an in (-0.55, 0.0, 0.55):   # plis au coin externe (on serre les yeux)
        x0, y0 = ex + sgn * 0.23 * s, ey + 0.02 * s + an * 0.08 * s
        L = (0.06 + 0.07 * k) * s
        ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + sgn * L * math.cos(an), y0 + L * math.sin(an))
        ctx.set_line_width(0.034 * s); rgba(ctx, LINE, 0.85 * k); ctx.stroke()
    ctx.new_path(); ctx.arc(ex, ey + 0.17 * s, 0.12 * s, 1.18 * math.pi, 1.82 * math.pi); ctx.set_line_width(0.025 * s); rgba(ctx, LINE, 0.35 * k); ctx.stroke()

def yawn_mouth(ctx, x, my, s, m, T, wf=1.0):
    """Bouche grande ouverte : gorge sombre, voile du palais et luette, dents du haut, langue reculée, lèvres tendues."""
    if m < 0.05:
        ctx.new_path(); ctx.arc(x, my - 0.06 * s, 0.10 * s, 0.25 * math.pi, 0.75 * math.pi); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1); ctx.stroke(); return
    w, h = (0.12 + 0.15 * m) * s * wf, (0.05 + 0.40 * m) * s
    cy = my + 0.17 * m * s
    def path():
        ctx.new_path(); ell(ctx, x, cy, w, h)
    path(); g = cairo.RadialGradient(x, cy + 0.20 * h, 0.05 * h, x, cy, h * 1.05)
    g.add_color_stop_rgb(0, *THROAT_D); g.add_color_stop_rgb(0.60, *mix(THROAT_D, THROAT, 0.55)); g.add_color_stop_rgb(1, *THROAT)
    ctx.set_source(g); ctx.fill()
    ctx.save(); path(); ctx.clip()
    if m > 0.35:   # voile du palais + luette, au fond de la gorge
        a_ = clamp((m - 0.35) / 0.30)
        ctx.new_path(); ctx.arc(x, cy - 0.05 * h, w * 0.60, math.pi * 1.05, math.pi * 1.95); ctx.set_line_width(0.05 * s); rgba(ctx, (0.92, 0.42, 0.50), 0.85 * a_); ctx.stroke()
        ctx.new_path(); ell(ctx, x, cy - 0.30 * h + 0.012 * s * math.sin(T * 9), 0.032 * s, 0.07 * s * a_); rgba(ctx, (0.96, 0.46, 0.54), a_); ctx.fill()
    ctx.rectangle(x - w, cy - h, 2 * w, (0.05 + 0.02 * m) * s); rgba(ctx, WHITE, 1); ctx.fill()   # dents du haut
    for i in range(-3, 4):
        ctx.rectangle(x + i * 0.055 * s - 1.5 * U, cy - h, 3 * U, (0.05 + 0.02 * m) * s); rgba(ctx, (0.75, 0.78, 0.85), 0.6); ctx.fill()
    ctx.new_path(); ell(ctx, x, cy + h * 0.82, w * 0.80, h * 0.42)   # langue
    gt = cairo.LinearGradient(0, cy + h * 0.4, 0, cy + h); gt.add_color_stop_rgb(0, *mix(TONGUE, WHITE, 0.15)); gt.add_color_stop_rgb(1, *TONGUE_D)
    ctx.set_source(gt); ctx.fill()
    ctx.new_path(); ctx.move_to(x, cy + h * 0.50); ctx.line_to(x, cy + h * 0.80); ctx.set_line_width(0.02 * s); rgba(ctx, TONGUE_D, 0.8); ctx.stroke()
    ctx.restore()
    path(); ctx.set_line_width(0.075 * s); rgba(ctx, LIP, 1); ctx.stroke_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()

# ---------------------------------------------------------------- les humains (qui bâillent, s'étirent…)
SHIRT5, SHIRT5_D = (1.0, 0.45, 0.70), (0.84, 0.22, 0.50)      # maman (rose)
SHIRT6, SHIRT6_D = (0.62, 0.44, 1.0), (0.40, 0.22, 0.82)      # papa (violet)
SHIRT7, SHIRT7_D = (0.58, 0.64, 0.78), (0.36, 0.42, 0.56)     # l'inconnu (gris)
HAIR4 = (0.62, 0.36, 0.16)
HANDS = {}
WHO = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
       3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "short"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short"),
       6: (SKIN3, SKIN3_D, HAIR4, SHIRT5, SHIRT5_D, "bun"), 7: (SKIN, SKIN_D, HAIR2, SHIRT6, SHIRT6_D, "short"),
       8: (SKIN2, SKIN2_D, (0.30, 0.30, 0.34), SHIRT7, SHIRT7_D, "short"),
       9: (SKIN3, SKIN3_D, (0.40, 0.22, 0.12), SHIRT5, SHIRT5_D, "long")}

def person(ctx, x, y, s, T, who=1, expr="smile", yawn=None, arms="down", look=(0, 0), coat=False, goggles=False, bottom=None, tilt=0.0):
    """Personnage ; yawn = (t0, D) → bâillement réaliste (bouche, yeux, larme) + bras qui s'étirent au-dessus de la tête."""
    sk, skd, hr, sh, shd, st = WHO[who]
    if coat: sh, shd = COAT, COAT_D
    arm = 0.0
    if isinstance(yawn, dict):   # bâillement piloté image par image (ralenti de la v2)
        m, e, tr, arm = yawn["m"], yawn["e"], yawn["tear"], yawn["arm"]
        YAWN.update(m=m, e=e, tear=tr, arm=arm)
        if m > 0.005 or e > 0.005 or tr > 0.005: expr = "yawn"
    elif yawn is not None:
        m, e, tr, arm = yv(T - yawn[0], yawn[1] if len(yawn) > 1 else 2.6)
        YAWN.update(m=m, e=e, tear=tr, arm=arm)
        if m > 0.005 or e > 0.005 or tr > 0.005: expr = "yawn"
    torso(ctx, x, y, s, sh, shd, bottom, coat)
    for sgn in (-1, 1):
        sh_ = (x + sgn * 1.00 * s, y + 1.25 * s)
        if arms == "phone":
            hd = (x + sgn * 0.34 * s, y + 1.82 * s); el = (x + sgn * 1.42 * s, y + 2.18 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS[sgn] = hd; continue
        if arms == "hold":   # ép. 072 : main droite (à l'écran) qui tient le verre près du visage, main gauche qui tient la brosse à dents levée
            if sgn > 0: hd = (x + 1.10 * s, y + 1.32 * s); el = (x + 1.70 * s, y + 2.30 * s)
            else: hd = (x - 1.05 * s, y + 1.38 * s); el = (x - 1.62 * s, y + 2.35 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS[sgn] = hd; continue
        if arms == "brush":  # ép. 072 : on se brosse les dents (la main gauche va et vient devant la bouche)
            if sgn < 0: hd = (x - 0.34 * s + 0.10 * s * math.sin(T * 24), y + 1.04 * s); el = (x - 1.50 * s, y + 2.05 * s)
            else: hd = (x + 1.32 * s, y + 2.45 * s); el = (x + 1.38 * s, y + 1.95 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS[sgn] = hd
            if sgn > 0: hand(ctx, hd[0], hd[1], 0.19 * s, sk)
            continue
        if arms == "show" and sgn > 0:    # ép. 073 : main droite (à l'écran) levée près de la tête (tient la brosse à cheveux)
            hd = (x + 1.32 * s, y + 0.52 * s); el = (x + 1.85 * s, y + 1.78 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS[sgn] = hd; continue
        if arms == "point" and sgn > 0:   # montre le spectateur du doigt
            hd = (x + 1.05 * s, y + 1.55 * s); el = (x + 1.55 * s, y + 2.05 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh)
            ctx.new_path(); ctx.move_to(hd[0], hd[1]); ctx.line_to(hd[0] - 0.05 * s, hd[1] - 0.34 * s); ctx.set_line_width(0.13 * s + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.13 * s); rgba(ctx, sk, 1); ctx.stroke()
            hand(ctx, hd[0], hd[1], 0.20 * s, sk); continue
        if arms == "bulb" and sgn > 0:   # l'index levé (« une théorie »)
            hd = (x + 1.45 * s, y + 0.05 * s); el = (x + 1.75 * s, y + 1.10 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh)
            ctx.new_path(); ctx.move_to(hd[0], hd[1]); ctx.line_to(hd[0], hd[1] - 0.34 * s); ctx.set_line_width(0.13 * s + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.13 * s); rgba(ctx, sk, 1); ctx.stroke()
            hand(ctx, hd[0], hd[1], 0.20 * s, sk); continue
        a_ = _sm(arm)   # bras le long du corps → levés en V au-dessus de la tête (étirement)
        el = (lerp(x + sgn * 1.38 * s, x + sgn * 1.55 * s, a_), lerp(y + 1.95 * s, y + 0.30 * s, a_))
        hd = (lerp(x + sgn * 1.32 * s, x + sgn * 1.05 * s, a_), lerp(y + 2.45 * s, y - 1.20 * s, a_))
        limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
    m_ = YAWN["m"] if expr == "yawn" else 0.0
    jx = 0.012 * s * math.sin(T * 47) if expr == "hold" else 0.0   # il tremble en se retenant
    head(ctx, x + jx, y - 0.06 * s * m_, s, T, expr, look, 0.0, hr, sk, skd, st, goggles, tilt)

def emo_pop(ctx, name, x, y, h, T, t0, a=1.0):
    """Émoji qui apparaît en « pop » à t0 et flotte doucement."""
    k = pk(T, t0, 0.25)
    if k <= 0: return
    sc_ = 0.5 + 0.5 * k + 0.15 * math.sin(math.pi * k)
    draw_emoji(ctx, name, x, y + 8 * U * math.sin(T * 3), h * sc_, a * clamp(k * 2))

# ================================================================ les plans de la v2 (un nouveau plan toutes les ~1 à 2 s)
_TAG = [False]
SIMPL = "Simplified illustration"
def zoom(ctx, x, y, z):
    ctx.translate(x, y); ctx.scale(z, z); ctx.translate(-x, -y)

def _kf(T, keys):
    """Courbe par images clés [(t, valeur), …], transitions adoucies."""
    if T <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if T < t1: return lerp(v0, v1, _sm((T - t0) / max(t1 - t0, 1e-3)))
    return keys[-1][1]


def dot(ctx, x, y, r, col, a=1.0):
    if r <= 0 or a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); rgba(ctx, col, a); ctx.fill()

def bubble(ctx, x, y, r, a=1.0):
    """Bulle de mousse : blanche, liseré bleu clair, reflet."""
    if r < 1 or a <= 0: return
    dot(ctx, x, y, r * 1.12, FOAMR, a)
    dot(ctx, x, y, r, (0.97, 0.99, 1.0), a)
    ctx.new_path(); ctx.arc(x, y, 0.70 * r, 0.10 * math.pi, 0.60 * math.pi); ctx.set_line_width(0.10 * r); rgba(ctx, FOAMR, 0.75 * a); ctx.stroke()
    dot(ctx, x - 0.33 * r, y - 0.35 * r, 0.22 * r, WHITE, a)

_rf = _rnd.Random(72)
FOAMPTS = [(_rf.uniform(-1, 1), _rf.uniform(-1, 1), _rf.uniform(0.45, 1.0), _rf.random() * 6.28) for _ in range(60)]
FOAMPTS = [(fx * 0.75, fy * 0.75, fr, ph) if fx * fx + fy * fy > 1 else (fx, fy, fr, ph) for fx, fy, fr, ph in FOAMPTS]
def foam_cluster(ctx, x, y, rx, ry, r, T, n=12, a=1.0, off=0, grow=1.0):
    """Amas de mousse : un contour sombre commun, puis les bulles."""
    if a <= 0 or grow <= 0: return
    pts = []
    for i in range(n):
        fx, fy, fr, ph = FOAMPTS[(i + off) % len(FOAMPTS)]
        rr = r * fr * (1 + 0.06 * math.sin(T * 4 + ph)) * clamp(grow * 1.6 - i / n * 0.6)
        pts.append((x + fx * rx * min(1.0, grow) + 0.05 * r * math.sin(T * 3 + ph), y + fy * ry * min(1.0, grow) + 0.05 * r * math.cos(T * 2.6 + ph), rr))
    ctx.push_group()
    for (px, py, rr) in pts: dot(ctx, px, py, rr * 1.12 + 6 * U, LINE, 1)
    for (px, py, rr) in pts: bubble(ctx, px, py, rr, 1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def float_bubbles(ctx, x, y, w, h, T, n=10, a=1.0, r=26, sp=0.45):
    """Bulles qui montent en se balançant."""
    for i in range(n):
        fx, fy, fr, ph = FOAMPTS[(i + 20) % len(FOAMPTS)]
        u = (T * sp + (fy + 1) / 2) % 1.0
        bubble(ctx, x + fx * w + 22 * U * math.sin(T * 2.2 + ph), y - u * h, r * U * (0.5 + fr), a * min(1.0, (1 - u) * 2.5) * min(1.0, u * 6))

def face(ctx, x, y, r, T, mood="happy", look=(0, 0), skin=WHITE, ph=0.0):
    """Visage mignon aux grands yeux (yeux à x ± 0,30 r ; bouche vers y + 0,30 r)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    es = 0.95 * r
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.30 * r, y
        if mood in ("sing", "joy"): eye(ctx, ex, ey, es, "joy", T)
        elif mood == "sleep":
            ctx.new_path(); ctx.arc(ex, ey - 0.04 * r, 0.14 * r, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.06 * r); rgba(ctx, LINE, 1); ctx.stroke()
        elif mood == "gross":
            ctx.new_path(); ctx.move_to(ex + sgn * 0.13 * r, ey - 0.12 * r); ctx.line_to(ex - sgn * 0.11 * r, ey); ctx.line_to(ex + sgn * 0.13 * r, ey + 0.12 * r)
            ctx.set_line_width(0.065 * r); rgba(ctx, LINE, 1); ctx.stroke()
        elif mood in ("shock", "busted", "shout"): eye(ctx, ex, ey, es, "shock", T, look)
        else: eye(ctx, ex, ey, es, "open", T + ph, look, 0.0, skin)
        rot, dy = None, -0.36
        if mood == "sly": rot, dy = (0.32, -0.30) if sgn < 0 else (-0.22, -0.42)
        elif mood == "shout": rot, dy = -sgn * 0.45, -0.32          # en colère
        elif mood in ("busted", "shock"): rot, dy = sgn * 0.30, -0.42  # inquiet
        elif mood == "innocent": rot, dy = sgn * 0.18, -0.38
        if rot is not None:
            ctx.save(); ctx.translate(ex, ey + dy * r); ctx.rotate(rot)
            ctx.new_path(); ctx.move_to(-0.12 * r, 0.02 * r); ctx.curve_to(-0.04 * r, -0.04 * r, 0.04 * r, -0.04 * r, 0.12 * r, 0.02 * r)
            ctx.set_line_width(0.055 * r); rgba(ctx, LINE, 1); ctx.stroke(); ctx.restore()
        ctx.new_path(); ell(ctx, x + sgn * 0.52 * r, y + 0.22 * r, 0.12 * r, 0.07 * r); rgba(ctx, (1.0, 0.40, 0.50), 0.55); ctx.fill()   # joues
    my = y + 0.30 * r; lw = 0.045 * r
    def outline(): ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    if mood == "sly":   # sourire en coin
        def mp():
            ctx.new_path(); ctx.move_to(x - 0.22 * r, my - 0.04 * r)
            ctx.curve_to(x - 0.10 * r, my + 0.18 * r, x + 0.18 * r, my + 0.16 * r, x + 0.28 * r, my - 0.11 * r)
            ctx.curve_to(x + 0.10 * r, my + 0.01 * r, x - 0.08 * r, my + 0.01 * r, x - 0.22 * r, my - 0.04 * r); ctx.close_path()
        mp(); rgba(ctx, MOUTH_R, 1); ctx.fill()
        ctx.save(); mp(); ctx.clip(); ctx.rectangle(x - 0.3 * r, my - 0.15 * r, 0.6 * r, 0.18 * r); rgba(ctx, WHITE, 1); ctx.fill(); ctx.restore()
        mp(); outline()
    elif mood in ("happy", "joy"):
        ctx.new_path(); ctx.move_to(x - 0.17 * r, my - 0.03 * r); ctx.curve_to(x - 0.12 * r, my + 0.22 * r, x + 0.12 * r, my + 0.22 * r, x + 0.17 * r, my - 0.03 * r); ctx.close_path()
        rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); outline()
        ctx.new_path(); ell(ctx, x, my + 0.10 * r, 0.08 * r, 0.045 * r); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    elif mood == "sing":
        ctx.new_path(); ell(ctx, x, my + 0.04 * r, 0.10 * r, 0.13 * r * (0.75 + 0.25 * math.sin(T * 10 + ph))); rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); outline()
    elif mood == "innocent":
        ctx.new_path(); ctx.arc(x, my - 0.08 * r, 0.12 * r, 0.2 * math.pi, 0.8 * math.pi); outline()
    elif mood == "sleep":
        ctx.new_path(); ctx.move_to(x - 0.08 * r, my); ctx.line_to(x + 0.08 * r, my); outline()
    elif mood in ("shock", "busted"):
        ctx.new_path(); ell(ctx, x, my + 0.03 * r, 0.07 * r, 0.09 * r); rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); outline()
    elif mood == "shout":
        ctx.new_path(); ell(ctx, x, my + 0.07 * r, 0.18 * r * (1 + 0.06 * math.sin(T * 30 + ph)), 0.16 * r); rgba(ctx, MOUTH_R, 1); ctx.fill()
        ctx.save(); ctx.new_path(); ell(ctx, x, my + 0.07 * r, 0.18 * r, 0.16 * r); ctx.clip()
        ctx.rectangle(x - 0.2 * r, my - 0.10 * r, 0.4 * r, 0.06 * r); rgba(ctx, WHITE, 1); ctx.fill()
        ctx.new_path(); ell(ctx, x, my + 0.20 * r, 0.11 * r, 0.06 * r); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill(); ctx.restore()
        ctx.new_path(); ell(ctx, x, my + 0.07 * r, 0.18 * r * (1 + 0.06 * math.sin(T * 30 + ph)), 0.16 * r); outline()
    elif mood == "gross":
        ctx.new_path(); ctx.move_to(x - 0.20 * r, my)
        for i in range(1, 9): ctx.line_to(x - 0.20 * r + i * 0.05 * r, my + (0.04 * r if i % 2 else -0.03 * r))
        outline()
        ctx.new_path(); ell(ctx, x + 0.06 * r, my + 0.09 * r, 0.07 * r, 0.09 * r, 0.2); rgba(ctx, (1.0, 0.45, 0.55), 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * r); rgba(ctx, LINE, 1); ctx.stroke()
    if mood == "busted":   # goutte de sueur
        dx_, dy_ = x + 0.62 * r, y - 0.30 * r
        ctx.new_path(); ctx.move_to(dx_, dy_ - 0.14 * r); ctx.curve_to(dx_ + 0.10 * r, dy_, dx_ + 0.08 * r, dy_ + 0.10 * r, dx_, dy_ + 0.10 * r)
        ctx.curve_to(dx_ - 0.08 * r, dy_ + 0.10 * r, dx_ - 0.10 * r, dy_, dx_, dy_ - 0.14 * r); rgba(ctx, (0.55, 0.85, 1.0), 0.95); ctx.fill_preserve(); ctx.set_line_width(0.02 * r); rgba(ctx, LINE, 0.8); ctx.stroke()


MOUTH_R = (0.45, 0.08, 0.12)
FOAMR = (0.55, 0.85, 1.0)

# ================================================================ ép. 073 : les cheveux, le cuir chevelu et le minuteur caché
HAIRC, HAIRC_D, HAIRC_L = (0.42, 0.24, 0.13), (0.24, 0.12, 0.06), (0.72, 0.48, 0.30)
SCALP, DERM, DERM_D = (1.0, 0.82, 0.72), (1.0, 0.70, 0.68), (0.90, 0.46, 0.52)
BULB, BULB_D = (1.0, 0.58, 0.66), (0.86, 0.30, 0.44)     # bulbe vivant (rose)
CLUB, CLUB_D = (1.0, 0.97, 0.90), (0.82, 0.76, 0.64)     # bulbe au repos (« massue » blanche)
SAND, SAND_D = (1.0, 0.84, 0.30), (0.92, 0.60, 0.10)
GLASS = (0.80, 0.95, 1.0)
WOOD, WOOD_D = (0.86, 0.55, 0.28), (0.60, 0.32, 0.14)
RED = (1.0, 0.22, 0.28)

def strand(ctx, pts, w, a=1.0, col=HAIRC):
    """Mèche épaisse (courbe de Bézier à 4 points) : contour, couleur, reflet."""
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    def p():
        ctx.new_path(); ctx.move_to(*pts[0]); ctx.curve_to(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1])
    p(); ctx.set_line_width(w + min(7 * U, 0.7 * w)); rgba(ctx, LINE, a); ctx.stroke()
    p(); ctx.set_line_width(w); rgba(ctx, col, a); ctx.stroke()
    p(); ctx.set_line_width(w * 0.26); rgba(ctx, HAIRC_L, 0.75 * a); ctx.stroke()

def loose_hair(ctx, x, y, L, ang, w, a=1.0):
    """Cheveu tombé (petite vague en S), centré en (x, y), orienté selon ang."""
    c, s_ = math.cos(ang), math.sin(ang)
    def P(u, v): return (x + u * c - v * s_, y + u * s_ + v * c)
    strand(ctx, [P(-L / 2, 0), P(-L / 6, L * 0.22), P(L / 6, -L * 0.22), P(L / 2, 0)], w, a)

_rh = _rnd.Random(73)
RAIN = [(_rh.random(), _rh.random(), _rh.uniform(0.7, 1.25), _rh.random() * 6.28, _rh.uniform(0.6, 1.1)) for _ in range(26)]
def hair_rain(ctx, T, a=1.0, n=16, sp=0.30, w=7):
    """Pluie de cheveux qui tombent en tournoyant."""
    for i, (fx, fy, fl, ph, v) in enumerate(RAIN[:n]):
        u = (T * sp * v + fy) % 1.0
        xx = W * (0.04 + 0.92 * fx) + 34 * U * math.sin(T * 2.0 + ph)
        yy = lerp(-0.08 * H, 1.06 * H, u)
        loose_hair(ctx, xx, yy, H * 0.085 * fl, ph + T * 1.2 * (1 if i % 2 else -1), w * U, a)

def shed(ctx, x, y, s, T, n=6, a=1.0, sp=0.9):
    """Cheveux qui se détachent de la chevelure (côtés de la tête) et tombent en tournoyant, devant le personnage."""
    for i in range(n):
        u = (T * sp + i / n) % 1.0
        sg = -1 if i % 2 else 1
        x0 = x + sg * (1.02 + 0.10 * ((i * 7) % 3)) * s; y0 = y + (-0.45 + 0.30 * ((i * 5) % 4)) * s
        xx = x0 + sg * 0.55 * s * u + 0.08 * s * math.sin(T * 3 + i); yy = y0 + 2.2 * s * u * u + 0.4 * s * u
        loose_hair(ctx, xx, yy, 0.55 * s, sg * (1.2 + 2.0 * u) + i, 7 * U, a * clamp(4 * u) * clamp(4 * (1 - u)))

# ---- la brosse à cheveux (pleine de cheveux)
_rb = _rnd.Random(31)
TANGLE = [(_rb.uniform(-0.8, 0.8), _rb.uniform(-0.5, 0.5), _rb.uniform(0, 6.28), _rb.uniform(0.6, 1.0)) for _ in range(9)]
DANGLE = [(-0.45, 0.9), (-0.05, 1.25), (0.35, 1.0), (0.62, 0.7)]
def hairbrush(ctx, x0, y0, x1, y1, w, T, hair=1.0):
    """Brosse plate du bout du manche (x0, y0) à la tête (x1, y1) ; hair = quantité de cheveux pris dedans (0..1)."""
    L = math.hypot(x1 - x0, y1 - y0); an = math.atan2(y1 - y0, x1 - x0)
    hx, hr, hw = 0.70 * L, 0.36 * L, 1.55 * w      # centre de la tête (le long du manche), demi-longueur, demi-largeur
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(an)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(hx - hr * 0.8, 0); ctx.set_line_width(w + 9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    g = cairo.LinearGradient(0, -w / 2, 0, w / 2); g.add_color_stop_rgb(0, 0.45, 0.95, 0.90); g.add_color_stop_rgb(0.5, 0.10, 0.75, 0.72); g.add_color_stop_rgb(1, 0.02, 0.48, 0.52)
    ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(hx - hr * 0.8, 0); ctx.set_line_width(w); ctx.set_source(g); ctx.stroke()
    ctx.new_path(); ell(ctx, hx, 0, hr, hw); ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, hx, 0, hr * 0.86, hw * 0.80); rgba(ctx, (0.18, 0.20, 0.30), 1); ctx.fill()     # coussin noir
    for i in range(-4, 5):        # picots à boule
        for j in range(-2, 3):
            px_, py_ = hx + i * hr * 0.19, j * hw * 0.30
            if (px_ - hx) ** 2 / (hr * 0.80) ** 2 + py_ ** 2 / (hw * 0.72) ** 2 > 1: continue
            dot(ctx, px_, py_, 0.11 * w, (0.92, 0.94, 1.0)); dot(ctx, px_ - 0.03 * w, py_ - 0.03 * w, 0.04 * w, WHITE)
    ctx.new_path(); ctx.move_to(0.06 * L, -0.25 * w); ctx.line_to(hx - hr * 0.9, -0.25 * w); ctx.set_line_width(0.18 * w); rgba(ctx, WHITE, 0.5); ctx.stroke()
    n = int(round(len(TANGLE) * clamp(hair)))
    for k in range(n):       # cheveux emmêlés sur les picots
        fx, fy, ph, fl = TANGLE[k]
        cx_, cy_ = hx + fx * hr * 0.75, fy * hw
        loose_hair(ctx, cx_, cy_, hr * 0.95 * fl, ph + 0.15 * math.sin(T * 2 + k), 0.16 * w)
    ctx.restore()
    hcx, hcy = x0 + math.cos(an) * hx, y0 + math.sin(an) * hx
    for k, (fx, fl) in enumerate(DANGLE[:int(round(len(DANGLE) * clamp(hair)))]):   # mèches qui pendent (vers le bas)
        sx_ = hcx + fx * hr * math.cos(an) * 0.8; sy_ = hcy + fx * hr * math.sin(an) * 0.8 + hw * 0.5
        sw = 0.10 * L * math.sin(T * 2.4 + k * 1.3)
        Lh = 0.42 * L * fl
        strand(ctx, [(sx_, sy_), (sx_ + 0.10 * L, sy_ + Lh * 0.35), (sx_ - 0.08 * L + sw, sy_ + Lh * 0.7), (sx_ + sw, sy_ + Lh)], 0.15 * w)

def woman(ctx, x, y, s, T, expr="shock", brush=True, hair=1.0, look=(0, 0), arms=None, bottom=H):
    """La jeune femme aux longs cheveux ; brush : elle montre sa brosse pleine de cheveux (main droite à l'écran)."""
    person(ctx, x, y, s, T, 9, expr, arms=arms or ("show" if brush else "down"), look=look, bottom=bottom)
    if brush and (arms or "show") == "show":
        hx, hy = HANDS[1]
        hairbrush(ctx, hx + 0.05 * s, hy + 0.30 * s, hx + 0.30 * s, hy - 1.55 * s, 0.17 * s, T, hair)
        hand(ctx, hx, hy, 0.19 * s, SKIN3)

# ---- le calendrier mural (les pages s'envolent)
def cal_page(ctx, x, y, w, big, sub, col, a=1.0, back=False):
    h = 1.12 * w
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 0.07 * w); ctx.set_line_width(12 * U); rgba(ctx, LINE, a); ctx.stroke_preserve()
    rgba(ctx, (0.90, 0.92, 0.97) if back else WHITE, a); ctx.fill()
    if back: return
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 0.07 * w); ctx.clip()
    ctx.rectangle(x - w / 2, y - h / 2, w, 0.27 * h); rgba(ctx, col, a); ctx.fill()
    ctx.restore()
    ctx.push_group()
    text(ctx, sub, x, y - h / 2 + 0.145 * h, 0.13 * w, WHITE, 1.0)
    poster_text(ctx, big, x, y + 0.14 * h, 0.40 * w, col, 0.86 * w)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def calendar(ctx, x, y, w, T, pages, t0, dt=0.17, dur=0.24, a=1.0):
    """pages = [(gros texte, petit texte, couleur)…] ; la page i s'envole à t0 + i × dt ; la dernière reste."""
    h = 1.12 * w; n = len(pages)
    k = sum(1 for i in range(n - 1) if T >= t0 + i * dt)      # pages déjà arrachées (ou en train)
    base = pages[min(k, n - 1)]
    cal_page(ctx, x, y, w, *base, a=a)
    for sgn in (-1, 1):   # anneaux
        dot(ctx, x + sgn * 0.26 * w, y - h / 2 + 0.02 * h, 0.05 * w, LINE, a)
        ctx.new_path(); ctx.arc(x + sgn * 0.26 * w, y - h / 2 - 0.01 * h, 0.06 * w, math.pi, 2 * math.pi); ctx.set_line_width(0.035 * w); rgba(ctx, (0.75, 0.78, 0.86), a); ctx.stroke()
    if k > 0:
        i = k - 1; p = clamp((T - t0 - i * dt) / dur)
        if p < 1:
            sy = math.cos(math.pi * p)
            ctx.save(); ctx.translate(x, y - h / 2 - p * 0.35 * h); ctx.rotate(-0.25 * p); ctx.scale(1, max(abs(sy), 0.02) * (1 if sy >= 0 else -1)); ctx.translate(-x, -(y - h / 2))
            cal_page(ctx, x, y, w, *pages[i], a=a * (1 - 0.5 * p), back=sy < 0)
            ctx.restore()

CAL_PAGES = [("TODAY", "STRESS", CORAL), ("+1", "MONTH", PURPLE), ("+2", "MONTHS", (0.10, 0.55, 1.0)), ("+3", "MONTHS", RED)]

# ---- le sablier (le minuteur caché)
def hourglass(ctx, x, y, s, T, k=0.5, mood="happy", a=1.0, look=(0, 0)):
    """Sablier aux grands yeux ; (x, y) = centre, s = demi-hauteur ; k = part du sable déjà tombée (0..1)."""
    if a <= 0: return
    ctx.push_group()
    bw = 0.60 * s
    for sx in (-1, 1):   # montants
        ctx.new_path(); rrect(ctx, x + sx * 0.74 * s - 0.045 * s, y - 0.95 * s, 0.09 * s, 1.90 * s, 0.04 * s); rgba(ctx, WOOD_D, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    def gp():
        ctx.new_path(); ctx.move_to(x - bw, y - 0.90 * s); ctx.line_to(x + bw, y - 0.90 * s)
        ctx.curve_to(x + bw, y - 0.30 * s, x + 0.07 * s, y - 0.18 * s, x + 0.07 * s, y)
        ctx.curve_to(x + 0.07 * s, y + 0.18 * s, x + bw, y + 0.30 * s, x + bw, y + 0.90 * s)
        ctx.line_to(x - bw, y + 0.90 * s)
        ctx.curve_to(x - bw, y + 0.30 * s, x - 0.07 * s, y + 0.18 * s, x - 0.07 * s, y)
        ctx.curve_to(x - 0.07 * s, y - 0.18 * s, x - bw, y - 0.30 * s, x - bw, y - 0.90 * s); ctx.close_path()
    gp(); rgba(ctx, GLASS, 0.55); ctx.fill()
    ctx.save(); gp(); ctx.clip()
    gs = cairo.LinearGradient(x - bw, 0, x + bw, 0); gs.add_color_stop_rgb(0, *SAND_D); gs.add_color_stop_rgb(0.45, *mix(SAND, WHITE, 0.25)); gs.add_color_stop_rgb(1, *SAND_D)
    yt = lerp(y - 0.62 * s, y - 0.02 * s, clamp(k))
    ctx.new_path(); ctx.move_to(x - bw, yt + 0.05 * s); ctx.curve_to(x - 0.3 * s, yt - 0.02 * s, x + 0.3 * s, yt - 0.02 * s, x + bw, yt + 0.05 * s)
    ctx.line_to(x + bw, y + 0.02 * s); ctx.line_to(x - bw, y + 0.02 * s); ctx.close_path(); ctx.set_source(gs); ctx.fill()
    yb = lerp(y + 0.86 * s, y + 0.30 * s, clamp(k))
    ctx.new_path(); ctx.move_to(x - bw, y + 0.92 * s); ctx.line_to(x - bw, yb + 0.20 * s); ctx.curve_to(x - 0.3 * s, yb + 0.05 * s, x - 0.1 * s, yb, x, yb)
    ctx.curve_to(x + 0.1 * s, yb, x + 0.3 * s, yb + 0.05 * s, x + bw, yb + 0.20 * s); ctx.line_to(x + bw, y + 0.92 * s); ctx.close_path(); ctx.set_source(gs); ctx.fill()
    if 0 < k < 1:
        ctx.new_path(); ctx.move_to(x, y - 0.02 * s); ctx.line_to(x, yb); ctx.set_line_width(0.035 * s); rgba(ctx, SAND, 1); ctx.stroke()
        for j in range(4):
            u = (T * 2.2 + j / 4) % 1
            dot(ctx, x + 0.02 * s * math.sin(j * 2 + T * 9), lerp(y, yb, u), 0.022 * s, SAND_D)
    ctx.restore()
    gp(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - bw * 0.70, y - 0.80 * s); ctx.curve_to(x - bw * 0.72, y - 0.45 * s, x - 0.25 * s, y - 0.25 * s, x - 0.12 * s, y - 0.12 * s)
    ctx.set_line_width(0.05 * s); rgba(ctx, WHITE, 0.75); ctx.stroke()
    for sy in (-1, 1):   # chapeaux en bois
        ctx.new_path(); rrect(ctx, x - 0.86 * s, y + sy * 0.98 * s - 0.10 * s, 1.72 * s, 0.20 * s, 0.07 * s)
        g = cairo.LinearGradient(0, y + sy * 0.98 * s - 0.10 * s, 0, y + sy * 0.98 * s + 0.10 * s); g.add_color_stop_rgb(0, *mix(WOOD, WHITE, 0.3)); g.add_color_stop_rgb(1, *WOOD_D)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    face(ctx, x, y - 0.50 * s, 0.52 * s, T, mood, look, skin=GLASS)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---- le cuir chevelu en coupe (schéma simplifié)
def skin_layer(ctx, T, sy):
    def top():
        ctx.move_to(-20, sy)
        for i in range(1, 13): ctx.line_to(W * i / 12, sy + 7 * U * math.sin(i * 1.7))
        ctx.line_to(W + 20, sy)
    ctx.new_path(); top(); ctx.line_to(W + 20, H + 20); ctx.line_to(-20, H + 20); ctx.close_path()
    g = cairo.LinearGradient(0, sy, 0, H); g.add_color_stop_rgb(0, *SCALP); g.add_color_stop_rgb(0.10, *mix(SCALP, DERM, 0.6)); g.add_color_stop_rgb(1, *mix(DERM, DERM_D, 0.55))
    ctx.set_source(g); ctx.fill()
    ctx.rectangle(0, sy + 0.012 * H, W, 0.020 * H); rgba(ctx, WHITE, 0.20); ctx.fill()
    for i in range(7):   # petits vaisseaux (texture)
        x0 = W * (0.05 + 0.15 * i); y0 = sy + H * (0.20 + 0.05 * (i % 3))
        ctx.new_path(); ctx.move_to(x0, y0)
        for j in range(1, 7): ctx.line_to(x0 + j * W * 0.018, y0 + 10 * U * math.sin(j * 1.9 + i))
        ctx.set_line_width(7 * U); rgba(ctx, (0.92, 0.36, 0.44), 0.35); ctx.stroke()
    ctx.new_path(); top(); ctx.set_line_width(12 * U); rgba(ctx, LINE, 0.9); ctx.stroke()

def follicle(ctx, x, sy, by, br):
    fw = br * 1.22
    ctx.new_path(); rrect(ctx, x - fw, sy - 6 * U, 2 * fw, by - sy + br * 1.05 + 6 * U, fw)
    rgba(ctx, mix(DERM, DERM_D, 0.35), 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 0.45); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - fw * 0.72, sy, 2 * fw * 0.72, by - sy + br * 0.6, fw * 0.72); rgba(ctx, mix(DERM, WHITE, 0.25), 0.55); ctx.fill()

def hair_body(ctx, x, sy, by, T, L, rest=0.0, ph=0.0, br=None, mood=None, a=1.0, papilla=True):
    """Le cheveu : tige au-dessus de la peau (longueur L), racine dans le follicule, bulbe mignon en bas.
    rest : 0 = il pousse (bulbe rose) → 1 = il se repose (bulbe blanc en massue, remonté, il dort)."""
    if a <= 0: return
    br = br or W * 0.05
    ctx.push_group()
    ry = by - (by - sy) * 0.30 * rest
    tip = sy - L
    sw = br * 0.30 * math.sin(T * 2.0 + ph)
    if papilla and rest < 0.5:   # papille (vaisseau qui nourrit le bulbe)
        ctx.new_path(); ell(ctx, x, by + br * 0.95, br * 0.42, br * 0.28); rgba(ctx, RED, 0.9 * (1 - 2 * rest)); ctx.fill()
    strand(ctx, [(x, ry), (x + 0.20 * br, lerp(ry, tip, 0.35)), (x - 0.30 * br + sw, lerp(ry, tip, 0.70)), (x + sw * 1.6, tip)], br * 0.46)
    r = br * (1.0 - 0.15 * rest)
    c0, c1 = mix(BULB, CLUB, rest), mix(BULB_D, CLUB_D, rest)
    ctx.new_path(); ell(ctx, x, ry, r * 1.02, r * 1.08)
    g = cairo.RadialGradient(x - 0.35 * r, ry - 0.4 * r, 0.05 * r, x, ry, r * 1.1); g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.45)); g.add_color_stop_rgb(0.6, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.075 * r); rgba(ctx, LINE, 1); ctx.stroke()
    face(ctx, x, ry + 0.08 * r, 0.86 * r, T, mood or ("sleep" if rest > 0.5 else "happy"), skin=c0, ph=ph)
    if rest > 0.5:
        draw_emoji(ctx, "zzz", x + 1.05 * r, ry - 1.15 * r - 0.12 * r * math.sin(T * 2.5 + ph), 0.85 * r, clamp((rest - 0.5) * 3))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def pop_fall(T, t0, by, sy):
    """Le cheveu sort de la peau puis tombe : (dx, dy, rot, alpha) à partir de t0."""
    u = T - t0
    if u <= 0: return 0.0, 0.0, 0.0, 1.0
    v0, g = -1.15 * H, 3.6 * H
    dy = v0 * u + 0.5 * g * u * u - (by - sy) * 0.55 * clamp(u / 0.18)
    return 0.22 * W * u, dy, 2.4 * u, clamp(1.6 - u * 1.1)

# ---- les déclencheurs : la fièvre, le bébé, le stress
def thermometer(ctx, x, y, s, T, k):
    """Thermomètre (x, y = centre du tube, s = demi-hauteur) ; k = niveau du rouge (0..1)."""
    tw = 0.20 * s
    ctx.new_path(); rrect(ctx, x - tw, y - s, 2 * tw, 1.75 * s, tw); rgba(ctx, LINE, 1); ctx.set_line_width(16 * U); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
    dot(ctx, x, y + 0.85 * s, 0.36 * s + 8 * U, LINE); dot(ctx, x, y + 0.85 * s, 0.36 * s, RED)
    top = lerp(y + 0.55 * s, y - 0.85 * s, clamp(k)) + 0.02 * s * math.sin(T * 9)
    ctx.new_path(); rrect(ctx, x - tw * 0.45, top, tw * 0.9, y + 0.85 * s - top, tw * 0.45); rgba(ctx, RED, 1); ctx.fill()
    for i in range(7):
        yy = y - 0.80 * s + i * 0.20 * s
        ctx.new_path(); ctx.move_to(x + tw * 0.55, yy); ctx.line_to(x + tw * 1.0, yy); ctx.set_line_width(6 * U); rgba(ctx, LINE, 0.6); ctx.stroke()
    dot(ctx, x - 0.12 * s, y + 0.75 * s, 0.08 * s, WHITE, 0.8)
    ctx.new_path(); ctx.move_to(x - tw * 0.5, y - 0.85 * s); ctx.line_to(x - tw * 0.5, y + 0.4 * s); ctx.set_line_width(0.05 * s); rgba(ctx, WHITE, 0.0); ctx.stroke()

def heat_waves(ctx, x, y, r, T, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        x0 = x + (i - 1) * r * 0.55; ph = (T * 1.4 + i / 3) % 1
        ctx.new_path(); ctx.move_to(x0, y - ph * r * 0.5)
        for j in range(1, 10): ctx.line_to(x0 + 0.10 * r * math.sin(j * 1.1 + T * 6 + i), y - ph * r * 0.5 - j * r / 10)
        ctx.set_line_width(14 * U); rgba(ctx, ORANGE, a * (1 - ph)); ctx.stroke()

def baby(ctx, x, y, s, T):
    """Bébé emmailloté aux grands yeux ; (x, y) = centre de la tête, s = rayon de la tête."""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    BL, BL_D = (1.0, 0.72, 0.86), (0.90, 0.42, 0.64)
    ctx.new_path(); ell(ctx, x, y + 1.25 * s, 1.15 * s, 1.55 * s)
    g = cairo.LinearGradient(x - 1.2 * s, 0, x + 1.2 * s, 0); g.add_color_stop_rgb(0, *BL_D); g.add_color_stop_rgb(0.5, *BL); g.add_color_stop_rgb(1, *BL_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for k_ in (0.2, 0.75):   # plis de la couverture
        ctx.new_path(); ctx.arc(x + 1.4 * s, y + (0.9 + k_) * s, 1.5 * s, 0.75 * math.pi, 1.05 * math.pi); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 0.55); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y - 0.02 * s, 1.18 * s, 0, 2 * math.pi); rgba(ctx, BL_D, 1); ctx.fill_preserve(); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()   # capuche
    ctx.new_path(); ctx.arc(x, y, 0.92 * s, 0, 2 * math.pi)
    gs = cairo.RadialGradient(x - 0.3 * s, y - 0.3 * s, 0.1 * s, x, y, s); gs.add_color_stop_rgb(0, *mix(SKIN3, WHITE, 0.3)); gs.add_color_stop_rgb(1, *SKIN3_D)
    ctx.set_source(gs); ctx.fill_preserve(); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.arc(x + 0.05 * s, y - 0.80 * s, 0.16 * s, 0.9 * math.pi, 2.3 * math.pi); ctx.set_line_width(0.07 * s); rgba(ctx, HAIRC, 1); ctx.stroke()   # petite boucle
    face(ctx, x, y + 0.08 * s, 1.05 * s, T, "happy", skin=SKIN3)

def storm(ctx, x, y, r, T, a=1.0):
    """Nuage d'orage (stress) avec éclair qui clignote et pluie."""
    puffs = [(0.0, 0.0, 0.55), (-0.52, 0.12, 0.40), (0.52, 0.12, 0.42), (-0.24, -0.30, 0.40), (0.28, -0.32, 0.38), (-0.85, 0.24, 0.28), (0.85, 0.24, 0.28)]
    for (dx, dy, rr) in puffs: dot(ctx, x + dx * r, y + dy * r, rr * r + 9 * U, LINE, a)
    for (dx, dy, rr) in puffs:
        cx_, cy_, R = x + dx * r, y + dy * r, rr * r
        ctx.new_path(); ctx.arc(cx_, cy_, R, 0, 2 * math.pi)
        g = cairo.RadialGradient(cx_ - 0.3 * R, cy_ - 0.35 * R, 0.05 * R, cx_, cy_, R); g.add_color_stop_rgb(0, 0.72, 0.74, 0.86); g.add_color_stop_rgb(1, 0.38, 0.40, 0.55)
        ctx.set_source(g); ctx.fill()
    fl = 1.0 if (T * 3.2) % 1 < 0.55 else 0.35
    ctx.new_path(); ctx.move_to(x + 0.05 * r, y + 0.35 * r); ctx.line_to(x - 0.22 * r, y + 0.95 * r); ctx.line_to(x + 0.02 * r, y + 0.90 * r)
    ctx.line_to(x - 0.14 * r, y + 1.45 * r); ctx.line_to(x + 0.30 * r, y + 0.72 * r); ctx.line_to(x + 0.06 * r, y + 0.76 * r); ctx.line_to(x + 0.28 * r, y + 0.35 * r); ctx.close_path()
    ctx.set_line_width(9 * U); rgba(ctx, LINE, a); ctx.stroke_preserve(); rgba(ctx, YEL, a * fl); ctx.fill()
    for i in range(6):
        u = (T * 1.8 + i / 6) % 1; xx = x + (i - 2.5) * 0.30 * r
        ctx.new_path(); ctx.move_to(xx, y + 0.45 * r + u * r); ctx.line_to(xx - 0.06 * r, y + 0.62 * r + u * r); ctx.set_line_width(10 * U); rgba(ctx, (0.45, 0.75, 1.0), a * (1 - u)); ctx.stroke()

# ---- la bonde de douche
def drain(ctx, x, y, r, T, mood="shock"):
    dot(ctx, x, y, r * 1.18 + 10 * U, LINE)
    ctx.new_path(); ctx.arc(x, y, r * 1.18, 0, 2 * math.pi)
    g = cairo.RadialGradient(x - 0.4 * r, y - 0.4 * r, 0.1 * r, x, y, 1.2 * r); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.6, 0.78, 0.82, 0.90); g.add_color_stop_rgb(1, 0.52, 0.56, 0.66)
    ctx.set_source(g); ctx.fill()
    for i in range(-3, 4):   # fentes
        if abs(i) == 3: continue
        ctx.new_path(); rrect(ctx, x + i * 0.24 * r - 0.06 * r, y + 0.18 * r, 0.12 * r, 0.55 * r - 0.08 * r * abs(i), 0.05 * r); rgba(ctx, (0.18, 0.20, 0.28), 1); ctx.fill()
    face(ctx, x, y - 0.28 * r, 0.95 * r, T, mood, skin=(0.86, 0.89, 0.95))

def hair_clump(ctx, x, y, r, T, k=1.0):
    n = int(round(9 * clamp(k)))
    for i in range(n):
        an = i * 2.1 + 0.3
        loose_hair(ctx, x + 0.45 * r * math.cos(an), y + 0.30 * r * math.sin(an), r * (1.2 + 0.25 * (i % 3)), an + 0.6 + 0.08 * math.sin(T * 2 + i), 0.075 * r)

def shower_floor(ctx, T):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.70, 0.92, 1.0); g.add_color_stop_rgb(1, 0.30, 0.66, 0.92)
    ctx.set_source(g); ctx.paint()
    n = 6; tw = W / n
    for j in range(12):
        for i in range(n + 1):
            ctx.new_path(); rrect(ctx, i * tw + 6 * U, j * tw + 6 * U, tw - 12 * U, tw - 12 * U, 14 * U); rgba(ctx, WHITE, 0.16 if (i + j) % 2 else 0.08); ctx.fill()
    for i in range(14):   # gouttes d'eau
        fx, fy = (i * 0.137) % 1, (i * 0.291 + 0.05) % 1
        ctx.new_path(); ell(ctx, W * fx, H * fy, 16 * U, 11 * U); rgba(ctx, WHITE, 0.35); ctx.fill()

def thought(ctx, x, y, rx, ry, T, a=1.0):
    """Bulle de pensée (nuage blanc) + petites bulles vers le bas à gauche."""
    pts = [(0, 0, 1.0), (-0.55, 0.15, 0.62), (0.55, 0.15, 0.62), (-0.30, -0.42, 0.60), (0.32, -0.42, 0.60), (0.0, 0.42, 0.62)]
    for (dx, dy, rr) in pts: ctx.new_path(); ell(ctx, x + dx * rx, y + dy * ry, rr * rx * 0.62 + 10 * U, rr * ry * 0.62 + 10 * U); rgba(ctx, LINE, a); ctx.fill()
    for (dx, dy, rr) in pts: ctx.new_path(); ell(ctx, x + dx * rx, y + dy * ry, rr * rx * 0.62, rr * ry * 0.62); rgba(ctx, WHITE, a); ctx.fill()
    for i, (dx, dy, rr) in enumerate(((-0.70, 0.95, 0.10), (-0.92, 1.25, 0.065))):
        dot(ctx, x + dx * rx, y + dy * ry, rr * rx + 8 * U, LINE, a); dot(ctx, x + dx * rx, y + dy * ry, rr * rx, WHITE, a)


# ================================================================ ép. 075 : les 4 aliments (dessins maison)
EGG, EGG_D = (1.0, 0.97, 0.88), (0.90, 0.78, 0.60)
LENT, LENT_D = (1.0, 0.56, 0.22), (0.74, 0.32, 0.10)
LEMON, LEMON_D = (1.0, 0.93, 0.22), (0.95, 0.68, 0.04)
LEAF, LEAF_D = (0.40, 0.88, 0.36), (0.10, 0.55, 0.20)
PUMP, PUMP_D = (1.0, 0.60, 0.14), (0.88, 0.34, 0.04)
SEED, SEED_D = (1.0, 0.97, 0.84), (0.82, 0.74, 0.52)
BOWL, BOWL_D = (0.30, 0.62, 1.0), (0.10, 0.30, 0.82)
AMBER, AMBER_D = (1.0, 0.64, 0.20), (0.78, 0.34, 0.05)
SHAMP, SHAMP_D = (1.0, 0.48, 0.80), (0.78, 0.18, 0.56)
BLOODC, BLOODC_D = (1.0, 0.20, 0.28), (0.66, 0.04, 0.14)
FE_C, ZN_C, VC_C = (0.62, 0.30, 0.95), (0.20, 0.72, 0.95), (1.0, 0.72, 0.05)

def gfill(ctx, x, y, r, c0, c1):
    """Dégradé radial « volume » (reflet en haut à gauche) appliqué au chemin courant."""
    g = cairo.RadialGradient(x - 0.35 * r, y - 0.45 * r, 0.05 * r, x, y, 1.25 * r)
    g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.45)); g.add_color_stop_rgb(0.55, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g)

def outlined(ctx, path, lw, c0, c1, gx, gy, gr):
    """Trace le contour (épaisseur lw) puis remplit avec le dégradé : contour visible = lw / 2."""
    path(); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    path(); gfill(ctx, gx, gy, gr, c0, c1); ctx.fill()

def popk(T, t0, dur=0.28):
    """Échelle d'apparition avec rebond (0 avant t0)."""
    k = pk(T, t0, dur)
    return 0.0 if k <= 0 else 0.45 + 0.55 * ease(k) + 0.14 * math.sin(math.pi * k)

def scaled(ctx, x, y, s):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-x, -y)

# ---- l'œuf
def egg_char(ctx, x, y, r, T, mood="happy", a=1.0, ph=0.0):
    """Œuf mignon (hauteur ≈ 2,6 r), centré en (x, y)."""
    if a <= 0 or r <= 0: return
    ctx.push_group()
    def p():
        ctx.new_path(); ctx.move_to(x, y - 1.30 * r)
        ctx.curve_to(x + 0.62 * r, y - 1.30 * r, x + 1.0 * r, y - 0.55 * r, x + 1.0 * r, y + 0.25 * r)
        ctx.curve_to(x + 1.0 * r, y + 0.88 * r, x + 0.55 * r, y + 1.25 * r, x, y + 1.25 * r)
        ctx.curve_to(x - 0.55 * r, y + 1.25 * r, x - 1.0 * r, y + 0.88 * r, x - 1.0 * r, y + 0.25 * r)
        ctx.curve_to(x - 1.0 * r, y - 0.55 * r, x - 0.62 * r, y - 1.30 * r, x, y - 1.30 * r); ctx.close_path()
    ctx.new_path(); ell(ctx, x, y + 1.30 * r, 0.85 * r, 0.16 * r); rgba(ctx, (0, 0, 0), 0.18); ctx.fill()
    outlined(ctx, p, 0.15 * r, EGG, EGG_D, x, y - 0.2 * r, 1.4 * r)
    ctx.new_path(); ell(ctx, x - 0.48 * r, y - 0.62 * r, 0.14 * r, 0.30 * r, 0.45); rgba(ctx, WHITE, 0.85); ctx.fill()
    face(ctx, x, y + 0.30 * r, 0.78 * r, T, mood, skin=EGG, ph=ph)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---- les lentilles
_rl = _rnd.Random(75)
LENTS = sorted([(_rl.uniform(-1, 1), _rl.random() ** 0.7, _rl.uniform(0, 6.28), _rl.uniform(0.85, 1.15)) for _ in range(85)], key=lambda q: -q[1])
def lentil(ctx, x, y, s, ang):
    ctx.new_path(); ell(ctx, x, y, s, 0.66 * s, ang); ctx.set_line_width(0.22 * s); rgba(ctx, LINE, 0.9); ctx.stroke_preserve()
    gfill(ctx, x, y, s, LENT, LENT_D); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.25 * s, y - 0.18 * s, 0.30 * s, 0.16 * s, ang); rgba(ctx, WHITE, 0.55); ctx.fill()

def lentil_dome(ctx, x, y, r, h=0.42, n=85):
    """Tas de lentilles (base de largeur 2 r sur la ligne y, hauteur h r)."""
    ctx.new_path(); ctx.move_to(x - 0.95 * r, y); ctx.curve_to(x - 0.80 * r, y - 1.25 * h * r, x + 0.80 * r, y - 1.25 * h * r, x + 0.95 * r, y)
    ctx.close_path(); rgba(ctx, LENT_D, 1); ctx.fill()
    for (fx, fy, ang, s) in LENTS[:n]:
        lx = x + fx * 0.86 * r; ly = y - fy * h * r * math.sqrt(max(0.0, 1 - fx * fx)) + 0.02 * r
        lentil(ctx, lx, ly, 0.085 * r * s, ang)

def lentil_bowl(ctx, x, y, r, T, mood="happy", a=1.0, ph=0.0):
    """Bol bleu plein de lentilles ; (x, y) = centre du bord du bol, largeur 2 r."""
    if a <= 0 or r <= 0: return
    ctx.push_group()
    ctx.new_path(); ell(ctx, x, y + 1.0 * r, 0.75 * r, 0.12 * r); rgba(ctx, (0, 0, 0), 0.18); ctx.fill()
    ctx.new_path(); ell(ctx, x, y, r, 0.20 * r); ctx.set_line_width(0.06 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, BOWL_D, 1); ctx.fill()
    lentil_dome(ctx, x, y + 0.06 * r, r)
    def body():
        ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.scale(r, 0.20 * r); ctx.arc(0, 0, 1, 0, math.pi); ctx.restore()
        ctx.curve_to(x - 1.0 * r, y + 0.55 * r, x - 0.55 * r, y + 0.95 * r, x, y + 0.95 * r)
        ctx.curve_to(x + 0.55 * r, y + 0.95 * r, x + 1.0 * r, y + 0.55 * r, x + r, y); ctx.close_path()
    outlined(ctx, body, 0.06 * r, BOWL, BOWL_D, x - 0.2 * r, y + 0.25 * r, 1.1 * r)
    for i in range(-3, 4):   # pois blancs
        dot(ctx, x + i * 0.26 * r, y + 0.18 * r + 0.012 * r * abs(i) ** 2, 0.045 * r, WHITE, 0.85)
    face(ctx, x, y + 0.52 * r, 0.44 * r, T, mood, skin=BOWL, ph=ph)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---- le citron
def leaf(ctx, x, y, L, ang):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(0.30 * L, -0.38 * L, 0.80 * L, -0.28 * L, L, 0); ctx.curve_to(0.80 * L, 0.28 * L, 0.30 * L, 0.38 * L, 0, 0); ctx.close_path()
    ctx.set_line_width(0.12 * L); rgba(ctx, LINE, 1); ctx.stroke_preserve(); gfill(ctx, 0.5 * L, 0, 0.5 * L, LEAF, LEAF_D); ctx.fill()
    ctx.new_path(); ctx.move_to(0.10 * L, 0); ctx.line_to(0.85 * L, 0); ctx.set_line_width(0.05 * L); rgba(ctx, LEAF_D, 1); ctx.stroke()
    ctx.restore()

def drop(ctx, x, y, r, col, a=1.0):
    if a <= 0 or r <= 0: return
    ctx.new_path(); ctx.move_to(x, y - 1.6 * r); ctx.curve_to(x + 0.4 * r, y - 0.9 * r, x + r, y - 0.3 * r, x + r, y + 0.2 * r)
    ctx.arc(x, y + 0.2 * r, r, 0, math.pi); ctx.curve_to(x - r, y - 0.3 * r, x - 0.4 * r, y - 0.9 * r, x, y - 1.6 * r); ctx.close_path()
    ctx.set_line_width(0.22 * r); rgba(ctx, LINE, 0.9 * a); ctx.stroke_preserve(); rgba(ctx, col, a); ctx.fill()
    dot(ctx, x - 0.35 * r, y, 0.25 * r, WHITE, 0.8 * a)

def lemon_char(ctx, x, y, r, T, mood="happy", a=1.0, sq=0.0, ph=0.0):
    """Citron mignon (largeur ≈ 2,6 r) ; sq (0..1) = pressé : il s'écrase un peu."""
    if a <= 0 or r <= 0: return
    ctx.push_group(); ctx.save()
    ctx.translate(x, y); ctx.scale(1 + 0.12 * sq, 1 - 0.14 * sq); ctx.translate(-x, -y)
    for sgn in (-1, 1):   # les petits bouts
        ctx.new_path(); ell(ctx, x + sgn * 1.22 * r, y, 0.20 * r, 0.16 * r); ctx.set_line_width(0.10 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, LEMON_D, 1); ctx.fill()
    def p():
        ctx.new_path(); ctx.move_to(x - 1.25 * r, y)
        ctx.curve_to(x - 1.10 * r, y - 1.0 * r, x + 1.10 * r, y - 1.0 * r, x + 1.25 * r, y)
        ctx.curve_to(x + 1.10 * r, y + 1.0 * r, x - 1.10 * r, y + 1.0 * r, x - 1.25 * r, y); ctx.close_path()
    outlined(ctx, p, 0.13 * r, LEMON, LEMON_D, x, y - 0.1 * r, 1.3 * r)
    for i in range(14):   # pores de la peau
        dot(ctx, x + 0.95 * r * math.cos(i * 2.4), y + 0.55 * r * math.sin(i * 2.4 + 0.5), 0.03 * r, LEMON_D, 0.55)
    ctx.new_path(); ell(ctx, x - 0.55 * r, y - 0.45 * r, 0.30 * r, 0.12 * r, -0.35); rgba(ctx, WHITE, 0.8); ctx.fill()
    leaf(ctx, x + 0.15 * r, y - 0.70 * r, 0.95 * r, -0.55)
    face(ctx, x, y + 0.05 * r, 0.80 * r, T, mood, skin=LEMON, ph=ph)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---- la courge et ses graines
def pumpkin_char(ctx, x, y, r, T, mood="happy", a=1.0, ph=0.0):
    """Petite courge mignonne (largeur ≈ 2,2 r)."""
    if a <= 0 or r <= 0: return
    ctx.push_group()
    ctx.new_path(); rrect(ctx, x - 0.12 * r, y - 1.10 * r, 0.24 * r, 0.40 * r, 0.08 * r); ctx.set_line_width(0.08 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.45, 0.65, 0.20), 1); ctx.fill()
    leaf(ctx, x + 0.05 * r, y - 0.92 * r, 0.65 * r, -0.35)
    for dx, w in ((-0.62, 0.52), (0.62, 0.52), (-0.32, 0.58), (0.32, 0.58), (0.0, 0.60)):
        cx_ = x + dx * r
        outlined(ctx, lambda cx_=cx_, w=w: (ctx.new_path(), ell(ctx, cx_, y, w * r, 0.80 * r)), 0.08 * r, PUMP, PUMP_D, cx_, y, 0.9 * r)
    ctx.new_path(); ell(ctx, x - 0.25 * r, y - 0.45 * r, 0.16 * r, 0.08 * r, -0.4); rgba(ctx, WHITE, 0.7); ctx.fill()
    face(ctx, x, y + 0.05 * r, 0.62 * r, T, mood, skin=PUMP, ph=ph)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def pseed(ctx, x, y, s, ang, T=0.0, mood=None, ph=0.0):
    """Graine de courge (goutte plate crème, liseré)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    def p():
        ctx.new_path(); ctx.move_to(0, -s); ctx.curve_to(0.58 * s, -0.92 * s, 0.66 * s, 0.55 * s, 0, 0.98 * s)
        ctx.curve_to(-0.66 * s, 0.55 * s, -0.58 * s, -0.92 * s, 0, -s); ctx.close_path()
    outlined(ctx, p, 0.16 * s, SEED, SEED_D, 0, 0, s)
    ctx.save(); ctx.scale(0.78, 0.84); p(); ctx.restore(); ctx.set_line_width(0.06 * s); rgba(ctx, SEED_D, 0.8); ctx.stroke()
    ctx.restore()
    if mood: face(ctx, x, y + 0.10 * s, 0.50 * s, T, mood, skin=SEED, ph=ph)

_rs = _rnd.Random(7)
SEEDS = [(_rs.uniform(-1, 1), _rs.uniform(0, 1), _rs.uniform(-0.9, 0.9)) for _ in range(16)]
def seed_pile(ctx, x, y, r, n=16):
    for (fx, fy, ang) in sorted(SEEDS[:n], key=lambda q: -q[1]):
        pseed(ctx, x + fx * 0.85 * r, y - fy * 0.45 * r * math.sqrt(max(0.0, 1 - fx * fx)), 0.17 * r, ang + 1.57 * (fx > 0))

# ---- les flacons
def capsule(ctx, x, y, L, ang, c1=CORAL, c2=WHITE, a=1.0):
    if a <= 0: return
    w = 0.42 * L
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.new_path(); rrect(ctx, -L / 2, -w / 2, L, w, w / 2); ctx.set_line_width(0.10 * L); rgba(ctx, LINE, a); ctx.stroke()
    ctx.save(); ctx.new_path(); rrect(ctx, -L / 2, -w / 2, L, w, w / 2); ctx.clip()
    ctx.rectangle(-L / 2, -w / 2, L / 2, w); rgba(ctx, c1, a); ctx.fill(); ctx.rectangle(0, -w / 2, L / 2, w); rgba(ctx, c2, a); ctx.fill()
    ctx.rectangle(-L / 2, -w / 2 + 0.12 * w, L, 0.16 * w); rgba(ctx, WHITE, 0.55 * a); ctx.fill(); ctx.restore()
    ctx.restore()

def pill_bottle(ctx, x, y, s, T, mood="sly", label="", col=AMBER, col_d=AMBER_D, a=1.0, tilt=0.0, ph=0.0):
    """Flacon de comprimés (largeur 2 s, du capuchon y − 1,45 s au fond y + 1,25 s)."""
    if a <= 0 or s <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.new_path(); ell(ctx, x, y + 1.30 * s, 0.95 * s, 0.14 * s); rgba(ctx, (0, 0, 0), 0.18); ctx.fill()
    outlined(ctx, lambda: (ctx.new_path(), rrect(ctx, x - s, y - 0.95 * s, 2 * s, 2.2 * s, 0.28 * s)), 0.10 * s, col, col_d, x - 0.3 * s, y - 0.3 * s, 1.6 * s)
    ctx.rectangle(x - 0.80 * s, y - 0.85 * s, 0.16 * s, 1.9 * s); rgba(ctx, WHITE, 0.30); ctx.fill()
    outlined(ctx, lambda: (ctx.new_path(), rrect(ctx, x - 1.10 * s, y - 1.45 * s, 2.2 * s, 0.58 * s, 0.14 * s)), 0.10 * s, WHITE, (0.80, 0.84, 0.92), x, y - 1.2 * s, 1.0 * s)
    for i in range(-5, 6):
        ctx.new_path(); ctx.move_to(x + i * 0.18 * s, y - 1.36 * s); ctx.line_to(x + i * 0.18 * s, y - 0.96 * s); ctx.set_line_width(0.04 * s); rgba(ctx, (0.70, 0.74, 0.84), 1); ctx.stroke()
    face(ctx, x, y - 0.42 * s, 0.62 * s, T, mood, skin=col, ph=ph)
    if label:
        ctx.new_path(); rrect(ctx, x - 0.86 * s, y + 0.18 * s, 1.72 * s, 0.86 * s, 0.10 * s); ctx.set_line_width(0.06 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
        font(ctx, 0.50 * s); tw = ctx.text_extents(label).width; sz = 0.50 * s * min(1.0, 1.45 * s / max(tw, 1))
        text(ctx, label, x, y + 0.61 * s, sz, col_d, 1.0)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def shampoo(ctx, x, y, s, T, mood="sly", col=SHAMP, col_d=SHAMP_D, a=1.0, label="", ph=0.0, face_on=True):
    """Flacon de shampoing à pompe (largeur 1,6 s, de la pompe y − 1,95 s au fond y + 1,40 s)."""
    if a <= 0 or s <= 0: return
    ctx.push_group()
    ctx.new_path(); ell(ctx, x, y + 1.42 * s, 0.75 * s, 0.12 * s); rgba(ctx, (0, 0, 0), 0.18); ctx.fill()
    outlined(ctx, lambda: (ctx.new_path(), rrect(ctx, x - 0.13 * s, y - 1.95 * s, 0.26 * s, 0.60 * s, 0.06 * s)), 0.07 * s, WHITE, (0.80, 0.84, 0.92), x, y - 1.7 * s, 0.4 * s)
    outlined(ctx, lambda: (ctx.new_path(), rrect(ctx, x - 0.13 * s, y - 1.95 * s, 0.70 * s, 0.20 * s, 0.08 * s)), 0.07 * s, WHITE, (0.80, 0.84, 0.92), x + 0.2 * s, y - 1.9 * s, 0.4 * s)
    outlined(ctx, lambda: (ctx.new_path(), rrect(ctx, x - 0.34 * s, y - 1.45 * s, 0.68 * s, 0.40 * s, 0.10 * s)), 0.07 * s, WHITE, (0.80, 0.84, 0.92), x, y - 1.3 * s, 0.5 * s)
    outlined(ctx, lambda: (ctx.new_path(), rrect(ctx, x - 0.80 * s, y - 1.12 * s, 1.60 * s, 2.52 * s, 0.50 * s)), 0.09 * s, col, col_d, x - 0.2 * s, y - 0.4 * s, 1.7 * s)
    ctx.new_path(); rrect(ctx, x - 0.62 * s, y - 0.95 * s, 0.14 * s, 1.9 * s, 0.07 * s); rgba(ctx, WHITE, 0.35); ctx.fill()
    if face_on: face(ctx, x, y - 0.40 * s, 0.56 * s, T, mood, skin=col, ph=ph)
    if label:
        ctx.new_path(); rrect(ctx, x - 0.62 * s, y + 0.30 * s, 1.24 * s, 0.62 * s, 0.12 * s); rgba(ctx, WHITE, 0.92); ctx.fill()
        font(ctx, 0.34 * s); tw = ctx.text_extents(label).width; sz = 0.34 * s * min(1.0, 1.05 * s / max(tw, 1))
        text(ctx, label, x, y + 0.61 * s, sz, col_d, 1.0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def big_x(ctx, x, y, r, k):
    """Grande croix rouge qui se dessine (k : 0..1)."""
    if k <= 0: return
    for i, (dx0, dy0, dx1, dy1) in enumerate(((-1, -1, 1, 1), (1, -1, -1, 1))):
        kk = clamp(k * 2 - i)
        if kk <= 0: continue
        x1, y1 = x + r * lerp(dx0, dx1, kk), y + r * lerp(dy0, dy1, kk)
        for col, lw in (((0, 0, 0), 0.34 * r), (RED, 0.22 * r)):
            ctx.new_path(); ctx.move_to(x + dx0 * r, y + dy0 * r); ctx.line_to(x1, y1); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, 1); ctx.stroke()

# ---- nutriments, badges, jauge, assiette, vaisseau sanguin
def nutrient(ctx, x, y, r, sym, col, a=1.0):
    if a <= 0 or r <= 0: return
    ctx.push_group()
    glow(ctx, x, y, 1.8 * r, col, 0.35)
    sphere(ctx, x, y, r, mix(col, WHITE, 0.15), mix(col, (0, 0, 0), 0.30), 0.10 * r)
    text(ctx, sym, x + 0.04 * r, y + 0.06 * r, 0.95 * r, (0, 0, 0), 0.35); text(ctx, sym, x, y, 0.95 * r, WHITE, 1.0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def badge(ctx, x, y, r, n, col, T, t0):
    sc_ = popk(T, t0, 0.30)
    if sc_ <= 0: return
    scaled(ctx, x, y, sc_)
    ctx.rotate(0.0)
    burst(ctx, x, y, 1.30 * r, T, YEL, CORAL)
    circle(ctx, x, y, r + 10 * U, LINE, 1); sphere(ctx, x, y, r, col, mix(col, (0, 0, 0), 0.35), 0.02 * r)
    poster_text(ctx, str(n), x, y - 0.02 * r, 1.25 * r, WHITE)
    ctx.restore()

def gauge(ctx, x, y, w, h, lvl, lab, col, T, a=1.0, blink=False):
    """Jauge verticale (type pile) ; lvl de 0 à 1 ; étiquette au-dessus."""
    if a <= 0: return
    ctx.push_group()
    ctx.new_path(); rrect(ctx, x - 0.22 * w, y - h / 2 - 0.10 * w, 0.44 * w, 0.14 * w, 0.04 * w); rgba(ctx, LINE, 1); ctx.fill()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 0.18 * w); ctx.set_line_width(0.10 * w); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 0.95); ctx.fill()
    fh = (h - 0.16 * w) * clamp(lvl); bl = (0.55 + 0.45 * math.sin(T * 12)) if blink else 1.0
    if fh > 0:
        ctx.new_path(); rrect(ctx, x - w / 2 + 0.08 * w, y + h / 2 - 0.08 * w - fh, w - 0.16 * w, fh, 0.10 * w); rgba(ctx, col, bl); ctx.fill()
    for i in range(1, 4):
        ctx.new_path(); ctx.move_to(x - w / 2 + 0.08 * w, y - h / 2 + i * h / 4); ctx.line_to(x - w / 2 + 0.30 * w, y - h / 2 + i * h / 4); ctx.set_line_width(0.05 * w); rgba(ctx, LINE, 0.5); ctx.stroke()
    pill(ctx, lab, x, y - h / 2 - 0.55 * w, WHITE, 0.30 * w / U)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def qslot(ctx, x, y, r, T, sc_=1.0, a=1.0):
    """Emplacement vide « ? » de l'assiette."""
    if sc_ <= 0 or a <= 0: return
    scaled(ctx, x, y, sc_)
    ctx.new_path(); ell(ctx, x, y, r, 0.62 * r); rgba(ctx, (0.86, 0.90, 1.0), a); ctx.fill_preserve()
    ctx.set_dash([0.22 * r, 0.14 * r], T * 40); ctx.set_line_width(0.10 * r); rgba(ctx, PURPLE, a); ctx.stroke(); ctx.set_dash([])
    poster_text(ctx, "?", x, y - 0.04 * r, 0.95 * r, CORAL)
    ctx.restore()

def plate(ctx, x, y, r, T, a=1.0):
    """Assiette blanche vue un peu de dessus (ellipse r × 0,62 r)."""
    if a <= 0: return
    ctx.push_group()
    ctx.new_path(); ell(ctx, x, y + 0.10 * r, 1.02 * r, 0.66 * r); rgba(ctx, (0, 0, 0), 0.25); ctx.fill()
    ctx.new_path(); ell(ctx, x, y, r, 0.62 * r); ctx.set_line_width(0.05 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, y - 0.62 * r, 0, y + 0.62 * r); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.84, 0.88, 0.96); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, x, y + 0.03 * r, 0.74 * r, 0.44 * r); rgba(ctx, (0.93, 0.95, 1.0), 1); ctx.fill_preserve(); ctx.set_line_width(0.025 * r); rgba(ctx, (0.70, 0.76, 0.90), 1); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.scale(0.88 * r, 0.53 * r); ctx.arc(0, 0, 1, 3.5, 4.4); ctx.restore(); ctx.set_line_width(0.04 * r); rgba(ctx, WHITE, 0.95); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

SLOTS = [(-0.36, -0.12), (0.36, -0.12), (-0.33, 0.20), (0.33, 0.20)]
def plate_foods(ctx, x, y, r, T, n=4, mystery4=False, mood="happy"):
    """Les 4 aliments sur l'assiette (œuf, lentilles, citron, graines) ; mystery4 : le 4e reste « ? »."""
    s_ = 0.17 * r
    if n >= 2: lentil_dome(ctx, x + 0.34 * r, y - 0.02 * r, 0.30 * r, 0.55, 40)
    if n >= 4 and not mystery4: seed_pile(ctx, x + 0.30 * r, y + 0.26 * r, 0.30 * r, 10)
    if n >= 4 and mystery4: qslot(ctx, x + 0.33 * r, y + 0.22 * r, 0.22 * r, T)
    if n >= 1: egg_char(ctx, x - 0.36 * r, y - 0.16 * r, 0.95 * s_, T, mood, ph=0.3)
    if n >= 3: lemon_char(ctx, x - 0.30 * r, y + 0.24 * r, 0.78 * s_, T, mood, ph=1.1)

def vessel_y(px, cx, base, lift):
    return base - lift * math.exp(-((px - cx) / (0.16 * W)) ** 2)

def blood_vessel(ctx, T, cx, base, lift, k=1.0, a=1.0):
    """Vaisseau sanguin sous la peau, qui remonte jusqu'à la papille ; globules rouges qui circulent (k : apparition)."""
    if a <= 0: return
    pts = [(-0.06 * W + i * 1.12 * W / 40, 0) for i in range(41)]
    pts = [(px, vessel_y(px, cx, base, lift)) for px, _ in pts]
    n = max(2, int(round(41 * clamp(k))))
    for col, lw in ((LINE, 0.060 * H), (BLOODC_D, 0.050 * H), (BLOODC, 0.032 * H)):
        ctx.new_path(); ctx.move_to(*pts[0])
        for p in pts[1:n]: ctx.line_to(*p)
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, col, a); ctx.stroke()
    for i in range(9):   # globules rouges (disques biconcaves)
        u = (T * 0.16 + i / 9) % 1.0
        px = lerp(-0.06 * W, 1.06 * W, u)
        if u > clamp(k): continue
        py = vessel_y(px, cx, base, lift) + 0.006 * H * math.sin(T * 5 + i)
        ctx.new_path(); ell(ctx, px, py, 0.030 * W, 0.020 * W, 0.3 * math.sin(T * 3 + i)); ctx.set_line_width(5 * U); rgba(ctx, LINE, 0.8 * a); ctx.stroke_preserve(); rgba(ctx, (1.0, 0.36, 0.40), a); ctx.fill()
        ctx.new_path(); ell(ctx, px, py, 0.013 * W, 0.008 * W); rgba(ctx, BLOODC_D, 0.8 * a); ctx.fill()

def bracket(ctx, x, y0, y1, col, k=1.0):
    """Accolade verticale (de y0 à y1) qui se dessine, avec petits bouts."""
    if k <= 0: return
    ye = lerp(y0, y1, clamp(k))
    for c_, lw in ((LINE, 26 * U), (col, 14 * U)):
        ctx.new_path(); ctx.move_to(x - 30 * U, y0); ctx.line_to(x, y0); ctx.line_to(x, ye)
        if k >= 1: ctx.line_to(x - 30 * U, y1)
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, c_, 1); ctx.stroke()

def arrow(ctx, x0, y0, x1, y1, col, w=30, k=1.0):
    """Grosse flèche droite (contour noir) qui avance de (x0, y0) vers (x1, y1)."""
    if k <= 0: return
    x1, y1 = lerp(x0, x1, clamp(k)), lerp(y0, y1, clamp(k))
    ang = math.atan2(y1 - y0, x1 - x0); hl = w * 2.6 * U
    ex, ey = x1 - math.cos(ang) * hl * 0.7, y1 - math.sin(ang) * hl * 0.7
    for c_, grow in ((LINE, 1.0), (col, 0.0)):
        ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(ex, ey); ctx.set_line_width(w * U + 18 * U * grow); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, c_, 1); ctx.stroke()
        h = hl * (1 + 0.25 * grow)
        ctx.new_path(); ctx.move_to(x1 + math.cos(ang) * 10 * U * grow, y1 + math.sin(ang) * 10 * U * grow)
        ctx.line_to(x1 - math.cos(ang - 0.5) * h, y1 - math.sin(ang - 0.5) * h); ctx.line_to(x1 - math.cos(ang + 0.5) * h, y1 - math.sin(ang + 0.5) * h); ctx.close_path(); rgba(ctx, c_, 1); ctx.fill()

# ================================================================ les plans (un nouveau plan toutes les ~1,5 à 2 s)
# ================================================================ ép. 076 : le PÈRE NOËL et ses origines
SRED, SRED_D = (0.95, 0.13, 0.17), (0.60, 0.03, 0.09)
TAN, TAN_D = (0.84, 0.66, 0.44), (0.58, 0.40, 0.22)
SBLUE, SBLUE_D = (0.24, 0.50, 0.98), (0.08, 0.20, 0.62)
SGRN, SGRN_D = (0.20, 0.74, 0.40), (0.05, 0.40, 0.18)
FUR_D = (0.78, 0.84, 0.95)
BOOT = (0.13, 0.10, 0.12)
CREAM, CREAM_D = (1.0, 0.96, 0.86), (0.84, 0.76, 0.60)
NOSE = (1.0, 0.55, 0.55)
WOOD, WOOD_D = (0.72, 0.46, 0.24), (0.46, 0.26, 0.12)
PAPER, PAPER_D = (0.99, 0.94, 0.80), (0.86, 0.76, 0.56)
COATS = {"red": (SRED, SRED_D), "tan": (TAN, TAN_D), "blue": (SBLUE, SBLUE_D), "green": (SGRN, SGRN_D)}
_TAG = [False]

def puffs(ctx, pts, lw, a=1.0, col=WHITE, col_d=FUR_D):
    """Fourrure / barbe : union de cercles (x, y, r) avec un contour sombre commun et une ombre douce."""
    if a <= 0: return
    ctx.push_group()
    for (px, py, rr) in pts: dot(ctx, px, py, rr + lw, LINE, 1)
    for (px, py, rr) in pts: dot(ctx, px, py, rr, col_d, 1)
    for (px, py, rr) in pts: dot(ctx, px - 0.08 * rr, py - 0.12 * rr, rr * 0.84, col, 1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def old_face(ctx, s, T, mood="happy", look=(0, 0), ph=0.0, beard_len=1.0, lw=None):
    """Barbe blanche, yeux immenses, joues, moustache, nez rond, sourcils blancs (repère : centre de la tête, rayon s)."""
    lw = lw or 0.075 * s
    bpts = []
    for i in range(13):
        an = math.radians(-12 + i * 204 / 12)
        bpts.append((0.88 * s * math.cos(an), 0.30 * s + (0.95 + 0.35 * (beard_len - 1)) * s * math.sin(an), 0.31 * s))
    bpts += [(0, 0.78 * s, 0.56 * s), (-0.46 * s, 0.58 * s, 0.42 * s), (0.46 * s, 0.58 * s, 0.42 * s)]
    if beard_len > 1: bpts += [(0, (0.78 + 0.6 * (beard_len - 1)) * s, 0.45 * s)]
    puffs(ctx, bpts, lw)
    mode = {"joy": "joy", "shock": "shock"}.get(mood, "open")
    for sgn in (-1, 1):
        eye(ctx, sgn * 0.29 * s, -0.10 * s, 0.92 * s, mode, T + ph, look, 0.0, SKIN)
        ctx.new_path(); ell(ctx, sgn * 0.53 * s, 0.10 * s, 0.12 * s, 0.07 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.55); ctx.fill()
        ctx.new_path(); ell(ctx, sgn * 0.30 * s, -0.44 * s, 0.16 * s, 0.075 * s, -sgn * 0.12); ctx.set_line_width(0.6 * lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
    # bouche (sous la moustache)
    ctx.new_path()
    if mood in ("shock",):
        ell(ctx, 0, 0.47 * s, 0.09 * s, 0.11 * s)
    elif mood in ("joy", "shout", "laugh"):
        ctx.move_to(-0.17 * s, 0.36 * s); ctx.curve_to(-0.14 * s, 0.66 * s, 0.14 * s, 0.66 * s, 0.17 * s, 0.36 * s); ctx.close_path()
    else:
        ctx.move_to(-0.13 * s, 0.37 * s); ctx.curve_to(-0.10 * s, 0.56 * s, 0.10 * s, 0.56 * s, 0.13 * s, 0.37 * s); ctx.close_path()
    rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); ctx.set_line_width(0.6 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    if mood in ("joy", "shout", "laugh", "happy"):
        ctx.new_path(); ell(ctx, 0, (0.52 if mood == "happy" else 0.56) * s, 0.07 * s, 0.035 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    for sgn in (-1, 1):   # moustache
        wig = 0.04 * math.sin(T * 6 + ph)
        ctx.new_path(); ell(ctx, sgn * 0.20 * s, 0.28 * s, 0.25 * s, 0.115 * s, sgn * (0.24 + wig)); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
    circle(ctx, 0, 0.14 * s, 0.13 * s + 0.5 * lw, LINE, 1)
    ctx.new_path(); ctx.arc(0, 0.14 * s, 0.13 * s, 0, 2 * math.pi); gfill(ctx, 0, 0.14 * s, 0.13 * s, NOSE, (0.86, 0.30, 0.34)); ctx.fill()

ARMS = {   # (épaule, coude, main) pour chaque côté, en multiples de s ; « wave » : la main droite s'agite
    "down": (((-0.78, 1.30), (-1.15, 1.62), (-1.22, 2.05)), ((0.78, 1.30), (1.15, 1.62), (1.22, 2.05))),
    "up": (((-0.78, 1.25), (-1.35, 0.95), (-1.45, 0.42)), ((0.78, 1.25), (1.35, 0.95), (1.45, 0.42))),
    "wave": (((-0.78, 1.30), (-1.15, 1.62), (-1.22, 2.05)), ((0.78, 1.25), (1.38, 1.05), (1.42, 0.45))),
    "hold": (((-0.78, 1.30), (-1.05, 1.85), (-0.45, 1.85)), ((0.78, 1.30), (1.05, 1.85), (0.45, 1.85))),
    "proud": (((-0.78, 1.30), (-1.40, 1.55), (-0.88, 1.98)), ((0.78, 1.30), (1.40, 1.55), (0.88, 1.98))),
    "point": (((-0.78, 1.30), (-1.15, 1.62), (-1.22, 2.05)), ((0.78, 1.28), (1.30, 1.25), (1.75, 1.00))),
}

def _arms(ctx, s, T, arms, C, lw, front=True, sleeve=None):
    sl = sleeve or C
    for side, (sh, el, hd) in enumerate(ARMS[arms]):
        hx, hy = hd[0] * s, hd[1] * s
        if arms == "wave" and side == 1: hx += 0.10 * s * math.sin(T * 9); hy += 0.05 * s * math.cos(T * 9)
        if arms == "up": hy += 0.06 * s * math.sin(T * 8 + side * 3)
        limb(ctx, [(sh[0] * s, sh[1] * s), (el[0] * s, el[1] * s), (hx, hy)], 0.40 * s, sl)
        cx_, cy_ = lerp(el[0] * s, hx, 0.70), lerp(el[1] * s, hy, 0.70)
        puffs(ctx, [(cx_, cy_, 0.17 * s)], 0.6 * lw)
        hand(ctx, hx, hy, 0.19 * s, WHITE)

def santa(ctx, x, y, s, T, coat="red", mood="happy", arms="down", look=(0, 0), tilt=0.0, ph=0.0, a=1.0, sx=1.0, legs=True):
    """Père Noël mignon aux grands yeux : (x, y) = centre de la tête, s = rayon de la tête ; du pompon aux bottes ≈ 4,9 s."""
    if a <= 0 or s <= 0: return
    C, CD = COATS[coat] if isinstance(coat, str) else coat
    lw = 0.075 * s
    ctx.push_group(); ctx.save()
    ctx.translate(x, y + 0.035 * s * math.sin(T * 4.2 + ph)); ctx.rotate(tilt); ctx.scale(sx, 1.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if legs:
        ctx.new_path(); ell(ctx, 0, 2.98 * s, 1.20 * s, 0.16 * s); rgba(ctx, (0, 0, 0), 0.20); ctx.fill()
        for sgn in (-1, 1):
            ctx.new_path(); rrect(ctx, sgn * 0.42 * s - 0.22 * s, 2.35 * s, 0.44 * s, 0.40 * s, 0.10 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, CD, 1); ctx.fill()
            def bp(sgn=sgn):
                ctx.new_path(); rrect(ctx, sgn * 0.48 * s - 0.33 * s, 2.64 * s, 0.66 * s, 0.32 * s, 0.15 * s)
            outlined(ctx, bp, 2 * lw, (0.32, 0.26, 0.30), BOOT, sgn * 0.42 * s, 2.72 * s, 0.4 * s)
    def bodyp():
        ctx.new_path(); ctx.move_to(-0.62 * s, 1.02 * s)
        ctx.curve_to(-1.28 * s, 1.35 * s, -1.22 * s, 2.55 * s, -0.96 * s, 2.64 * s)
        ctx.line_to(0.96 * s, 2.64 * s)
        ctx.curve_to(1.22 * s, 2.55 * s, 1.28 * s, 1.35 * s, 0.62 * s, 1.02 * s); ctx.close_path()
    outlined(ctx, bodyp, 2 * lw, C, CD, -0.35 * s, 1.55 * s, 1.5 * s)
    ctx.save(); bodyp(); ctx.clip()
    ctx.rectangle(-0.17 * s, 0.9 * s, 0.34 * s, 1.9 * s); rgba(ctx, WHITE, 1); ctx.fill()
    ctx.rectangle(-1.5 * s, 1.88 * s, 3.0 * s, 0.27 * s); rgba(ctx, BOOT, 1); ctx.fill()
    ctx.restore()
    puffs(ctx, [(-0.96 * s + i * 0.192 * s, 2.62 * s, 0.13 * s) for i in range(11)], 0.5 * lw)
    ctx.new_path(); rrect(ctx, -0.23 * s, 1.83 * s, 0.46 * s, 0.37 * s, 0.07 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.new_path(); rrect(ctx, -0.11 * s, 1.93 * s, 0.22 * s, 0.17 * s, 0.03 * s); rgba(ctx, BOOT, 1); ctx.fill()
    _arms(ctx, s, T, arms, C, lw)
    # tête
    circle(ctx, 0, 0, s + lw, LINE, 1)
    ctx.new_path(); ctx.arc(0, 0, s, 0, 2 * math.pi); gfill(ctx, 0, 0, s, SKIN, SKIN_D); ctx.fill()
    fl = 0.10 * math.sin(T * 3.0 + ph)
    tipx, tipy = (1.10 + fl) * s, (-1.15 + 0.5 * fl) * s
    def hatp():
        ctx.new_path(); ctx.move_to(-0.94 * s, -0.66 * s)
        ctx.curve_to(-0.86 * s, -1.80 * s, 0.30 * s, -2.10 * s, tipx, tipy)
        ctx.curve_to(0.58 * s, -1.42 * s, 0.72 * s, -1.02 * s, 0.94 * s, -0.66 * s); ctx.close_path()
    outlined(ctx, hatp, 2 * lw, C, CD, -0.3 * s, -1.35 * s, 1.3 * s)
    old_face(ctx, s, T, mood, look, ph, 1.0, lw)
    puffs(ctx, [(-0.96 * s + i * 0.24 * s, -0.70 * s + 0.03 * s * math.sin(i * 1.7), 0.17 * s) for i in range(9)], 0.6 * lw)
    puffs(ctx, [(tipx, tipy + 0.05 * s, 0.22 * s)], 0.6 * lw)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def bishop(ctx, x, y, s, T, cape=SRED, cape_d=SRED_D, mitre=CREAM, mitre_d=CREAM_D, robe=CREAM, robe_d=CREAM_D, mood="happy",
           arms="down", look=(0, 0), tilt=0.0, ph=0.0, a=1.0, sx=1.0, staff=True):
    """Saint Nicolas, évêque : mitre, longue barbe, robe, cape, crosse dorée (même repère que santa)."""
    if a <= 0 or s <= 0: return
    lw = 0.075 * s
    ctx.push_group(); ctx.save()
    ctx.translate(x, y + 0.03 * s * math.sin(T * 3.6 + ph)); ctx.rotate(tilt); ctx.scale(sx, 1.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ell(ctx, 0, 2.98 * s, 1.30 * s, 0.16 * s); rgba(ctx, (0, 0, 0), 0.20); ctx.fill()
    if staff:   # crosse
        sx_ = 1.42 * s
        for col, w_ in ((LINE, 0.20 * s), (GOLD, 0.11 * s)):
            ctx.new_path(); ctx.move_to(sx_, 2.90 * s); ctx.line_to(sx_, -1.05 * s); ctx.arc_negative(sx_ - 0.26 * s, -1.05 * s, 0.26 * s, 0.0, -math.pi * 1.25)
            ctx.set_line_width(w_); rgba(ctx, col, 1); ctx.stroke()
    def robep():
        ctx.new_path(); ctx.move_to(-0.60 * s, 1.00 * s); ctx.line_to(-1.12 * s, 2.86 * s); ctx.line_to(1.12 * s, 2.86 * s); ctx.line_to(0.60 * s, 1.00 * s); ctx.close_path()
    outlined(ctx, robep, 2 * lw, robe, robe_d, -0.3 * s, 1.6 * s, 1.6 * s)
    ctx.save(); robep(); ctx.clip(); ctx.rectangle(-1.5 * s, 2.62 * s, 3 * s, 0.14 * s); rgba(ctx, GOLD, 1); ctx.fill(); ctx.restore()
    for sgn in (-1, 1):   # cape
        def capep(sgn=sgn):
            ctx.new_path(); ctx.move_to(sgn * 0.30 * s, 0.98 * s); ctx.curve_to(sgn * 1.10 * s, 1.05 * s, sgn * 1.35 * s, 1.90 * s, sgn * 1.28 * s, 2.55 * s)
            ctx.line_to(sgn * 0.62 * s, 2.40 * s); ctx.curve_to(sgn * 0.50 * s, 1.80 * s, sgn * 0.42 * s, 1.30 * s, sgn * 0.30 * s, 0.98 * s); ctx.close_path()
        outlined(ctx, capep, 2 * lw, cape, cape_d, sgn * 0.8 * s, 1.5 * s, 1.2 * s)
        ctx.new_path(); ctx.move_to(sgn * 0.62 * s, 2.40 * s); ctx.curve_to(sgn * 0.50 * s, 1.80 * s, sgn * 0.42 * s, 1.30 * s, sgn * 0.30 * s, 0.98 * s)
        ctx.set_line_width(0.10 * s); rgba(ctx, GOLD, 1); ctx.stroke()
    _arms(ctx, s, T, arms, cape, lw, sleeve=cape)
    circle(ctx, 0, 0, s + lw, LINE, 1)
    ctx.new_path(); ctx.arc(0, 0, s, 0, 2 * math.pi); gfill(ctx, 0, 0, s, SKIN, SKIN_D); ctx.fill()
    def mitp():
        ctx.new_path(); ctx.move_to(-0.66 * s, -0.58 * s); ctx.line_to(-0.62 * s, -1.30 * s); ctx.curve_to(-0.45 * s, -1.75 * s, -0.15 * s, -1.98 * s, 0, -2.12 * s)
        ctx.curve_to(0.15 * s, -1.98 * s, 0.45 * s, -1.75 * s, 0.62 * s, -1.30 * s); ctx.line_to(0.66 * s, -0.58 * s); ctx.close_path()
    outlined(ctx, mitp, 2 * lw, mitre, mitre_d, -0.2 * s, -1.4 * s, 1.2 * s)
    ctx.save(); mitp(); ctx.clip()
    ctx.rectangle(-0.10 * s, -2.2 * s, 0.20 * s, 1.7 * s); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.rectangle(-0.8 * s, -0.80 * s, 1.6 * s, 0.24 * s); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.restore()
    for (rx_, ry_, w_, h_) in ((-0.05, -1.62, 0.10, 0.44), (-0.17, -1.50, 0.34, 0.10)):   # petite croix dorée
        ctx.new_path(); ctx.rectangle(rx_ * s, ry_ * s, w_ * s, h_ * s); ctx.set_line_width(0.5 * lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, GOLD, 1); ctx.fill()
    old_face(ctx, s, T, mood, look, ph, 1.35, lw)
    if staff: hand(ctx, 1.42 * s, 1.55 * s, 0.19 * s, SKIN)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def stamp(ctx, s, x, y, size, col, T, t0, rot=-0.18, emoji=None):
    """Tampon qui s'écrase (zoom arrière rapide + secousse), cadre arrondi et texte."""
    k = pk(T, t0, 0.16)
    if k <= 0: return
    sc_ = 1.0 + 1.6 * (1 - k) + 0.05 * math.sin(math.pi * clamp((T - t0 - 0.16) / 0.2))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc_, sc_)
    font(ctx, size); tw = ctx.text_extents(s).width; ew = 1.05 * size if emoji else 0
    w_, h_ = tw + ew + 0.9 * size, 1.45 * size
    ctx.new_path(); rrect(ctx, -w_ / 2, -h_ / 2, w_, h_, 0.25 * size); rgba(ctx, WHITE, 0.92 * k); ctx.fill_preserve()
    ctx.set_line_width(0.16 * size); rgba(ctx, col, k); ctx.stroke()
    text(ctx, s, -ew / 2, 0.02 * size, size, col, k)
    if emoji: draw_emoji(ctx, emoji, tw / 2 - ew / 2 + 0.75 * size, 0, 0.95 * size, k)
    ctx.restore()

SNOW = [(_rnd.Random(76 + i).random(), _rnd.Random(176 + i).random(), _rnd.Random(276 + i).uniform(0.5, 1.2)) for i in range(40)]
def snow(ctx, T, a=0.9, sp=0.06):
    for (fx, fy, r) in SNOW:
        y_ = (fy + T * sp * r) % 1.0
        dot(ctx, W * fx + 18 * U * math.sin(T * 1.5 + fx * 9), H * y_, 9 * U * r, WHITE, a * (0.5 + 0.5 * r))

def night_bg(ctx, T, c0=(0.16, 0.20, 0.52), c1=(0.03, 0.04, 0.16), moon_xy=(0.76, 0.20)):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c0); ctx.set_source(g); ctx.paint()
    stars(ctx, T); moon(ctx, W * moon_xy[0], H * moon_xy[1], W * 0.075)


# ================================================================ ép. 077 : les rennes (dessins maison)
FUR, FUR_DK = (0.76, 0.50, 0.28), (0.48, 0.29, 0.15)        # pelage du renne
MUZ, MUZ_D = (0.99, 0.90, 0.76), (0.86, 0.70, 0.54)          # museau, poitrail
ANT, ANT_D = (1.0, 0.92, 0.74), (0.80, 0.64, 0.42)           # bois
RNOSE, RNOSE_D = (1.0, 0.16, 0.20), (0.62, 0.0, 0.06)        # nez rouge de Rudolph
BOW, BOW_D = (1.0, 0.42, 0.72), (0.84, 0.16, 0.50)           # nœud rose
HOOF = (0.24, 0.16, 0.13)
OTHER = {"deer": ((0.84, 0.56, 0.30), (0.60, 0.36, 0.18)), "elk": ((0.90, 0.72, 0.48), (0.62, 0.44, 0.26)),
         "moose": ((0.44, 0.30, 0.22), (0.26, 0.17, 0.12))}

def antler(ctx, bx, by, sgn, L, lw):
    """Bois ramifié de taille L, qui part de (bx, by) vers le haut et l'extérieur (sgn = -1 : gauche, +1 : droite)."""
    if L <= 2: return
    def p():
        ctx.new_path(); ctx.move_to(bx, by)
        ctx.curve_to(bx + sgn * 0.30 * L, by - 0.55 * L, bx + sgn * 0.85 * L, by - 0.80 * L, bx + sgn * 0.95 * L, by - 1.45 * L)
        ctx.move_to(bx + sgn * 0.20 * L, by - 0.40 * L); ctx.curve_to(bx + sgn * 0.06 * L, by - 0.70 * L, bx - sgn * 0.02 * L, by - 0.86 * L, bx + sgn * 0.03 * L, by - 1.06 * L)
        ctx.move_to(bx + sgn * 0.58 * L, by - 0.72 * L); ctx.curve_to(bx + sgn * 0.48 * L, by - 1.00 * L, bx + sgn * 0.46 * L, by - 1.16 * L, bx + sgn * 0.52 * L, by - 1.34 * L)
        ctx.move_to(bx + sgn * 0.80 * L, by - 0.95 * L); ctx.curve_to(bx + sgn * 1.05 * L, by - 1.00 * L, bx + sgn * 1.20 * L, by - 1.06 * L, bx + sgn * 1.30 * L, by - 1.20 * L)
        ctx.move_to(bx + sgn * 0.93 * L, by - 1.30 * L); ctx.line_to(bx + sgn * 1.13 * L, by - 1.56 * L)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    p(); ctx.set_line_width(0.18 * L + 2 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    p(); ctx.set_line_width(0.18 * L); rgba(ctx, ANT_D, 1); ctx.stroke()
    ctx.save(); ctx.translate(-0.025 * L, -0.03 * L); p(); ctx.set_line_width(0.10 * L); rgba(ctx, ANT, 1); ctx.stroke(); ctx.restore()

def bow(ctx, x, y, r, k=1.0):
    """Nœud rose (deux boucles, deux pans, le nœud), qui apparaît avec un rebond (k)."""
    if k <= 0 or r <= 0: return
    scaled(ctx, x, y, k)
    lw = 0.12 * r
    for sgn in (-1, 1):
        def tail(sgn=sgn):
            ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + sgn * 0.55 * r, y + 1.05 * r); ctx.line_to(x + sgn * 0.20 * r, y + 0.95 * r); ctx.close_path()
        outlined(ctx, tail, 2 * lw, BOW, BOW_D, x, y + 0.5 * r, r)
    for sgn in (-1, 1):
        def loop(sgn=sgn):
            ctx.new_path(); ctx.move_to(x, y)
            ctx.curve_to(x + sgn * 0.6 * r, y - 0.95 * r, x + sgn * 1.35 * r, y - 0.55 * r, x + sgn * 1.15 * r, y + 0.05 * r)
            ctx.curve_to(x + sgn * 1.0 * r, y + 0.55 * r, x + sgn * 0.45 * r, y + 0.35 * r, x, y); ctx.close_path()
        outlined(ctx, loop, 2 * lw, BOW, BOW_D, x + sgn * 0.6 * r, y - 0.2 * r, r)
    circle(ctx, x, y, 0.32 * r + lw, LINE, 1); ctx.new_path(); ctx.arc(x, y, 0.32 * r, 0, 2 * math.pi); gfill(ctx, x, y, 0.32 * r, BOW, BOW_D); ctx.fill()
    ctx.restore()

def lashes(ctx, ex, ey, es, sgn, lw):
    """Trois cils recourbés sur le bord extérieur de l'œil (repère de eye() : demi-axes 0,242 es × 0,297 es)."""
    rx, ry = 0.25 * es, 0.31 * es
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, an in enumerate((-60, -32, -6)):
        a_ = math.radians(an)
        x0, y0 = ex + sgn * rx * math.cos(a_), ey + ry * math.sin(a_)
        L = 0.16 * es
        ctx.new_path(); ctx.move_to(x0, y0)
        ctx.curve_to(x0 + sgn * 0.6 * L * math.cos(a_), y0 + 0.6 * L * math.sin(a_) - 0.25 * L, x0 + sgn * L * math.cos(a_ - 0.4), y0 + L * math.sin(a_ - 0.4), x0 + sgn * 1.1 * L * math.cos(a_ - 0.55), y0 + 1.1 * L * math.sin(a_ - 0.55) - 0.05 * L)
        ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()

def deer(ctx, x, y, s, T, ant=1.0, girl=False, red=False, bowk=0.0, mood="happy", look=(0, 0), ph=0.0, a=1.0,
         fur=None, drop=None, body=True, shiver=0.0, tilt=0.0, muzzle=1.0, glow_ant=0.0):
    """Renne mignon de face : (x, y) = centre de la tête, s = rayon de la tête ; des bois (ant = 1) aux sabots ≈ 5 s.
    ant = taille des bois (0 : sans bois) ; drop = (dx, dy, rot) en multiples de s : les bois se détachent et tombent ;
    girl = cils ; bowk = nœud rose (0 → 1) ; red = nez rouge lumineux ; glow_ant = halo doré sur les bois."""
    if a <= 0 or s <= 0: return
    C, CD = fur or (FUR, FUR_DK)
    lw = 0.075 * s
    ctx.push_group(); ctx.save()
    ctx.translate(x + shiver * 0.035 * s * math.sin(T * 63), y + 0.03 * s * math.sin(T * 3.8 + ph)); ctx.rotate(tilt)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if body:
        ctx.new_path(); ell(ctx, 0, 2.80 * s, 1.20 * s, 0.15 * s); rgba(ctx, (0, 0, 0), 0.18); ctx.fill()
        for sgn in (-1, 1):                                   # pattes arrière
            ctx.new_path(); rrect(ctx, sgn * 0.66 * s - 0.15 * s, 1.95 * s, 0.30 * s, 0.70 * s, 0.13 * s); ctx.set_line_width(2 * lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, CD, 1); ctx.fill()
            ctx.new_path(); rrect(ctx, sgn * 0.66 * s - 0.17 * s, 2.52 * s, 0.34 * s, 0.20 * s, 0.07 * s); rgba(ctx, HOOF, 1); ctx.fill()
        def bodyp():
            ctx.new_path(); ctx.move_to(-0.55 * s, 0.70 * s)
            ctx.curve_to(-1.15 * s, 0.95 * s, -1.10 * s, 2.30 * s, -0.70 * s, 2.36 * s); ctx.line_to(0.70 * s, 2.36 * s)
            ctx.curve_to(1.10 * s, 2.30 * s, 1.15 * s, 0.95 * s, 0.55 * s, 0.70 * s); ctx.close_path()
        outlined(ctx, bodyp, 2 * lw, C, CD, -0.3 * s, 1.3 * s, 1.4 * s)
        ctx.new_path(); ell(ctx, 0, 1.70 * s, 0.46 * s, 0.55 * s); rgba(ctx, MUZ, 0.95); ctx.fill()
        for sgn in (-1, 1):                                   # pattes avant
            ctx.new_path(); rrect(ctx, sgn * 0.30 * s - 0.15 * s, 2.05 * s, 0.30 * s, 0.68 * s, 0.13 * s); ctx.set_line_width(2 * lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, C, 1); ctx.fill()
            ctx.new_path(); rrect(ctx, sgn * 0.30 * s - 0.18 * s, 2.58 * s, 0.36 * s, 0.20 * s, 0.07 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, HOOF, 1); ctx.fill()
        puffs(ctx, [(-0.30 * s, 0.95 * s, 0.24 * s), (0.0, 1.02 * s, 0.28 * s), (0.30 * s, 0.95 * s, 0.24 * s), (0.0, 1.28 * s, 0.20 * s)], 0.6 * lw, 1.0, MUZ, MUZ_D)
    for sgn in (-1, 1):                                       # oreilles
        flap = 0.10 * math.sin(T * 2.3 + ph + sgn)
        ctx.save(); ctx.translate(sgn * 0.92 * s, -0.30 * s); ctx.rotate(sgn * (-0.38 + flap))
        def ear(): ctx.new_path(); ell(ctx, sgn * 0.26 * s, 0, 0.40 * s, 0.19 * s)
        outlined(ctx, ear, 2 * lw, C, CD, sgn * 0.2 * s, -0.05 * s, 0.4 * s)
        ctx.new_path(); ell(ctx, sgn * 0.30 * s, 0.01 * s, 0.24 * s, 0.09 * s); rgba(ctx, (1.0, 0.68, 0.72), 1); ctx.fill()
        ctx.restore()
    if ant > 0:                                               # bois (derrière la tête)
        if glow_ant > 0: glow(ctx, 0, -1.6 * s, 1.9 * s * ant, YEL, 0.45 * glow_ant)
        for sgn in (-1, 1):
            bx, by = sgn * 0.40 * s, -0.66 * s
            if drop:
                dx, dy, rot = drop
                ctx.save(); ctx.translate(bx + sgn * dx * s, by + dy * s); ctx.rotate(sgn * rot); antler(ctx, 0, 0, sgn, s * ant, lw); ctx.restore()
            else: antler(ctx, bx, by, sgn, s * ant, lw)
    def headp(): ctx.new_path(); ell(ctx, 0, 0, 1.0 * s, 0.90 * s)
    outlined(ctx, headp, 2 * lw, C, CD, -0.25 * s, -0.25 * s, 1.1 * s)
    if red: glow(ctx, 0, 0.30 * s, (0.80 + 0.15 * math.sin(T * 4 + ph)) * s, RNOSE, 0.45)   # lueur du nez, sous les yeux
    ctx.new_path(); ell(ctx, 0, -0.62 * s, 0.30 * s, 0.16 * s); rgba(ctx, mix(C, WHITE, 0.25), 0.8); ctx.fill()   # touffe claire sur le front
    # yeux
    mode = {"joy": "joy", "shock": "shock"}.get(mood, "open")
    for sgn in (-1, 1):
        ex, ey = sgn * 0.40 * s, -0.12 * s
        if mood == "wink" and sgn == 1: eye(ctx, ex, ey, 1.10 * s, "joy", T + ph, look, 0.0, C)
        else: eye(ctx, ex, ey, 1.10 * s, mode, T + ph, look, 0.0, C)
        if girl and mode != "joy": lashes(ctx, ex, ey, 1.10 * s, sgn, 0.05 * s)
        ctx.new_path(); ell(ctx, sgn * 0.66 * s, 0.24 * s, 0.14 * s, 0.08 * s); rgba(ctx, (1.0, 0.42, 0.52), 0.55); ctx.fill()
    # museau, nez, bouche
    mz = muzzle
    ctx.new_path(); ell(ctx, 0, 0.46 * s, 0.50 * s * mz, 0.34 * s * mz); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, MUZ, 1); ctx.fill()
    ny = 0.30 * s
    if red:
        glow(ctx, 0, ny, 0.42 * s, RNOSE, 0.45)
        sphere(ctx, 0, ny, 0.21 * s, RNOSE, RNOSE_D, 0.06 * s)
        circle(ctx, -0.07 * s, ny - 0.08 * s, 0.055 * s, WHITE, 0.9)
    else:
        sphere(ctx, 0, ny, 0.16 * s, (0.40, 0.26, 0.22), (0.14, 0.08, 0.07), 0.05 * s)
        circle(ctx, -0.05 * s, ny - 0.06 * s, 0.04 * s, WHITE, 0.8)
    my = 0.60 * s
    ctx.new_path()
    if mood == "shock": ell(ctx, 0, my + 0.02 * s, 0.07 * s, 0.09 * s); rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); ctx.set_line_width(0.6 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood in ("joy", "wink", "proud"):
        ctx.move_to(-0.17 * s, my - 0.06 * s); ctx.curve_to(-0.14 * s, my + 0.20 * s, 0.14 * s, my + 0.20 * s, 0.17 * s, my - 0.06 * s); ctx.close_path()
        rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); ctx.set_line_width(0.6 * lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, 0, my + 0.08 * s, 0.07 * s, 0.035 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    elif mood == "sad":
        ctx.move_to(-0.12 * s, my + 0.06 * s); ctx.curve_to(-0.06 * s, my - 0.04 * s, 0.06 * s, my - 0.04 * s, 0.12 * s, my + 0.06 * s); ctx.set_line_width(0.7 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood == "oops":
        ctx.move_to(-0.15 * s, my); ctx.curve_to(-0.07 * s, my + 0.05 * s, 0.0, my - 0.04 * s, 0.07 * s, my + 0.02 * s); ctx.line_to(0.15 * s, my - 0.02 * s); ctx.set_line_width(0.7 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.move_to(-0.13 * s, my - 0.04 * s); ctx.curve_to(-0.06 * s, my + 0.08 * s, 0.06 * s, my + 0.08 * s, 0.13 * s, my - 0.04 * s); ctx.set_line_width(0.7 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    if bowk > 0: bow(ctx, 0, -0.86 * s, 0.30 * s, bowk)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def rprof(ctx, x, y, s, T, ph=0.0, ant=1.0, girl=False, red=False, bowk=0.0, gallop=True, head_down=0.0, dig=False, flip=False,
          a=1.0, mood="happy", glow_ant=0.0, fur=None, look=(0.6, 0)):
    """Renne mignon de profil (tête à droite ; flip : à gauche) ; (x, y) = centre du corps, s = demi-longueur du corps."""
    if a <= 0 or s <= 0: return
    C, CD = fur or (FUR, FUR_DK)
    lw = 0.12 * s
    ctx.push_group(); ctx.save()
    if flip: ctx.translate(x, 0); ctx.scale(-1, 1); ctx.translate(-x, 0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    gal = math.sin(T * 11 + ph) if gallop else 0.0
    if not gallop: ctx.new_path(); ell(ctx, x, y + 1.02 * s, 1.15 * s, 0.10 * s); rgba(ctx, (0, 0, 0), 0.16); ctx.fill()
    for i, (lx, sgn) in enumerate(((-0.55, 1), (-0.35, -1), (0.45, 1), (0.65, -1))):
        an = 0.55 * gal * sgn
        if dig and i == 3: an = -0.9 + 0.55 * math.sin(T * 14)        # la patte avant gratte la neige
        x0, y0 = x + lx * s, y + 0.25 * s
        x1, y1 = x0 + math.sin(an) * 0.75 * s, y0 + math.cos(an) * 0.75 * s
        ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x1, y1)
        ctx.set_line_width(0.22 * s + lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.22 * s); rgba(ctx, CD if i % 2 else C, 1); ctx.stroke()
        circle(ctx, x1, y1, 0.13 * s, HOOF, 1)
    def bp(): ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.50 * s, -0.06)
    outlined(ctx, bp, 2 * lw, C, CD, x - 0.3 * s, y - 0.2 * s, s)
    ctx.new_path(); ell(ctx, x + 0.10 * s, y + 0.22 * s, 0.62 * s, 0.20 * s, -0.06); rgba(ctx, MUZ, 0.85); ctx.fill()
    puffs(ctx, [(x - 0.97 * s, y - 0.25 * s, 0.17 * s)], 0.5 * lw, 1.0, MUZ, MUZ_D)
    # cou + tête (pivotent vers le sol : head_down)
    pvx, pvy = x + 0.55 * s, y - 0.05 * s
    ctx.save(); ctx.translate(pvx, pvy); ctx.rotate(1.05 * head_down); ctx.translate(-pvx, -pvy)
    nx, ny = x + 0.85 * s, y - 0.58 * s
    ctx.new_path(); ctx.move_to(x + 0.50 * s, y - 0.08 * s); ctx.line_to(nx, ny); ctx.set_line_width(0.48 * s + lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.48 * s); rgba(ctx, C, 1); ctx.stroke()
    puffs(ctx, [(x + 0.72 * s, y - 0.20 * s, 0.16 * s), (x + 0.80 * s, y - 0.02 * s, 0.14 * s)], 0.5 * lw, 1.0, MUZ, MUZ_D)
    hx, hy = x + 1.08 * s, y - 0.82 * s
    if ant > 0:
        if glow_ant > 0: glow(ctx, hx - 0.3 * s, hy - 0.9 * s, 1.2 * s * ant, YEL, 0.45 * glow_ant)
        ctx.save(); ctx.translate(hx + 0.10 * s, hy - 0.30 * s); ctx.rotate(0.30); antler(ctx, 0, 0, -1, 0.62 * s * ant, 0.5 * lw); ctx.restore()
        ctx.save(); ctx.translate(hx - 0.10 * s, hy - 0.30 * s); ctx.rotate(-0.05); antler(ctx, 0, 0, -1, 0.66 * s * ant, 0.5 * lw); ctx.restore()
    ctx.save(); ctx.translate(hx - 0.30 * s, hy - 0.18 * s); ctx.rotate(-0.55 + 0.08 * math.sin(T * 2.5 + ph))
    def ear(): ctx.new_path(); ell(ctx, -0.16 * s, 0, 0.22 * s, 0.10 * s)
    outlined(ctx, ear, 2 * lw, C, CD, -0.1 * s, 0, 0.2 * s); ctx.restore()
    def hp(): ctx.new_path(); ell(ctx, hx, hy, 0.44 * s, 0.40 * s)
    outlined(ctx, hp, 2 * lw, C, CD, hx - 0.1 * s, hy - 0.1 * s, 0.5 * s)
    ctx.new_path(); ell(ctx, hx + 0.38 * s, hy + 0.10 * s, 0.23 * s, 0.18 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, MUZ, 1); ctx.fill()
    if red:
        glow(ctx, hx + 0.58 * s, hy + 0.04 * s, 0.55 * s, RNOSE, 0.6)
        sphere(ctx, hx + 0.58 * s, hy + 0.04 * s, 0.11 * s, RNOSE, RNOSE_D, 0.03 * s)
    else: circle(ctx, hx + 0.56 * s, hy + 0.04 * s, 0.085 * s, LINE, 1)
    ctx.new_path(); ctx.move_to(hx + 0.32 * s, hy + 0.20 * s); ctx.curve_to(hx + 0.38 * s, hy + 0.26 * s, hx + 0.46 * s, hy + 0.26 * s, hx + 0.52 * s, hy + 0.20 * s)
    ctx.set_line_width(0.4 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    mode = {"joy": "joy", "shock": "shock"}.get(mood, "open")
    eye(ctx, hx + 0.06 * s, hy - 0.07 * s, 0.78 * s, mode, T + ph, look, 0.0, C)
    if girl and mode != "joy": lashes(ctx, hx + 0.06 * s, hy - 0.07 * s, 0.78 * s, -1, 0.035 * s)
    ctx.new_path(); ell(ctx, hx - 0.14 * s, hy + 0.16 * s, 0.09 * s, 0.05 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.6); ctx.fill()
    if bowk > 0: bow(ctx, hx - 0.30 * s, hy - 0.38 * s, 0.17 * s, bowk)
    ctx.restore()
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def sleigh(ctx, x, y, s, T):
    """Traîneau rouge et or avec le Père Noël (s = rayon de sa tête) — repris de l'ép. 076."""
    santa(ctx, x, y - 0.2 * s, s, T, "red", "joy", "wave", legs=False)
    def p():
        ctx.new_path(); ctx.move_to(x - 1.7 * s, y + 0.7 * s); ctx.curve_to(x - 2.3 * s, y - 0.6 * s, x - 1.6 * s, y - 0.4 * s, x - 1.4 * s, y + 0.5 * s)
        ctx.line_to(x + 1.6 * s, y + 0.9 * s); ctx.curve_to(x + 1.9 * s, y + 1.6 * s, x + 1.4 * s, y + 2.1 * s, x + 0.6 * s, y + 2.1 * s); ctx.line_to(x - 1.3 * s, y + 2.1 * s); ctx.close_path()
    outlined(ctx, p, 0.16 * s, SRED, SRED_D, x - 0.6 * s, y + 0.8 * s, 2.2 * s)
    ctx.new_path(); ctx.move_to(x - 1.6 * s, y + 1.35 * s); ctx.line_to(x + 1.4 * s, y + 1.35 * s); ctx.set_line_width(0.12 * s); rgba(ctx, GOLD, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - 1.9 * s, y + 2.45 * s); ctx.line_to(x + 1.5 * s, y + 2.45 * s); ctx.curve_to(x + 2.3 * s, y + 2.45 * s, x + 2.4 * s, y + 1.9 * s, x + 2.0 * s, y + 1.75 * s)
    ctx.set_line_width(0.30 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.16 * s); rgba(ctx, GOLD, 1); ctx.stroke()
    for xx in (-1.0, 0.6):
        ctx.new_path(); ctx.move_to(x + xx * s, y + 2.1 * s); ctx.line_to(x + xx * s, y + 2.45 * s); ctx.set_line_width(0.14 * s); rgba(ctx, GOLD, 1); ctx.stroke()

# ---- décors
def pine(ctx, x, y, h, col=(0.10, 0.52, 0.42), a=1.0):
    """Sapin (3 étages) avec de la neige sur les branches ; (x, y) = pied du tronc."""
    ctx.push_group()
    ctx.rectangle(x - 0.05 * h, y - 0.12 * h, 0.10 * h, 0.12 * h); rgba(ctx, (0.40, 0.24, 0.14), 1); ctx.fill()
    for k in range(3):
        yb = y - 0.10 * h - k * 0.27 * h; w_ = (0.44 - 0.10 * k) * h
        ctx.new_path(); ctx.move_to(x - w_, yb); ctx.line_to(x, yb - 0.42 * h); ctx.line_to(x + w_, yb); ctx.close_path(); rgba(ctx, col, 1); ctx.fill()
        ctx.new_path(); ctx.move_to(x - 0.55 * w_, yb - 0.17 * h); ctx.line_to(x, yb - 0.42 * h); ctx.line_to(x + 0.55 * w_, yb - 0.17 * h)
        ctx.curve_to(x + 0.2 * w_, yb - 0.12 * h, x - 0.2 * w_, yb - 0.22 * h, x - 0.55 * w_, yb - 0.17 * h); rgba(ctx, WHITE, 0.92); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

TREES = [(0.06, 0.62, 0.20), (0.20, 0.60, 0.15), (0.80, 0.61, 0.18), (0.95, 0.60, 0.22), (0.34, 0.595, 0.10), (0.66, 0.595, 0.11)]
def hills(ctx, y0, col=(0.97, 0.99, 1.0), col_d=(0.78, 0.87, 0.98)):
    ctx.new_path(); ell(ctx, W * 0.15, H * y0 + 0.09 * H, W * 0.75, 0.11 * H); rgba(ctx, col_d, 1); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.85, H * y0 + 0.10 * H, W * 0.80, 0.12 * H); rgba(ctx, mix(col, col_d, 0.35), 1); ctx.fill()
    ctx.rectangle(0, H * y0 + 0.07 * H, W, H); rgba(ctx, col, 1); ctx.fill()
    ctx.rectangle(0, H * y0 + 0.07 * H, W, 6 * U); rgba(ctx, WHITE, 0.9); ctx.fill()

def winter_bg(ctx, T, y0=0.62, night=False, trees=True, c0=(0.36, 0.72, 1.0), c1=(0.86, 0.95, 1.0), snow_a=0.85, snow_sp=0.06):
    if night: night_bg(ctx, T, moon_xy=(0.78, 0.30))
    else:
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(0.6, *c1); ctx.set_source(g); ctx.paint()
        glow(ctx, W * 0.46, H * 0.40, W * 0.70, WHITE, 0.45)
    if trees:
        for (fx, fy, fh) in TREES: pine(ctx, W * fx, H * fy, H * fh, (0.08, 0.42, 0.40) if night else (0.12, 0.58, 0.46), 0.95)
    hills(ctx, y0, (0.86, 0.90, 1.0) if night else (0.98, 0.99, 1.0), (0.60, 0.68, 0.92) if night else (0.78, 0.87, 0.98))
    snow(ctx, T, snow_a, snow_sp)

LEAVES = [(_rnd.Random(77 + i).random(), _rnd.Random(177 + i).random(), _rnd.Random(277 + i).uniform(0.6, 1.2), _rnd.Random(377 + i).random() * 6.28) for i in range(22)]
LEAFC = [(1.0, 0.55, 0.10), (0.95, 0.30, 0.12), (1.0, 0.80, 0.20), (0.85, 0.40, 0.10)]
def leaf_shape(ctx, x, y, r, rot, col):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); ctx.move_to(0, -r); ctx.curve_to(0.8 * r, -0.5 * r, 0.6 * r, 0.6 * r, 0, r); ctx.curve_to(-0.6 * r, 0.6 * r, -0.8 * r, -0.5 * r, 0, -r)
    rgba(ctx, col, 1); ctx.fill_preserve(); ctx.set_line_width(4 * U); rgba(ctx, mix(col, (0, 0, 0), 0.35), 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, -0.8 * r); ctx.line_to(0, 0.9 * r); ctx.set_line_width(3 * U); ctx.stroke(); ctx.restore()

def fall_bg(ctx, T):
    bg(ctx, T, (1.0, 0.86, 0.52), (0.96, 0.42, 0.18), 0.46, 0.40, rays=True)
    for (fx, fy, fh) in TREES[:4]:
        x_, y_ = W * fx, H * fy
        ctx.rectangle(x_ - 0.03 * H, y_ - 0.12 * H, 0.06 * H * fh / 0.2, 0.14 * H); rgba(ctx, (0.45, 0.26, 0.14), 1); ctx.fill()
        for k in range(5): circle(ctx, x_ + 0.06 * H * math.cos(k * 1.3), y_ - 0.17 * H + 0.05 * H * math.sin(k * 1.9), 0.075 * H, LEAFC[k % 4], 1)
    hills(ctx, 0.62, (0.98, 0.78, 0.48), (0.90, 0.58, 0.30))
    for i, (fx, fy, r, ph) in enumerate(LEAVES):
        y_ = (fy + T * 0.07 * r) % 1.0
        leaf_shape(ctx, W * fx + 30 * U * math.sin(T * 1.7 + ph), H * y_, 26 * U * r, T * 1.5 * r + ph, LEAFC[i % 4])

def sign_badge(ctx, x, y, r, emo_name, col, T, t0, a=1.0):
    """Pastille ♀ / ♂ qui apparaît avec un rebond."""
    sc_ = popk(T, t0, 0.28)
    if sc_ <= 0 or a <= 0: return
    scaled(ctx, x, y, sc_)
    circle(ctx, x, y, r + 9 * U, LINE, a); sphere(ctx, x, y, r, col, mix(col, (0, 0, 0), 0.30), 0.02 * r)
    draw_emoji(ctx, emo_name, x, y, 1.15 * r, a)
    ctx.restore()

def label_pill(ctx, s_, x, y, col, size, a=1.0, fg=DARK, emoji=None):
    pill(ctx, s_, x, y, col, size, a, fg, emoji)

# ---- les plans
RX, RY, RS = W * 0.46, H * 0.465, W * 0.175          # image 1 : Rudolph en grand (des bois aux sabots ≈ 0,47 H)


# ================================================================ ép. 079 : la super Lune de Noël (dessins maison)
MOONC, MOONC_D = (1.0, 0.97, 0.84), (0.94, 0.78, 0.46)        # lune claire, ombre dorée
CRATER = (0.93, 0.82, 0.58)
SKY0, SKY1 = (0.03, 0.03, 0.18), (0.20, 0.14, 0.52)           # nuit : haut → horizon
CYANT = (0.45, 0.92, 1.0)
LIGHTC = [(1.0, 0.82, 0.30), (1.0, 0.35, 0.40), (0.45, 1.0, 0.55), (0.50, 0.80, 1.0), (1.0, 0.55, 0.85)]
CRATERS = [(-0.44, -0.30, 0.15), (0.30, -0.46, 0.11), (0.52, 0.06, 0.12), (-0.10, 0.60, 0.10), (-0.58, 0.24, 0.08), (0.26, 0.60, 0.07), (-0.20, -0.62, 0.07)]

def cute_moon(ctx, x, y, r, T, mood="happy", look=(0, 0), glow_k=1.0, ph=0.0, a=1.0):
    """La Lune mignonne aux grands yeux (r = rayon)."""
    if a <= 0 or r <= 0: return
    ctx.push_group()
    glow(ctx, x, y, r * 2.2, (1.0, 0.90, 0.55), 0.38 * glow_k)
    glow(ctx, x, y, r * 1.45, WHITE, 0.30 * glow_k)
    def p(): ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    outlined(ctx, p, 0.05 * r, MOONC, MOONC_D, x, y, r)
    for (dx, dy, rr) in CRATERS:
        ctx.new_path(); ell(ctx, x + dx * r, y + dy * r, rr * r, rr * r * 0.86); rgba(ctx, CRATER, 0.65); ctx.fill()
        ctx.new_path(); ctx.arc(x + dx * r, y + dy * r, rr * r * 0.86, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.018 * r); rgba(ctx, WHITE, 0.7); ctx.stroke()
    face(ctx, x, y + 0.04 * r, 0.62 * r, T, mood, look, skin=MOONC, ph=ph)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def earth_char(ctx, x, y, r, T, mood="happy", look=(0, 0), ph=0.0):
    circle(ctx, x, y, r * 1.05, LINE, 1)
    earth(ctx, x, y, r)
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    g = cairo.RadialGradient(x - 0.35 * r, y - 0.40 * r, 0.05 * r, x, y, 1.1 * r)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.35); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 0, 0, 0.2, 0.35)
    ctx.set_source(g); ctx.paint(); ctx.restore()
    face(ctx, x, y + 0.08 * r, 0.56 * r, T, mood, look, skin=SEA, ph=ph)

def sun_disc(ctx, x, y, r, T, a=1.0):
    if a <= 0: return
    ctx.push_group()
    glow(ctx, x, y, r * 2.6, ORANGE, 0.45); glow(ctx, x, y, r * 1.7, YEL, 0.55)
    for i in range(14):
        an = i * 2 * math.pi / 14 + T * 0.25
        ctx.new_path(); ctx.move_to(x + math.cos(an - 0.09) * r * 1.08, y + math.sin(an - 0.09) * r * 1.08)
        ctx.line_to(x + math.cos(an) * r * 1.50, y + math.sin(an) * r * 1.50)
        ctx.line_to(x + math.cos(an + 0.09) * r * 1.08, y + math.sin(an + 0.09) * r * 1.08); ctx.close_path(); rgba(ctx, YEL, 0.9); ctx.fill()
    sphere(ctx, x, y, r, (1.0, 0.86, 0.25), (1.0, 0.52, 0.05))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def rays(ctx, x, y, T, a=0.08, n=18, col=WHITE):
    for i in range(n):
        an = i * 2 * math.pi / n + T * 0.18
        ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, H, an, an + math.pi / n * 0.8); ctx.close_path(); rgba(ctx, col, a); ctx.fill()

def night_sky(ctx, T, top=SKY0, hor=SKY1, y1=0.68):
    g = cairo.LinearGradient(0, 0, 0, H * y1); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *hor); ctx.set_source(g); ctx.paint()
    glow(ctx, W * 0.10, H * 0.50, W * 0.60, PURPLE, 0.22); glow(ctx, W * 0.92, H * 0.56, W * 0.55, CYAN, 0.14)
    stars(ctx, T)

def space_bg(ctx, T):
    g = cairo.RadialGradient(W * 0.5, H * 0.45, 10, W * 0.5, H * 0.45, H * 0.72)
    g.add_color_stop_rgb(0, 0.22, 0.12, 0.46); g.add_color_stop_rgb(0.6, 0.07, 0.05, 0.24); g.add_color_stop_rgb(1, 0.01, 0.02, 0.08)
    ctx.set_source(g); ctx.paint()
    glow(ctx, W * 0.15, H * 0.28, W * 0.55, PINK, 0.16); glow(ctx, W * 0.88, H * 0.72, W * 0.60, CYAN, 0.14)
    stars(ctx, T)

def dusk_sky(ctx, T, stops, y1=0.66, star_a=0.0):
    g = cairo.LinearGradient(0, 0, 0, H * y1)
    for (p_, c_) in stops: g.add_color_stop_rgb(p_, *c_)
    ctx.set_source(g); ctx.paint()
    if star_a > 0: stars(ctx, T, star_a)
SUNSET = [(0, (0.26, 0.12, 0.50)), (0.55, (0.96, 0.38, 0.55)), (1, (1.0, 0.72, 0.32))]
DUSK = [(0, (0.07, 0.06, 0.28)), (0.62, (0.38, 0.22, 0.66)), (1, (0.96, 0.52, 0.58))]
NIGHTFALL = [(0, (0.04, 0.05, 0.22)), (0.70, (0.22, 0.22, 0.62)), (1, (0.58, 0.46, 0.86))]

def snow_hills(ctx, y0, c_back=(0.62, 0.58, 0.92), c_front=(0.94, 0.94, 1.0)):
    ctx.new_path(); ell(ctx, W * 0.20, H * y0 + 0.04 * H, W * 0.78, 0.07 * H); rgba(ctx, c_back, 1); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.88, H * y0 + 0.05 * H, W * 0.72, 0.08 * H); rgba(ctx, mix(c_back, c_front, 0.45), 1); ctx.fill()
    g = cairo.LinearGradient(0, H * y0 + 0.045 * H, 0, H)
    g.add_color_stop_rgb(0, *c_front); g.add_color_stop_rgb(1, *mix(c_front, c_back, 0.40))
    ctx.rectangle(0, H * y0 + 0.045 * H, W, H); ctx.set_source(g); ctx.fill()
    ctx.rectangle(0, H * y0 + 0.045 * H, W, 6 * U); rgba(ctx, WHITE, 0.9); ctx.fill()

def foreground(ctx, T, col=(0.08, 0.40, 0.40)):
    pine(ctx, W * -0.02, H * 1.03, H * 0.30, col, 1)
    pine(ctx, W * 1.03, H * 1.04, H * 0.27, col, 1)
    for (fx, fy, s_) in ((0.30, 0.86, 1.0), (0.62, 0.90, 0.8), (0.46, 0.80, 0.7), (0.78, 0.82, 0.9)):
        star_path(ctx, W * fx, H * fy, 14 * U * s_ * (0.7 + 0.3 * math.sin(T * 3 + fx * 20)), 4, 0.35); rgba(ctx, WHITE, 0.95); ctx.fill()

HOUSE_COL = [((1.0, 0.36, 0.40), (0.72, 0.12, 0.22)), ((0.36, 0.62, 1.0), (0.14, 0.30, 0.78)),
             ((1.0, 0.76, 0.28), (0.84, 0.46, 0.08)), ((0.45, 0.86, 0.55), (0.14, 0.52, 0.30)), ((0.78, 0.55, 1.0), (0.46, 0.26, 0.82))]
def cottage(ctx, x, y, w, i, T):
    """Maisonnette enneigée aux fenêtres allumées ; (x, y) = bas du mur au centre ; w = largeur du mur."""
    c0, c1 = HOUSE_COL[i % len(HOUSE_COL)]
    h = 0.62 * w; top = y - h
    cx_ = x + 0.25 * w
    ctx.rectangle(cx_ - 0.06 * w, top - 0.42 * w, 0.12 * w, 0.32 * w); rgba(ctx, (0.50, 0.26, 0.22), 1); ctx.fill()
    for j in range(3):
        u = (T * 0.30 + j * 0.33 + i * 0.17) % 1.0
        circle(ctx, cx_ + 0.06 * w * math.sin(u * 5 + i), top - 0.48 * w - u * 0.5 * w, 0.06 * w * (0.6 + u), WHITE, 0.45 * (1 - u))
    def wall(): ctx.new_path(); ctx.rectangle(x - w / 2, top, w, h)
    outlined(ctx, wall, 12 * U, c0, c1, x, top + h / 2, w * 0.7)
    ctx.new_path(); ctx.move_to(x - 0.64 * w, top + 0.03 * w); ctx.line_to(x, top - 0.50 * w); ctx.line_to(x + 0.64 * w, top + 0.03 * w); ctx.close_path()
    ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
    for j in range(7): circle(ctx, x - 0.57 * w + j * 0.19 * w, top + 0.045 * w, 0.065 * w, WHITE, 1)
    ctx.new_path(); ctx.move_to(x - 0.40 * w, top - 0.12 * w); ctx.line_to(x, top - 0.40 * w); ctx.set_line_width(0.03 * w); rgba(ctx, (0.80, 0.86, 1.0), 1); ctx.stroke()
    for dx in (-0.25, 0.25):
        wx, wy = x + dx * w, top + 0.27 * w
        fl = 0.85 + 0.15 * math.sin(T * 5 + i * 2 + dx * 9)
        glow(ctx, wx, wy, 0.26 * w, YEL, 0.45 * fl)
        rrect(ctx, wx - 0.10 * w, wy - 0.09 * w, 0.20 * w, 0.18 * w, 0.03 * w); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        rgba(ctx, mix((1.0, 0.70, 0.25), (1.0, 0.92, 0.55), fl), 1); ctx.fill()
        ctx.new_path(); ctx.move_to(wx, wy - 0.09 * w); ctx.line_to(wx, wy + 0.09 * w); ctx.move_to(wx - 0.10 * w, wy); ctx.line_to(wx + 0.10 * w, wy)
        ctx.set_line_width(5 * U); rgba(ctx, LINE, 0.8); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - 0.07 * w, y - 0.30 * w, 0.14 * w, 0.30 * w, 0.05 * w); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.52, 0.28, 0.14), 1); ctx.fill()
    circle(ctx, x, y - 0.40 * w, 0.06 * w, (0.20, 0.62, 0.30), 1); circle(ctx, x, y - 0.40 * w, 0.03 * w, c1, 1)   # couronne de Noël

def xmas_tree(ctx, x, y, h, T, a=1.0):
    """Grand sapin de village décoré (lumières qui scintillent, étoile) ; (x, y) = pied du tronc."""
    glow(ctx, x, y - 0.55 * h, 0.70 * h, YEL, 0.22 * a)
    pine(ctx, x, y, h, (0.10, 0.58, 0.42), a)
    rng = _rnd.Random(790)
    for i in range(26):
        kk = i % 3; yb = y - 0.10 * h - kk * 0.27 * h; w_ = (0.44 - 0.10 * kk) * h
        f = rng.uniform(0.12, 0.78); yy = yb - f * 0.42 * h * 0.92; half = w_ * (1 - f) * 0.82
        xx = x + rng.uniform(-1, 1) * half; ph = rng.random() * 6.28
        col = LIGHTC[i % len(LIGHTC)]; tw = 0.55 + 0.45 * math.sin(T * 4.5 + ph)
        glow(ctx, xx, yy, 0.05 * h, col, 0.55 * tw * a); circle(ctx, xx, yy, 0.016 * h, mix(col, WHITE, 0.35 * tw), a)
    sy_ = y - 0.10 * h - 2 * 0.27 * h - 0.42 * h
    glow(ctx, x, sy_, 0.16 * h, YEL, 0.6 * a)
    star_path(ctx, x, sy_, 0.075 * h, rot=-math.pi / 2 + 0.06 * math.sin(T * 2)); ctx.set_line_width(8 * U); rgba(ctx, LINE, a); ctx.stroke_preserve(); rgba(ctx, YEL, a); ctx.fill()

PINES_BACK = [(0.02, 0.712, 0.15), (0.235, 0.705, 0.11), (0.755, 0.708, 0.12), (0.99, 0.712, 0.16), (0.555, 0.700, 0.09)]
COTTAGES = [(0.125, 0.742, 0.200, 0), (0.335, 0.748, 0.150, 1), (0.665, 0.746, 0.170, 2), (0.885, 0.742, 0.205, 3)]
def village(ctx, T, y0=0.655, tree=(0.485, 0.752, 0.165)):
    snow_hills(ctx, y0, (0.62, 0.66, 0.96), (0.93, 0.95, 1.0))
    for (fx, fy, fh) in PINES_BACK: pine(ctx, W * fx, H * fy, H * fh, (0.10, 0.44, 0.48), 1)
    for (fx, fy, fw, i) in COTTAGES: cottage(ctx, W * fx, H * fy, W * fw, i, T)
    if tree: xmas_tree(ctx, W * tree[0], H * tree[1], H * tree[2], T)
    foreground(ctx, T)

M1X, M1Y, M1R = 0.46, 0.455, 0.385          # la Lune de l'image 1
def village_scene(ctx, T, mood="happy", look=(0, 0.3), r=M1R, my=M1Y, rise=0.0, glow_k=1.0):
    night_sky(ctx, T)
    rays(ctx, W * M1X, H * my, T, 0.06)
    cute_moon(ctx, W * M1X, H * (my + rise), W * r, T, mood, look, glow_k)
    village(ctx, T)
    snow(ctx, T, 0.85, 0.05)


def compass(ctx, x, y, r, T, ang, a=1.0):
    """Boussole ; ang = angle de l'aiguille depuis le nord (sens horaire, radians)."""
    ctx.push_group()
    glow(ctx, x, y, r * 1.6, CYANT, 0.30)
    circle(ctx, x, y, r * 1.10, LINE, 1); circle(ctx, x, y, r * 1.02, (0.98, 0.84, 0.36), 1); circle(ctx, x, y, r * 0.90, WHITE, 1)
    for i in range(16):
        an = i * math.pi / 8 - math.pi / 2; L = 0.16 if i % 4 == 0 else 0.08
        ctx.new_path(); ctx.move_to(x + math.cos(an) * r * 0.88, y + math.sin(an) * r * 0.88); ctx.line_to(x + math.cos(an) * r * (0.88 - L), y + math.sin(an) * r * (0.88 - L))
        ctx.set_line_width(6 * U); rgba(ctx, LINE, 0.8); ctx.stroke()
    for i, L_ in enumerate("NESW"):
        an = i * math.pi / 2 - math.pi / 2
        text(ctx, L_, x + math.cos(an) * r * 0.58, y + math.sin(an) * r * 0.58 + 4 * U, r * 0.30, RED if L_ == "N" else LINE)
    ca, sa = math.sin(ang), -math.cos(ang)            # direction de l'aiguille
    px_, py_ = -sa, ca
    tipx, tipy = x + ca * r * 0.80, y + sa * r * 0.80; tlx, tly = x - ca * r * 0.55, y - sa * r * 0.55
    for (ex_, ey_, col) in ((tipx, tipy, RED), (tlx, tly, (0.62, 0.68, 0.82))):
        ctx.new_path(); ctx.move_to(ex_, ey_); ctx.line_to(x + px_ * r * 0.13, y + py_ * r * 0.13); ctx.line_to(x - px_ * r * 0.13, y - py_ * r * 0.13); ctx.close_path()
        ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, col, 1); ctx.fill()
    circle(ctx, x, y, r * 0.07, LINE, 1); circle(ctx, x, y, r * 0.04, GOLD, 1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ================================================================ ép. 080 : le test du petit doigt (dessins maison, style « montée en gamme »)
def stext(ctx, s, x, y, size, col=WHITE, a=1.0, maxw=None, track=0.045, face="Inter ExtraBold", halo=1.0):
    """Titre « montée en gamme » (ép. 079) : lettres légèrement espacées, halo sombre diffus, centré en (x, y)."""
    if a <= 0.01 or not s: return
    ctx.select_font_face(face, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    def adv(sz):
        ctx.set_font_size(sz); v = [ctx.text_extents(c).x_advance for c in s]
        return v, sum(v) + track * sz * (len(s) - 1)
    av, tw = adv(size)
    if maxw and tw > maxw: size *= maxw / tw; av, tw = adv(size)
    caph = ctx.text_extents("H").height
    ctx.new_path(); xx, yb = x - tw / 2, y + caph / 2
    for c, ad in zip(s, av): ctx.move_to(xx, yb); ctx.text_path(c); xx += ad + track * size
    path = ctx.copy_path()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw_, al_ in ((0.46, 0.05), (0.32, 0.08), (0.20, 0.12), (0.11, 0.20)):
        ctx.new_path(); ctx.append_path(path); ctx.set_line_width(size * lw_ * halo); ctx.set_source_rgba(0.0, 0.01, 0.06, al_ * a); ctx.stroke()
    ctx.new_path(); ctx.append_path(path); rgba(ctx, col, a); ctx.fill()

WARM = (1.0, 0.84, 0.48)          # or chaud de la Lune (titres)
ICE = (0.70, 0.90, 1.0)           # bleu glacier
P1, P2 = 0.115, 0.180             # lignes de titre (fractions de H)
_EC_ON = _json.load(open(EP + "/meta_en.json", encoding="utf-8")).get("end_card", True)
EC_T0 = (S1("lesson") + 0.15) if _EC_ON else None   # même instant que ENDCARD_T0 du moteur (version YouTube avec CTA)
TEND = S1("lesson") + 0.6

# ================================================================ personnage et palette (repris de l'ép. 084)
INK = (0.20, 0.12, 0.12)
SK, SK_D, SK_L = (0.96, 0.75, 0.62), (0.80, 0.53, 0.42), (1.0, 0.88, 0.78)
NOSE = (0.74, 0.46, 0.38)
HR, HR_D, HR_L = (0.30, 0.18, 0.11), (0.13, 0.07, 0.05), (0.54, 0.34, 0.20)
HD, HD_D, HD_L = (1.0, 0.74, 0.18), (0.80, 0.47, 0.06), (1.0, 0.90, 0.56)        # sweat moutarde
DN, DN_D, DN_L = (0.24, 0.45, 0.82), (0.12, 0.24, 0.54), (0.48, 0.66, 0.96)        # jean
SHC, SHC_D = (0.98, 0.98, 1.0), (0.66, 0.70, 0.82)                                # baskets
STRIPE = (0.10, 0.78, 0.80)
OKG = (0.30, 0.92, 0.52)
NOC = (1.0, 0.30, 0.32)
SKYC = [(0, (0.05, 0.17, 0.50)), (0.55, (0.20, 0.52, 0.96)), (1, (0.66, 0.89, 1.0))]
SILC, RIM = (0.04, 0.05, 0.12), (0.60, 0.72, 1.0)
SNOWC, SNOW_D = (0.97, 0.98, 1.0), (0.72, 0.80, 0.96)
PINEC, PINE_D = (0.10, 0.46, 0.36), (0.04, 0.26, 0.22)
SPEEDC = (1.0, 0.56, 0.22)
RCAP = cairo.LINE_CAP_ROUND; RJOIN = cairo.LINE_JOIN_ROUND

def lgrad(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in stops: g.add_color_stop_rgb(o, *c)
    ctx.set_source(g)

def rgrad(ctx, x, y, r, c0, c1, cl=None):
    g = cairo.RadialGradient(x - 0.35 * r, y - 0.40 * r, 0.05 * r, x, y, 1.2 * r)
    g.add_color_stop_rgb(0, *(cl or mix(c0, WHITE, 0.40))); g.add_color_stop_rgb(0.55, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g)

def ink(ctx, lw, a=1.0, col=INK):
    ctx.set_line_width(lw); ctx.set_line_join(RJOIN); ctx.set_line_cap(RCAP); rgba(ctx, col, a); ctx.stroke()

BLINKS = [1.10, 4.20, 13.30, 15.05, 24.60, 33.70]
def _blink84(T):
    return max([math.sin(math.pi * (T - b) / 0.16) for b in BLINKS if 0 <= T - b <= 0.16] + [0.0])

# ---------------------------------------------------------------- le voyageur (personnage original, articulé)
def face84(ctx, T, expr="calm", look=(0.0, 0.0), mouth=None, eyes=None):
    """Visage (unités : rayon de tête, centre (0, 0)) : yeux en amande, expression discrète, pas de joues roses."""
    ctx.new_path(); ctx.move_to(0, -0.98)
    ctx.curve_to(0.50, -0.98, 0.88, -0.62, 0.87, -0.05); ctx.curve_to(0.86, 0.44, 0.56, 0.88, 0, 0.99)
    ctx.curve_to(-0.56, 0.88, -0.86, 0.44, -0.87, -0.05); ctx.curve_to(-0.88, -0.62, -0.50, -0.98, 0, -0.98); ctx.close_path()
    fp = ctx.copy_path(); ctx.set_line_width(0.06); rgba(ctx, INK, 1); ctx.stroke()
    ctx.append_path(fp); g = cairo.RadialGradient(-0.25, -0.30, 0.05, 0, 0.05, 1.05)
    g.add_color_stop_rgb(0, *SK_L); g.add_color_stop_rgb(0.62, *SK); g.add_color_stop_rgb(1, *SK_D); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.append_path(fp); ctx.clip()
    ctx.new_path(); ell(ctx, 0.05, -0.55, 0.95, 0.30); rgba(ctx, SK_D, 0.28); ctx.fill()                  # ombre sous la frange
    ctx.new_path(); ell(ctx, 0.0, 0.98, 0.60, 0.16); rgba(ctx, SK_D, 0.35); ctx.fill(); ctx.restore()     # menton
    BR = {"calm": (-0.24, -0.29), "happy": (-0.27, -0.31), "worry": (-0.22, -0.41), "shock": (-0.37, -0.43),
          "focus": (-0.32, -0.22), "brow": (-0.24, -0.29), "daze": (-0.25, -0.30), "pain": (-0.16, -0.52)}
    for sgn in (-1, 1):                                                                       # sourcils
        yo, yi = BR.get(expr, BR["calm"])
        if expr == "brow" and sgn < 0: yo, yi = -0.42, -0.40
        ctx.new_path(); ctx.move_to(sgn * 0.54, yo); ctx.curve_to(sgn * 0.44, yo - 0.08, sgn * 0.28, yi - 0.03, sgn * 0.17, yi)
        ink(ctx, 0.075, 0.95, HR_D)
    if expr == "pain":                                                                    # plis de douleur entre les sourcils
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(sgn * 0.075, -0.47); ctx.curve_to(sgn * 0.045, -0.41, sgn * 0.05, -0.36, sgn * 0.08, -0.31); ink(ctx, 0.028, 0.55, SK_D)
    lid = 0.10 if expr == "focus" else 0.0
    for sgn in (-1, 1):                                                                       # yeux en amande
        ex = sgn * 0.35
        if eyes == "squeeze":                                                             # yeux plissés (ça pique !)
            ctx.new_path(); ctx.move_to(sgn * 0.55, -0.02); ctx.curve_to(sgn * 0.40, 0.02, sgn * 0.28, 0.06, sgn * 0.18, 0.10)
            ctx.curve_to(sgn * 0.28, 0.13, sgn * 0.40, 0.17, sgn * 0.54, 0.22); ink(ctx, 0.075 if expr == "pain" else 0.062)
            continue
        if expr == "daze":
            ctx.new_path(); ctx.move_to(sgn * 0.18, 0.12); ctx.curve_to(sgn * 0.26, 0.01, sgn * 0.44, 0.0, sgn * 0.54, 0.10); ink(ctx, 0.055)
            continue
        ctx.save()
        if expr == "shock": ctx.translate(ex, 0.07); ctx.scale(1.05, 1.25); ctx.translate(-ex, -0.07)
        def almond():
            ctx.new_path(); ctx.move_to(sgn * 0.17, 0.11)
            ctx.curve_to(sgn * 0.24, -0.05, sgn * 0.44, -0.08, sgn * 0.55, 0.04)
            ctx.curve_to(sgn * 0.45, 0.19, sgn * 0.26, 0.21, sgn * 0.17, 0.11); ctx.close_path()
        almond(); rgba(ctx, (0.99, 0.98, 0.97), 1); ctx.fill()
        ctx.save(); almond(); ctx.clip()
        ix, iy = ex + 0.06 * look[0], 0.06 + 0.04 * look[1]
        ctx.new_path(); ctx.arc(ix, iy, 0.118, 0, 2 * math.pi)
        gi = cairo.RadialGradient(ix, iy + 0.03, 0.01, ix, iy, 0.118)
        gi.add_color_stop_rgb(0, 0.52, 0.56, 0.30); gi.add_color_stop_rgb(0.7, 0.30, 0.30, 0.14); gi.add_color_stop_rgb(1, 0.14, 0.10, 0.05)
        ctx.set_source(gi); ctx.fill()
        circle(ctx, ix, iy, 0.056, (0.05, 0.03, 0.03), 1)
        circle(ctx, ix - 0.035, iy - 0.04, 0.028, WHITE, 0.95)
        lk = max(lid, _blink84(T))
        if lk > 0: ctx.rectangle(ex - 0.5, -0.4, 1.0, 0.36 + 0.32 * lk); rgba(ctx, SK, 1); ctx.fill()
        ctx.restore()
        lk = max(lid, _blink84(T))
        ctx.new_path(); ctx.move_to(sgn * 0.17, 0.11); ctx.curve_to(sgn * 0.24, -0.05 + 0.15 * lk, sgn * 0.44, -0.08 + 0.15 * lk, sgn * 0.57, 0.02)
        ink(ctx, 0.058)
        ctx.new_path(); ctx.move_to(sgn * 0.20, 0.15); ctx.curve_to(sgn * 0.28, 0.20, sgn * 0.44, 0.19, sgn * 0.52, 0.07); ink(ctx, 0.02, 0.45)
        ctx.restore()
    ctx.new_path(); ctx.move_to(0.03, 0.24); ctx.curve_to(0.10, 0.34, 0.09, 0.44, -0.03, 0.46); ink(ctx, 0.038, 0.9, NOSE)
    LIPC = (0.56, 0.24, 0.22)
    ctx.new_path()
    if mouth == "tongue":                                                                 # bouche ouverte, langue tirée
        ell(ctx, 0.0, 0.66, 0.21, 0.11); rgba(ctx, (0.36, 0.08, 0.10), 1); ctx.fill_preserve(); ink(ctx, 0.04, 1.0, LIPC)
        ctx.new_path(); ctx.move_to(-0.17, 0.64); ctx.curve_to(-0.21, 0.86, -0.15, 1.08, 0.0, 1.10)
        ctx.curve_to(0.15, 1.08, 0.21, 0.86, 0.17, 0.64); ctx.close_path()
        g = cairo.LinearGradient(0, 0.64, 0, 1.10); g.add_color_stop_rgb(0, 0.86, 0.32, 0.40); g.add_color_stop_rgb(1, 1.0, 0.56, 0.62)
        ctx.set_source(g); ctx.fill_preserve(); ink(ctx, 0.035, 1.0, (0.56, 0.16, 0.22))
        ctx.new_path(); ctx.move_to(0.0, 0.72); ctx.line_to(0.0, 0.96); ink(ctx, 0.022, 0.55, (0.66, 0.18, 0.26))
        return
    if mouth == "bigtongue":                                                              # grande bouche : la langue est dessinée par big_tongue()
        ell(ctx, 0.0, 0.645, 0.34, 0.17); mp = ctx.copy_path(); rgba(ctx, (0.34, 0.06, 0.10), 1); ctx.fill()
        ctx.save(); ctx.append_path(mp); ctx.clip(); ctx.rectangle(-0.30, 0.46, 0.60, 0.09); rgba(ctx, WHITE, 1); ctx.fill(); ctx.restore()
        ctx.append_path(mp); ink(ctx, 0.045, 1.0, LIPC)
        return
    if mouth == "open":                                                                   # grande bouche (on croque)
        ell(ctx, 0.0, 0.66, 0.20, 0.15); rgba(ctx, (0.36, 0.08, 0.10), 1); ctx.fill_preserve(); ink(ctx, 0.04, 1.0, LIPC)
        ctx.new_path(); rrect(ctx, -0.13, 0.53, 0.26, 0.06, 0.02); rgba(ctx, WHITE, 1); ctx.fill()
        return
    if mouth == "grimace":                                                                # dents serrées
        rrect(ctx, -0.22, 0.58, 0.44, 0.15, 0.06); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ink(ctx, 0.04, 1.0, LIPC)
        ctx.new_path(); ctx.move_to(-0.20, 0.655); ctx.line_to(0.20, 0.655); ink(ctx, 0.02, 0.7, (0.6, 0.5, 0.5))
        for xx in (-0.10, 0.0, 0.10):
            ctx.new_path(); ctx.move_to(xx, 0.59); ctx.line_to(xx, 0.72); ink(ctx, 0.015, 0.5, (0.6, 0.5, 0.5))
        return
    if mouth == "chew":                                                                   # joue pleine, sourire
        ctx.move_to(-0.17, 0.62); ctx.curve_to(-0.07, 0.69, 0.07, 0.69, 0.17, 0.60); ink(ctx, 0.045, 1.0, LIPC)
        ctx.new_path(); ell(ctx, 0.50, 0.50, 0.20, 0.15); rgba(ctx, SK_D, 0.30); ctx.fill()
        return
    if expr == "worry":
        ctx.move_to(-0.13, 0.67); ctx.curve_to(-0.05, 0.63, 0.05, 0.69, 0.13, 0.65); ink(ctx, 0.045, 1.0, LIPC)
    elif expr == "shock":
        ell(ctx, 0.0, 0.67, 0.075, 0.095); rgba(ctx, (0.40, 0.10, 0.12), 1); ctx.fill_preserve(); ink(ctx, 0.04, 1.0, LIPC)
    elif expr in ("focus", "brow"):
        ctx.move_to(-0.13, 0.66); ctx.curve_to(-0.03, 0.70, 0.08, 0.68, 0.18, 0.60); ink(ctx, 0.045, 1.0, LIPC)
    elif expr in ("happy", "daze"):
        ctx.move_to(-0.21, 0.59); ctx.curve_to(-0.10, 0.76, 0.10, 0.76, 0.21, 0.59); ctx.curve_to(0.08, 0.63, -0.08, 0.63, -0.21, 0.59)
        ctx.close_path(); rgba(ctx, (0.42, 0.10, 0.12), 1); ctx.fill_preserve(); ink(ctx, 0.04, 1.0, LIPC)
    else:
        ctx.move_to(-0.17, 0.61); ctx.curve_to(-0.07, 0.70, 0.07, 0.70, 0.18, 0.60); ink(ctx, 0.045, 1.0, LIPC)

def ears84(ctx):
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, sgn * 0.86, 0.10, 0.16, 0.25, sgn * 0.15); ctx.set_line_width(0.05); rgba(ctx, INK, 1); ctx.stroke_preserve()
        rgrad(ctx, sgn * 0.86, 0.1, 0.25, SK, SK_D, SK_L); ctx.fill()
        ctx.new_path(); ctx.move_to(sgn * 0.84, 0.0); ctx.curve_to(sgn * 0.93, 0.02, sgn * 0.93, 0.20, sgn * 0.84, 0.22); ink(ctx, 0.025, 0.6, SK_D)

def _hairgrad(ctx, y0=-1.1):
    g = cairo.RadialGradient(-0.3, y0 + 0.25, 0.05, 0, -0.4, 1.2)
    g.add_color_stop_rgb(0, *HR_L); g.add_color_stop_rgb(0.5, *HR); g.add_color_stop_rgb(1, *HR_D); ctx.set_source(g)

def hair84(ctx, T, wind=1.0):
    """Cheveux courts ; trois mèches du dessus flottent dans le vent."""
    f = [0.07 * wind * math.sin(T * 13 + i * 1.9) for i in range(4)]
    ctx.new_path(); ctx.move_to(-0.90, -0.02)
    ctx.curve_to(-0.99, -0.60, -0.74, -1.02, -0.40, -1.10)
    ctx.line_to(-0.34 + f[0], -1.40); ctx.line_to(-0.14, -1.14)
    ctx.line_to(0.02 + f[1], -1.46); ctx.line_to(0.18, -1.14)
    ctx.line_to(0.40 + f[2], -1.36); ctx.line_to(0.50, -1.06)
    ctx.curve_to(0.82, -0.94, 1.00, -0.60, 0.91, -0.02)
    ctx.curve_to(0.86, -0.22, 0.80, -0.36, 0.70, -0.44)
    for (px, py) in ((0.56, -0.40), (0.42, -0.58), (0.24, -0.47), (0.04, -0.63), (-0.16, -0.50), (-0.36, -0.62), (-0.52, -0.46), (-0.70, -0.52)):
        ctx.line_to(px, py)
    ctx.curve_to(-0.80, -0.36, -0.86, -0.20, -0.90, -0.02); ctx.close_path()
    pth = ctx.copy_path(); ctx.set_line_width(0.06); rgba(ctx, INK, 1); ctx.stroke()
    ctx.append_path(pth); _hairgrad(ctx); ctx.fill()
    ctx.new_path(); ctx.move_to(-0.62, -0.86); ctx.curve_to(-0.36, -1.0, 0.0, -1.04, 0.30, -0.96); ink(ctx, 0.07, 0.40, HR_L)
    for (x0, y0, x1, y1) in ((0.10, -1.02, -0.06, -0.70), (0.52, -0.92, 0.40, -0.62), (-0.40, -0.96, -0.52, -0.60)):
        ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x1, y1); ink(ctx, 0.025, 0.5, HR_D)

def head_back84(ctx, T, wind=1.0):
    ears84(ctx)
    f = [0.06 * wind * math.sin(T * 13 + i * 1.9) for i in range(3)]
    ctx.new_path(); ctx.move_to(-0.90, 0.20)
    ctx.curve_to(-1.02, -0.62, -0.70, -1.08, -0.36, -1.10); ctx.line_to(-0.28 + f[0], -1.36); ctx.line_to(-0.08, -1.13)
    ctx.line_to(0.06 + f[1], -1.42); ctx.line_to(0.22, -1.12); ctx.line_to(0.42 + f[2], -1.30); ctx.line_to(0.50, -1.04)
    ctx.curve_to(0.86, -0.90, 1.04, -0.50, 0.90, 0.20); ctx.curve_to(0.70, 0.70, -0.70, 0.70, -0.90, 0.20); ctx.close_path()
    pth = ctx.copy_path(); ctx.set_line_width(0.06); rgba(ctx, INK, 1); ctx.stroke()
    ctx.append_path(pth); _hairgrad(ctx); ctx.fill()
    for i in range(6):
        an = -2.6 + i * 0.42
        ctx.new_path(); ctx.move_to(0.1 * math.cos(an), -0.25 + 0.1 * math.sin(an)); ctx.line_to(0.80 * math.cos(an), -0.25 + 0.85 * math.sin(an)); ink(ctx, 0.025, 0.45, HR_D)

def helmet84(ctx):
    """Casque de vol en cuir (années 1940) : sert à la silhouette sans visage."""
    ctx.new_path(); ctx.move_to(-0.95, 0.35); ctx.curve_to(-1.05, -0.70, -0.55, -1.12, 0, -1.12)
    ctx.curve_to(0.55, -1.12, 1.05, -0.70, 0.95, 0.35); ctx.line_to(0.70, 0.62); ctx.line_to(-0.70, 0.62); ctx.close_path()
    rgba(ctx, (0.40, 0.26, 0.16), 1); ctx.fill()
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, sgn * 0.36, -0.42, 0.30, 0.20); rgba(ctx, (0.30, 0.30, 0.34), 1); ctx.fill()   # lunettes relevées
    ctx.new_path(); ell(ctx, 0, 0.0, 0.86, 0.99); rgba(ctx, SK, 1); ctx.fill()

LA1, LA2, LL1, LL2 = 1.45, 1.30, 2.10, 2.00
SHO, HIP, BCY = (1.10, 1.62), (0.55, 4.05), 2.75
POSES = {
    "flail": {"a": (146, 172), "l": (16, 6)},
    "star": {"a": (106, 116), "l": (30, 34)},
    "relax": {"a": (98, 126), "l": (24, 18)},
    "dive": {"a": (8, 4), "l": (3, 1)},
    "track": {"a": (18, 10), "l": (4, 2)},
    "upright": {"a": (150, 262), "l": (3, 0)},
    "down": {"a": (14, 8), "l": (3, 1)},
    "point": {"a": (112, 124), "l": (24, 16), "x": {"ra": (44, 36)}},
    "shrug": {"a": (62, 150), "l": (10, 4)},
    "cheer": {"a": (140, 160), "l": (6, 2)},
}
def pose(name, **kw):
    b = POSES[name]; d = {"la": b["a"], "ra": b["a"], "ll": b["l"], "rl": b["l"]}
    d.update(b.get("x", {})); d.update(kw); return d
def pmix(p, q, k):
    return {key: (lerp(p[key][0], q[key][0], k), lerp(p[key][1], q[key][1], k)) for key in p}
def wig(p, T, amp=1.0):
    o = {}
    for i, key in enumerate(("la", "ra", "ll", "rl")):
        f = amp * (6.0 if key[1] == "a" else 3.0)
        o[key] = (p[key][0] + f * math.sin(T * 7.3 + i * 1.7), p[key][1] + f * 1.4 * math.sin(T * 8.6 + i * 2.3))
    return o

def dvec(side, th):
    r = math.radians(th); return (side * math.sin(r), math.cos(r))

def limb_geo(base, side, th, L1, L2):
    d1, d2 = dvec(side, th[0]), dvec(side, th[1])
    j = (base[0] + d1[0] * L1, base[1] + d1[1] * L1); e = (j[0] + d2[0] * L2, j[1] + d2[1] * L2)
    c = ((j[0] - 0.125 * (base[0] + e[0])) / 0.75, (j[1] - 0.125 * (base[1] + e[1])) / 0.75)
    return base, c, e, d2

def tube(ctx, P, w, c, cd, cl=None, olw=0.08):
    p0, cc, p2 = P
    def p():
        ctx.new_path(); ctx.move_to(*p0); ctx.curve_to(cc[0], cc[1], cc[0], cc[1], p2[0], p2[1])
    ctx.set_line_cap(RCAP); ctx.set_line_join(RJOIN)
    p(); ctx.set_line_width(w + olw); rgba(ctx, INK, 1); ctx.stroke()
    p(); ctx.set_line_width(w); rgba(ctx, cd, 1); ctx.stroke()
    ctx.save(); ctx.translate(-0.06 * w, -0.08 * w); p(); ctx.set_line_width(w * 0.74); rgba(ctx, c, 1); ctx.stroke(); ctx.restore()
    if cl: ctx.save(); ctx.translate(-0.14 * w, -0.18 * w); p(); ctx.set_line_width(w * 0.20); rgba(ctx, cl, 0.55); ctx.stroke(); ctx.restore()

def hand84(ctx, x, y, d, side, r=0.31):
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.atan2(d[0], -d[1]))
    ctx.new_path(); ell(ctx, 0, -0.04, r * 0.95, r * 1.18); ctx.set_line_width(0.06); rgba(ctx, INK, 1); ctx.stroke_preserve(); rgrad(ctx, 0, 0, r, SK, SK_D, SK_L); ctx.fill()
    ctx.new_path(); ell(ctx, side * r * 0.80, 0.06, r * 0.32, r * 0.55, side * 0.5); ctx.set_line_width(0.05); rgba(ctx, INK, 1); ctx.stroke_preserve()
    rgrad(ctx, side * r * 0.8, 0.06, r * 0.4, SK, SK_D, SK_L); ctx.fill()
    for i in (-1, 0, 1):
        ctx.new_path(); ctx.move_to(i * r * 0.32, -r * 0.62); ctx.line_to(i * r * 0.32, -r * 1.05); ink(ctx, 0.025, 0.4, SK_D)
    ctx.restore()

def shoe84(ctx, e, d):
    ctx.save(); ctx.translate(e[0] + d[0] * 0.42, e[1] + d[1] * 0.42); ctx.rotate(math.atan2(d[0], -d[1]))
    ctx.new_path(); ell(ctx, 0, -0.10, 0.50, 0.68); rgba(ctx, SHC_D, 1); ctx.fill_preserve(); ink(ctx, 0.07)
    ctx.new_path(); ell(ctx, 0, 0.0, 0.44, 0.58); rgrad(ctx, -0.1, -0.1, 0.6, SHC, mix(SHC_D, WHITE, 0.4)); ctx.fill_preserve(); ink(ctx, 0.05)
    ctx.new_path(); ell(ctx, 0, -0.30, 0.30, 0.24); rgba(ctx, (0.88, 0.90, 0.96), 1); ctx.fill_preserve(); ink(ctx, 0.03, 0.6)
    for i in range(3):
        ctx.new_path(); ctx.move_to(-0.16, 0.06 + i * 0.13); ctx.line_to(0.16, 0.09 + i * 0.13); ink(ctx, 0.045, 0.9, (0.36, 0.40, 0.55))
    ctx.new_path(); ctx.move_to(-0.40, -0.06); ctx.curve_to(-0.30, 0.26, 0.10, 0.44, 0.38, 0.30); ink(ctx, 0.07, 1.0, STRIPE)
    ctx.restore()

def torso_path(ctx):
    ctx.new_path(); ctx.move_to(-1.15, 1.20)
    ctx.curve_to(-1.55, 1.25, -1.62, 1.70, -1.52, 2.20); ctx.curve_to(-1.40, 3.00, -1.30, 3.70, -1.28, 4.30)
    ctx.curve_to(-0.60, 4.45, 0.60, 4.45, 1.28, 4.30); ctx.curve_to(1.30, 3.70, 1.40, 3.00, 1.52, 2.20)
    ctx.curve_to(1.62, 1.70, 1.55, 1.25, 1.15, 1.20); ctx.curve_to(0.60, 1.05, -0.60, 1.05, -1.15, 1.20); ctx.close_path()

def guy(ctx, x, y, s, T, P, rot=0.0, expr="calm", look=(0.0, 0.0), view="front", sil=False, helmet=False,
        wind=1.0, a=1.0, ghost=0.0, xk=0.0, bandage=0.0):
    """Le voyageur (ou, avec sil=True, une silhouette sans visage), centre du buste en (x, y), s = rayon de tête en pixels.
    P : angles des bras et des jambes (degrés depuis le bas, vers l'extérieur) ; rot : rotation du corps entier."""
    if a <= 0.01 or s <= 0.5: return
    group = sil or a < 0.999
    if group: ctx.push_group()
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.translate(0, -BCY)
    arms = {sd: limb_geo((sd * SHO[0], SHO[1]), sd, P["ra" if sd > 0 else "la"], LA1, LA2) for sd in (-1, 1)}
    legs = {sd: limb_geo((sd * HIP[0], HIP[1]), sd, P["rl" if sd > 0 else "ll"], LL1, LL2) for sd in (-1, 1)}
    up = P["la"][1] > 200 or P["ra"][1] > 200
    rrect(ctx, -1.08, 3.80, 2.16, 1.05, 0.45); rgba(ctx, DN, 1); ctx.fill_preserve(); ink(ctx, 0.07)
    for sd in (-1, 1):
        p0, c, e, d = legs[sd]
        shoe84(ctx, e, d)
        tube(ctx, (p0, c, e), 0.98, DN, DN_D, DN_L)
        ctx.save(); ctx.translate(sd * 0.30, 0.0); ctx.new_path(); ctx.move_to(p0[0], p0[1] + 0.35)
        ctx.curve_to(c[0], c[1], c[0], c[1], e[0], e[1] - 0.2); ctx.set_dash([0.10, 0.08]); ink(ctx, 0.032, 0.8, (1.0, 0.72, 0.30)); ctx.set_dash([]); ctx.restore()
        ctx.new_path(); ell(ctx, e[0], e[1], 0.52, 0.20, math.atan2(d[1], d[0]) + math.pi / 2); rgba(ctx, DN_L, 1); ctx.fill_preserve(); ink(ctx, 0.05)
        if bandage > 0 and sd > 0:
            bx, by = lerp(c[0], e[0], 0.55), lerp(c[1], e[1], 0.55)
            for k_ in range(3):
                ctx.new_path(); ell(ctx, bx + d[0] * (k_ - 1) * 0.22, by + d[1] * (k_ - 1) * 0.22, 0.54, 0.13, math.atan2(d[1], d[0]) + math.pi / 2)
                rgba(ctx, WHITE, bandage); ctx.fill()
    if view == "front":
        ctx.new_path(); ell(ctx, 0, 1.18, 1.05, 0.40); rgba(ctx, HD_D, 1); ctx.fill_preserve(); ink(ctx, 0.07)
    torso_path(ctx); tp = ctx.copy_path()
    lgrad(ctx, -1.6, 0, 1.6, 0, [(0, HD_D), (0.28, HD), (0.46, HD_L), (0.66, HD), (1, HD_D)]); ctx.fill()
    ctx.append_path(tp); ink(ctx, 0.08)
    ctx.save(); ctx.append_path(tp); ctx.clip()
    ctx.rectangle(-2, 4.02, 4, 0.6); rgba(ctx, HD_D, 1); ctx.fill()
    for i in range(-8, 9):
        ctx.new_path(); ctx.move_to(i * 0.18, 4.06); ctx.line_to(i * 0.18, 4.45); ink(ctx, 0.025, 0.45, mix(HD_D, INK, 0.3))
    if view == "front":
        ctx.new_path(); ctx.move_to(-0.95, 3.02); ctx.line_to(0.95, 3.02); ctx.curve_to(1.05, 3.40, 1.14, 3.70, 1.10, 4.02)
        ctx.line_to(-1.10, 4.02); ctx.curve_to(-1.14, 3.70, -1.05, 3.40, -0.95, 3.02); ctx.close_path()
        rgba(ctx, mix(HD, HD_D, 0.22), 1); ctx.fill_preserve(); ink(ctx, 0.045, 0.8)
        for sd in (-1, 1):
            ctx.new_path(); ctx.move_to(sd * 0.95, 3.06); ctx.curve_to(sd * 1.02, 3.40, sd * 1.06, 3.62, sd * 1.06, 3.80); ink(ctx, 0.05, 0.8, HD_D)
    else:
        ctx.new_path(); ctx.move_to(0, 1.4); ctx.curve_to(0.05, 2.4, -0.05, 3.2, 0, 4.0); ink(ctx, 0.04, 0.35, HD_D)
    for sd in (-1, 1):
        ctx.new_path(); ctx.move_to(sd * 1.45, 2.0); ctx.curve_to(sd * 1.10, 2.6, sd * 1.20, 3.2, sd * 1.35, 3.9); ink(ctx, 0.04, 0.35, HD_D)
    ctx.restore()
    if view == "back":                                                                         # capuche sur le dos (par-dessus le cou)
        rrect(ctx, -0.30, 0.62, 0.60, 0.72, 0.20); rgrad(ctx, 0, 0.9, 0.5, SK_D, mix(SK_D, INK, 0.2)); ctx.fill_preserve(); ink(ctx, 0.05)
        ctx.new_path(); ctx.move_to(-0.95, 1.20); ctx.curve_to(-1.05, 1.90, -0.55, 2.55, 0, 2.62)
        ctx.curve_to(0.55, 2.55, 1.05, 1.90, 0.95, 1.20); ctx.curve_to(0.5, 1.05, -0.5, 1.05, -0.95, 1.20); ctx.close_path()
        lgrad(ctx, 0, 1.1, 0, 2.6, [(0, HD_D), (1, HD)]); ctx.fill_preserve(); ink(ctx, 0.07)
        ctx.new_path(); ctx.move_to(-0.60, 1.30); ctx.curve_to(-0.55, 1.90, 0.55, 1.90, 0.60, 1.30); ink(ctx, 0.05, 0.6, HD_D)
    if ghost > 0:                                                                              # le sac de parachute… absent
        ctx.save(); rrect(ctx, -1.05, 1.55, 2.10, 2.35, 0.40); ctx.set_dash([0.18, 0.13]); ink(ctx, 0.09, ghost, WHITE); ctx.set_dash([]); ctx.restore()
        for sd in (-1, 1):
            ctx.new_path(); ctx.move_to(sd * 0.75, 1.25); ctx.line_to(sd * 0.85, 1.60); ctx.set_dash([0.10, 0.10]); ink(ctx, 0.07, ghost * 0.8, WHITE); ctx.set_dash([])
        if xk > 0:
            for i, (dx0, dy0, dx1, dy1) in enumerate(((-1, -1, 1, 1), (1, -1, -1, 1))):
                kk = clamp(xk * 2 - i)
                if kk <= 0: continue
                ctx.new_path(); ctx.move_to(dx0 * 0.85, 2.72 + dy0 * 0.85); ctx.line_to(lerp(dx0, dx1, kk) * 0.85, 2.72 + lerp(dy0, dy1, kk) * 0.85)
                ctx.set_line_width(0.42); ctx.set_line_cap(RCAP); rgba(ctx, (0.25, 0.0, 0.02), 0.9); ctx.stroke_preserve()
                ctx.set_line_width(0.28); rgba(ctx, NOC, 1); ctx.stroke()
    def draw_arm(sd):
        p0, c, e, d = arms[sd]
        hand84(ctx, e[0] + d[0] * 0.24, e[1] + d[1] * 0.24, d, sd)
        tube(ctx, (p0, c, e), 0.84, HD, HD_D, HD_L)
        ctx.new_path(); ell(ctx, e[0], e[1], 0.46, 0.20, math.atan2(d[1], d[0]) + math.pi / 2); rgba(ctx, HD_D, 1); ctx.fill_preserve(); ink(ctx, 0.05)
    if not up:
        for sd in (-1, 1): draw_arm(sd)
    if view == "front":
        rrect(ctx, -0.30, 0.62, 0.60, 0.72, 0.20); rgrad(ctx, 0, 0.9, 0.5, SK_D, mix(SK_D, INK, 0.2)); ctx.fill_preserve(); ink(ctx, 0.05)
        ctx.new_path(); ell(ctx, 0, 1.22, 0.64, 0.22); ink(ctx, 0.30, 1.0, INK)
        ctx.new_path(); ell(ctx, 0, 1.22, 0.64, 0.22); ink(ctx, 0.22, 1.0, HD_D)
        for sd in (-1, 1):                                                                     # cordons de la capuche
            sw = 0.10 * wind * math.sin(T * 10 + sd)
            ctx.new_path(); ctx.move_to(sd * 0.22, 1.32); ctx.curve_to(sd * 0.24, 1.75, sd * 0.26 + sw, 2.05, sd * 0.28 + sw * 1.6, 2.32)
            ink(ctx, 0.11, 1.0, INK); ctx.new_path(); ctx.move_to(sd * 0.22, 1.32)
            ctx.curve_to(sd * 0.24, 1.75, sd * 0.26 + sw, 2.05, sd * 0.28 + sw * 1.6, 2.32); ink(ctx, 0.065, 1.0, (0.98, 0.95, 0.88))
            rrect(ctx, sd * 0.28 + sw * 1.6 - 0.05, 2.30, 0.10, 0.16, 0.03); rgba(ctx, (0.62, 0.64, 0.72), 1); ctx.fill()
        if helmet: helmet84(ctx); face84(ctx, T, expr, look)
        else: ears84(ctx); face84(ctx, T, expr, look); hair84(ctx, T, wind)
    else:
        head_back84(ctx, T, wind)
    if up:
        for sd in (-1, 1): draw_arm(sd)
    ctx.restore()
    if group:
        pat = ctx.pop_group()
        if sil:
            ctx.save(); ctx.translate(-0.035 * s, -0.045 * s); rgba(ctx, RIM, 0.80 * a); ctx.mask(pat); ctx.restore()
            rgba(ctx, SILC, a); ctx.mask(pat)
        else:
            ctx.set_source(pat); ctx.paint_with_alpha(a)

# ---------------------------------------------------------------- le ciel (nuages qui montent = on tombe)
_rc = _rnd.Random(841)
CLOUDS = sorted([(_rc.uniform(-0.1, 1.1), _rc.uniform(0, 1.6), _rc.uniform(0.07, 0.15), _rc.choice((0.45, 0.70, 1.0)), _rc.random()) for _ in range(15)], key=lambda c: c[3])
STREAKS = [(_rc.uniform(0.04, 0.96), _rc.uniform(0, 1.3), _rc.uniform(0.08, 0.20)) for _ in range(20)]
WISPS = [(_rc.uniform(-0.1, 1.1), _rc.uniform(0, 2.0), _rc.uniform(0.16, 0.26)) for _ in range(4)]

def check_mark(ctx, x, y, r, k=1.0, col=OKG):
    """Coche verte dessinée (k : 0..1)."""
    if k <= 0: return
    sc_ = 0.6 + 0.4 * ease(k) + 0.12 * math.sin(math.pi * clamp(k))
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    circle(ctx, 0, 0, r * 1.06, (0.02, 0.10, 0.06), 0.55); circle(ctx, 0, 0, r, col, 1)
    ctx.new_path(); ctx.move_to(-0.48 * r, 0.02 * r); ctx.line_to(-0.12 * r, 0.40 * r); ctx.line_to(0.52 * r, -0.36 * r)
    ink(ctx, 0.20 * r, 1.0, WHITE); ctx.restore()

def clock_icon(ctx, x, y, r, col=WHITE, a=1.0):
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_line_width(0.16 * r); rgba(ctx, col, a); ctx.stroke()
    ctx.new_path(); ctx.move_to(x, y - 0.6 * r); ctx.line_to(x, y); ctx.line_to(x + 0.45 * r, y + 0.2 * r); ctx.set_line_width(0.14 * r); ctx.set_line_cap(RCAP); rgba(ctx, col, a); ctx.stroke()

def polyline_k(ctx, pts, k):
    """Trace la ligne brisée pts jusqu'à la fraction k de sa longueur ; renvoie le point atteint."""
    L = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    tot = sum(L) or 1; rem = clamp(k) * tot
    ctx.new_path(); ctx.move_to(*pts[0]); last = pts[0]
    for i, l in enumerate(L):
        if rem <= 0: break
        u = min(1.0, rem / l) if l > 0 else 1.0
        last = (lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u)); ctx.line_to(*last); rem -= l
    return last

def blue_bg(ctx, T, c0=(0.12, 0.22, 0.50), c1=(0.03, 0.05, 0.18)):
    g = cairo.RadialGradient(W * 0.5, H * 0.42, 10, W * 0.5, H * 0.42, H * 0.65)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); ctx.set_source(g); ctx.paint()
    for i in range(-2, 30):
        x_ = i * 90 * U + (T * 6 * U) % (90 * U)
        ctx.new_path(); ctx.move_to(x_, 0); ctx.line_to(x_, H); ctx.set_line_width(1.5 * U); rgba(ctx, (0.55, 0.75, 1.0), 0.07); ctx.stroke()
    for j in range(0, 32):
        y_ = j * 90 * U
        ctx.new_path(); ctx.move_to(0, y_); ctx.line_to(W, y_); ctx.set_line_width(1.5 * U); rgba(ctx, (0.55, 0.75, 1.0), 0.07); ctx.stroke()


# ================================================================ ép. 085 : « Pineapple Eats You Back » (dessins maison)
# Faits vérifiés le 2026-12-27 : l'ananas frais contient de la bromélaïne, une enzyme qui coupe les protéines (manuels de biochimie ;
# McGill OSS ; HowStuffWorks) ; elle attendrit la viande et la rend pâteuse si on la laisse trop longtemps (PBS, HowStuffWorks) ;
# la langue est un muscle ; selon l'hypothèse admise, l'enzyme attaque les protéines de la couche protectrice (mucines) et l'acidité du
# fruit irrite ensuite la bouche (Live Science, McGill OSS : « may », d'où « scientists think ») ; la bouche se répare vite (Live Science) ;
# la chaleur détruit l'enzyme : ananas grillé ou en conserve (Live Science ; McGill OSS, Jell-O « do not add fresh pineapple »).
SIMPL = "Simplified illustration"


# ================================================================ ép. 087 : « How to Survive Falling Through Ice » (dessins maison)
# Faits vérifiés le 2026-12-29 : règle « 1-10-1 » de Gordon Giesbrecht (Université du Manitoba) : environ 1 minute de choc du froid
# (halètement) pour reprendre son souffle, environ 10 minutes de mouvements utiles avant que les bras faiblissent ; se retourner vers
# l'endroit d'où l'on vient, là où la glace a tenu ; bras étendus sur la glace, battre des jambes pour remettre le corps à
# l'horizontale, se hisser petit à petit ; ne pas se lever : rouler en s'éloignant du trou pour répartir son poids (MN DNR,
# Wisconsin DNR, Colorado Parks & Wildlife, CBC) ; « Professor Popsicle » (G. Giesbrecht) a plongé exprès dans des lacs gelés pour le
# démontrer (Outside, McGill OSS). Le scientifique n'est montré qu'en silhouette (aucun visage d'une personne réelle).
BLINKS = [0.75, 3.35, 5.90, 9.25, 12.15, 15.45, 19.15, 22.45, 25.25, 31.05, 37.65]
ICE0, ICE1, ICE2 = (0.90, 0.97, 1.0), (0.64, 0.86, 0.99), (0.36, 0.62, 0.92)
ICE_EDGE = (0.82, 0.97, 1.0)
HOLE0, HOLE1 = (0.07, 0.34, 0.56), (0.01, 0.07, 0.20)
CRK = (0.14, 0.34, 0.66)
SKY0, SKY1 = (0.26, 0.56, 1.0), (0.84, 0.94, 1.0)
DANGER = (1.0, 0.27, 0.30)
WAT0, WAT1 = (0.10, 0.50, 0.78), (0.02, 0.10, 0.30)
WATL = (0.66, 0.97, 1.0)
ICEC = (0.56, 0.92, 1.0)            # titres « glace »
CARDC = [(0.30, 0.78, 1.0), (1.0, 0.66, 0.22), (0.30, 0.84, 0.52), (0.70, 0.50, 1.0)]
WORDS4 = ["BREATHE", "TURN BACK", "KICK", "ROLL"]
_ri = _rnd.Random(871)
PART = [(_ri.random(), _ri.random(), _ri.uniform(0.6, 1.6), _ri.random() * 6.28) for _ in range(46)]
BUBS = [(_ri.uniform(-1, 1), _ri.random(), _ri.uniform(0.5, 1.4), _ri.uniform(0.7, 1.3), _ri.random() * 6.28) for _ in range(40)]
FAR_PINES = [(fx, _ri.uniform(0.045, 0.085)) for fx in (0.02, 0.07, 0.12, 0.17, 0.25, 0.31, 0.58, 0.64, 0.70, 0.77, 0.83, 0.90, 0.96)]
PATCHES = [(_ri.random(), _ri.uniform(0.05, 1.0), _ri.uniform(0.05, 0.16)) for _ in range(16)]
SPARK = [(_ri.random(), _ri.random(), _ri.uniform(0.5, 1.2), _ri.random() * 6.28) for _ in range(30)]

def wave_y(x, T, y0, amp=1.0):
    return y0 + amp * (6 * U * math.sin(x / (W * 0.11) + T * 2.2) + 3 * U * math.sin(x / (W * 0.045) - T * 3.1))

def rays(ctx, T, y0=0.0, a=0.16, n=7):
    for i in range(n):
        x0 = W * (0.04 + 0.15 * i) + 30 * U * math.sin(T * 0.6 + i * 1.3)
        ctx.new_path(); ctx.move_to(x0 - 36 * U, y0); ctx.line_to(x0 + 36 * U, y0); ctx.line_to(x0 + 240 * U, H); ctx.line_to(x0 + 70 * U, H); ctx.close_path()
        g = cairo.LinearGradient(0, y0, 0, H); g.add_color_stop_rgba(0, 0.85, 1, 1, a); g.add_color_stop_rgba(1, 0.85, 1, 1, 0); ctx.set_source(g); ctx.fill()

def particles(ctx, T, y0=0.0, a=1.0):
    for (fx, fy, s, ph) in PART:
        y = y0 + (H - y0) * ((fy - T * 0.012 * s) % 1.0)
        circle(ctx, W * fx + 8 * U * math.sin(T * 0.8 + ph), y, 3.2 * U * s, WATL, 0.22 * a)

def bub(ctx, x, y, r, a=1.0):
    if r < 1 or a <= 0.01: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); rgba(ctx, WATL, 0.18 * a); ctx.fill_preserve()
    ctx.set_line_width(max(1.5, 0.16 * r)); rgba(ctx, WHITE, 0.85 * a); ctx.stroke()
    circle(ctx, x - 0.35 * r, y - 0.38 * r, 0.24 * r, WHITE, 0.9 * a)

def bubbles(ctx, x, y, w, h, T, n=12, a=1.0, r=16, sp=0.55, off=0):
    for i in range(n):
        fx, fy, fr, fs, ph = BUBS[(i + off) % len(BUBS)]
        u = (T * sp * fs + fy) % 1.0
        bub(ctx, x + fx * w + 16 * U * math.sin(T * 2.4 + ph), y - u * h, r * U * fr * (0.7 + 0.5 * u), a * min(1.0, (1 - u) * 3) * min(1.0, u * 8))

def splash(ctx, x, y, r, lt, a=1.0, seed=863):
    """Gerbe d'eau : jets effilés + gouttes qui retombent + écume (lt = temps depuis l'impact)."""
    if lt < 0 or a <= 0: return
    k = clamp(lt / 1.6)
    rs = _rnd.Random(seed)
    ctx.new_path(); ell(ctx, x, y + 4 * U, r * 1.05, r * 0.13); rgba(ctx, WHITE, 0.75 * a * (1 - 0.5 * k)); ctx.fill()
    for i in range(11):
        dev = rs.uniform(-0.85, 0.85); bx = x + rs.uniform(-0.7, 0.7) * r
        L = r * rs.uniform(0.7, 1.45) * math.sin(math.pi * clamp(lt / 1.5 + 0.18)) * (1.0 - 0.35 * abs(dev))
        if L <= 4 * U: continue
        w0 = r * rs.uniform(0.07, 0.12)
        ctx.save(); ctx.translate(bx, y); ctx.rotate(dev)
        ctx.new_path(); ctx.move_to(-w0, 6 * U); ctx.curve_to(-w0 * 0.8, -L * 0.45, -w0 * 0.25, -L * 0.85, 0, -L)
        ctx.curve_to(w0 * 0.25, -L * 0.85, w0 * 0.8, -L * 0.45, w0, 6 * U); ctx.close_path()
        rgba(ctx, WATL, 0.88 * a); ctx.fill_preserve(); ctx.set_line_width(3 * U); rgba(ctx, WHITE, 0.9 * a); ctx.stroke()
        ctx.new_path(); ctx.move_to(-w0 * 0.3, -L * 0.15); ctx.line_to(-w0 * 0.12, -L * 0.75); ink(ctx, 3 * U, 0.8 * a, WHITE)
        circle(ctx, 0, -L - 16 * U, w0 * 0.55, WATL, 0.95 * a); circle(ctx, -w0 * 0.18, -L - 19 * U, w0 * 0.2, WHITE, a)
        ctx.restore()
    for i in range(26):
        fx = rs.uniform(-1, 1); vy = rs.uniform(0.7, 1.3); s_ = rs.uniform(0.5, 1.2)
        t = lt % 1.7 if i % 3 == 0 else lt
        px = x + fx * r * 1.3 * (0.2 + t); py = y - vy * r * 2.6 * t + r * 3.2 * t * t
        if py > y + 8 * U or t > 1.6: continue
        circle(ctx, px, py, 10 * U * s_, WATL, 0.95 * a); circle(ctx, px - 3 * U, py - 3 * U, 3.2 * U * s_, WHITE, a)

def bust86(ctx, x, y, s, T, expr="calm", look=(0.0, 0.0), mouth=None, eyes=None, tilt=0.0, puff=0.0, wet=0.0, yb=None):
    """Le personnage en buste (sweat moutarde), tête en (x, y), s = rayon de tête."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    yb = yb if yb is not None else (H - y) / s + 1.0
    ctx.new_path(); ctx.move_to(-1.15, 1.20); ctx.curve_to(-1.62, 1.30, -1.92, 1.70, -1.98, 2.50); ctx.line_to(-2.10, yb)
    ctx.line_to(2.10, yb); ctx.line_to(1.98, 2.50); ctx.curve_to(1.92, 1.70, 1.62, 1.30, 1.15, 1.20); ctx.curve_to(0.6, 1.05, -0.6, 1.05, -1.15, 1.20); ctx.close_path()
    tp = ctx.copy_path(); lgrad(ctx, -2.1, 0, 2.1, 0, [(0, HD_D), (0.28, HD), (0.46, HD_L), (0.66, HD), (1, HD_D)]); ctx.fill()
    ctx.append_path(tp); ink(ctx, 0.08)
    rrect(ctx, -0.30, 0.62, 0.60, 0.72, 0.20); rgrad(ctx, 0, 0.9, 0.5, SK_D, mix(SK_D, INK, 0.2)); ctx.fill_preserve(); ink(ctx, 0.05)
    ctx.new_path(); ell(ctx, 0, 1.22, 0.64, 0.22); ink(ctx, 0.30, 1.0, INK)
    ctx.new_path(); ell(ctx, 0, 1.22, 0.64, 0.22); ink(ctx, 0.22, 1.0, HD_D)
    ears84(ctx); face84(ctx, T, expr, look, mouth=mouth, eyes=eyes)
    if puff > 0:
        ctx.new_path(); ell(ctx, 0.0, 0.66, 0.26, 0.12); rgba(ctx, SK, 1); ctx.fill()
        for sgn in (-1, 1):
            ctx.new_path(); ell(ctx, sgn * 0.50, 0.52, 0.03 + 0.19 * puff, 0.03 + 0.15 * puff)
            g = cairo.RadialGradient(sgn * 0.45, 0.46, 0.01, sgn * 0.5, 0.52, 0.22); g.add_color_stop_rgb(0, *SK_L); g.add_color_stop_rgb(1, *SK)
            ctx.set_source(g); ctx.fill()
        ctx.new_path(); ctx.move_to(-0.09, 0.66); ctx.curve_to(-0.03, 0.62, 0.03, 0.62, 0.09, 0.66); ink(ctx, 0.05, 1.0, (0.56, 0.24, 0.22))
    hair84(ctx, T * (1.0 - 0.8 * wet), 0.25 + 2.2 * wet)
    ctx.restore()

def bust_back(ctx, x, y, s, T, yb=4.0):
    """Le même personnage vu de dos (capuche, nuque) : aucun visage."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-1.15, 1.20); ctx.curve_to(-1.62, 1.30, -1.92, 1.70, -1.98, 2.50); ctx.line_to(-2.10, yb)
    ctx.line_to(2.10, yb); ctx.line_to(1.98, 2.50); ctx.curve_to(1.92, 1.70, 1.62, 1.30, 1.15, 1.20); ctx.curve_to(0.6, 1.05, -0.6, 1.05, -1.15, 1.20); ctx.close_path()
    tp = ctx.copy_path(); lgrad(ctx, -2.1, 0, 2.1, 0, [(0, HD_D), (0.30, HD), (0.50, HD_L), (0.70, HD), (1, HD_D)]); ctx.fill()
    ctx.append_path(tp); ink(ctx, 0.08)
    rrect(ctx, -0.30, 0.55, 0.60, 0.72, 0.20); rgrad(ctx, 0, 0.9, 0.5, SK_D, mix(SK_D, INK, 0.2)); ctx.fill_preserve(); ink(ctx, 0.05)
    ctx.new_path(); ctx.move_to(-0.95, 1.15); ctx.curve_to(-1.05, 1.85, -0.55, 2.45, 0, 2.52)
    ctx.curve_to(0.55, 2.45, 1.05, 1.85, 0.95, 1.15); ctx.curve_to(0.5, 1.0, -0.5, 1.0, -0.95, 1.15); ctx.close_path()
    lgrad(ctx, 0, 1.1, 0, 2.5, [(0, HD_D), (1, HD)]); ctx.fill_preserve(); ink(ctx, 0.07)
    head_back84(ctx, T, 0.5)
    ctx.restore()

def hand_reach(ctx, tx, ty, T, fx, fy, su, r=0.33):
    """Bras (manche du sweat) qui part de (fx, fy) et main en (tx, ty) ; su = taille d'une unité en px."""
    d = (tx - fx, ty - fy); L = math.hypot(*d) or 1.0; d = (d[0] / L, d[1] / L)
    ctx.save(); ctx.translate(tx, ty); ctx.scale(su, su)
    bx, by = (fx - tx) / su, (fy - ty) / su
    ex, ey = -d[0] * 0.30, -d[1] * 0.30
    tube(ctx, ((bx, by), ((bx + ex) / 2 + 0.10 * (1 if bx < 0 else -1), (by + ey) / 2 - 0.25), (ex, ey)), 0.95, HD, HD_D, HD_L)
    ctx.new_path(); ell(ctx, ex, ey, 0.50, 0.22, math.atan2(d[1], d[0]) + math.pi / 2); rgba(ctx, HD_D, 1); ctx.fill_preserve(); ink(ctx, 0.05)
    hand84(ctx, 0.0, 0.0, d, 1 if tx > fx else -1, r)
    ctx.restore()

def step_card(ctx, x, y, w, h, n, k, label=None, lk=0.0, hl=0.0):
    """Carte numérotée (n = 0..3) avec son icône ; label (mot) qui apparaît avec lk."""
    if k <= 0: return
    sc_ = 0.55 + 0.45 * ease(k) + 0.10 * math.sin(math.pi * clamp(k))
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    col = CARDC[n]
    glow(ctx, 0, 0, w * 0.75, col, 0.25 + 0.25 * hl)
    rrect(ctx, -w / 2, -h / 2, w, h, 34 * U); lgrad(ctx, 0, -h / 2, 0, h / 2, [(0, mix(col, WHITE, 0.10)), (1, mix(col, (0.02, 0.04, 0.14), 0.55))]); ctx.fill_preserve()
    ctx.set_line_width(5 * U); rgba(ctx, mix(col, WHITE, 0.5), 0.9); ctx.stroke()
    circle(ctx, -w / 2 + 52 * U, -h / 2 + 52 * U, 36 * U, (0.04, 0.05, 0.14), 0.85)
    stext(ctx, str(n + 1), -w / 2 + 52 * U, -h / 2 + 52 * U, 48 * U, WARM, 1.0, None, 0.0, halo=0.5)
    iy = -h * 0.06 if label else 0.0
    ICONS[n](ctx, 0, iy - (h * 0.06 * lk if label else 0), h * 0.26)
    if label and lk > 0:
        stext(ctx, label, 0, h * 0.30 + (1 - ease(lk)) * 20 * U, 66 * U, WHITE, ease(lk), w * 0.86)
    ctx.restore()

def stopwatch(ctx, x, y, r, T, frac, col=DANGER, digits=None, pulse=0.0, done=0.0):
    """Chronomètre : anneau du temps restant (frac), aiguille, chiffres éventuels."""
    sc_ = 1.0 + 0.05 * pulse
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    rrect(ctx, -0.16 * r, -1.36 * r, 0.32 * r, 0.24 * r, 0.06 * r); rgba(ctx, (0.75, 0.78, 0.88), 1); ctx.fill_preserve(); ink(ctx, 0.05 * r)
    rrect(ctx, -0.07 * r, -1.16 * r, 0.14 * r, 0.20 * r, 0.03 * r); rgba(ctx, (0.55, 0.58, 0.70), 1); ctx.fill()
    circle(ctx, 0, 0, r * 1.08, (0.02, 0.03, 0.10), 0.9)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi); rgrad(ctx, 0, 0, r, (0.30, 0.32, 0.44), (0.10, 0.11, 0.18)); ctx.fill()
    ring = mix(col, OKG, done)
    ctx.new_path(); ctx.arc(0, 0, r * 0.86, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(frac)); ctx.set_line_width(r * 0.16); ctx.set_line_cap(RCAP)
    rgba(ctx, ring, 1); ctx.stroke()
    for i in range(12):
        an = i * math.pi / 6
        ctx.new_path(); ctx.move_to(0.62 * r * math.cos(an), 0.62 * r * math.sin(an)); ctx.line_to(0.70 * r * math.cos(an), 0.70 * r * math.sin(an))
        ink(ctx, 0.05 * r, 0.8, WHITE)
    if digits:
        stext(ctx, digits, 0, 0, r * 0.58, mix(WHITE, OKG, done), 1.0, r * 1.2, 0.0, halo=0.4)
    else:
        an = -math.pi / 2 + 2 * math.pi * (1 - clamp(frac))
        ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(0.58 * r * math.cos(an), 0.58 * r * math.sin(an)); ink(ctx, 0.07 * r, 1.0, WHITE)
        circle(ctx, 0, 0, 0.08 * r, WHITE, 1)
    ctx.restore()

def no_sign(ctx, x, y, r, k, a=1.0):
    """Panneau d'interdiction rouge (cercle barré) qui se dessine."""
    if k <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(k * 1.5)); ctx.set_line_width(r * 0.16); ctx.set_line_cap(RCAP)
    rgba(ctx, (0.30, 0.0, 0.02), 0.5 * a); ctx.set_line_width(r * 0.22); ctx.stroke_preserve(); ctx.set_line_width(r * 0.16); rgba(ctx, DANGER, a); ctx.stroke()
    kk = clamp(k * 1.5 - 0.6)
    if kk > 0:
        d = r * 0.70
        ctx.new_path(); ctx.move_to(x - d, y - d); ctx.line_to(lerp(x - d, x + d, kk), lerp(y - d, y + d, kk)); ctx.set_line_width(r * 0.16); rgba(ctx, DANGER, a); ctx.stroke()

def big_x86(ctx, x, y, r, k, a=1.0):
    if k <= 0: return
    sc_ = 0.6 + 0.4 * ease(k) + 0.15 * math.sin(math.pi * clamp(k))
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    for lw, col in ((0.40, (0.25, 0.0, 0.02)), (0.28, DANGER)):
        for (dx0, dy0, dx1, dy1) in ((-1, -1, 1, 1), (1, -1, -1, 1)):
            ctx.new_path(); ctx.move_to(dx0 * r * 0.7, dy0 * r * 0.7); ctx.line_to(dx1 * r * 0.7, dy1 * r * 0.7)
            ctx.set_line_width(r * lw); ctx.set_line_cap(RCAP); rgba(ctx, col, a); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- décors : lac gelé, fissures, trou dans la glace
def poly(ctx, pts):
    ctx.new_path(); ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()

def jag(x, y, rx, ry, seed, n=26, amp=0.10):
    rs = _rnd.Random(seed)
    return [(x + rx * (1 + rs.uniform(-amp, amp)) * math.cos(2 * math.pi * i / n), y + ry * (1 + rs.uniform(-amp, amp)) * math.sin(2 * math.pi * i / n)) for i in range(n)]

def lake_bg(ctx, T, hy=0.34, sun=True):
    """Lac gelé en perspective : ciel d'hiver, sapins enneigés sur la rive, glace bleutée et neige."""
    y0 = H * hy
    lgrad(ctx, 0, 0, 0, y0, [(0, SKY0), (1, SKY1)]); ctx.rectangle(0, 0, W, y0 + 2); ctx.fill()
    if sun:
        glow(ctx, W * 0.74, y0 * 0.55, W * 0.40, (1.0, 0.96, 0.80), 0.50)
        circle(ctx, W * 0.74, y0 * 0.55, W * 0.045, (1.0, 0.98, 0.90), 0.95)
    ctx.new_path(); ell(ctx, W * 0.15, y0 + 6 * U, W * 0.55, H * 0.030); rgba(ctx, (0.80, 0.90, 1.0), 1); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.88, y0 + 8 * U, W * 0.50, H * 0.036); rgba(ctx, (0.74, 0.86, 0.99), 1); ctx.fill()
    for (fx, fh) in FAR_PINES: pine(ctx, W * fx, y0 + 10 * U, H * fh, (0.10, 0.46, 0.42), 1.0)
    ctx.rectangle(0, y0 + 4 * U, W, 14 * U); rgba(ctx, WHITE, 1); ctx.fill()
    yi = y0 + 18 * U
    lgrad(ctx, 0, yi, 0, H, [(0, ICE0), (0.30, ICE1), (1, ICE2)]); ctx.rectangle(0, yi, W, H); ctx.fill()
    for i in range(-8, 9):
        ctx.new_path(); ctx.move_to(W * 0.5 + i * W * 0.05, yi); ctx.line_to(W * 0.5 + i * W * 0.42, H)
        ctx.set_line_width(3 * U); rgba(ctx, WHITE, 0.16); ctx.stroke()
    for (fx, fy, fr) in PATCHES:
        yy = yi + (H - yi) * fy; sc_ = 0.25 + 0.75 * fy
        ctx.new_path(); ell(ctx, W * fx, yy, W * fr * sc_, W * fr * sc_ * 0.20); rgba(ctx, WHITE, 0.50); ctx.fill()
    glow(ctx, W * 0.62, yi + H * 0.10, W * 0.45, WHITE, 0.22)
    for (fx, fy, s, ph) in SPARK:                                                     # scintillements sur la glace
        al = 0.6 * max(0.0, math.sin(T * 2.2 + ph)) ** 6
        if al > 0.02:
            x_, y_ = W * fx, yi + (H - yi) * fy
            for an in (0, math.pi / 2):
                ctx.new_path(); ctx.move_to(x_ - 14 * U * s * math.cos(an), y_ - 14 * U * s * math.sin(an)); ctx.line_to(x_ + 14 * U * s * math.cos(an), y_ + 14 * U * s * math.sin(an))
                ink(ctx, 3 * U, al, WHITE)

def crack_set(seed, n=9, flat=0.30):
    rs = _rnd.Random(seed); out = []
    for i in range(n):
        an = i * 2 * math.pi / n + rs.uniform(-0.25, 0.25); L = rs.uniform(0.55, 1.0)
        pts = [(0.0, 0.0)]; x_, y_ = 0.0, 0.0
        for j in range(5):
            aj = an + rs.uniform(-0.35, 0.35); x_ += math.cos(aj) * L / 5; y_ += math.sin(aj) * L / 5 * flat; pts.append((x_, y_))
        bj = rs.randint(2, 3); ba = an + rs.choice((-1, 1)) * rs.uniform(0.5, 0.9); bl = L * rs.uniform(0.25, 0.40)
        bx, by = pts[bj]; br = [(bx, by), (bx + math.cos(ba) * bl * 0.5, by + math.sin(ba) * bl * 0.5 * flat), (bx + math.cos(ba + 0.2) * bl, by + math.sin(ba + 0.2) * bl * flat)]
        out.append((pts, br))
    return out
CRACKS = {sd: crack_set(sd) for sd in (871, 872, 873)}

def cracks(ctx, x, y, R, k, seed=871, a=1.0, red=0.0):
    """Fissures qui partent de (x, y) en étoile sur la glace (vue en perspective)."""
    if k <= 0 or a <= 0: return
    ctx.set_line_cap(RCAP); ctx.set_line_join(RJOIN)
    for i, (pts, br) in enumerate(CRACKS[seed]):
        kk = clamp(k * 1.3 - i * 0.03)
        if kk <= 0: continue
        P = [(x + px * R, y + py * R) for px, py in pts]; B = [(x + px * R, y + py * R) for px, py in br]
        for lw, c_, al in ((15 * U, mix(CRK, DANGER, red), 0.50), (6 * U, WHITE, 0.98)):
            polyline_k(ctx, P, kk); ctx.set_line_width(lw); rgba(ctx, c_, al * a); ctx.stroke()
            kb = clamp(kk * 2 - 1)
            if kb > 0: polyline_k(ctx, B, kb); ctx.set_line_width(lw * 0.7); rgba(ctx, c_, al * a); ctx.stroke()

def ice_hole(ctx, x, y, rx, ry, T, seed=874, wall=0.24):
    """Trou dans la glace : eau sombre, épaisseur de la glace visible sur le bord du fond, reflets."""
    pts = jag(x, y, rx, ry, seed)
    poly(ctx, pts); rgba(ctx, ICE_EDGE, 1); ctx.fill()
    ctx.save(); poly(ctx, pts); ctx.clip()
    poly(ctx, [(px, py + ry * wall) for px, py in pts]); lgrad(ctx, 0, y - ry, 0, y + ry, [(0, HOLE0), (1, HOLE1)]); ctx.fill()
    for i in range(5):
        yy = y + ry * (-0.25 + 0.22 * i); xx = x + rx * 0.25 * math.sin(T * 0.9 + i * 1.7)
        ctx.new_path(); ctx.move_to(xx - rx * (0.35 - 0.04 * i), yy); ctx.line_to(xx + rx * (0.35 - 0.04 * i), yy)
        ctx.set_line_width(5 * U); ctx.set_line_cap(RCAP); rgba(ctx, WATL, 0.22 - 0.03 * i); ctx.stroke()
    ctx.restore()
    poly(ctx, pts); ctx.set_line_width(9 * U); rgba(ctx, CRK, 0.45); ctx.stroke()
    poly(ctx, pts); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.95); ctx.stroke()

def ripples(ctx, x, y, r, T, flat=0.16, a=1.0):
    for i in range(3):
        u = (T * 0.9 + i / 3.0) % 1.0
        ctx.new_path(); ell(ctx, x, y, r * (0.85 + 0.55 * u), r * (0.85 + 0.55 * u) * flat)
        ctx.set_line_width(5 * U); rgba(ctx, WHITE, a * 0.55 * (1 - u)); ctx.stroke()

def ice_chunks(ctx, x, y, rx, ry, T, n=7, seed=875, a=1.0):
    """Plaques de glace cassée qui flottent dans le trou."""
    rs = _rnd.Random(seed)
    for i in range(n):
        an = rs.uniform(0, 2 * math.pi); d = rs.uniform(0.55, 0.92)
        cx_, cy_ = x + math.cos(an) * rx * d, y + math.sin(an) * ry * d + 3 * U * math.sin(T * 2 + i)
        sz = rs.uniform(0.07, 0.13) * rx
        pts = [(cx_ + sz * (1 + rs.uniform(-0.3, 0.3)) * math.cos(2 * math.pi * j / 5 + an), cy_ + sz * 0.35 * (1 + rs.uniform(-0.3, 0.3)) * math.sin(2 * math.pi * j / 5 + an)) for j in range(5)]
        poly(ctx, [(px, py + 8 * U) for px, py in pts]); rgba(ctx, (0.40, 0.70, 0.95), 0.9 * a); ctx.fill()
        poly(ctx, pts); rgba(ctx, ICE0, a); ctx.fill_preserve(); ctx.set_line_width(3 * U); rgba(ctx, WHITE, a); ctx.stroke()

def breath(ctx, x, y, T, s, rate=1.2, a=1.0, big=0.0, dirx=1.0):
    """Nuages de buée qui sortent de la bouche (x, y) ; big > 0 : grosse bouffée (halètement)."""
    for i in range(3):
        ph = (T * rate + i / 3.0) % 1.0
        r = s * (0.10 + 0.40 * ph) * (1 + 1.4 * big)
        al = a * 0.62 * (1 - ph) * min(1.0, ph * 6)
        circle(ctx, x + dirx * s * (0.15 + 0.9 * ph) * (1 + big), y + s * (0.05 - 0.55 * ph), r, WHITE, al)
        circle(ctx, x + dirx * s * (0.30 + 0.9 * ph) * (1 + big), y + s * (0.12 - 0.50 * ph), r * 0.7, WHITE, al * 0.8)

def frost(ctx, x, y, s, T, a=1.0):
    """Givre (petits cristaux) sur les cheveux et les épaules."""
    rs = _rnd.Random(876)
    for i in range(16):
        an = rs.uniform(-2.8, -0.3); d = rs.uniform(0.85, 1.15)
        px, py = x + math.cos(an) * s * d, y + math.sin(an) * s * d
        al = a * (0.55 + 0.45 * math.sin(T * 3 + i))
        for k_ in range(3):
            b = k_ * math.pi / 3
            ctx.new_path(); ctx.move_to(px - 7 * U * math.cos(b), py - 7 * U * math.sin(b)); ctx.line_to(px + 7 * U * math.cos(b), py + 7 * U * math.sin(b))
            ink(ctx, 2.6 * U, al, WHITE)

def in_hole(ctx, T, cx, wl, s, rx, ry, expr="shock", look=(0.0, 0.0), mouth=None, eyes=None, rise=0.0, hands=None,
            wob=0.0, br=1.0, br_big=0.0, br_rate=1.2, frost_a=0.0, shiver=0.0, wet=0.3, tilt=0.0, puff=0.0, seed=874, back=False):
    """Le personnage dans le trou (buste hors de l'eau, mains posées sur la glace) ; hands = [(x, y), (x, y)] en fractions."""
    ice_hole(ctx, cx, wl, rx, ry, T, seed)
    ice_chunks(ctx, cx, wl, rx, ry, T, 5, seed + 1)
    sh = shiver * 5 * U * math.sin(T * 55)
    hy = wl - 2.30 * s - rise * s + 4 * U * math.sin(T * 1.6)
    shl = [(cx + sd * 1.70 * s + sh, hy + 2.05 * s) for sd in (-1, 1)]
    if back and hands:
        for (hx_, hy_), sp in zip(hands, shl):
            hand_reach(ctx, W * hx_ + wob * 6 * U * math.sin(T * 40 + hx_ * 9), H * hy_, T, sp[0], sp[1], s * 0.95)
    ctx.save(); ctx.rectangle(0, 0, W, wl + 2 * U); ctx.clip()
    if back: bust_back(ctx, cx + sh, hy, s, T)
    else: bust86(ctx, cx + sh, hy, s, T, expr, look, mouth=mouth, eyes=eyes, wet=wet, tilt=tilt, puff=puff)
    ctx.restore()
    ripples(ctx, cx, wl, s * 2.2, T, ry / rx)
    if hands and not back:
        for (hx_, hy_), sp in zip(hands, shl):
            hand_reach(ctx, W * hx_ + wob * 6 * U * math.sin(T * 40 + hx_ * 9), H * hy_, T, sp[0], sp[1], s * 0.95)
    if frost_a > 0: frost(ctx, cx + sh, hy, s * 1.05, T, frost_a)
    if br > 0 and not back: breath(ctx, cx + sh + 0.20 * s, hy + 0.62 * s, T, s, br_rate, br, br_big)
    return hy

# ---------------------------------------------------------------- vue en coupe (schéma simplifié) : la glace, l'eau, le corps
CY0, CY1 = 0.455, 0.492          # dessus / dessous de la plaque de glace (fractions de H)
def cut_bg(ctx, T, g0=0.24, g1=0.44):
    y0, y1 = H * CY0, H * CY1
    lgrad(ctx, 0, 0, 0, y0, [(0, SKY0), (1, SKY1)]); ctx.rectangle(0, 0, W, y0); ctx.fill()
    for (fx, fh) in FAR_PINES: pine(ctx, W * fx, y0 - 2 * U, H * fh * 1.3, (0.10, 0.46, 0.42), 0.9)
    lgrad(ctx, 0, y0, 0, H, [(0, WAT0), (1, WAT1)]); ctx.rectangle(0, y0 + 12 * U, W, H); ctx.fill()
    rays(ctx, T, y1, 0.12)
    particles(ctx, T, y1, 0.8)
    for (xa, xb, sd) in ((-20 * U, W * g0, 877), (W * g1, W + 20 * U, 878)):
        rs = _rnd.Random(sd)
        ctx.new_path(); ctx.move_to(xa, y0); ctx.line_to(xb, y0)
        ed = xb if xa < 0 else xa
        for j in range(5): ctx.line_to(ed + rs.uniform(-10, 10) * U, y0 + (y1 - y0) * (j + 1) / 5)
        ctx.line_to(xa if xa < 0 else xb, y1); ctx.line_to(xa if xa < 0 else xb, y0); ctx.close_path()
        pth = ctx.copy_path()
        lgrad(ctx, 0, y0, 0, y1, [(0, ICE_EDGE), (1, ICE2)]); ctx.fill()
        ctx.append_path(pth); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.9); ctx.stroke()
        rrect(ctx, min(xa, xb), y0 - 12 * U, abs(xb - xa), 16 * U, 8 * U); rgba(ctx, WHITE, 1); ctx.fill()

def cut_water_over(ctx, T, g0=0.24, g1=0.44, a=0.50):
    """Eau translucide par-dessus ce qui est immergé (dans le trou et sous la glace)."""
    y0, y1 = H * CY0, H * CY1; yw = y0 + (y1 - y0) * 0.30
    ctx.save()
    ctx.new_path(); ctx.move_to(W * g0, yw)
    for i in range(13): x_ = lerp(W * g0, W * g1, i / 12); ctx.line_to(x_, wave_y(x_, T, yw, 0.6))
    ctx.line_to(W * g1, y1); ctx.line_to(W + 20, y1); ctx.line_to(W + 20, H + 20); ctx.line_to(-20, H + 20); ctx.line_to(-20, y1); ctx.line_to(W * g0, y1); ctx.close_path()
    ctx.clip(); ctx.push_group(); lgrad(ctx, 0, y0, 0, H, [(0, WAT0), (1, WAT1)]); ctx.paint(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()
    ctx.new_path()
    for i in range(13): x_ = lerp(W * g0, W * g1, i / 12); ctx.line_to(x_, wave_y(x_, T, yw, 0.6))
    ink(ctx, 4 * U, 0.9, WATL)

def kick_pose(T, amp=1.0, arms=(168, 178)):
    w = 13.0
    return {"la": arms, "ra": arms, "ll": (10 + 22 * amp * math.sin(T * w), 8 + 18 * amp * math.sin(T * w + 1.2)),
            "rl": (10 - 22 * amp * math.sin(T * w), 8 - 18 * amp * math.sin(T * w + 1.2))}

# ---------------------------------------------------------------- vue plongeante : le trou, les traces de pas, la rive
def footprints(ctx, T, pts, sz, lit=0.0, checks=None, a=1.0):
    """Traces de chaussures (pts = liste (x, y, échelle)) ; lit : part des traces éclairées ; checks : instants des coches."""
    n = len(pts)
    for i, (x, y, sc) in enumerate(pts):
        sd = 1 if i % 2 == 0 else -1
        px = x + sd * 50 * U * sc; L = sz * sc
        glo = clamp(lit * n - (n - 1 - i))
        if glo > 0: glow(ctx, px, y, 0.55 * L, OKG, 0.28 * glo)
        col = mix((0.20, 0.38, 0.76), (0.12, 0.56, 0.32), 0.80 * glo)
        for (dy, rx_, ry_) in ((-0.20, 0.17, 0.25), (0.26, 0.13, 0.15)):                 # semelle, talon
            ctx.new_path(); ell(ctx, px, y + dy * L * 0.55, rx_ * L, ry_ * L * 0.55); rgba(ctx, col, 0.80 * a); ctx.fill_preserve()
            ctx.set_line_width(4 * U * sc); rgba(ctx, WHITE, 0.85 * a); ctx.stroke()
            for j in range(3):
                yy = y + (dy - 0.10 + 0.08 * j) * L * 0.55
                if dy < 0: ctx.new_path(); ctx.move_to(px - rx_ * L * 0.6, yy); ctx.line_to(px + rx_ * L * 0.6, yy); ink(ctx, 3 * U * sc, 0.35 * a, WHITE)
        if checks and T >= checks[i]:
            check_mark(ctx, px + sd * 0.30 * L, y - 0.10 * L, 30 * U * sc, ease(clamp((T - checks[i]) / 0.25)))

def trail(n=7, y_far=0.50, y_near=0.98, x=0.5):
    out = []
    for i in range(n):
        u = i / (n - 1)
        y = lerp(y_far, y_near, u ** 1.15); sc = lerp(0.85, 1.9, u)
        out.append((W * x, H * y, sc))
    return out

def thin_ice(ctx, T, y0, y1, a=1.0):
    """Glace plus sombre et fine devant le trou (on ne sait pas si elle tient)."""
    ctx.save(); ctx.rectangle(0, y0, W, y1 - y0); ctx.clip()
    ctx.push_group()
    for i, (fx, fr) in enumerate(((0.22, 0.20), (0.55, 0.26), (0.84, 0.18), (0.38, 0.14))):
        ctx.new_path(); ell(ctx, W * fx, lerp(y0, y1, 0.45 + 0.1 * math.sin(i)), W * fr, (y1 - y0) * 0.36); rgba(ctx, (0.14, 0.34, 0.62), 0.55); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

# ---------------------------------------------------------------- icônes des 4 cartes
def icon_breathe(ctx, x, y, r, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(r, r)
    for (cx_, cy_, rr) in ((-0.30, 0.10, 0.42), (0.18, -0.08, 0.50), (0.62, 0.18, 0.34)):
        circle(ctx, cx_, cy_, rr, WHITE, 0.95 * a)
    for i in range(3):
        ctx.new_path(); ctx.move_to(-0.95, -0.45 + i * 0.35); ctx.curve_to(-0.75, -0.55 + i * 0.35, -0.60, -0.35 + i * 0.35, -0.45, -0.45 + i * 0.35)
        ctx.set_line_width(0.10); ctx.set_line_cap(RCAP); rgba(ctx, (0.10, 0.20, 0.40), 0.8 * a); ctx.stroke()
    ctx.restore()

def icon_turn(ctx, x, y, r, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(r, r)
    ctx.new_path(); ctx.move_to(0.55, 0.75); ctx.line_to(0.55, -0.15); ctx.arc_negative(0.0, -0.15, 0.55, 0, math.pi); ctx.line_to(-0.55, 0.35)
    ctx.set_line_width(0.22); ctx.set_line_cap(RCAP); ctx.set_line_join(RJOIN); rgba(ctx, WHITE, a); ctx.stroke()
    ctx.new_path(); ctx.move_to(-0.95, 0.20); ctx.line_to(-0.55, 0.80); ctx.line_to(-0.15, 0.20); ctx.close_path(); rgba(ctx, WHITE, a); ctx.fill()
    ctx.restore()

def icon_kick(ctx, x, y, r, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(r, r)
    ctx.new_path()
    for i in range(13): xx = -1.0 + i * 0.167; ctx.line_to(xx, 0.12 + 0.07 * math.sin(i * 1.5))
    ctx.set_line_width(0.10); ctx.set_line_cap(RCAP); rgba(ctx, WATL, a); ctx.stroke()
    rrect(ctx, -0.35, -0.16, 0.95, 0.34, 0.17); rgba(ctx, WHITE, a); ctx.fill()                 # corps à plat
    circle(ctx, 0.78, -0.02, 0.20, WHITE, a)                                                   # tête
    for (x1, y1) in ((-0.95, -0.38), (-0.95, 0.30)):                                           # jambes qui battent
        ctx.new_path(); ctx.move_to(-0.30, 0.0); ctx.line_to(x1, y1); ctx.set_line_width(0.16); rgba(ctx, WHITE, a); ctx.stroke()
    for i, rr in enumerate((0.28, 0.44)):
        ctx.new_path(); ctx.arc(-1.0, -0.04, rr, math.pi * 0.70, math.pi * 1.30); ctx.set_line_width(0.07); rgba(ctx, WATL, 0.9 * a); ctx.stroke()
    ctx.restore()

def icon_roll(ctx, x, y, r, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(r, r)
    rrect(ctx, -0.55, -0.22, 1.10, 0.44, 0.22); rgba(ctx, WHITE, a); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, 0.82, math.pi * 0.15, math.pi * 1.55); ctx.set_line_width(0.14); ctx.set_line_cap(RCAP); rgba(ctx, WHITE, a); ctx.stroke()
    an = math.pi * 1.55; ex, ey = 0.82 * math.cos(an), 0.82 * math.sin(an)
    ctx.new_path(); ctx.move_to(ex + 0.30, ey - 0.02); ctx.line_to(ex - 0.06, ey - 0.28); ctx.line_to(ex - 0.04, ey + 0.26); ctx.close_path(); rgba(ctx, WHITE, a); ctx.fill()
    ctx.restore()

ICONS = [icon_breathe, icon_turn, icon_kick, icon_roll]

def popsicle(ctx, x, y, r, k, T):
    """Glace à l'eau (le surnom « Professor Popsicle »)."""
    if k <= 0: return
    sc_ = 0.5 + 0.5 * ease(k) + 0.12 * math.sin(math.pi * clamp(k))
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.18 + 0.05 * math.sin(T * 2)); ctx.scale(sc_ * r, sc_ * r)
    glow(ctx, 0, 0, 1.6, (0.5, 0.9, 1.0), 0.35)
    rrect(ctx, -0.12, 0.55, 0.24, 0.85, 0.10); rgba(ctx, (0.92, 0.76, 0.52), 1); ctx.fill_preserve(); ink(ctx, 0.05)
    rrect(ctx, -0.48, -0.95, 0.96, 1.62, 0.42); lgrad(ctx, -0.5, 0, 0.5, 0, [(0, (0.24, 0.62, 1.0)), (0.5, (0.62, 0.90, 1.0)), (1, (0.30, 0.66, 1.0))]); ctx.fill_preserve(); ink(ctx, 0.06)
    rrect(ctx, -0.30, -0.78, 0.14, 1.10, 0.07); rgba(ctx, WHITE, 0.6); ctx.fill()
    ctx.restore()

# ================================================================ les plans (un nouveau plan toutes les ~1,5 à 2 s)
T_BREAK = A(7) - 0.03                 # « …if you FELL through the ice » : la glace cède
FX0 = 0.645                           # pieds du personnage debout (fraction de H) = centre du trou
S_STAND = W * 0.078

def fall_scene(ctx, T, lt0=0.0, zoom_on=True):
    """Image 1 : il marche sur le lac, la glace craque sous ses pieds, puis elle cède et il passe à travers."""
    lb = T - T_BREAK
    wl = H * FX0; s = S_STAND
    z = (1.0 + 0.04 * clamp(T / 1.2)) if lb < 0 else lerp(1.04, 1.50, ease(clamp(lb / 1.0)))
    ctx.save()
    if zoom_on: zoom(ctx, W * 0.5, wl - H * 0.075, z)
    if 0 <= lb < 0.35:
        ctx.translate(14 * U * math.sin(lb * 90) * (1 - lb / 0.35), 10 * U * math.cos(lb * 77) * (1 - lb / 0.35))
    lake_bg(ctx, T, 0.30)
    rx, ry = W * 0.25, H * 0.048
    if lb < 0:
        kc = 0.55 + 0.45 * ease(clamp(T / T_BREAK))
        cracks(ctx, W * 0.5, wl, W * 0.62, kc, 871)
        ctx.new_path(); ell(ctx, W * 0.5, wl + 6 * U, W * 0.14, H * 0.012); rgba(ctx, (0.20, 0.40, 0.70), 0.30); ctx.fill()
        P = pose("star", la=(62 + 6 * math.sin(T * 9), 78), ra=(58 + 6 * math.sin(T * 8 + 1), 74), ll=(9, 4), rl=(9, 4))
        shake = 3 * U * math.sin(T * 47) * clamp(T / 0.8)
        guy(ctx, W * 0.5 + shake, wl - 5.40 * s, s, T, P, 0.0, "shock", (0.0, 0.75))
    else:
        cracks(ctx, W * 0.5, wl, W * 0.62, 1.0, 871)
        k = clamp(lb / 0.22)
        ice_hole(ctx, W * 0.5, wl, rx * (0.6 + 0.4 * ease(k)), ry * (0.6 + 0.4 * ease(k)), T, 874)
        ice_chunks(ctx, W * 0.5, wl, rx, ry, T, 6, 875)
        drop = ease(k) * 6.0 * s - 0.55 * s * math.sin(math.pi * clamp((lb - 0.22) / 0.6)) * (lb > 0.22)
        y = wl - 5.40 * s + drop
        ka = ease(clamp((lb - 0.45) / 0.35))
        splash(ctx, W * 0.5, wl, W * 0.26, lb, 1.0)
        P = pmix(pose("flail"), pose("star", la=(98, 104), ra=(98, 104)), ka)
        P = wig(P, T, 1.0 - 0.7 * ka)
        ctx.save(); ctx.rectangle(0, 0, W, wl + 2 * U); ctx.clip()
        guy(ctx, W * 0.5, y, s, T, P, 0.0, "shock", (0.0, -0.2) if ka < 0.5 else (0.0, 0.2))
        ctx.restore()
        ripples(ctx, W * 0.5, wl, s * 2.4, T, ry / rx)
        if lb > 0.6: breath(ctx, W * 0.5 + 0.2 * s, y - 2.75 * s + 0.62 * s, T, s, 1.8, 1.0, 0.4)
        splash(ctx, W * 0.5, wl + 4 * U, W * 0.12, lb - 0.05, 0.55, 887)
    snow(ctx, T, 0.7, 0.05)
    ctx.restore()

def sh_fall(ctx, T, lt, k):                  # « How would you get out if you fell through the ice? »
    fall_scene(ctx, T, lt)

HOLE_W = (0.50, 0.555, 0.40, 0.070)          # centre x, ligne d'eau, rayons du trou (fractions)
def sh_rush(ctx, T, lt, k):                  # « And no, » : gros plan, il panique et veut sortir tout de suite
    ctx.save(); zoom(ctx, W * 0.5, H * 0.45, lerp(1.10, 1.0, ease(clamp(lt / 0.6))))
    lake_bg(ctx, T, 0.26)
    cx, wl, rx, ry = W * 0.5, H * 0.588, W * 0.42, H * 0.072
    hands = [(0.22 - 0.02 * math.sin(T * 9), 0.650), (0.78 + 0.02 * math.sin(T * 8), 0.650)]
    in_hole(ctx, T, cx, wl, W * 0.130, rx, ry, "shock", (0.0, 0.3), rise=0.15 + 0.12 * math.sin(T * 7), hands=hands,
            br=1.0, br_big=0.5, br_rate=2.4, wob=1.0, wet=0.4)
    splash(ctx, W * 0.20, wl + 10 * U, W * 0.09, lt % 0.9, 0.6, 880); splash(ctx, W * 0.80, wl + 10 * U, W * 0.09, (lt + 0.45) % 0.9, 0.6, 881)
    snow(ctx, T, 0.6, 0.05)
    ctx.restore()

def sh_climb(ctx, T, lt, k):                 # « …you shouldn't climb out right away. » : il force, le bord casse, il retombe
    ctx.save(); zoom(ctx, W * 0.5, H * 0.50, lerp(1.0, 1.06, k))
    lake_bg(ctx, T, 0.26)
    cx, wl, rx, ry = W * 0.5, H * 0.588, W * 0.42, H * 0.072
    tb = A(17) - 0.05 - (T - lt)                                    # instant (local) où le bord cède
    up = ease(clamp(lt / 0.45)) * (1 - ease(clamp((lt - tb) / 0.18)))
    hands = [(0.28, 0.636 + 0.02 * up), (0.72, 0.636 + 0.02 * up)]
    in_hole(ctx, T, cx, wl, W * 0.130, rx, ry, "worry" if lt < tb else "shock", (0.0, 0.5), rise=1.0 * up, hands=hands,
            br=1.0, br_big=0.6, br_rate=2.6, wob=0.6, wet=0.5)
    if lt >= tb:
        splash(ctx, W * 0.20, wl + 10 * U, W * 0.11, lt - tb, 0.9, 882); splash(ctx, W * 0.80, wl + 10 * U, W * 0.11, lt - tb - 0.04, 0.9, 888)
        big_x86(ctx, W * 0.83, H * 0.33, W * 0.11, clamp((lt - tb - 0.10) / 0.3))
    snow(ctx, T, 0.6, 0.05)
    ctx.restore()

def thermo(ctx, x, y, h, lvl, T):
    """Thermomètre (sans chiffres) dont le liquide descend jusqu'au gel."""
    w = h * 0.16
    rrect(ctx, x - w / 2 - 6 * U, y - h / 2 - 6 * U, w + 12 * U, h + 12 * U, w / 2 + 6 * U); rgba(ctx, (0.04, 0.06, 0.16), 0.55); ctx.fill()
    rrect(ctx, x - w / 2, y - h / 2, w, h, w / 2); lgrad(ctx, x - w / 2, 0, x + w / 2, 0, [(0, (0.82, 0.88, 0.98)), (0.5, WHITE), (1, (0.78, 0.85, 0.96))]); ctx.fill()
    circle(ctx, x, y + h / 2, w * 0.95, (0.04, 0.06, 0.16), 0.55); circle(ctx, x, y + h / 2, w * 0.85, (0.30, 0.72, 1.0), 1)
    yl = lerp(y + h / 2, y - h / 2 + w * 0.6, lvl)
    rrect(ctx, x - w * 0.22, yl, w * 0.44, y + h / 2 - yl, w * 0.22); rgba(ctx, (0.30, 0.72, 1.0), 1); ctx.fill()
    for i in range(7):
        yy = y - h / 2 + h * (0.12 + 0.12 * i)
        ctx.new_path(); ctx.move_to(x + w * 0.10, yy); ctx.line_to(x + w * 0.40, yy); ink(ctx, 3 * U, 0.6, (0.30, 0.36, 0.50))
    for i in range(3):
        an = T * 0.8 + i * 2.1
        px, py = x + w * 1.4 * math.cos(an), y - h * 0.15 + h * 0.3 * math.sin(an * 0.7)
        for b in range(3):
            bb = b * math.pi / 3
            ctx.new_path(); ctx.move_to(px - 12 * U * math.cos(bb), py - 12 * U * math.sin(bb)); ctx.line_to(px + 12 * U * math.cos(bb), py + 12 * U * math.sin(bb)); ink(ctx, 3.5 * U, 0.9, WHITE)

def sh_cold(ctx, T, lt, k):                  # « First, the freezing water… » : il grelotte, le thermomètre chute
    ctx.save(); zoom(ctx, W * 0.42, H * 0.48, lerp(1.0, 1.07, k))
    lake_bg(ctx, T, 0.26)
    in_hole(ctx, T, W * 0.38, H * 0.590, W * 0.122, W * 0.36, H * 0.070, "worry", (0.4, 0.0), rise=0.0,
            hands=[(0.14, 0.650), (0.62, 0.650)], br=0.9, br_rate=1.6, frost_a=ease(clamp(lt / 0.8)), shiver=1.0, wet=0.4)
    thermo(ctx, W * 0.84, H * 0.44, H * 0.26, lerp(0.85, 0.06, ease(clamp(lt / 1.2))), T)
    snow(ctx, T, 0.7, 0.05)
    ctx.restore()

def sh_gasp(ctx, T, lt, k):                  # « …makes you GASP » : très gros plan, grande inspiration
    ctx.save(); zoom(ctx, W * 0.5, H * 0.40, lerp(1.18, 1.0, ease(clamp(lt / 0.35))))
    lake_bg(ctx, T, 0.22)
    cx, wl = W * 0.5, H * 0.64
    ice_hole(ctx, cx, wl, W * 0.55, H * 0.09, T, 874)
    s = W * 0.19
    hy = wl - 2.25 * s
    ctx.save(); ctx.rectangle(0, 0, W, wl + 2 * U); ctx.clip()
    bust86(ctx, cx, hy, s, T, "shock", (0.0, -0.2), mouth="open", wet=0.4)
    ctx.restore()
    ripples(ctx, cx, wl, s * 2.2, T, 0.16)
    breath(ctx, cx + 0.15 * s, hy + 0.66 * s, T + 0.3, s * 0.8, 2.6, 1.0, 1.0)
    for i in range(8):                                                       # traits d'inspiration
        an = -math.pi / 2 + (i - 3.5) * 0.30
        r0, r1 = s * 1.35, s * (1.60 + 0.15 * math.sin(T * 20 + i))
        ctx.new_path(); ctx.move_to(cx + r0 * math.cos(an), hy + r0 * math.sin(an)); ctx.line_to(cx + r1 * math.cos(an), hy + r1 * math.sin(an))
        ink(ctx, 8 * U, 0.9 * ease(clamp(lt / 0.2)), WHITE)
    frost(ctx, cx, hy, s * 1.05, T, 0.9)
    ctx.restore()

def sh_breathe(ctx, T, lt, k):               # « …so take one minute to control your breathing. »
    tc = A(31) - (T - lt)                                                    # « control » : la respiration se calme
    calm = ease(clamp((lt - tc) / 0.6))
    ctx.save(); zoom(ctx, W * 0.40, H * 0.46, lerp(1.0, 1.10, ease(k)))
    lake_bg(ctx, T, 0.26)
    in_hole(ctx, T, W * 0.38, H * 0.590, W * 0.122, W * 0.36, H * 0.070, "focus" if calm > 0.5 else "worry", (0.0, 0.1),
            eyes="squeeze" if calm > 0.5 else None, hands=[(0.13, 0.650), (0.63, 0.650)], br=1.0, br_rate=lerp(2.2, 0.75, calm),
            br_big=lerp(0.5, 0.15, calm), frost_a=0.8, shiver=1.0 - calm, wet=0.4)
    tot = 1.0 + (A(34) - A(28))
    u = clamp(lt / (tot * 0.92))
    sec = int(math.ceil(60 * (1 - u) - 1e-6))
    stopwatch(ctx, W * 0.82, H * 0.335, W * 0.095, T, 1 - u, (1.0, 0.70, 0.22), "1:00" if sec >= 60 else f"0:{sec:02d}", 0.0, ease(clamp((u - 0.97) / 0.03)))
    snow(ctx, T, 0.7, 0.05)
    ctx.restore()

def sh_ten(ctx, T, lt, k):                   # « Then, you have about ten minutes… »
    ctx.save(); zoom(ctx, W * 0.5, H * 0.45, lerp(1.08, 1.0, ease(clamp(lt / 0.5))))
    lake_bg(ctx, T, 0.26)
    in_hole(ctx, T, W * 0.36, H * 0.595, W * 0.115, W * 0.34, H * 0.068, "focus", (0.6, -0.3),
            hands=[(0.13, 0.652), (0.59, 0.652)], br=0.8, br_rate=0.9, frost_a=0.8, wet=0.4)
    kk = ease(clamp(lt / 0.35))
    ctx.save(); ctx.translate(W * 0.78, H * 0.37); ctx.scale(0.6 + 0.4 * kk, 0.6 + 0.4 * kk)
    stopwatch(ctx, 0, 0, W * 0.12, T, 1.0 - 0.12 * clamp(lt / 2.0), (0.30, 0.78, 1.0), None)
    ctx.restore()
    snow(ctx, T, 0.7, 0.05)
    ctx.restore()

def sh_weak(ctx, T, lt, k):                  # « …before your arms get too weak. » : les bras tremblent, la force baisse
    ctx.save(); zoom(ctx, W * 0.5, H * 0.52, lerp(1.0, 1.08, k))
    lake_bg(ctx, T, 0.24)
    sl = 0.02 * ease(clamp(lt / 1.2))
    in_hole(ctx, T, W * 0.42, H * 0.590, W * 0.130, W * 0.42, H * 0.072, "worry", (0.0, 0.5),
            hands=[(0.16 + sl, 0.645 - sl), (0.68 - sl, 0.645 - sl)], wob=1.6, br=0.8, br_rate=1.3, frost_a=1.0, wet=0.4)
    for sd, hx_ in ((-1, 0.16), (1, 0.68)):                                   # traînées : les mains glissent
        ctx.new_path(); ctx.move_to(W * hx_, H * 0.645); ctx.line_to(W * (hx_ - sd * sl * 1.0), H * (0.645 - sl)); ink(ctx, 6 * U, 0.5, WHITE)
    lv = lerp(1.0, 0.18, ease(clamp(lt / 1.1)))                              # jauge de force
    x0, y0, bw, bh = W * 0.87, H * 0.30, W * 0.090, H * 0.24
    rrect(ctx, x0 - bw / 2 - 8 * U, y0 - 8 * U, bw + 16 * U, bh + 16 * U, 24 * U); rgba(ctx, (0.04, 0.05, 0.14), 0.75); ctx.fill()
    rrect(ctx, x0 - bw / 2, y0 + bh * (1 - lv), bw, bh * lv, 16 * U); rgba(ctx, mix(DANGER, OKG, lv), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(x0 + 4 * U, y0 - 60 * U); ctx.line_to(x0 - 22 * U, y0 - 22 * U); ctx.line_to(x0 + 2 * U, y0 - 22 * U); ctx.line_to(x0 - 6 * U, y0 + 4 * U)
    ctx.line_to(x0 + 26 * U, y0 - 34 * U); ctx.line_to(x0 + 4 * U, y0 - 34 * U); ctx.close_path(); rgba(ctx, WARM, 1); ctx.fill_preserve(); ink(ctx, 3 * U, 0.8)
    snow(ctx, T, 0.7, 0.05)
    ctx.restore()

TOP_HOLE = (0.50, 0.440, 0.32, 0.055)
def top_view(ctx, T, back=True, turn=0.0, lit=0.0, checks=None, z=1.0, zc=(0.5, 0.5), red=0.0):
    """Vue plongeante : le trou, la glace fine devant, les traces de pas qui reviennent vers la rive."""
    ctx.save(); zoom(ctx, W * zc[0], H * zc[1], z)
    lake_bg(ctx, T, 0.16, sun=False)
    cx, wl, rx, ry = W * TOP_HOLE[0], H * TOP_HOLE[1], W * TOP_HOLE[2], H * TOP_HOLE[3]
    footprints(ctx, T, trail(5, 0.545, 0.885), 165 * U, lit, checks)
    # le personnage se retourne (vu de dos → de face), écrasé horizontalement pendant le demi-tour
    sx = abs(math.cos(math.pi * turn)); facing = turn >= 0.5
    s = W * 0.095
    ice_hole(ctx, cx, wl, rx, ry, T, 879)
    if not facing:
        hands = [(cx / W - 0.13, (wl - ry * 1.15) / H), (cx / W + 0.13, (wl - ry * 1.15) / H)]
    else:
        hands = [(cx / W - 0.17, (wl + ry * 1.25) / H), (cx / W + 0.17, (wl + ry * 1.25) / H)]
    ctx.save(); ctx.translate(cx, 0); ctx.scale(max(0.06, sx), 1.0); ctx.translate(-cx, 0)
    in_hole(ctx, T, cx, wl, s, 1e-3, 1e-3, "focus", (0.0, 0.5), hands=hands if sx > 0.35 else None, br=0.7, br_rate=0.9,
            back=not facing, wet=0.3)
    ctx.restore()
    ripples(ctx, cx, wl, s * 2.2, T, ry / rx)
    snow(ctx, T, 0.6, 0.05)
    ctx.restore()

def sh_turn(ctx, T, lt, k):                  # « So turn around, toward the way you came: »
    t0 = A(47) - (T - lt); tu = clamp((lt - t0) / 0.55)
    z = lerp(1.12, 1.0, ease(clamp(lt / 0.6)))
    top_view(ctx, T, True, ease(tu), lit=ease(clamp((T - A(49)) / (A(53) - A(49)))), z=z, zc=(0.5, 0.45))
    if tu > 0.05 and T < A(53) + 0.6:                                        # flèche du demi-tour, au-dessus de la tête
        a_ = ease(clamp((tu - 0.05) / 0.3)) * (1 - ease(clamp((T - A(53)) / 0.4)))
        s = W * 0.095; hx, hy = W * 0.5, H * TOP_HOLE[1] - 2.30 * s
        ctx.save(); zoom(ctx, W * 0.5, H * 0.45, z); ctx.translate(hx, hy)
        R = 2.35 * s; a0 = math.pi * 0.96; a1 = a0 + math.pi * 1.08 * ease(clamp(tu * 1.3))
        ctx.new_path(); ctx.arc(0, 0, R, a0, a1); ctx.set_line_cap(RCAP)
        rgba(ctx, (0.25, 0.10, 0.0), 0.5 * a_); ctx.set_line_width(26 * U); ctx.stroke_preserve(); ctx.set_line_width(17 * U); rgba(ctx, WARM, a_); ctx.stroke()
        ex, ey = R * math.cos(a1), R * math.sin(a1); tx, ty = -math.sin(a1), math.cos(a1)
        ctx.new_path(); ctx.move_to(ex + tx * 46 * U, ey + ty * 46 * U); ctx.line_to(ex - ty * 34 * U, ey + tx * 34 * U); ctx.line_to(ex + ty * 34 * U, ey - tx * 34 * U); ctx.close_path()
        rgba(ctx, WARM, a_); ctx.fill()
        ctx.restore()

def sh_held(ctx, T, lt, k):                  # « …that ice already held your weight. » : coche verte sur chaque trace
    n = 5; t0 = A(55)
    checks = [t0 + (A(59) - t0) * (n - 1 - i) / (n - 1) for i in range(n)]
    top_view(ctx, T, False, 1.0, lit=1.0, checks=checks, z=lerp(1.0, 1.05, ease(k)), zc=(0.5, 0.36))

def sh_wide(ctx, T, lt, k):                  # « Spread your arms wide on the ice, »
    ex = ease(clamp((T - A(62)) / 0.5))
    ctx.save(); zoom(ctx, W * 0.5, H * 0.50, lerp(1.06, 1.0, ease(clamp(lt / 0.5))))
    lake_bg(ctx, T, 0.26)
    hands = [(lerp(0.28, 0.07, ex), lerp(0.645, 0.600, ex)), (lerp(0.72, 0.93, ex), lerp(0.645, 0.600, ex))]
    in_hole(ctx, T, W * 0.5, H * 0.592, W * 0.118, W * 0.35, H * 0.068, "focus", (0.0, 0.2), hands=hands, br=0.7, br_rate=0.9, frost_a=0.7, wet=0.4)
    if ex > 0.2:
        for sd in (-1, 1):
            a_ = ease(clamp((ex - 0.2) / 0.4))
            x0 = W * (0.5 + sd * 0.22); x1 = W * (0.5 + sd * 0.40)
            yy = H * 0.52
            ctx.new_path(); ctx.move_to(x0, yy); ctx.line_to(x1, yy); ctx.set_line_width(16 * U); ctx.set_line_cap(RCAP); rgba(ctx, WARM, a_); ctx.stroke()
            ctx.new_path(); ctx.move_to(x1 + sd * 30 * U, yy); ctx.line_to(x1 - sd * 10 * U, yy - 34 * U); ctx.line_to(x1 - sd * 10 * U, yy + 34 * U); ctx.close_path(); rgba(ctx, WARM, a_); ctx.fill()
    snow(ctx, T, 0.7, 0.05)
    ctx.restore()

G0, G1 = 0.10, 0.50                           # bords du trou dans la vue en coupe
def body_cut(ctx, T, lv, slide=0.0, sil=False, kick=1.0):
    """Le corps dans la vue en coupe : lv = 0 vertical (bras posés sur la glace des deux côtés), 1 à l'horizontale à la
    surface (bras devant lui sur la glace) ; slide : il glisse sur la glace (fraction de W)."""
    y0, y1 = H * CY0, H * CY1; yw = y0 + (y1 - y0) * 0.30; s = W * 0.052
    e = ease(lv)
    rot = lerp(0.0, 1.45, e) + 0.03 * math.sin(T * 3) * kick
    x = lerp(W * 0.30, W * G1 - 1.0 * s, e); y = lerp(y0 + 0.85 * s, yw - 0.55 * s, e)
    if slide > 0:
        x += slide * W; y = lerp(y, y0 - 1.30 * s, clamp(slide / 0.08))
    P = kick_pose(T, kick, (lerp(96, 168, e), lerp(100, 178, e)))
    guy(ctx, x, y, s, T, P, rot, "focus", (0.8, 0.0), sil=sil)
    return x, y, s, rot

def sh_kick(ctx, T, lt, k):                  # « …and kick your legs hard, until your body is level. » (schéma simplifié)
    _TAG[0] = SIMPL
    lv = ease(clamp((T - A(70)) / (A(76) + 0.35 - A(70))))
    ctx.save(); zoom(ctx, W * 0.34, H * 0.47, lerp(1.10, 1.20, ease(k)))
    cut_bg(ctx, T, G0, G1)
    x, y, s, rot = body_cut(ctx, T, lv)
    cut_water_over(ctx, T, G0, G1, 0.45)
    fx = x - math.sin(rot) * 5.6 * s; fy = y + math.cos(rot) * 5.6 * s
    bubbles(ctx, fx, fy, 80 * U, 160 * U, T, 10, 0.9, 12, 1.2)
    for i in range(3):                                                        # traits de battement
        u = (T * 3 + i / 3) % 1.0
        ctx.new_path(); ctx.arc(fx, fy, (40 + 70 * u) * U, math.pi * 0.2, math.pi * 0.8); ink(ctx, 5 * U, 0.7 * (1 - u), WHITE)
    ctx.restore()

def sh_pull(ctx, T, lt, k):                  # « Then, pull yourself out, » (schéma simplifié) : il avance sur la glace
    _TAG[0] = SIMPL
    sl = 0.07 * ease(clamp(lt / 0.55)) + 0.07 * ease(clamp((lt - 0.80) / 0.55))
    ctx.save(); zoom(ctx, W * 0.46, H * 0.46, lerp(1.20, 1.12, ease(k)))
    cut_bg(ctx, T, G0, G1)
    x, y, s, rot = body_cut(ctx, T, 1.0, sl, kick=0.6)
    cut_water_over(ctx, T, G0, G1, 0.45)
    for i in range(3):
        xx = x - (180 + 70 * i) * U; ctx.new_path(); ctx.move_to(xx, y - 30 * U + i * 22 * U); ctx.line_to(xx - 90 * U, y - 30 * U + i * 22 * U)
        ink(ctx, 6 * U, 0.6 * (0.5 + 0.5 * math.sin(T * 6 + i)), WHITE)
    ctx.restore()

def sh_inch(ctx, T, lt, k):                  # « …little by little. » : vue de dessus, à plat ventre, il glisse hors du trou par à-coups
    steps = ease(clamp((T - A(81)) / 0.40)) + ease(clamp((T - A(83)) / 0.40))
    ctx.save(); zoom(ctx, W * 0.5, H * 0.45, lerp(1.06, 1.0, ease(k)))
    lake_bg(ctx, T, 0.12, sun=False)
    hx, hy0, hrx, hry = W * 0.15, H * 0.470, W * 0.20, H * 0.075
    ice_hole(ctx, hx, hy0, hrx, hry, T, 885, 0.12)
    s = W * 0.055
    x = hx + 5.2 * s + steps * W * 0.065; y = hy0
    for i in range(int(steps + 0.999)):                                       # traînées d'eau
        ctx.new_path(); ell(ctx, W * 0.36 + i * W * 0.065, y + 4 * U, W * 0.05, H * 0.030); rgba(ctx, (0.40, 0.66, 0.95), 0.35); ctx.fill()
    ctx.new_path(); ell(ctx, x + 1.0 * s, y + 0.55 * s, 6.0 * s, 1.45 * s); rgba(ctx, (0.16, 0.34, 0.66), 0.22); ctx.fill()      # ombre portée
    tr = (T - (A(81) if T < A(83) else A(83)))
    reach = 0.5 + 0.5 * math.cos(math.pi * clamp(tr / 0.4)) if tr >= 0 else 1.0
    P = pose("upright", la=(lerp(140, 172, reach), 178), ra=(lerp(140, 172, reach), 178), ll=(6 + 4 * math.sin(T * 9), 2), rl=(6 - 4 * math.sin(T * 9), 2))
    guy(ctx, x, y, s, T, P, math.pi / 2, "focus", view="back")
    pts = jag(hx, hy0, hrx, hry, 885)                                          # les jambes encore dans l'eau
    ctx.save(); poly(ctx, [(px, py + hry * 0.12) for px, py in pts]); ctx.clip()
    ctx.push_group(); lgrad(ctx, 0, hy0 - hry, 0, hy0 + hry, [(0, HOLE0), (1, HOLE1)]); ctx.paint(); ctx.pop_group_to_source(); ctx.paint_with_alpha(0.55)
    ctx.restore()
    snow(ctx, T, 0.6, 0.05)
    ctx.restore()

def sh_stand(ctx, T, lt, k):                 # « And don't stand up! » : debout, la glace craque sous ses pieds
    ctx.save(); zoom(ctx, W * 0.5, H * 0.45, lerp(1.0, 1.08, ease(k)))
    lake_bg(ctx, T, 0.30)
    ice_hole(ctx, W * 0.16, H * 0.600, W * 0.20, H * 0.036, T, 884)
    s = S_STAND * 1.05; fy = H * 0.615
    kc = ease(clamp((T - A(86) - 0.10) / 0.6))
    cracks(ctx, W * 0.58, fy, W * 0.58, kc, 873, 1.0, kc)
    wob = 4 * U * math.sin(T * 40) * kc
    P = pose("star", la=(44 + 8 * math.sin(T * 9), 62), ra=(40 + 8 * math.sin(T * 8), 60), ll=(9, 4), rl=(9, 4))
    guy(ctx, W * 0.58 + wob, fy - 5.40 * s, s, T, P, 0.0, "shock" if kc > 0.2 else "worry", (0.0, 0.7))
    no_sign(ctx, W * 0.58, fy - 2.60 * s, W * 0.33, clamp((T - A(87)) / 0.45), 0.95)
    snow(ctx, T, 0.7, 0.05)
    ctx.restore()

def roll_body(ctx, x, y, s, T, phi, a=1.0):
    """Le corps allongé (vue de dessus) qui roule : écrasé selon la rotation, de face puis de dos."""
    c = math.cos(phi)
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, 0.45 + 0.55 * abs(c)); ctx.translate(-x, -y)
    P = pose("upright", la=(168, 178), ra=(168, 178), ll=(4, 2), rl=(4, 2))
    guy(ctx, x, y, s, T, P, math.pi / 2, "focus", (0.0, 0.0), view="front" if c >= 0 else "back", a=a)
    ctx.restore()

def sh_roll(ctx, T, lt, k):                  # « Roll away from the hole, to spread your weight. » : vue de dessus
    ctx.save(); zoom(ctx, W * 0.5, H * 0.45, lerp(1.04, 1.0, ease(clamp(lt / 0.6))) if T < A(94) else lerp(1.0, 1.10, ease(clamp((T - A(94)) / 0.6))))
    lake_bg(ctx, T, 0.12, sun=False)
    ice_hole(ctx, W * 0.5, H * 0.285, W * 0.30, H * 0.045, T, 885)
    u = ease(clamp(lt / 1.25))
    phi = u * 2 * math.pi
    y = lerp(H * 0.37, H * 0.545, u)
    s = W * 0.060
    for i in range(4):                                                        # traces de glissade
        yy = lerp(H * 0.35, y, i / 3)
        ctx.new_path(); ell(ctx, W * 0.5, yy, W * 0.26, H * 0.012); rgba(ctx, (0.45, 0.70, 0.96), 0.35 * u); ctx.fill()
    ks = ease(clamp((T - A(94)) / 0.45))
    if ks > 0:                                                                # le poids réparti sur toute la longueur du corps
        glow(ctx, W * 0.5, y, W * 0.42, OKG, 0.35 * ks)
        ctx.new_path(); ell(ctx, W * 0.5, y + 10 * U, W * 0.40 * (0.5 + 0.5 * ks), H * 0.028); rgba(ctx, OKG, 0.45 * ks); ctx.fill()
    roll_body(ctx, W * 0.5, y, s, T, phi)
    if ks > 0:
        for i in range(6):
            xx = W * (0.25 + 0.10 * i); yy = y - H * 0.075 + 8 * U * math.sin(T * 6 + i)
            ctx.new_path(); ctx.move_to(xx, yy - 34 * U); ctx.line_to(xx, yy); ink(ctx, 10 * U, ks, OKG)
            ctx.new_path(); ctx.move_to(xx - 16 * U, yy - 12 * U); ctx.line_to(xx, yy + 4 * U); ctx.line_to(xx + 16 * U, yy - 12 * U); ink(ctx, 10 * U, ks, OKG)
    elif u < 1:
        for sd in (-1, 1):                                                    # flèches courbes de roulade
            ctx.new_path(); ctx.arc(W * (0.5 + sd * 0.38), y, W * 0.07, math.pi * (0.6 if sd > 0 else -0.4), math.pi * (1.5 if sd > 0 else 0.5))
            ink(ctx, 10 * U, 0.85 * ease(clamp(lt / 0.3)), WARM)
    snow(ctx, T, 0.6, 0.05)
    ctx.restore()

def sh_spread(ctx, T, lt, k):                # « …to spread your weight. » (schéma simplifié) : debout = tout sur 2 pieds ; allongé = réparti
    _TAG[0] = SIMPL
    lake_bg(ctx, T, 0.20, sun=False)
    ka = ease(clamp(lt / 0.30)); kb = ease(clamp((lt - 0.25) / 0.30))
    rrect(ctx, W * 0.06, H * 0.245, W * 0.40, H * 0.40, 40 * U); rgba(ctx, (0.04, 0.06, 0.18), 0.35 * ka); ctx.fill()
    rrect(ctx, W * 0.54, H * 0.245, W * 0.40, H * 0.40, 40 * U); rgba(ctx, (0.04, 0.06, 0.18), 0.35 * kb); ctx.fill()
    s1 = W * 0.032; fy = H * 0.575
    if ka > 0:
        guy(ctx, W * 0.26, fy - 5.40 * s1, s1, T, pose("relax", la=(18, 10), ra=(18, 10), ll=(5, 2), rl=(5, 2)), 0.0, "worry", (0.0, 0.5), a=ka)
        ctx.new_path(); ell(ctx, W * 0.26, fy + 4 * U, W * 0.05, H * 0.008); rgba(ctx, DANGER, 0.85 * ka); ctx.fill()
        cracks(ctx, W * 0.26, fy + 4 * U, W * 0.17, ka, 871, ka, 1.0)
        ctx.new_path(); ctx.move_to(W * 0.26, H * 0.29); ctx.line_to(W * 0.26, H * 0.34); ink(ctx, 20 * U, ka, DANGER)
        ctx.new_path(); ctx.move_to(W * 0.21, H * 0.33); ctx.line_to(W * 0.26, H * 0.36); ctx.line_to(W * 0.31, H * 0.33); ink(ctx, 20 * U, ka, DANGER)
    if kb > 0:
        s2 = W * 0.034
        guy(ctx, W * 0.74, fy - 1.3 * s2, s2, T, pose("upright", la=(168, 178), ra=(168, 178), ll=(4, 2), rl=(4, 2)), math.pi / 2, "calm", (0.0, 0.0), a=kb)
        ctx.new_path(); ell(ctx, W * 0.74, fy + 2 * U, W * 0.17, H * 0.012); rgba(ctx, OKG, 0.70 * kb); ctx.fill()
        for i in range(5):
            xx = W * (0.62 + 0.06 * i)
            ctx.new_path(); ctx.move_to(xx, H * 0.47); ctx.line_to(xx, H * 0.50); ink(ctx, 9 * U, kb, OKG)
            ctx.new_path(); ctx.move_to(xx - 14 * U, H * 0.49); ctx.line_to(xx, H * 0.505); ctx.line_to(xx + 14 * U, H * 0.49); ink(ctx, 9 * U, kb, OKG)
    snow(ctx, T, 0.5, 0.05)

def prof_bg(ctx, T):
    lake_bg(ctx, T, 0.32)
    x0, y0, w, h = W * 0.36, H * 0.565, W * 0.42, H * 0.060          # trou rectangulaire découpé pour l'expérience
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + w, y0); ctx.line_to(x0 + w + W * 0.04, y0 + h); ctx.line_to(x0 - W * 0.04, y0 + h); ctx.close_path()
    rgba(ctx, ICE_EDGE, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(x0, y0 + h * 0.25); ctx.line_to(x0 + w, y0 + h * 0.25); ctx.line_to(x0 + w + W * 0.04, y0 + h); ctx.line_to(x0 - W * 0.04, y0 + h); ctx.close_path()
    lgrad(ctx, 0, y0, 0, y0 + h, [(0, HOLE0), (1, HOLE1)]); ctx.fill()
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + w, y0); ctx.line_to(x0 + w + W * 0.04, y0 + h); ctx.line_to(x0 - W * 0.04, y0 + h); ctx.close_path()
    ink(ctx, 4 * U, 0.95, WHITE)
    return x0, y0, w, h

def sh_prof(ctx, T, lt, k):                  # « A scientist nicknamed Professor Popsicle… » (silhouette, aucun visage)
    ctx.save(); zoom(ctx, W * 0.5, H * 0.45, lerp(1.0, 1.10, ease(k)) if T < A(100) else lerp(1.12, 1.02, ease(clamp((T - A(100)) / 0.6))))
    prof_bg(ctx, T)
    s = W * 0.060
    guy(ctx, W * 0.26, H * 0.585 - 5.40 * s, s, T, pose("relax", la=(22, 12), ra=(30, 70)), 0.0, sil=True)
    ctx.restore()
    popsicle(ctx, W * 0.74, H * 0.36, W * 0.085, clamp((T - A(100)) / 0.35), T)

def sh_jump(ctx, T, lt, k):                  # « …has jumped into frozen lakes on purpose, » : la silhouette saute dans le trou
    ctx.save(); zoom(ctx, W * 0.52, H * 0.47, lerp(1.0, 1.08, ease(k)))
    x0, y0, w, h = prof_bg(ctx, T)
    s = W * 0.060
    u = clamp(lt / 0.55)
    xj = lerp(W * 0.26, W * 0.57, u); yj = lerp(H * 0.585 - 5.40 * s, y0 + h * 0.5 - 1.0 * s, u) - math.sin(math.pi * u) * H * 0.10
    if u < 1:
        guy(ctx, xj, yj, s, T, pose("cheer"), 0.25 * u, sil=True)
    else:
        ctx.save(); ctx.rectangle(0, 0, W, y0 + h * 0.5); ctx.clip()
        guy(ctx, W * 0.57, y0 + h * 0.5 + 0.9 * s + 0.3 * s * math.sin(T * 2), s, T, pose("star", la=(96, 104), ra=(96, 104)), 0.0, sil=True)
        ctx.restore()
        splash(ctx, W * 0.57, y0 + h * 0.5, W * 0.20, lt - 0.55, 1.0, 886)
    ctx.restore()

def sh_works(ctx, T, lt, k):                 # « …to show it works. » : la silhouette ressort à plat, coche verte
    _TAG[0] = SIMPL
    ctx.save(); zoom(ctx, W * 0.46, H * 0.46, 1.12)
    cut_bg(ctx, T, G0, G1)
    body_cut(ctx, T, 1.0, 0.04 + 0.12 * ease(clamp(lt / 1.0)), sil=True, kick=0.5)
    cut_water_over(ctx, T, G0, G1, 0.45)
    ctx.restore()
    check_mark(ctx, W * 0.20, H * 0.33, W * 0.09, clamp((T - A(112)) / 0.35))

def four_cards(ctx, T, t0s, labels=None, lts=None, y0=0.40, hl=-1):
    cw, ch = W * 0.40, H * 0.15
    for n in range(4):
        cx = W * (0.285 if n % 2 == 0 else 0.715); cy = H * (y0 + (0.0 if n < 2 else 0.18))
        k = ease(clamp((T - t0s[n]) / 0.30)) if t0s[n] is not None else 0.0
        lk = ease(clamp((T - lts[n]) / 0.25)) if (labels and lts and lts[n] is not None) else 0.0
        step_card(ctx, cx, cy, cw, ch, n, k, labels[n] if labels else None, lk, 1.0 if n == hl else 0.0)

def sh_lesson(ctx, T, lt, k):                # « So remember: breathe, turn back, kick, roll. And send this to someone who goes out on the ice. »
    lake_bg(ctx, T, 0.30)
    ctx.rectangle(0, 0, W, H); rgba(ctx, (0.02, 0.05, 0.16), 0.55); ctx.fill()
    glow(ctx, W * 0.5, H * 0.45, W * 0.7, (0.6, 0.9, 1.0), 0.2)
    t0 = A(114) - 0.05
    lts = [A(115), A(116), A(118), A(119)]
    hl = max([i for i, t_ in enumerate(lts) if T >= t_] + [-1])
    four_cards(ctx, T, [t0, t0 + 0.08, t0 + 0.16, t0 + 0.24], WORDS4, lts, y0=0.34, hl=hl if T < A(120) else -1)
    sk = ease(clamp((T - A(121)) / 0.3))
    if sk > 0:
        ctx.save(); ctx.translate(W * 0.50, H * 0.645); ctx.scale(0.6 + 0.4 * sk, 0.6 + 0.4 * sk)
        circle(ctx, 0, 0, W * 0.065, (0.04, 0.05, 0.14), 0.8)
        ctx.new_path(); ctx.move_to(-W * 0.03, W * 0.025); ctx.curve_to(-W * 0.025, -W * 0.01, 0, -W * 0.02, W * 0.02, -W * 0.02)
        ctx.move_to(W * 0.005, -W * 0.045); ctx.line_to(W * 0.035, -W * 0.02); ctx.line_to(W * 0.005, W * 0.005)
        ink(ctx, 9 * U, 1.0, WHITE); ctx.restore()
    snow(ctx, T, 0.5, 0.04)

SHOTS = [
    (0.0, sh_fall), (A(11), sh_rush), (A(15), sh_climb),
    (A(19), sh_cold), (A(25), sh_gasp), (A(28), sh_breathe),
    (A(34), sh_ten), (A(42), sh_weak),
    (A(46), sh_turn), (A(54), sh_held),
    (A(60), sh_wide), (A(68), sh_kick),
    (A(77), sh_pull), (A(81), sh_inch),
    (A(84), sh_stand), (A(88), sh_roll),
    (A(97), sh_prof), (A(103), sh_jump), (A(110), sh_works),
    (A(113), sh_lesson),
]

def draw_shot(ctx, T):
    i = max(j for j, (t0, _) in enumerate(SHOTS) if T >= t0 or j == 0)
    t0, fn = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEND
    lt = max(0.0, T - t0); k = clamp(lt / max(t1 - t0, 0.1))
    fn(ctx, T, lt, k)

# ---------------------------------------------------------------- titres : un seul bloc à la fois, halo doux
def titles(ctx, T):
    def vis(a, b, fin=0.22, fout=0.16):
        kin = 1.0 if a <= 0 else ease(clamp((T - a) / fin))
        return kin * (1 - ease(clamp((T - (b - fout)) / fout))), kin
    def ttl(s, a, b, size=150, col=WHITE, y=P1 + 0.012, maxw=None):
        al, kin = vis(a, b)
        if al > 0: stext(ctx, s, W * 0.5, H * y + (1 - kin) * 24 * U, size * U, col, al, maxw or W * 0.88)
    def ttl2(s1, s2, a, b, z1=130, z2=180, c1=WHITE, c2=WARM):
        al, kin = vis(a, b)
        if al > 0:
            stext(ctx, s1, W * 0.5, H * (P1 - 0.004) + (1 - kin) * 24 * U, z1 * U, c1, al, W * 0.90)
            stext(ctx, s2, W * 0.5, H * (P1 - 0.004) + 0.39 * (z1 + z2) * U + 6 * U + (1 - kin) * 24 * U, z2 * U, c2, al, W * 0.90)
    ttl2("HOW WOULD YOU", "GET OUT?", -1, A(11) - 0.02, 125, 185, WHITE, WARM)
    ttl2("DON'T CLIMB", "OUT YET!", A(11), A(19) - 0.02, 140, 170, WHITE, DANGER)
    ttl("FREEZING WATER", A(19), A(25) - 0.02, 140, ICEC)
    ttl("GASP!", A(25), A(28) - 0.02, 220, WHITE)
    ttl("BREATHE FIRST", A(28), A(34) - 0.02, 150, ICEC)
    ttl2("THEN YOU HAVE", "10 MINUTES", A(34), A(42) - 0.02, 120, 175, WHITE, WARM)
    ttl("ARMS GET WEAK", A(42), A(46) - 0.02, 145, DANGER)
    ttl("TURN AROUND", A(46), A(54) - 0.02, 165, WARM)
    ttl2("THAT ICE", "HELD YOU", A(54), A(60) - 0.02, 140, 175, WHITE, OKG)
    ttl("ARMS WIDE", A(60), A(68) - 0.02, 175, WARM)
    ttl("KICK HARD!", A(68), A(72) - 0.02, 175, ICEC)
    ttl2("UNTIL YOUR BODY", "IS LEVEL", A(72), A(77) - 0.02, 115, 170, WHITE, ICEC)
    ttl("PULL YOURSELF OUT", A(77), A(81) - 0.02, 120, WARM)
    ttl("LITTLE BY LITTLE", A(81), A(84) - 0.02, 135, WHITE)
    ttl("DON'T STAND UP!", A(84), A(88) - 0.02, 140, DANGER)
    ttl("ROLL AWAY", A(88), A(94) - 0.02, 175, WARM)
    ttl2("SPREAD", "YOUR WEIGHT", A(94), A(97) - 0.02, 140, 150, WHITE, OKG)
    ttl("A SCIENTIST", A(97), A(100) - 0.02, 165, WHITE)
    ttl2("PROFESSOR", "POPSICLE", A(100), A(103) - 0.02, 140, 175, WHITE, ICEC)
    ttl2("JUMPED IN", "ON PURPOSE", A(103), A(110) - 0.02, 150, 140, WHITE, WARM)
    ttl("IT WORKS", A(110), A(113) - 0.02, 175, OKG)
    ttl("REMEMBER", A(113), A(115) - 0.02, 165, WHITE)

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = False
    draw_shot(ctx, T)
    scrim(ctx, 0.25, 0.40)
    if _TAG[0]: tag(ctx, _TAG[0], 1.0)
    titles(ctx, T)
    if EC_T0 and T > EC_T0:
        ke = ease(clamp((T - EC_T0) / 0.35))
        g = cairo.RadialGradient(W * 0.5, H * 0.28, 0, W * 0.5, H * 0.28, W * 0.52)
        g.add_color_stop_rgba(0, 0.01, 0.01, 0.05, 0.62 * ke); g.add_color_stop_rgba(0.6, 0.01, 0.01, 0.05, 0.40 * ke); g.add_color_stop_rgba(1, 0.01, 0.01, 0.05, 0)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

SCN = ("hook", "gasp", "ten", "turn", "kick", "pull", "roll", "proof", "lesson")
def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in SCN}
SHORT_SCENES = list(SCN)

# ---------------------------------------------------------------- affiche 9:16 et miniature verticale (= l'image 1 + nos titres)
def _cover(ctx, safe):
    T = T_BREAK + 0.42
    ctx.save()
    if safe: ctx.translate(0, H * 0.06)
    if not safe: ctx.translate(0, -H * 0.03)
    zoom(ctx, W * 0.5, H * FX0 - H * 0.08, 1.42 if not safe else 1.22)
    fall_scene(ctx, T, zoom_on=False)
    ctx.restore()
    y1, y2 = (0.150, 0.222) if not safe else (0.262, 0.332)
    scrim(ctx, 0.32 if not safe else 0.42, 0.55)
    stext(ctx, "HOW WOULD YOU", W * 0.5, H * y1, (135 if not safe else 125) * U, WHITE, 1.0, W * 0.90, halo=1.4)
    stext(ctx, "GET OUT?", W * 0.5, H * y2, (190 if not safe else 170) * U, WARM, 1.0, W * 0.90, halo=1.4)

def cover(ctx):
    """Affiche 9:16 (TikTok, Instagram, Facebook) : l'image 1 (il passe à travers la glace) + « HOW WOULD YOU GET OUT? »."""
    _cover(ctx, False)

def cover_yt(ctx):
    """Miniature YouTube du Short, verticale : titre et personnage resserrés dans le carré central (22–78 % de H)."""
    _cover(ctx, True)

# ---------------------------------------------------------------- bruitages (originaux : moteur + build/rw/sfx/*.wav, sfx87.py)
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
for (t_, fn) in SHOTS[1:]:
    _s("whoosh", t_ - 0.08, 0.10)
_f("crack", 0.0, 0.55); _f("sing", 0.35, 0.25); _f("crack", 0.65, 0.40)
_f("break", T_BREAK, 0.60); _f("splash", T_BREAK + 0.05, 0.55)
_f("slosh", A(11) + 0.05, 0.35); _f("slosh", A(13), 0.30)
_f("break", A(17) - 0.05, 0.35); _f("splash", A(17), 0.35); _f("stamp", A(18) + 0.05, 0.30)
_s("shimmer", A(19) + 0.1, 0.20)
_f("breath", A(25), 0.30)
for i in range(4): _s("tick", A(28) + 0.1 + i * 0.5, 0.35)
_f("breath", A(31) + 0.2, 0.25)
_s("ding", A(34) - 0.12, 0.22)
for i in range(4): _s("tick", A(34) + 0.3 + i * 0.42, 0.40)
_f("slosh", A(43), 0.25)
_f("scrape", A(47), 0.35); _f("slosh", A(47) + 0.2, 0.25)
for i in range(4): _f("pop", A(55) + i * (A(59) - A(55)) / 4, 0.20)
_s("ding", A(59) + 0.1, 0.22)
_f("scrape", A(62), 0.30)
for i in range(6): _f("slosh", A(68) + i * 0.33, 0.30)
_f("scrape", A(78), 0.40); _f("scrape", A(81), 0.35); _f("scrape", A(83), 0.35)
_f("crack", A(86) + 0.15, 0.55); _s("hit", A(87) + 0.05, 0.25)
_f("scrape", A(88), 0.40); _f("scrape", A(89) + 0.3, 0.35)
_s("shimmer", A(94) + 0.05, 0.20)
_s("shimmer", A(100), 0.22); _f("pop", A(100) + 0.05, 0.25)
_f("splash", A(103) + 0.55, 0.55)
_s("ding", A(112) + 0.05, 0.28)
for i, w_ in enumerate((115, 116, 118, 119)): _f("pop", A(w_) + 0.02, 0.28)
_s("ding", A(119) + 0.25, 0.25)
if EC_T0:
    _s("whoosh", EC_T0 - 0.05, 0.14); _f("pop", EC_T0 + 0.36, 0.24); _s("ding", EC_T0 + 0.72, 0.30)
