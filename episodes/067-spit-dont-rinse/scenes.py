exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 067 (Short seul, 9:16, ≈ 34 s) — « You've Been Brushing Wrong 🪥 », en DESSINS MAISON (personnages des ép. 063–066).
# Sujet choisi par Nazik (2026-12-11, 3e proposition « le spectateur, comme la 064 ») ; accroche n° 1 validée après « plus provocateur ».
# Faits (sources dans meta_en.json) : le NHS conseille de cracher sans rincer, car l'eau dilue le fluor concentré laissé par le
# dentifrice et réduit son effet ; même chose pour le bain de bouche (à prendre à un autre moment, ex. après le déjeuner) ;
# l'ADA (American Dental Association) confirme : laisser le fluor ≥ 15 min aide l'émail à résister aux acides ; si l'on rince,
# attendre 15 à 20 min. Nuance : l'effet compte surtout pour les personnes sujettes aux caries (formulation prudente, aucun danger exagéré).
# Voix de secours Kokoro (af_heart) : ElevenLabs épuisé et Runway déconnecté le 2026-12-11 ; mots horodatés = build/words.json
# (faster-whisper ; add_words.py les ajoute à timeline.json). Musique : piste originale dance-pop générée pour l'ép. 064, non publiée.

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
    if a <= 0 or h <= 0.5: return
    s_ = emo(n); k = h / s_.get_height()
    ctx.save(); ctx.translate(x - s_.get_width() * k / 2, y - h / 2); ctx.scale(k, k)
    ctx.set_source_rgba(1, 1, 1, 0.95 * a)
    for i in range(12):
        ang = 2 * math.pi * i / 12; ctx.mask_surface(s_, 5 * math.cos(ang), 5 * math.sin(ang))
    ctx.set_source_surface(s_, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(a)
    ctx.restore()

def title(ctx, s, y, size, col, k, emoji=None, maxw=None):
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

def lab_bg(ctx, T, tint=(0.12, 0.62, 0.66)):
    """Laboratoire : mur turquoise, carrelage, étagère de fioles qui bouillonnent."""
    vgrad(ctx, mix(tint, WHITE, 0.15), mix(tint, (0, 0, 0), 0.45))
    for i in range(12):
        ctx.rectangle(W * i / 11, 0, 3 * U, H); ctx.rectangle(0, H * i / 11, W, 3 * U); rgba(ctx, WHITE, 0.08); ctx.fill()
    ys = H * 0.235
    ctx.rectangle(0, ys, W, 18 * U); rgba(ctx, (0.55, 0.32, 0.25), 1); ctx.fill()
    for i, (fx, col) in enumerate(((0.10, PINK), (0.24, YEL), (0.70, GREEN), (0.84, CORAL), (0.95, CYAN))):
        flask(ctx, W * fx, ys, W * 0.045, col, T, i)

def flask(ctx, x, ybase, r, col, T, i=0):
    ctx.new_path(); ctx.move_to(x - r * 0.35, ybase - r * 2.2); ctx.line_to(x - r * 0.35, ybase - r * 1.3)
    ctx.line_to(x - r, ybase); ctx.line_to(x + r, ybase); ctx.line_to(x + r * 0.35, ybase - r * 1.3); ctx.line_to(x + r * 0.35, ybase - r * 2.2); ctx.close_path()
    rgba(ctx, WHITE, 0.35); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 0.6); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - r * 0.62, ybase - r * 0.8); ctx.line_to(x - r * 0.95, ybase - 3 * U); ctx.line_to(x + r * 0.95, ybase - 3 * U); ctx.line_to(x + r * 0.62, ybase - r * 0.8); ctx.close_path()
    rgba(ctx, col, 0.95); ctx.fill()
    for k in range(3):
        ph = (T * 0.9 + k / 3 + i * 0.21) % 1
        circle(ctx, x + r * 0.25 * math.sin(k * 2 + i), ybase - r * (0.9 + 1.8 * ph), r * 0.12 * (1 - ph * 0.5), col, 0.9 * (1 - ph))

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

def head(ctx, x, y, s, T, expr="smile", look=(0, 0), lid=0.0, hair=HAIR, skin=SKIN, skin_d=SKIN_D, style="bun", goggles=False, tilt=0.0, masc=0.0, lashes=False):
    """Tête (x, y = centre, s = rayon). expr : smile | happy | joy | focus | flat | shock. style : bun (chignon) | puffs (2 macarons)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    lw = 0.035 * s
    hg = cairo.LinearGradient(0, y - 1.4 * s, 0, y); hg.add_color_stop_rgb(0, *mix(hair, WHITE, 0.18)); hg.add_color_stop_rgb(1, *mix(hair, (0, 0, 0), 0.2))
    if style == "bun":   # chignon (derrière la tête)
        ctx.new_path(); ctx.arc(x + 0.08 * s, y - 1.02 * s, 0.36 * s, 0, 2 * math.pi); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.arc(x + 0.08 * s, y - 1.02 * s, 0.22 * s, 3.6, 5.4); ctx.set_line_width(0.03 * s); rgba(ctx, WHITE, 0.30); ctx.stroke()
        heart_path(ctx, x + 0.40 * s, y - 0.98 * s, 0.11 * s); rgba(ctx, PINK, 1); ctx.fill()   # petite barrette cœur
    elif style == "short":   # cheveux courts : petite mèche relevée sur le dessus
        ctx.new_path(); ctx.move_to(x - 0.20 * s, y - 0.86 * s); ctx.curve_to(x - 0.10 * s, y - 1.30 * s, x + 0.35 * s, y - 1.28 * s, x + 0.42 * s, y - 1.02 * s)
        ctx.curve_to(x + 0.25 * s, y - 1.08 * s, x + 0.10 * s, y - 0.98 * s, x + 0.05 * s, y - 0.84 * s); ctx.close_path(); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    elif style == "long":   # cheveux longs jusqu'aux épaules (la maman)
        ctx.new_path(); ctx.move_to(x - 1.05 * s, y - 0.25 * s)
        ctx.curve_to(x - 1.30 * s, y + 0.55 * s, x - 1.22 * s, y + 1.25 * s, x - 0.88 * s, y + 1.50 * s); ctx.line_to(x + 0.88 * s, y + 1.50 * s)
        ctx.curve_to(x + 1.22 * s, y + 1.25 * s, x + 1.30 * s, y + 0.55 * s, x + 1.05 * s, y - 0.25 * s)
        ctx.curve_to(x + 1.02 * s, y - 1.25 * s, x - 1.02 * s, y - 1.25 * s, x - 1.05 * s, y - 0.25 * s); ctx.close_path()
        ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(x + sgn * 1.02 * s, y + 0.2 * s); ctx.curve_to(x + sgn * 1.12 * s, y + 0.7 * s, x + sgn * 1.05 * s, y + 1.1 * s, x + sgn * 0.90 * s, y + 1.35 * s)
            ctx.set_line_width(0.04 * s); rgba(ctx, WHITE, 0.22); ctx.stroke()
        heart_path(ctx, x + 0.62 * s, y - 0.78 * s, 0.13 * s); rgba(ctx, PINK, 1); ctx.fill_preserve(); ctx.set_line_width(0.025 * s); rgba(ctx, LINE, 0.8); ctx.stroke()
    elif style == "quiff":   # banane de beau gosse (le papa)
        ctx.new_path(); ctx.move_to(x - 0.82 * s, y - 0.50 * s)
        ctx.curve_to(x - 0.80 * s, y - 1.35 * s, x + 0.05 * s, y - 1.62 * s, x + 0.72 * s, y - 1.34 * s)
        ctx.curve_to(x + 1.08 * s, y - 1.18 * s, x + 1.04 * s, y - 0.72 * s, x + 0.86 * s, y - 0.48 * s); ctx.close_path()
        ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(x - 0.40 * s, y - 1.15 * s); ctx.curve_to(x - 0.10 * s, y - 1.42 * s, x + 0.35 * s, y - 1.42 * s, x + 0.62 * s, y - 1.22 * s)
        ctx.set_line_width(0.05 * s); rgba(ctx, WHITE, 0.30); ctx.stroke()
    else:                # deux macarons sur les côtés
        for sgn in (-1, 1):
            ctx.new_path(); ctx.arc(x + sgn * 0.88 * s, y - 0.62 * s, 0.32 * s, 0, 2 * math.pi); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in ((-1, 1) if style != "long" else ()):   # oreilles
        circle(ctx, x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, skin_d, 1)
        ctx.new_path(); ctx.arc(x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, 0, 2 * math.pi); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        circle(ctx, x + sgn * 0.95 * s, y + 0.12 * s, 0.09 * s, mix(skin_d, (1.0, 0.45, 0.45), 0.4), 1)
    face_path(ctx, x, y, s, masc)
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.3 * s, 0.1 * s, x, y, 1.05 * s)
    g.add_color_stop_rgb(0, *mix(skin, WHITE, 0.30)); g.add_color_stop_rgb(0.75, *skin); g.add_color_stop_rgb(1, *skin_d)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    # cheveux : frange
    ctx.new_path(); ctx.move_to(x - 0.99 * s, y - 0.02 * s)
    ctx.curve_to(x - 1.02 * s, y - 0.95 * s, x + 1.02 * s, y - 0.95 * s, x + 0.99 * s, y - 0.02 * s)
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
        eye(ctx, ex, ey, s, mode, T, look, lid, skin)
        if expr == "shock": a0, dy_ = 0.25, -0.30
        elif expr == "focus": a0, dy_ = 0.38, -0.16
        elif expr == "flat": a0, dy_ = 0.0, -0.17
        elif expr == "joy": a0, dy_ = -0.15, -0.30
        else: a0, dy_ = 0.10, -0.22
        bx_, by_ = ex, ey + (dy_ - 0.20) * s
        ctx.save(); ctx.translate(bx_, by_); ctx.rotate(sgn * a0)
        bw_ = 0.12 + 0.07 * masc
        ctx.new_path(); ctx.move_to(-bw_ * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s * (1 - 0.6 * min(masc, 1)), 0.04 * s, -0.04 * s * (1 - 0.6 * min(masc, 1)), bw_ * s, 0.02 * s)
        ctx.set_line_width((0.05 + 0.08 * masc) * s); rgba(ctx, hair, 1); ctx.stroke(); ctx.restore()
        if lashes and mode == "open": draw_lashes(ctx, ex, ey, s, sgn)
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.46 * s, 0.15 * s, 0.085 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.75 if expr == "joy" else 0.50); ctx.fill()
    # nez
    ctx.new_path(); ctx.arc(x, y + 0.36 * s, 0.06 * s, 0.1 * math.pi, 0.9 * math.pi); ctx.set_line_width(0.035 * s); rgba(ctx, skin_d, 1); ctx.stroke()
    # bouche
    my = y + 0.58 * s
    if expr == "shock":
        ctx.new_path(); ell(ctx, x, my + 0.04 * s, 0.15 * s, 0.19 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    elif expr in ("happy", "joy"):
        wq = 0.30 if expr == "joy" else 0.20; dq = 0.40 if expr == "joy" else 0.24
        ctx.new_path(); ctx.move_to(x - wq * s, my - 0.05 * s); ctx.curve_to(x - wq * 0.7 * s, my + dq * s, x + wq * 0.7 * s, my + dq * s, x + wq * s, my - 0.05 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        if expr == "joy":
            ctx.save(); ctx.new_path(); ctx.move_to(x - wq * s, my - 0.05 * s); ctx.curve_to(x - wq * 0.7 * s, my + dq * s, x + wq * 0.7 * s, my + dq * s, x + wq * s, my - 0.05 * s); ctx.close_path(); ctx.clip()
            ctx.rectangle(x - wq * s, my - 0.06 * s, 2 * wq * s, 0.07 * s); rgba(ctx, WHITE, 1); ctx.fill(); ctx.restore()
        ctx.new_path(); ell(ctx, x, my + (0.22 if expr == "joy" else 0.13) * s, 0.10 * s, 0.06 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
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

HANDS = {}
def kid(ctx, x, y, s, T, expr="smile", arms="tickle", k=0.0, who=1, bottom=None, shake=0.0, look=(0, 0), wig=1.0, coat=False, goggles=False, tgt=None, masc=0.0, lashes=None):
    """Personnage mignon (who=1 : chignon, sweat orange ; who=2 : l'ami, macarons, sweat turquoise)."""
    sk, skd, hr, sh, shd, st = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
                                3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "quiff"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short"),
                                5: (SKIN, SKIN_D, GREYH, SHIRT5, SHIRT5_D, "short"), 6: (SKIN, SKIN_D, HAIR, BLAZ, BLAZ_D, "bun"),
                                7: (SKIN, SKIN_D, HAIR, DRESS, DRESS_D, "long"), 8: (SKIN, SKIN_D, HAIR, GOLDT, GOLDT_D, "puffs"),
                                9: (SKIN3, SKIN3_D, HAIR3, SHIRT4, SHIRT4_D, "short")}[who]
    if lashes is None: lashes = who in (7, 8)
    if coat: sh, shd = COAT, COAT_D
    x += shake * 0.035 * s * math.sin(T * 41); y += shake * 0.025 * s * math.sin(T * 57)
    torso(ctx, x, y, s, sh, shd, bottom, coat)
    if who == 6: office_badge(ctx, x, y, s)
    for sgn in (-1, 1):
        sh_ = (x + sgn * 1.00 * s, y + 1.25 * s)
        if arms == "tickle" or (arms == "feather" and sgn < 0):   # se chatouille les côtes
            hd = (x + sgn * 0.92 * s, y + 1.85 * s + 0.04 * s * math.sin(T * 19 + sgn) * wig); el = (x + sgn * 1.58 * s, y + 2.00 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh)
            tickle_hand(ctx, hd[0], hd[1], 0.20 * s, T, math.pi if sgn > 0 else 0.0, sk, wig, sgn)
        elif arms == "feather":   # main droite qui tient la plume (la plume est dessinée par le plan, devant le visage)
            hd = (x + 1.00 * s, y + 1.30 * s + 0.05 * s * math.sin(T * 14)); el = (x + 1.62 * s, y + 2.05 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS["feather"] = hd
        elif arms == "up":   # bras en l'air (fou rire)
            w_ = 0.10 * s * math.sin(T * 18)
            el = (x + sgn * 1.62 * s, y + 0.95 * s + sgn * w_); hd = (x + sgn * 1.70 * s, y - 0.15 * s - sgn * w_)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
        elif arms == "move" and sgn > 0:   # la main part vers le ventre (k = avancement)
            kk = ease(k)
            hd = (lerp(x + 1.85 * s, x + 0.45 * s, kk), lerp(y + 0.65 * s, y + 1.80 * s, kk)); el = (lerp(x + 1.75 * s, x + 1.50 * s, kk), lerp(y + 1.45 * s, y + 2.05 * s, kk))
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); tickle_hand(ctx, hd[0], hd[1], 0.20 * s, T, lerp(-0.3, math.pi * 0.85, kk), sk, wig)
        elif arms == "other" and sgn > 0:   # chatouille quelqu'un d'autre (main droite vers tgt)
            hd = tgt; el = (x + 1.45 * s, y + 2.05 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); tickle_hand(ctx, hd[0], hd[1], 0.20 * s, T, 0.0, sk, wig)
        elif arms == "reach" and sgn > 0:   # main droite tendue, paume vers le haut (sous le robot)
            hd = (x + 2.00 * s, y + 1.45 * s); el = (x + 1.45 * s, y + 1.85 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh)
            ctx.new_path(); ell(ctx, hd[0], hd[1], 0.26 * s, 0.14 * s); rgba(ctx, LINE, 1); ctx.fill()
            ctx.new_path(); ell(ctx, hd[0], hd[1], 0.23 * s, 0.11 * s); rgba(ctx, sk, 1); ctx.fill()
        elif arms == "reach":               # main gauche sur la manette
            hd = (x - 1.15 * s, y + 2.15 * s); el = (x - 1.55 * s, y + 1.80 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
        elif arms == "flex":   # biceps contractés, poings levés
            el = (x + sgn * 1.75 * s, y + 1.20 * s); hd = (x + sgn * 1.55 * s, y + 0.35 * s + 0.05 * s * math.sin(T * 9))
            limb(ctx, [sh_, el, hd], 0.34 * s, sh)
            circle(ctx, x + sgn * 1.55 * s, y + 1.02 * s, 0.24 * s, LINE, 1); circle(ctx, x + sgn * 1.55 * s, y + 1.02 * s, 0.19 * s, sh, 1)
            hand(ctx, hd[0], hd[1], 0.21 * s, sk)
        elif arms in ("pointR", "pointL") and sgn == (1 if arms == "pointR" else -1):   # bras tendu qui montre l'autre
            hd = (x + sgn * 2.05 * s, y + 0.95 * s + 0.04 * s * math.sin(T * 8)); el = (x + sgn * 1.55 * s, y + 1.25 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
            ctx.new_path(); ctx.move_to(hd[0], hd[1]); ctx.line_to(hd[0] + sgn * 0.32 * s, hd[1] - 0.02 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(0.13 * s + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.13 * s); rgba(ctx, sk, 1); ctx.stroke()
        elif arms in ("brush", "brushcup", "cup", "hold") and sgn > 0:   # ép. 067 : main droite à la bouche (brosse, gobelet) ou qui tient un objet
            if arms in ("brush", "brushcup"):
                hd = (x + 0.66 * s + 0.07 * s * math.sin(T * 24), y + 0.80 * s + 0.025 * s * math.sin(T * 12)); el = (x + 1.70 * s, y + 1.95 * s)
            elif arms == "cup":
                hd = (x + 0.40 * s, y + 0.84 * s); el = (x + 1.45 * s, y + 2.00 * s)
            else:
                hd = (x + 1.35 * s, y + 1.60 * s + 0.03 * s * math.sin(T * 5)); el = (x + 1.65 * s, y + 2.10 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS["R"] = (el, hd, s, sk, sh)
        elif arms == "brushcup":   # ép. 067 : main gauche levée qui tient le gobelet
            hd = (x - 1.55 * s, y + 0.95 * s + 0.03 * s * math.sin(T * 5)); el = (x - 1.80 * s, y + 1.95 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS["L"] = (el, hd, s, sk, sh)
        else:   # bras le long du corps
            el = (x + sgn * 1.38 * s, y + 1.95 * s); hd = (x + sgn * 1.32 * s, y + 2.45 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
    head(ctx, x, y, s, T, expr, look, 0.0, hr, sk, skd, st, goggles, 0.0, masc, lashes)
    if who == 5: glasses(ctx, x, y, s)
    if SUNGL[0]: sunglasses(ctx, x, y, s)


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

# ---------------------------------------------------------------- ép. 065 : couleurs, accessoires
GREYH = (0.86, 0.86, 0.92)
SHIRT5, SHIRT5_D = (0.72, 0.46, 0.98), (0.46, 0.25, 0.78)     # gilet violet (la personne âgée)
BLAZ, BLAZ_D = (0.26, 0.42, 0.92), (0.12, 0.22, 0.62)         # veste de bureau (l'héroïne adulte)
SAND, SAND_D = (1.0, 0.89, 0.62), (0.96, 0.72, 0.40)
GOLDS = (1.0, 0.78, 0.28)
WOOD, WOOD_D = (0.72, 0.44, 0.22), (0.48, 0.26, 0.12)
SUNGL = [False]
PHOTO_COLS = [CYAN, PINK, GREEN, YEL, CORAL, PURPLE, ORANGE]

def glasses(ctx, x, y, s):
    ctx.set_line_width(0.06 * s); rgba(ctx, LINE, 1)
    for sgn in (-1, 1):
        ctx.new_path(); ctx.arc(x + sgn * 0.40 * s, y + 0.12 * s, 0.31 * s, 0, 2 * math.pi); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - 0.10 * s, y + 0.06 * s); ctx.curve_to(x - 0.04 * s, y, x + 0.04 * s, y, x + 0.10 * s, y + 0.06 * s); ctx.stroke()

def sunglasses(ctx, x, y, s):
    for sgn in (-1, 1):
        rrect(ctx, x + sgn * 0.40 * s - 0.30 * s, y - 0.06 * s, 0.60 * s, 0.40 * s, 0.15 * s)
        g = cairo.LinearGradient(0, y - 0.06 * s, 0, y + 0.34 * s); g.add_color_stop_rgb(0, 0.15, 0.10, 0.35); g.add_color_stop_rgb(1, 0.05, 0.02, 0.12)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x + sgn * 0.40 * s - 0.10 * s, y + 0.05 * s, 0.10 * s, 0.05 * s, -0.4); rgba(ctx, WHITE, 0.7); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 0.12 * s, y + 0.02 * s); ctx.line_to(x + 0.12 * s, y + 0.02 * s); ctx.set_line_width(0.06 * s); rgba(ctx, LINE, 1); ctx.stroke()

def office_badge(ctx, x, y, s):
    ctx.set_line_width(0.05 * s); rgba(ctx, CORAL, 1)
    ctx.new_path(); ctx.move_to(x - 0.32 * s, y + 0.86 * s); ctx.line_to(x - 0.02 * s, y + 1.55 * s); ctx.move_to(x + 0.32 * s, y + 0.86 * s); ctx.line_to(x + 0.02 * s, y + 1.55 * s); ctx.stroke()
    rrect(ctx, x - 0.19 * s, y + 1.52 * s, 0.38 * s, 0.46 * s, 0.05 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y + 1.66 * s, 0.07 * s, BLAZ, 1); ctx.rectangle(x - 0.11 * s, y + 1.80 * s, 0.22 * s, 0.03 * s); rgba(ctx, LINE, 0.5); ctx.fill()

def sun(ctx, x, y, r, T, face=True, a=1.0, cool=False):
    glow(ctx, x, y, r * 2.4, YEL, 0.50 * a)
    for i in range(14):
        an = T * 0.5 + i * 2 * math.pi / 14
        ctx.new_path(); ctx.move_to(x + r * 1.05 * math.cos(an - 0.14), y + r * 1.05 * math.sin(an - 0.14))
        ctx.line_to(x + r * (1.55 + 0.08 * math.sin(T * 5 + i)) * math.cos(an), y + r * (1.55 + 0.08 * math.sin(T * 5 + i)) * math.sin(an))
        ctx.line_to(x + r * 1.05 * math.cos(an + 0.14), y + r * 1.05 * math.sin(an + 0.14)); ctx.close_path()
        rgba(ctx, ORANGE if i % 2 else YEL, a); ctx.fill()
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.3 * r, 0.1 * r, x, y, r); g.add_color_stop_rgb(0, 1, 0.98, 0.70); g.add_color_stop_rgb(1, *YEL)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.06 * r); rgba(ctx, ORANGE, a); ctx.stroke()
    if not face: return
    if cool: sunglasses(ctx, x, y - 0.12 * r, 0.80 * r)
    else:
        for sgn in (-1, 1): eye(ctx, x + sgn * 0.33 * r, y - 0.05 * r, 0.85 * r, "open", T, skin=YEL)
    ctx.new_path(); ctx.arc(x, y + 0.30 * r, 0.24 * r, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.07 * r); rgba(ctx, LINE, a); ctx.stroke()
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, x + sgn * 0.58 * r, y + 0.30 * r, 0.14 * r, 0.08 * r); rgba(ctx, CORAL, 0.6 * a); ctx.fill()

def clouds(ctx, T, ys=(0.10, 0.22), a=0.95):
    for i, (fx, fy, sc) in enumerate(((0.12, ys[0], 1.0), (0.55, ys[1], 0.8), (0.95, ys[0] + 0.04, 0.9))):
        x = ((fx + T * 0.015 * (1 + i * 0.3)) % 1.3 - 0.15) * W; y = H * fy; r = 70 * U * sc
        for dx, dy, rr in ((-1.0, 0.2, 0.75), (0, 0, 1.0), (1.0, 0.15, 0.8), (0.5, 0.35, 0.7), (-0.5, 0.35, 0.7)):
            circle(ctx, x + dx * r, y + dy * r, rr * r, WHITE, a)

def beach_bg(ctx, T, hy=0.56):
    g = cairo.LinearGradient(0, 0, 0, H * hy); g.add_color_stop_rgb(0, 0.22, 0.66, 1.0); g.add_color_stop_rgb(1, 0.70, 0.95, 1.0)
    ctx.rectangle(0, 0, W, H * hy); ctx.set_source(g); ctx.fill()
    clouds(ctx, T, (0.30, 0.40), 0.85)
    sy = H * hy; sh = H * 0.075
    g = cairo.LinearGradient(0, sy, 0, sy + sh); g.add_color_stop_rgb(0, 0.10, 0.78, 0.90); g.add_color_stop_rgb(1, 0.05, 0.55, 0.85)
    ctx.rectangle(0, sy, W, sh); ctx.set_source(g); ctx.fill()
    for j in range(3):
        yy = sy + sh * (0.25 + 0.28 * j); ctx.new_path()
        for i in range(0, 41):
            xx = W * i / 40; ctx.line_to(xx, yy + 8 * U * math.sin(xx / (60 * U) + T * 3 + j))
        ctx.set_line_width(6 * U); rgba(ctx, WHITE, 0.55); ctx.stroke()
    g = cairo.LinearGradient(0, sy + sh, 0, H); g.add_color_stop_rgb(0, *SAND); g.add_color_stop_rgb(1, *SAND_D)
    ctx.rectangle(0, sy + sh, W, H - sy - sh); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.move_to(0, sy + sh)
    for i in range(0, 41):
        xx = W * i / 40; ctx.line_to(xx, sy + sh + 10 * U + 10 * U * math.sin(xx / (50 * U) + T * 2))
    ctx.line_to(W, sy + sh); ctx.close_path(); rgba(ctx, WHITE, 0.85); ctx.fill()

def icecream(ctx, x, y, s, T, a=1.0):
    """Cornet de glace (y = haut du cornet, s = largeur du cornet)."""
    ctx.new_path(); ctx.move_to(x - s * 0.5, y); ctx.line_to(x, y + s * 1.25); ctx.line_to(x + s * 0.5, y); ctx.close_path()
    rgba(ctx, (0.95, 0.66, 0.32), a); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, a); ctx.stroke()
    ctx.save(); ctx.new_path(); ctx.move_to(x - s * 0.5, y); ctx.line_to(x, y + s * 1.25); ctx.line_to(x + s * 0.5, y); ctx.close_path(); ctx.clip()
    for i in range(-4, 5):
        ctx.new_path(); ctx.move_to(x + i * s * 0.22, y); ctx.line_to(x + i * s * 0.22 + s * 0.9, y + s * 1.3); ctx.move_to(x + i * s * 0.22, y); ctx.line_to(x + i * s * 0.22 - s * 0.9, y + s * 1.3)
        ctx.set_line_width(4 * U); rgba(ctx, (0.75, 0.45, 0.20), a); ctx.stroke()
    ctx.restore()
    for (dx, dy, col) in ((0, -0.30, PINK), (0.02, -0.78, (0.65, 1.0, 0.80))):
        circle(ctx, x + dx * s, y + dy * s, s * 0.50 + 4 * U, LINE, a); circle(ctx, x + dx * s, y + dy * s, s * 0.50, col, a)
        circle(ctx, x + dx * s - s * 0.18, y + dy * s - s * 0.16, s * 0.12, WHITE, 0.6 * a)
    circle(ctx, x + s * 0.05, y - s * 1.30, s * 0.16 + 4 * U, LINE, a); circle(ctx, x + s * 0.05, y - s * 1.30, s * 0.16, (0.92, 0.10, 0.25), a)
    ph = (T * 0.8) % 1
    ctx.new_path(); ell(ctx, x - s * 0.32, y + s * (0.05 + 0.25 * ph), s * 0.07, s * 0.11); rgba(ctx, PINK, a * (1 - ph)); ctx.fill()

def hourglass(ctx, x, y, s, T, k, a=1.0, rot=0.0):
    """Sablier (centre x, y ; demi-hauteur ≈ 1,2 s) ; k = part du sable tombée."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.translate(-x, -y)
    def glass():
        ctx.new_path(); ctx.move_to(x - 0.52 * s, y - 1.06 * s)
        ctx.curve_to(x - 0.52 * s, y - 0.40 * s, x - 0.07 * s, y - 0.20 * s, x - 0.07 * s, y)
        ctx.curve_to(x - 0.07 * s, y + 0.20 * s, x - 0.52 * s, y + 0.40 * s, x - 0.52 * s, y + 1.06 * s)
        ctx.line_to(x + 0.52 * s, y + 1.06 * s)
        ctx.curve_to(x + 0.52 * s, y + 0.40 * s, x + 0.07 * s, y + 0.20 * s, x + 0.07 * s, y)
        ctx.curve_to(x + 0.07 * s, y - 0.20 * s, x + 0.52 * s, y - 0.40 * s, x + 0.52 * s, y - 1.06 * s); ctx.close_path()
    glow(ctx, x, y, s * 1.6, YEL, 0.25 * a)
    glass(); rgba(ctx, WHITE, 0.45 * a); ctx.fill()
    ctx.save(); glass(); ctx.clip()
    yt = lerp(y - 0.92 * s, y - 0.02 * s, k)
    ctx.rectangle(x - s, yt, 2 * s, y - yt); rgba(ctx, GOLDS, a); ctx.fill()
    yb = lerp(y + 1.06 * s, y + 0.30 * s, k)
    ctx.new_path(); ctx.move_to(x - s, y + 1.1 * s); ctx.line_to(x - s, yb + 0.25 * s); ctx.line_to(x, yb - 0.10 * s); ctx.line_to(x + s, yb + 0.25 * s); ctx.line_to(x + s, y + 1.1 * s); ctx.close_path(); rgba(ctx, GOLDS, a); ctx.fill()
    if k < 0.99:
        ctx.rectangle(x - 0.025 * s, y - 0.05 * s, 0.05 * s, yb - y); rgba(ctx, GOLDS, a); ctx.fill()
        for i in range(4):
            ph = (T * 2.5 + i / 4) % 1; circle(ctx, x + 0.01 * s * math.sin(i * 3), y + (yb - y) * ph, 0.03 * s, (1.0, 0.92, 0.55), a)
    ctx.restore()
    glass(); ctx.set_line_width(9 * U); rgba(ctx, LINE, a); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.30 * s, y - 0.62 * s, 0.07 * s, 0.22 * s, 0.25); rgba(ctx, WHITE, 0.55 * a); ctx.fill()
    for yy in (y - 1.06 * s - 0.16 * s, y + 1.06 * s):
        rrect(ctx, x - 0.78 * s, yy, 1.56 * s, 0.16 * s, 0.06 * s); g = cairo.LinearGradient(0, yy, 0, yy + 0.16 * s); g.add_color_stop_rgb(0, *WOOD); g.add_color_stop_rgb(1, *WOOD_D)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, a); ctx.stroke()
    for sgn in (-1, 1):
        rrect(ctx, x + sgn * 0.66 * s - 0.05 * s, y - 1.06 * s, 0.10 * s, 2.12 * s, 0.04 * s); rgba(ctx, WOOD, a); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, a); ctx.stroke()
    ctx.restore()

def calendar(ctx, x, y, w, month, day=None, col=CORAL, rot=0.0, a=1.0, wings=0.0, T=0.0, emoji=None):
    """Page de calendrier (centre x, y ; largeur w) ; wings > 0 : petites ailes qui battent ; emoji : à la place du numéro."""
    if a <= 0: return
    h = w * 1.05
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    if wings > 0:
        for sgn in (-1, 1):
            fl = 0.55 * math.sin(T * 24)
            ctx.save(); ctx.translate(sgn * w * 0.45, -h * 0.10); ctx.rotate(sgn * (-0.45 + fl))
            for j in range(3):
                ctx.new_path(); ell(ctx, sgn * w * (0.22 + 0.08 * j), -w * 0.04 * j, w * (0.30 - 0.04 * j), w * 0.11, sgn * (-0.25 - 0.18 * j))
                rgba(ctx, WHITE, a); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, a); ctx.stroke()
            ctx.restore()
    rrect(ctx, -w / 2 + 10 * U, -h / 2 + 14 * U, w, h, w * 0.08); rgba(ctx, (0, 0, 0), 0.25 * a); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, w * 0.08); rgba(ctx, LINE, a); ctx.set_line_width(10 * U); ctx.stroke_preserve(); rgba(ctx, WHITE, a); ctx.fill()
    ctx.save(); rrect(ctx, -w / 2, -h / 2, w, h, w * 0.08); ctx.clip(); ctx.rectangle(-w / 2, -h / 2, w, h * 0.28); rgba(ctx, col, a); ctx.fill(); ctx.restore()
    text(ctx, month, 0, -h / 2 + h * 0.14, w * 0.17, WHITE, a)
    if emoji: draw_emoji(ctx, emoji, 0, h * 0.13, w * 0.46, a)
    elif day is not None: text(ctx, str(day), 0, h * 0.12, w * 0.44, LINE, a)
    for sgn in (-1, 1):
        rrect(ctx, sgn * w * 0.26 - w * 0.035, -h / 2 - w * 0.07, w * 0.07, w * 0.15, w * 0.03); rgba(ctx, (0.30, 0.32, 0.40), a); ctx.fill()
    ctx.restore()

def alarm_clock(ctx, x, y, r, T, speed=1.0, a=1.0, col=CORAL):
    for sgn in (-1, 1):   # cloches + pieds
        ctx.new_path(); ctx.arc(x + sgn * 0.62 * r, y - 0.80 * r, 0.32 * r, math.pi, 2 * math.pi); ctx.close_path(); rgba(ctx, col, a); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, a); ctx.stroke()
        ctx.new_path(); ctx.move_to(x + sgn * 0.55 * r, y + 0.80 * r); ctx.line_to(x + sgn * 0.78 * r, y + 1.12 * r); ctx.set_line_width(0.12 * r); rgba(ctx, LINE, a); ctx.stroke()
    circle(ctx, x, y, r * 1.08, LINE, a); circle(ctx, x, y, r, col, a); circle(ctx, x, y, r * 0.84, WHITE, a)
    for i in range(12):
        an = i * math.pi / 6; r0 = r * (0.68 if i % 3 == 0 else 0.74)
        ctx.new_path(); ctx.move_to(x + r0 * math.cos(an), y + r0 * math.sin(an)); ctx.line_to(x + r * 0.80 * math.cos(an), y + r * 0.80 * math.sin(an))
        ctx.set_line_width((10 if i % 3 == 0 else 5) * U); rgba(ctx, LINE, a); ctx.stroke()
    for (ang, L, w_) in ((T * speed * 0.35, 0.42, 0.10), (T * speed * 4.0, 0.62, 0.06)):
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + L * r * math.sin(ang), y - L * r * math.cos(ang)); ctx.set_line_width(w_ * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, a); ctx.stroke()
    circle(ctx, x, y, 0.07 * r, CORAL, a)

def brain_char(ctx, x, y, s, T, mood="smile", look=(0, 0), arms=None, a=1.0):
    """Cerveau mignon aux grands yeux. mood : smile | happy | joy | shock | bored. arms : None | 'hold' | 'up'."""
    y += 0.04 * s * math.sin(T * 4)
    lobes = []
    for i in range(11):
        an = i * 2 * math.pi / 11 + 0.2
        lobes.append((x + 0.92 * s * math.cos(an), y + 0.66 * s * math.sin(an), 0.36 * s * (1 + 0.08 * math.sin(i * 2.3))))
    for sgn in (-1, 1):   # petits pieds
        ctx.new_path(); ell(ctx, x + sgn * 0.42 * s, y + 0.98 * s, 0.22 * s, 0.12 * s); rgba(ctx, BRAIN_D, a); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, a); ctx.stroke()
    if arms:
        for sgn in (-1, 1):
            sh_ = (x + sgn * 0.95 * s, y + 0.25 * s)
            hd = (x + sgn * 1.30 * s, y + 0.55 * s) if arms == "hold" else (x + sgn * 1.45 * s, y - 0.60 * s + 0.08 * s * math.sin(T * 14 + sgn))
            limb(ctx, [sh_, hd], 0.14 * s, BRAIN_D); circle(ctx, hd[0], hd[1], 0.14 * s, LINE, a); circle(ctx, hd[0], hd[1], 0.11 * s, BRAIN, a)
    for (lx, ly, lr) in lobes: circle(ctx, lx, ly, lr + 0.045 * s, LINE, a)
    ctx.new_path(); ell(ctx, x, y, 0.98 * s, 0.74 * s); rgba(ctx, LINE, a); ctx.fill()
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.4 * s, 0.1 * s, x, y, 1.3 * s); g.add_color_stop_rgb(0, *mix(BRAIN, WHITE, 0.35)); g.add_color_stop_rgb(1, *BRAIN)
    for (lx, ly, lr) in lobes: ctx.new_path(); ctx.arc(lx, ly, lr, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, x, y, 0.98 * s, 0.74 * s); ctx.set_source(g); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(0.045 * s); rgba(ctx, BRAIN_D, a)
    for (px, py, an) in ((-0.62, -0.55, 0.3), (0.55, -0.62, -0.4), (-0.95, 0.05, 1.2), (0.95, 0.10, -1.2), (-0.30, -0.80, 0.0), (0.25, -0.85, 0.2)):
        ctx.new_path(); ctx.arc(x + px * s, y + py * s, 0.16 * s, an + 0.4, an + 2.6); ctx.stroke()
    ctx.new_path(); ctx.move_to(x, y - 1.0 * s); ctx.curve_to(x + 0.08 * s, y - 0.75 * s, x - 0.08 * s, y - 0.55 * s, x, y - 0.40 * s); ctx.stroke()
    lid = 0.45 if mood == "bored" else 0.0
    mode = {"joy": "joy", "shock": "shock"}.get(mood, "open")
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.33 * s, y + 0.02 * s, 0.90 * s, mode, T, look, lid, skin=BRAIN)
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.36 * s, 0.13 * s, 0.07 * s); rgba(ctx, (1.0, 0.35, 0.50), 0.6 * a); ctx.fill()
    my = y + 0.46 * s
    if mood == "shock":
        ctx.new_path(); ell(ctx, x, my, 0.11 * s, 0.14 * s); rgba(ctx, (0.45, 0.08, 0.12), a); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, a); ctx.stroke()
    elif mood in ("happy", "joy"):
        ctx.new_path(); ctx.move_to(x - 0.18 * s, my - 0.05 * s); ctx.curve_to(x - 0.12 * s, my + 0.22 * s, x + 0.12 * s, my + 0.22 * s, x + 0.18 * s, my - 0.05 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), a); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, a); ctx.stroke()
        ctx.new_path(); ell(ctx, x, my + 0.09 * s, 0.07 * s, 0.04 * s); rgba(ctx, (1.0, 0.50, 0.60), a); ctx.fill()
    elif mood == "bored":
        ctx.new_path(); ctx.move_to(x - 0.12 * s, my); ctx.line_to(x + 0.12 * s, my); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, a); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.08 * s, 0.13 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, a); ctx.stroke()

def polaroid(ctx, x, y, w, emoji, rot=0.0, a=1.0, grey=False, col=None):
    """Photo souvenir (cadre blanc, image colorée + émoji)."""
    if a <= 0: return
    h = w * 1.18
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rrect(ctx, -w / 2 + 8 * U, -h / 2 + 12 * U, w, h, 10 * U); rgba(ctx, (0, 0, 0), 0.25 * a); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 10 * U); rgba(ctx, LINE, a); ctx.set_line_width(7 * U); ctx.stroke_preserve(); rgba(ctx, WHITE, a); ctx.fill()
    pw = w * 0.84; ph_ = pw
    c = (0.62, 0.64, 0.70) if grey else (col or CYAN)
    ctx.rectangle(-pw / 2, -h / 2 + w * 0.08, pw, ph_)
    g = cairo.LinearGradient(0, -h / 2, 0, -h / 2 + ph_); g.add_color_stop_rgb(0, *mix(c, WHITE, 0.35)); g.add_color_stop_rgb(1, *c); ctx.set_source(g); ctx.fill()
    if grey:
        draw_emoji(ctx, emoji, 0, -h / 2 + w * 0.08 + ph_ / 2, pw * 0.62, 0.30 * a)
    else:
        draw_emoji(ctx, emoji, 0, -h / 2 + w * 0.08 + ph_ / 2, pw * 0.66, a)
    ctx.restore()

def album(ctx, x, y, w, thick, col, T, label="MEMORIES", a=1.0, emoji="photo", tabs=True):
    """Album photo posé à plat, vu de face : couverture + tranche des pages (épaisseur thick, en unités de W)."""
    if a <= 0: return
    h = w * 0.70; t = W * thick
    x0, y0 = x - w / 2, y - h / 2
    rrect(ctx, x0 + 14 * U, y0 + 20 * U, w, h + t + 24 * U, 18 * U); rgba(ctx, (0, 0, 0), 0.25 * a); ctx.fill()
    rrect(ctx, x0, y0 + t + 10 * U, w, h + 12 * U, 18 * U); rgba(ctx, mix(col, (0, 0, 0), 0.35), a); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, a); ctx.stroke()
    ctx.rectangle(x0 + 14 * U, y0 + h - 4 * U, w - 28 * U, t + 14 * U); rgba(ctx, (0.99, 0.97, 0.92), a); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, a); ctx.stroke()
    n = max(1, int(t / (9 * U)))
    for i in range(n):
        yy = y0 + h + 4 * U + (t + 4 * U) * (i + 0.5) / n
        ctx.new_path(); ctx.move_to(x0 + 18 * U, yy); ctx.line_to(x0 + w - 18 * U, yy); ctx.set_line_width(2.5 * U); rgba(ctx, (0.70, 0.66, 0.60), a); ctx.stroke()
    if tabs and t > 40 * U:
        for i in range(min(9, n // 2)):
            yy = y0 + h + 6 * U + (t - 6 * U) * (i + 0.5) / min(9, n // 2); xx = x0 + w * (0.15 + 0.08 * ((i * 7) % 9))
            rrect(ctx, xx, yy - 6 * U, 70 * U, 12 * U, 4 * U); rgba(ctx, PHOTO_COLS[i % len(PHOTO_COLS)], a); ctx.fill()
    rrect(ctx, x0, y0, w, h, 18 * U)
    g = cairo.LinearGradient(x0, y0, x0 + w, y0 + h); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.25)); g.add_color_stop_rgb(1, *col); ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(8 * U); rgba(ctx, LINE, a); ctx.stroke()
    ctx.rectangle(x0 + w * 0.06, y0, w * 0.05, h); rgba(ctx, (0, 0, 0), 0.18 * a); ctx.fill()
    polaroid(ctx, x + w * 0.05, y - h * 0.08, w * 0.30, emoji, -0.06, a, col=WHITE)
    if label: text(ctx, label, x + w * 0.05, y + h * 0.34, w * 0.085, WHITE, a)

def snowflakes(ctx, T, n=40, seed=7, a=1.0):
    r_ = _rnd.Random(seed)
    for i in range(n):
        fx, sp, sz, ph = r_.random(), r_.uniform(0.05, 0.12), r_.uniform(0.6, 1.5), r_.random() * 6.28
        yy = ((r_.random() + T * sp) % 1.1 - 0.05) * H; xx = W * fx + 30 * U * math.sin(T * 1.5 + ph)
        star_path(ctx, xx, yy, 16 * U * sz, 6, 0.45, T + ph); rgba(ctx, WHITE, 0.9 * a); ctx.fill()

def snowman(ctx, x, y, s, T):
    for (dy, r) in ((0.0, 0.62), (-0.95, 0.46), (-1.65, 0.34)):
        circle(ctx, x, y + dy * s, r * s + 6 * U, LINE, 1); circle(ctx, x, y + dy * s, r * s, WHITE, 1)
    for sgn in (-1, 1): circle(ctx, x + sgn * 0.12 * s, y - 1.72 * s, 0.05 * s, LINE, 1)
    ctx.new_path(); ctx.move_to(x, y - 1.64 * s); ctx.line_to(x + 0.30 * s, y - 1.60 * s); ctx.line_to(x, y - 1.56 * s); ctx.close_path(); rgba(ctx, ORANGE, 1); ctx.fill()
    for j in range(3): circle(ctx, x, y - (0.75 + 0.22 * j) * s, 0.04 * s, LINE, 1)
    ctx.rectangle(x - 0.36 * s, y - 1.38 * s, 0.72 * s, 0.10 * s); rgba(ctx, CORAL, 1); ctx.fill()

def bike(ctx, x, y, s, T, col=CORAL):
    """Vélo (x, y = moyeu du pédalier ; s = rayon des roues)."""
    rw, fw = (x - 1.55 * s, y), (x + 1.55 * s, y)
    for (cx_, cy_) in (rw, fw):
        circle(ctx, cx_, cy_, s * 1.0, LINE, 1); circle(ctx, cx_, cy_, s * 0.86, (0.92, 0.95, 1.0), 1)
        for i in range(6):
            an = -T * 9 + i * math.pi / 3
            ctx.new_path(); ctx.move_to(cx_, cy_); ctx.line_to(cx_ + 0.84 * s * math.cos(an), cy_ + 0.84 * s * math.sin(an)); ctx.set_line_width(3 * U); rgba(ctx, (0.55, 0.58, 0.65), 1); ctx.stroke()
        circle(ctx, cx_, cy_, 0.10 * s, LINE, 1)
    seat = (x - 0.45 * s, y - 1.25 * s); bar = (x + 1.10 * s, y - 1.45 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for w_, c_ in ((0.20 * s + 8 * U, LINE), (0.20 * s, col)):
        ctx.new_path(); ctx.move_to(*rw); ctx.line_to(x, y); ctx.line_to(seat[0], seat[1] + 0.15 * s); ctx.line_to(*rw)
        ctx.move_to(x, y); ctx.line_to(x + 1.0 * s, y - 1.15 * s); ctx.line_to(seat[0] + 0.05 * s, seat[1] + 0.25 * s)
        ctx.move_to(*fw); ctx.line_to(*bar)
        ctx.set_line_width(w_); rgba(ctx, c_, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, seat[0], seat[1], 0.36 * s, 0.11 * s); rgba(ctx, LINE, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(bar[0] - 0.25 * s, bar[1] - 0.05 * s); ctx.line_to(bar[0] + 0.20 * s, bar[1] - 0.15 * s); ctx.set_line_width(0.16 * s); rgba(ctx, LINE, 1); ctx.stroke()
    return seat, bar

def school(ctx, x, y, s, T):
    """École (x, y = bas de la façade ; s = demi-largeur)."""
    ctx.new_path(); ctx.move_to(x - 1.15 * s, y - 1.25 * s); ctx.line_to(x, y - 1.95 * s); ctx.line_to(x + 1.15 * s, y - 1.25 * s); ctx.close_path()
    rgba(ctx, (0.90, 0.20, 0.30), 1); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 1.0 * s, y - 1.30 * s, 2.0 * s, 1.30 * s, 10 * U); g = cairo.LinearGradient(0, y - 1.3 * s, 0, y); g.add_color_stop_rgb(0, 1.0, 0.86, 0.45); g.add_color_stop_rgb(1, 1.0, 0.70, 0.30)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y - 1.50 * s, 0.20 * s, WHITE, 1); ctx.new_path(); ctx.arc(x, y - 1.50 * s, 0.20 * s, 0, 2 * math.pi); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for ang, L in ((T * 0.5, 0.10), (T * 3, 0.15)):
        ctx.new_path(); ctx.move_to(x, y - 1.50 * s); ctx.line_to(x + L * s * math.sin(ang), y - 1.50 * s - L * s * math.cos(ang)); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for fx in (-0.68, -0.30, 0.30, 0.68):
        rrect(ctx, x + fx * s - 0.13 * s, y - 1.08 * s, 0.26 * s, 0.30 * s, 6 * U); rgba(ctx, (0.55, 0.88, 1.0), 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.18 * s, y - 0.52 * s, 0.36 * s, 0.52 * s, 0.16 * s); rgba(ctx, (0.30, 0.55, 0.95), 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x + 0.85 * s, y - 1.30 * s); ctx.line_to(x + 0.85 * s, y - 2.05 * s); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x + 0.85 * s, y - 2.05 * s)
    for i in range(9): ctx.line_to(x + 0.85 * s + i * 0.05 * s, y - 2.05 * s + 0.03 * s * math.sin(T * 8 + i))
    ctx.line_to(x + 1.25 * s, y - 1.80 * s); ctx.line_to(x + 0.85 * s, y - 1.80 * s); ctx.close_path(); rgba(ctx, GREEN, 1); ctx.fill()

def bus(ctx, x, y, s, T, a=1.0, face=True):
    """Bus jaune (x, y = centre de la caisse ; s = demi-hauteur). L'héroïne adulte, blasée, à la fenêtre."""
    rrect(ctx, x - 2.2 * s, y - 1.0 * s, 4.4 * s, 2.0 * s, 0.30 * s); g = cairo.LinearGradient(0, y - s, 0, y + s); g.add_color_stop_rgb(0, 1.0, 0.86, 0.20); g.add_color_stop_rgb(1, 1.0, 0.66, 0.05)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, a); ctx.stroke()
    for i in range(4):
        wx = x - 1.95 * s + i * 0.95 * s
        rrect(ctx, wx, y - 0.80 * s, 0.75 * s, 0.75 * s, 0.10 * s); rgba(ctx, (0.62, 0.90, 1.0), a); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, a); ctx.stroke()
        if face and i == 1:
            ctx.save(); rrect(ctx, wx, y - 0.80 * s, 0.75 * s, 0.75 * s, 0.10 * s); ctx.clip()
            head(ctx, wx + 0.375 * s, y - 0.33 * s, 0.30 * s, T, "flat", (0.6, 0), 0.0, HAIR, SKIN, SKIN_D, "bun"); ctx.restore()
    ctx.rectangle(x - 2.2 * s, y + 0.20 * s, 4.4 * s, 0.14 * s); rgba(ctx, LINE, 0.85 * a); ctx.fill()
    for fx in (-1.35, 1.35):
        circle(ctx, x + fx * s, y + 1.0 * s, 0.42 * s, LINE, a); circle(ctx, x + fx * s, y + 1.0 * s, 0.20 * s, (0.75, 0.78, 0.85), a)
    circle(ctx, x + 2.08 * s, y + 0.55 * s, 0.10 * s, WHITE, a)

def desk_scene(ctx, x, y, s, T, expr="flat"):
    """L'héroïne adulte à son bureau (x, y = centre de la tête)."""
    kid(ctx, x, y, s, T, expr, "down", who=6, bottom=y + 3.0 * s)
    dy = y + 2.15 * s
    rrect(ctx, x - 2.6 * s, dy, 5.2 * s, 0.30 * s, 0.06 * s); rgba(ctx, WOOD, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.rectangle(x - 2.4 * s, dy + 0.30 * s, 0.25 * s, H); ctx.rectangle(x + 2.15 * s, dy + 0.30 * s, 0.25 * s, H); rgba(ctx, WOOD_D, 1); ctx.fill()
    mx, my_ = x - 1.30 * s, dy - 0.85 * s   # écran (de dos par rapport à elle : face à nous)
    rrect(ctx, mx - 0.85 * s, my_ - 0.60 * s, 1.70 * s, 1.15 * s, 0.10 * s); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, mx - 0.76 * s, my_ - 0.51 * s, 1.52 * s, 0.97 * s, 0.06 * s); rgba(ctx, (0.85, 0.92, 1.0), 1); ctx.fill()
    for j in range(5):
        ctx.rectangle(mx - 0.66 * s, my_ - 0.40 * s + j * 0.17 * s, 1.32 * s * (0.5 + 0.5 * ((j * 3) % 5) / 4), 0.08 * s); rgba(ctx, (0.40, 0.60, 0.95), 1); ctx.fill()
    ctx.rectangle(mx - 0.10 * s, my_ + 0.55 * s, 0.20 * s, 0.30 * s); rgba(ctx, LINE, 1); ctx.fill()
    cx_, cy_ = x + 1.55 * s, dy - 0.30 * s   # tasse de café qui fume
    rrect(ctx, cx_ - 0.28 * s, cy_ - 0.20 * s, 0.56 * s, 0.50 * s, 0.08 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.arc(cx_ + 0.30 * s, cy_ + 0.05 * s, 0.12 * s, -1.3, 1.3); ctx.set_line_width(6 * U); ctx.stroke()
    for i in range(2):
        ph = (T * 0.8 + i * 0.5) % 1
        ctx.new_path(); ctx.move_to(cx_ - 0.08 * s + i * 0.16 * s, cy_ - 0.25 * s)
        ctx.curve_to(cx_ + 0.06 * s + i * 0.16 * s, cy_ - 0.45 * s, cx_ - 0.20 * s + i * 0.16 * s, cy_ - 0.60 * s, cx_ - 0.02 * s + i * 0.16 * s, cy_ - 0.80 * s)
        ctx.set_line_width(6 * U); rgba(ctx, WHITE, 0.8 * (1 - ph)); ctx.stroke()

def loop_arrows(ctx, x, y, r, T, col=WHITE, a=1.0, speed=2.2):
    for j in range(2):
        a0 = T * speed + j * math.pi
        ctx.new_path(); ctx.arc(x, y, r, a0, a0 + 2.3); ctx.set_line_width(r * 0.16 + 8 * U); rgba(ctx, LINE, a); ctx.stroke()
        ctx.new_path(); ctx.arc(x, y, r, a0, a0 + 2.3); ctx.set_line_width(r * 0.16); rgba(ctx, col, a); ctx.stroke()
        an = a0 + 2.3; tx, ty = x + r * math.cos(an), y + r * math.sin(an)
        dx, dy = -math.sin(an), math.cos(an)
        ctx.new_path(); ctx.move_to(tx + dx * r * 0.28, ty + dy * r * 0.28); ctx.line_to(tx + math.cos(an) * r * 0.22, ty + math.sin(an) * r * 0.22); ctx.line_to(tx - math.cos(an) * r * 0.22, ty - math.sin(an) * r * 0.22); ctx.close_path()
        rgba(ctx, col, a); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, a); ctx.stroke()

def burst(ctx, x, y, r, s, col, k, T, rot=0.0):
    """Pastille étoilée « NEW! » qui surgit."""
    if k <= 0: return
    sc_ = ease(clamp(k * 1.5)) * (1 + 0.15 * math.sin(math.pi * clamp(k * 1.5)))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot + 0.08 * math.sin(T * 6)); ctx.scale(sc_, sc_)
    star_path(ctx, 0, 0, r * 1.06, 12, 0.80); rgba(ctx, LINE, 1); ctx.fill()
    star_path(ctx, 0, 0, r, 12, 0.80); rgba(ctx, col, 1); ctx.fill()
    text(ctx, s, 0, 0, r * 0.52, WHITE if col not in (YEL, GREEN, CYAN) else DARK)
    ctx.restore()

def clipboard(ctx, x, y, s, T, k):
    """Questionnaire (x, y = centre ; s = demi-largeur) ; k = progression de la coche sur « FASTER »."""
    rrect(ctx, x - s, y - 1.30 * s, 2 * s, 2.6 * s, 0.10 * s); rgba(ctx, WOOD, 1); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.86 * s, y - 1.12 * s, 1.72 * s, 2.32 * s, 0.05 * s); rgba(ctx, WHITE, 1); ctx.fill()
    rrect(ctx, x - 0.40 * s, y - 1.42 * s, 0.80 * s, 0.32 * s, 0.08 * s); rgba(ctx, (0.75, 0.78, 0.85), 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    text(ctx, "THE LAST", x, y - 0.86 * s, 0.17 * s, LINE); text(ctx, "10 YEARS WENT…", x, y - 0.64 * s, 0.17 * s, LINE)
    for j, lab in enumerate(("SLOW", "NORMAL", "FAST")):
        yy = y - 0.20 * s + j * 0.42 * s
        rrect(ctx, x - 0.70 * s, yy - 0.14 * s, 0.28 * s, 0.28 * s, 0.05 * s); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
        text(ctx, lab, x - 0.30 * s, yy, 0.17 * s, LINE, align="l")
        if j == 2 and k > 0:
            kk = ease(k); ctx.new_path(); ctx.move_to(x - 0.66 * s, yy)
            if kk < 0.4: ctx.line_to(x - 0.66 * s + 0.10 * s * kk / 0.4, yy + 0.12 * s * kk / 0.4)
            else:
                ctx.line_to(x - 0.56 * s, yy + 0.12 * s); ctx.line_to(x - 0.56 * s + 0.30 * s * (kk - 0.4) / 0.6, yy + 0.12 * s - 0.40 * s * (kk - 0.4) / 0.6)
            ctx.set_line_width(0.08 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.10, 0.70, 0.30), 1); ctx.stroke()

def mini_person(ctx, x, y, r, i, T, pop=1.0):
    if pop <= 0: return
    sc_ = ease(clamp(pop * 1.4)) * (1 + 0.2 * math.sin(math.pi * clamp(pop * 1.4)))
    skins = (SKIN, SKIN2, SKIN3); hairs = (HAIR, HAIR2, GREYH, (0.95, 0.70, 0.25), HAIR3); shirts = (CORAL, CYAN, GREEN, PURPLE, YEL, PINK, ORANGE)
    sk = skins[i % 3]; hr = hairs[(i * 7) % 5]; sh = shirts[(i * 5) % 7]
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    ctx.new_path(); ctx.arc(0, r * 1.75, r * 1.05, math.pi, 2 * math.pi); ctx.close_path(); rgba(ctx, sh, 1); ctx.fill_preserve(); ctx.set_line_width(4 * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, 0, 0, r + 4 * U, LINE, 1); circle(ctx, 0, 0, r, sk, 1)
    ctx.new_path(); ctx.arc(0, -r * 0.05, r, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); rgba(ctx, hr, 1); ctx.fill()
    for sgn in (-1, 1): circle(ctx, sgn * r * 0.35, r * 0.15, r * 0.13, LINE, 1)
    ctx.new_path(); ctx.arc(0, r * 0.35, r * 0.22, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(3 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.restore()

def life_pie(ctx, x, y, r, n, T, k, col=CYAN, hi=YEL):
    """La vie en disque, découpée en n années ; la part de l'année en cours sort du disque (k)."""
    glow(ctx, x, y, r * 1.5, hi, 0.25)
    circle(ctx, x + 10 * U, y + 14 * U, r, (0, 0, 0), 0.25)
    circle(ctx, x, y, r + 7 * U, LINE, 1)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.35)); g.add_color_stop_rgb(1, *col)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    a0 = -math.pi / 2; da = 2 * math.pi / n
    for i in range(n):
        an = a0 + i * da
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + r * math.cos(an), y + r * math.sin(an)); ctx.set_line_width((7 if n < 10 else 2.5) * U); rgba(ctx, WHITE, 0.85 if n < 10 else 0.55); ctx.stroke()
    ex = ease(k) * r * 0.35; mid = a0 + da / 2
    ox, oy = x + ex * math.cos(mid), y + ex * math.sin(mid)
    ctx.new_path(); ctx.move_to(ox, oy); ctx.arc(ox, oy, r * (1 + 0.06 * ease(k)), a0, a0 + da); ctx.close_path()
    rgba(ctx, hi, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()

def cake(ctx, x, y, s, T, num):
    """Gâteau d'anniversaire (x, y = bas du gâteau ; s = demi-largeur) avec bougie(s) « num »."""
    rrect(ctx, x - s, y - 0.95 * s, 2 * s, 0.95 * s, 0.12 * s); rgba(ctx, (0.98, 0.80, 0.60), 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - s, y - 0.95 * s + 0.12 * s); ctx.arc(x - s + 0.12 * s, y - 0.95 * s + 0.12 * s, 0.12 * s, math.pi, 1.5 * math.pi); ctx.line_to(x + s - 0.12 * s, y - 0.95 * s)
    ctx.arc(x + s - 0.12 * s, y - 0.95 * s + 0.12 * s, 0.12 * s, 1.5 * math.pi, 2 * math.pi)
    for i in range(8, -1, -1):
        xx = x - s + 2 * s * i / 8; ctx.line_to(xx, y - 0.95 * s + (0.38 if i % 2 else 0.22) * s)
    ctx.close_path(); rgba(ctx, PINK, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(6):
        circle(ctx, x - 0.75 * s + i * 0.30 * s, y - 0.40 * s, 0.05 * s, PHOTO_COLS[i % 7], 1)
    poster_text(ctx, str(num), x, y - 1.45 * s, 0.85 * s, YEL)
    for i, dx in enumerate((-0.35, 0.35) if len(str(num)) > 1 else (0.0,)):
        fx, fy = x + dx * s, y - 2.05 * s
        fl = 1 + 0.15 * math.sin(T * 18 + i)
        ctx.new_path(); ctx.move_to(fx, fy - 0.22 * s * fl); ctx.curve_to(fx + 0.12 * s, fy - 0.05 * s, fx + 0.08 * s, fy + 0.07 * s, fx, fy + 0.07 * s)
        ctx.curve_to(fx - 0.08 * s, fy + 0.07 * s, fx - 0.12 * s, fy - 0.05 * s, fx, fy - 0.22 * s * fl); rgba(ctx, ORANGE, 1); ctx.fill()
        glow(ctx, fx, fy - 0.05 * s, 0.25 * s, YEL, 0.5)

def suitcase(ctx, x, y, s, T, col=CORAL):
    """Valise à roulettes (x, y = centre ; s = demi-largeur) couverte d'autocollants."""
    rrect(ctx, x - 0.35 * s, y - 1.05 * s, 0.70 * s, 0.40 * s, 0.12 * s); ctx.set_line_width(0.10 * s); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - s, y - 0.80 * s, 2 * s, 1.60 * s, 0.18 * s)
    g = cairo.LinearGradient(x - s, 0, x + s, 0); g.add_color_stop_rgb(0, *mix(col, (0, 0, 0), 0.15)); g.add_color_stop_rgb(0.5, *mix(col, WHITE, 0.15)); g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.15))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for fx in (-0.55, 0.0, 0.55):
        ctx.rectangle(x + fx * s - 0.04 * s, y - 0.80 * s, 0.08 * s, 1.60 * s); rgba(ctx, (0, 0, 0), 0.12); ctx.fill()
    for (fx, fy, e_, rot) in ((-0.45, -0.35, "palm", -0.2), (0.45, 0.25, "plane", 0.15), (-0.30, 0.42, "camera", 0.1), (0.42, -0.42, "star", 0.0)):
        circle(ctx, x + fx * s, y + fy * s, 0.26 * s, WHITE, 1); draw_emoji(ctx, e_, x + fx * s, y + fy * s, 0.36 * s)
    for sgn in (-1, 1):
        circle(ctx, x + sgn * 0.70 * s, y + 0.92 * s, 0.13 * s, LINE, 1)

def phone(ctx, x, y, s, T, k=1.0):
    """Téléphone : message « ⏳💨 » envoyé (bulle qui monte)."""
    rrect(ctx, x - 0.55 * s, y - 1.0 * s, 1.10 * s, 2.0 * s, 0.18 * s); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, x - 0.47 * s, y - 0.88 * s, 0.94 * s, 1.76 * s, 0.12 * s); rgba(ctx, (0.92, 0.96, 1.0), 1); ctx.fill()
    by = y + 0.45 * s - 0.55 * s * ease(clamp(k * 1.5))
    rrect(ctx, x - 0.32 * s, by - 0.22 * s, 0.70 * s, 0.44 * s, 0.18 * s); rgba(ctx, (0.20, 0.60, 1.0), 1); ctx.fill()
    draw_emoji(ctx, "hourglass", x - 0.10 * s, by, 0.28 * s); draw_emoji(ctx, "fast", x + 0.18 * s, by, 0.24 * s)
    circle(ctx, x + 0.30 * s, y + 0.70 * s, 0.11 * s, (0.20, 0.60, 1.0), 1)
    ctx.new_path(); ctx.move_to(x + 0.25 * s, y + 0.64 * s); ctx.line_to(x + 0.36 * s, y + 0.70 * s); ctx.line_to(x + 0.25 * s, y + 0.76 * s); ctx.close_path(); rgba(ctx, WHITE, 1); ctx.fill()

def pop(T, t0, dur=0.30): return ease(clamp((T - t0) / dur)) * (1 + 0.12 * math.sin(math.pi * clamp((T - t0) / dur)))

# ---------------------------------------------------------------- plans
_TAG = [False]
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

# ================================================================ ép. 066 : « Sorry Guys, Beauty Goes to Your Sister »
DRESS, DRESS_D = (1.0, 0.42, 0.66), (0.82, 0.18, 0.46)       # robe rose (la maman)
GOLDT, GOLDT_D = (1.0, 0.82, 0.22), (0.95, 0.56, 0.06)       # haut doré (la fille)
FLAGB = (0.0, 0.37, 0.74)

def face_path(ctx, x, y, s, m=0.0):
    """Contour du visage : ovale (m = 0) ou mâchoire de plus en plus carrée (m = masculinité, 0 → 1,6)."""
    ctx.new_path()
    if m <= 0: ell(ctx, x, y, 1.0 * s, 0.94 * s); return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, 0.94 * s); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore()
    _jaw_lower(ctx, x, y, s, m); ctx.close_path()

def _jaw_lower(ctx, x, y, s, m, start=False):
    m1 = min(m, 1.6)
    yb = y + (0.94 + 0.10 * m1) * s; c = max(0.12, 0.42 - 0.16 * m1); wj = 1.0 + 0.04 * m1
    if start: ctx.move_to(x + wj * s, y + 0.30 * s)
    else: ctx.line_to(x + wj * s, y + 0.30 * s)
    ctx.curve_to(x + wj * s, yb - 0.30 * c * s, x + (wj - 0.4 * c) * s, yb, x + (wj - c) * s, yb)
    ctx.line_to(x - (wj - c) * s, yb)
    ctx.curve_to(x - (wj - 0.4 * c) * s, yb, x - wj * s, yb - 0.30 * c * s, x - wj * s, y + 0.30 * s)

def draw_lashes(ctx, ex, ey, s, sgn):
    rx, ry = 0.22 * s * 1.10, 0.27 * s * 1.08
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1)
    for th in (0.45, 0.85, 1.22):
        px_, py_ = ex + sgn * rx * math.sin(th), ey - ry * math.cos(th)
        ctx.new_path(); ctx.move_to(px_, py_); ctx.line_to(px_ + sgn * 0.12 * s * math.sin(th + 0.3), py_ - 0.12 * s * math.cos(th + 0.3)); ctx.stroke()

def beauty_stream(ctx, x0, y0, x1, y1, T, bend=0.0, a=1.0, n=28, miss=0.0, speed=0.9):
    """Flux d'étoiles dorées et roses de (x0, y0) vers (x1, y1) ; miss ≠ 0 : le flux fait un écart au dernier moment et rate la cible."""
    cxp, cyp = (x0 + x1) / 2 + bend, (y0 + y1) / 2 - abs(bend) * 0.3
    for i in range(n):
        u = (T * speed + i / n) % 1
        bx = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cxp + u * u * x1
        by = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cyp + u * u * y1
        if miss: bx += miss * max(0.0, u - 0.55) ** 2 * 5.0; by -= abs(miss) * max(0.0, u - 0.55) ** 2 * 0.9
        r = (13 + 7 * math.sin(i * 1.7 + T * 6)) * U
        al = a * (0.35 + 0.65 * math.sin(math.pi * u))
        star_path(ctx, bx, by, r * 1.9); rgba(ctx, LINE, 0.35 * al); ctx.fill()
        star_path(ctx, bx, by, r * 1.5); rgba(ctx, (YEL, PINK, WHITE)[i % 3], al); ctx.fill()

def frame_box(ctx, x, y, w, h, col, a=1.0):
    rrect(ctx, x - w / 2 - 16 * U, y - h / 2 - 16 * U, w + 32 * U, h + 32 * U, 30 * U); rgba(ctx, LINE, a); ctx.fill()
    rrect(ctx, x - w / 2 - 9 * U, y - h / 2 - 9 * U, w + 18 * U, h + 18 * U, 26 * U); rgba(ctx, col, a); ctx.fill()
    rrect(ctx, x - w / 2 + 9 * U, y - h / 2 + 9 * U, w - 18 * U, h - 18 * U, 18 * U)
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgb(0, 0.86, 0.95, 1.0); g.add_color_stop_rgb(1, 1.0, 1.0, 1.0)
    ctx.set_source(g); ctx.fill()

def portrait(ctx, x, y, w, h, who, T, expr="smile", col=CYAN, masc=0.0, a=1.0, sc=1.0, dx=0.0, sungl=False):
    """Photo encadrée d'un personnage (buste), qui « claque » à l'apparition (sc)."""
    if a <= 0 or sc <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.translate(-x, -y)
    frame_box(ctx, x, y, w, h, col, a)
    ctx.save(); rrect(ctx, x - w / 2 + 9 * U, y - h / 2 + 9 * U, w - 18 * U, h - 18 * U, 18 * U); ctx.clip()
    s = min(w, h * 1.6) * 0.20
    SUNGL[0] = sungl
    kid(ctx, x + dx, y - h * 0.08, s, T, expr, "down", who=who, bottom=y + h / 2, masc=masc)
    SUNGL[0] = False
    ctx.restore(); ctx.restore()

def rating(ctx, x, y, n, size, k=1.0, a=1.0):
    """5 étoiles (n pleines) qui apparaissent l'une après l'autre (k)."""
    for i in range(5):
        kk = ease(clamp(k * 5.5 - i))
        if kk <= 0: continue
        sx = x + (i - 2) * size * 2.35; r = size * (0.5 + 0.5 * kk)
        star_path(ctx, sx, y, r * 1.22); rgba(ctx, LINE, a); ctx.fill()
        star_path(ctx, sx, y, r); rgba(ctx, YEL if i < n else (0.80, 0.84, 0.92), a); ctx.fill()

def fat_arrow(ctx, x0, y0, x1, y1, col, w=26, a=1.0, dashed=False, broken=0.0):
    ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); hl = w * 2.2 * U
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(ang)
    segs = [(0, L - hl)]
    if broken > 0: g0 = (L - hl) * 0.38; segs = [(0, g0), (g0 + (L - hl) * 0.30 * broken, L - hl)]
    for lw, c in ((w * U + 12 * U, LINE), (w * U, col)):
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, c, a)
        ctx.set_dash([w * 1.4 * U, w * 1.1 * U] if dashed else [])
        for (p, q) in segs:
            ctx.new_path(); ctx.move_to(p, 0); ctx.line_to(q, 0); ctx.stroke()
        ctx.set_dash([])
    for gr, c in ((10 * U, LINE), (0, col)):
        ctx.new_path(); ctx.move_to(L + gr * 0.6, 0); ctx.line_to(L - hl - gr, -hl * 0.75 - gr); ctx.line_to(L - hl - gr, hl * 0.75 + gr); ctx.close_path()
        rgba(ctx, c, a); ctx.fill()
    ctx.restore()

def saltire(ctx, x0, y0, w, h):
    ctx.rectangle(x0, y0, w, h); rgba(ctx, FLAGB, 1); ctx.fill()
    ctx.save(); ctx.rectangle(x0, y0, w, h); ctx.clip()
    ctx.set_line_width(h * 0.20); rgba(ctx, WHITE, 1)
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + w, y0 + h); ctx.move_to(x0 + w, y0); ctx.line_to(x0, y0 + h); ctx.stroke()
    ctx.restore()

def flag(ctx, x, y, w, h, T):
    """Drapeau écossais qui flotte au vent, sur son mât."""
    x0, y0 = x - w / 2, y - h / 2
    rrect(ctx, x0 - 34 * U, y0 - 40 * U, 22 * U, h * 2.9, 10 * U); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, x0 - 30 * U, y0 - 36 * U, 14 * U, h * 2.9, 7 * U); rgba(ctx, (0.85, 0.86, 0.92), 1); ctx.fill()
    circle(ctx, x0 - 23 * U, y0 - 44 * U, 20 * U, GOLDS, 1)
    N = 36
    for i in range(N):
        u = i / N; wv = 20 * U * math.sin(T * 5.5 - u * 6.5) * (0.25 + u)
        sh = 0.10 * math.sin(T * 5.5 - u * 6.5 - 0.8)
        ctx.save(); ctx.rectangle(x0 + w * u, y0 + wv - 2 * U, w / N + 1.5, h + 4 * U); ctx.clip(); ctx.translate(0, wv)
        rrect(ctx, x0 - 8 * U, y0 - 8 * U, w + 16 * U, h + 16 * U, 6 * U); rgba(ctx, LINE, 1); ctx.fill()
        saltire(ctx, x0, y0, w, h)
        ctx.rectangle(x0, y0, w, h); rgba(ctx, (1, 1, 1) if sh > 0 else (0, 0, 0), abs(sh)); ctx.fill()
        ctx.restore()

def mini_family(ctx, x, y, w, h, T, girl=True, col=CYAN, rot=0.0, sc=1.0):
    """Photo de famille encadrée (têtes seules) : papa, maman et un enfant."""
    if sc <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc); ctx.translate(-x, -y)
    frame_box(ctx, x, y, w, h, col)
    ctx.save(); rrect(ctx, x - w / 2 + 9 * U, y - h / 2 + 9 * U, w - 18 * U, h - 18 * U, 18 * U); ctx.clip()
    s = h * 0.19
    head(ctx, x - w * 0.24, y - h * 0.08, s, T, "smile", hair=HAIR3, skin=SKIN3, skin_d=SKIN3_D, style="quiff", masc=0.5)
    head(ctx, x + w * 0.24, y - h * 0.08, s * 0.96, T, "happy", hair=HAIR, style="long", lashes=True)
    if girl: head(ctx, x, y + h * 0.20, s * 0.80, T, "joy", hair=HAIR, style="puffs", lashes=True)
    else: head(ctx, x, y + h * 0.20, s * 0.80, T, "smile", hair=HAIR3, skin=SKIN3, skin_d=SKIN3_D, style="short")
    ctx.restore(); ctx.restore()

def gene_ball(ctx, x, y, r, col, rot=0.0):
    circle(ctx, x, y, r * 1.14, LINE, 1); circle(ctx, x, y, r, col, 1)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.set_line_width(r * 0.14); rgba(ctx, WHITE, 0.95)
    for ph in (0, math.pi):
        ctx.new_path()
        for j in range(13):
            v = -0.62 + 1.24 * j / 12; ctx.line_to(r * 0.32 * math.sin(v * 5 + ph), v * r)
        ctx.stroke()
    ctx.restore()
    circle(ctx, x - r * 0.35, y - r * 0.38, r * 0.18, WHITE, 0.75)

def gene_globe(ctx, x, y, r, T):
    """Machine de loterie : une sphère de verre où tournent des boules d'ADN."""
    ctx.new_path(); ctx.move_to(x - r * 0.55, y + r * 1.45); ctx.line_to(x - r * 0.25, y + r * 0.95); ctx.line_to(x + r * 0.25, y + r * 0.95); ctx.line_to(x + r * 0.55, y + r * 1.45); ctx.close_path()
    rgba(ctx, CORAL, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, r * 1.04, LINE, 1)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.add_color_stop_rgba(0, 1, 1, 1, 0.75); g.add_color_stop_rgba(1, 0.75, 0.90, 1.0, 0.55)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for j in range(14):
        sp = 3.2 * (1 + 0.25 * (j % 3)); an = T * sp + j * 2.4; rr = r * (0.18 + 0.58 * ((j * 0.37) % 1))
        gene_ball(ctx, x + rr * math.cos(an), y + rr * math.sin(an) * 0.9, r * 0.17, PHOTO_COLS[j % 7], an)
    ctx.new_path(); ctx.arc(x, y, r * 0.86, 3.5, 4.4); ctx.set_line_width(r * 0.07); rgba(ctx, WHITE, 0.8); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()

def neq(ctx, x, y, s, T, a=1.0):
    """Gros signe « ≠ » néon."""
    for lw, c, al in ((s * 0.34, LINE, 1.0), (s * 0.22, YEL, 1.0)):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(lw); rgba(ctx, c, al * a)
        ctx.new_path(); ctx.move_to(x - s * 0.7, y - s * 0.28); ctx.line_to(x + s * 0.7, y - s * 0.28)
        ctx.move_to(x - s * 0.7, y + s * 0.28); ctx.line_to(x + s * 0.7, y + s * 0.28)
        ctx.move_to(x + s * 0.38, y - s * 0.85); ctx.line_to(x - s * 0.38, y + s * 0.85); ctx.stroke()

def badge_circle(ctx, x, y, r, col, T):
    glow(ctx, x, y, r * 1.7, col, 0.45)
    circle(ctx, x, y, r * 1.06, LINE, 1)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.45)); g.add_color_stop_rgb(1, *col)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

def hearts_up(ctx, x, y, w, T, n=7, a=1.0):
    for i in range(n):
        ph = (T * 0.45 + i / n) % 1
        hx = x + w * ((i * 0.37) % 1 - 0.5) + 14 * U * math.sin(T * 3 + i); hy = y - ph * H * 0.18
        heart_path(ctx, hx, hy, (22 + 10 * (i % 3)) * U); rgba(ctx, (PINK, CORAL, (1, 0.6, 0.8))[i % 3], a * math.sin(math.pi * ph)); ctx.fill()

# ---------------------------------------------------------------- plans


# ================================================================ ép. 067 : « You've Been Brushing Wrong »
BRUSH_C, BRUSH_D = (0.20, 0.78, 1.0), (0.05, 0.45, 0.85)
FLUO, FLUO_D = (0.35, 0.95, 1.0), (0.04, 0.55, 0.85)
ACID, ACID_D = (0.80, 1.0, 0.32), (0.30, 0.68, 0.08)
RED = (0.96, 0.16, 0.22)
CUPC = (1.0, 0.42, 0.50)
MWASH, MWASH_D = (0.10, 0.85, 0.78), (0.02, 0.52, 0.62)

def grip(ctx, key, fore=True):
    """Redessine l'avant-bras et la main par-dessus l'objet tenu (brosse, gobelet…)."""
    if key not in HANDS: return
    el, hd, s, sk, sh = HANDS[key]
    if fore: limb(ctx, [el, hd], 0.32 * s, sh)
    hand(ctx, hd[0], hd[1], 0.19 * s, sk)

def toothbrush(ctx, hx, hy, L, ang, col=BRUSH_C, cold=BRUSH_D, paste=0.0, a=1.0, flip=False):
    """Brosse à dents : tête (poils, dentifrice) en (hx, hy), manche vers l'angle `ang`, longueur L."""
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    if flip: ctx.scale(1, -1)
    t = 0.10 * L; lw = max(4 * U, 0.018 * L)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(-0.20 * L, -0.30 * t); ctx.line_to(0.14 * L, -0.26 * t)
    ctx.curve_to(0.30 * L, -0.26 * t, 0.36 * L, -0.60 * t, 0.50 * L, -0.62 * t); ctx.line_to(0.96 * L, -0.55 * t)
    ctx.arc(0.96 * L, 0, 0.55 * t, -math.pi / 2, math.pi / 2); ctx.line_to(0.50 * L, 0.62 * t)
    ctx.curve_to(0.36 * L, 0.60 * t, 0.30 * L, 0.40 * t, 0.14 * L, 0.40 * t); ctx.line_to(-0.20 * L, 0.40 * t)
    ctx.arc_negative(-0.20 * L, 0.05 * t, 0.35 * t, math.pi / 2, -math.pi / 2); ctx.close_path()
    g = cairo.LinearGradient(0, -0.6 * t, 0, 0.6 * t); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.40)); g.add_color_stop_rgb(0.5, *col); g.add_color_stop_rgb(1, *cold)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, a); ctx.stroke()
    rrect(ctx, 0.56 * L, -0.36 * t, 0.34 * L, 0.20 * t, 0.10 * t); rgba(ctx, WHITE, 0.60 * a); ctx.fill()
    for i in range(7):   # touffes de poils
        bx = -0.20 * L + i * 0.052 * L
        rrect(ctx, bx, -1.30 * t, 0.040 * L, 1.02 * t, 0.012 * L); rgba(ctx, (0.94, 0.99, 1.0) if i % 2 else (0.60, 0.92, 1.0), a); ctx.fill_preserve()
        ctx.set_line_width(lw * 0.6); rgba(ctx, LINE, a); ctx.stroke()
    if paste > 0:   # boudin de dentifrice rayé
        ctx.new_path(); ctx.move_to(-0.21 * L, -1.62 * t)
        for i in range(1, 9): ctx.line_to(-0.21 * L + i * 0.050 * L * paste, -1.62 * t - 0.18 * t * math.sin(i * 1.3))
        ctx.set_line_width(0.66 * t + lw * 1.6); rgba(ctx, LINE, a); ctx.stroke_preserve()
        ctx.set_line_width(0.66 * t); rgba(ctx, WHITE, a); ctx.stroke_preserve()
        ctx.set_line_width(0.18 * t); rgba(ctx, FLUO, a); ctx.stroke()
    ctx.restore()

FOAMB = [(-0.9, 0.0, 0.42), (-0.45, -0.25, 0.50), (0.05, -0.30, 0.55), (0.55, -0.20, 0.48), (0.95, 0.05, 0.40),
         (-0.55, 0.30, 0.45), (0.0, 0.25, 0.52), (0.55, 0.30, 0.44), (1.30, 0.30, 0.24), (-1.25, 0.35, 0.22)]
def foam(ctx, x, y, r, T, a=1.0):
    """Mousse de dentifrice (grappe de bulles qui frémit)."""
    if a <= 0 or r <= 0: return
    pts = [(x + fx * r + 0.05 * r * math.sin(T * 9 + i), y + fy * r + 0.05 * r * math.cos(T * 7 + i), fr * r * (1 + 0.06 * math.sin(T * 11 + i * 2)))
           for i, (fx, fy, fr) in enumerate(FOAMB)]
    ctx.new_path()
    for (px, py, pr) in pts: ctx.new_sub_path(); ctx.arc(px, py, pr, 0, 2 * math.pi)
    ctx.set_line_width(max(4 * U, 0.10 * r)); rgba(ctx, (0.40, 0.66, 0.90), a); ctx.stroke_preserve(); rgba(ctx, WHITE, a); ctx.fill()
    for (px, py, pr) in pts:
        ctx.new_path(); ctx.arc(px - pr * 0.15, py - pr * 0.15, pr * 0.45, math.pi * 1.05, math.pi * 1.55); ctx.set_line_width(max(2 * U, 0.05 * r)); rgba(ctx, (0.62, 0.88, 1.0), a); ctx.stroke()

def cup(ctx, x, y, h, T, rot=0.0, col=CUPC, water=0.0, a=1.0):
    """Gobelet de salle de bains (x, y = centre, h = hauteur), rot = inclinaison."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    tw, bw = 0.40 * h, 0.30 * h
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.move_to(-tw, -h / 2); ctx.line_to(tw, -h / 2); ctx.line_to(bw, h / 2); ctx.line_to(-bw, h / 2); ctx.close_path()
    g = cairo.LinearGradient(-tw, 0, tw, 0); g.add_color_stop_rgb(0, *mix(col, DARK, 0.12)); g.add_color_stop_rgb(0.32, *mix(col, WHITE, 0.35)); g.add_color_stop_rgb(1, *mix(col, DARK, 0.28))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.05 * h); rgba(ctx, LINE, a); ctx.stroke()
    for yy in (-0.14, 0.10):   # bandes décoratives
        w0 = tw + (bw - tw) * (yy + 0.5)
        ctx.rectangle(-w0 * 0.92, yy * h, w0 * 1.84, 0.07 * h); rgba(ctx, WHITE, 0.80 * a); ctx.fill()
    ctx.new_path(); ell(ctx, 0, -h / 2, tw, 0.10 * h); rgba(ctx, mix(col, WHITE, 0.55), a); ctx.fill_preserve(); ctx.set_line_width(0.045 * h); rgba(ctx, LINE, a); ctx.stroke()
    if water > 0:
        ctx.new_path(); ell(ctx, 0, -h / 2 + 0.012 * h, tw * 0.82, 0.07 * h); rgba(ctx, (0.35, 0.78, 1.0), a * water); ctx.fill()
        ctx.new_path(); ell(ctx, -tw * 0.30, -h / 2, tw * 0.22, 0.025 * h); rgba(ctx, WHITE, 0.85 * a * water); ctx.fill()
    ctx.restore()

def ring(ctx, x, y, r, T, a=1.0, col=RED):
    """Cercle rouge qui signale un détail."""
    if a <= 0: return
    rr = r * (1.0 + 0.04 * math.sin(T * 8))
    ctx.new_path(); ctx.arc(x, y, rr, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(a * 1.2)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(30 * U); rgba(ctx, WHITE, 0.95); ctx.stroke_preserve(); ctx.set_line_width(18 * U); rgba(ctx, col, 1); ctx.stroke()

def brusher(ctx, T, x, y, s, expr="happy", cupx=False, foam_a=1.0, who=1, cup_water=1.0):
    """Le personnage qui se brosse les dents (mousse à la bouche) ; cupx = gobelet d'eau dans la main gauche."""
    kid(ctx, x, y, s, T, expr, "brushcup" if cupx else "brush", who=who, bottom=H)
    el, hd, _, _, _ = HANDS["R"]
    toothbrush(ctx, hd[0] - 0.60 * s, hd[1] - 0.20 * s, 1.55 * s, 0.30)
    foam(ctx, x - 0.04 * s + 0.03 * s * math.sin(T * 24), y + 0.68 * s, 0.20 * s, T, foam_a)
    grip(ctx, "R")
    if cupx:
        _, hd, _, _, _ = HANDS["L"]
        cup(ctx, hd[0], hd[1] - 0.24 * s, 0.85 * s, T, 0.0, CUPC, cup_water)
        grip(ctx, "L", fore=False)
        return (hd[0], hd[1] - 0.24 * s)

# ---- la dent (personnage), le fluor, les acides
def tooth_path(ctx, x, y, s):
    ctx.new_path(); ctx.move_to(x - 0.95 * s, y - 0.55 * s)
    ctx.curve_to(x - 1.02 * s, y - 1.18 * s, x - 0.36 * s, y - 1.28 * s, x, y - 0.96 * s)
    ctx.curve_to(x + 0.36 * s, y - 1.28 * s, x + 1.02 * s, y - 1.18 * s, x + 0.95 * s, y - 0.55 * s)
    ctx.curve_to(x + 0.92 * s, y + 0.10 * s, x + 0.82 * s, y + 0.55 * s, x + 0.74 * s, y + 1.22 * s)
    ctx.curve_to(x + 0.68 * s, y + 1.58 * s, x + 0.36 * s, y + 1.58 * s, x + 0.30 * s, y + 1.20 * s)
    ctx.curve_to(x + 0.22 * s, y + 0.78 * s, x - 0.22 * s, y + 0.78 * s, x - 0.30 * s, y + 1.20 * s)
    ctx.curve_to(x - 0.36 * s, y + 1.58 * s, x - 0.68 * s, y + 1.58 * s, x - 0.74 * s, y + 1.22 * s)
    ctx.curve_to(x - 0.82 * s, y + 0.55 * s, x - 0.92 * s, y + 0.10 * s, x - 0.95 * s, y - 0.55 * s)
    ctx.close_path()

def mouth(ctx, x, my, s, expr):
    lw = 0.04 * s
    if expr == "shock":
        ctx.new_path(); ell(ctx, x, my + 0.04 * s, 0.15 * s, 0.19 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    elif expr in ("happy", "joy"):
        wq = 0.30 if expr == "joy" else 0.22; dq = 0.40 if expr == "joy" else 0.28
        ctx.new_path(); ctx.move_to(x - wq * s, my - 0.05 * s); ctx.curve_to(x - wq * 0.7 * s, my + dq * s, x + wq * 0.7 * s, my + dq * s, x + wq * s, my - 0.05 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x, my + (0.22 if expr == "joy" else 0.15) * s, 0.10 * s, 0.06 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    elif expr == "flat":
        ctx.new_path(); ctx.move_to(x - 0.15 * s, my); ctx.line_to(x + 0.15 * s, my); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.08 * s, 0.14 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(0.05 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()

def tooth_char(ctx, x, y, s, T, expr="happy", shield=0.0, film=0.0, look=(0, 0), wet=0.0):
    """Molaire mignonne aux grands yeux ; film = fluor laissé dessus (lueur cyan) ; shield = bulle protectrice."""
    y += 0.035 * s * math.sin(T * 3.0)
    cy_ = y + 0.18 * s
    if shield > 0:   # bulle derrière
        glow(ctx, x, cy_, s * 2.2, FLUO, 0.40 * shield)
        ctx.new_path(); ell(ctx, x, cy_, 1.48 * s, 1.92 * s); rgba(ctx, FLUO, 0.20 * shield); ctx.fill()
    if film > 0: glow(ctx, x, y, s * 1.7, FLUO, 0.45 * film)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    tooth_path(ctx, x, y, s)
    g = cairo.LinearGradient(x - s, y - s, x + s, y + 1.5 * s); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.55, 0.94, 0.97, 1.0); g.add_color_stop_rgb(1, 0.76, 0.85, 0.98)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.065 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.58 * s, y - 0.70 * s, 0.13 * s, 0.24 * s, -0.5); rgba(ctx, WHITE, 0.95); ctx.fill()
    if film > 0:
        tooth_path(ctx, x, y, s); ctx.set_line_width(0.13 * s); rgba(ctx, FLUO, 0.55 * film); ctx.stroke()
        tooth_path(ctx, x, y, s); rgba(ctx, FLUO, 0.10 * film); ctx.fill()
    mode = {"joy": "joy", "shock": "shock"}.get(expr, "open")
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.38 * s, y - 0.22 * s, s * 1.0, mode, T, look, 0.0, (0.94, 0.97, 1.0))
        ctx.new_path(); ell(ctx, x + sgn * 0.64 * s, y + 0.14 * s, 0.14 * s, 0.08 * s); rgba(ctx, (1.0, 0.45, 0.58), 0.65); ctx.fill()
    mouth(ctx, x, y + 0.26 * s, s, expr)
    if expr == "shock":   # goutte de sueur
        dx_, dy_ = x + 0.95 * s, y - 0.75 * s
        ctx.new_path(); ctx.move_to(dx_, dy_ - 0.16 * s); ctx.curve_to(dx_ + 0.11 * s, dy_, dx_ + 0.09 * s, dy_ + 0.11 * s, dx_, dy_ + 0.11 * s)
        ctx.curve_to(dx_ - 0.09 * s, dy_ + 0.11 * s, dx_ - 0.11 * s, dy_, dx_, dy_ - 0.16 * s); rgba(ctx, (0.55, 0.85, 1.0), 0.95); ctx.fill()
    if shield > 0:   # contour lumineux de la bulle, devant
        ctx.new_path(); ell(ctx, x, cy_, 1.48 * s * (0.85 + 0.15 * shield), 1.92 * s * (0.85 + 0.15 * shield))
        ctx.set_line_width(0.10 * s); rgba(ctx, WHITE, 0.55 * shield); ctx.stroke_preserve(); ctx.set_line_width(0.05 * s); rgba(ctx, FLUO, shield); ctx.stroke()
        ctx.new_path(); ctx.arc(x, cy_, 1.30 * s, math.pi * 1.12, math.pi * 1.42); ctx.set_line_width(0.07 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, WHITE, 0.75 * shield); ctx.stroke()

def f_dot(ctx, x, y, r, a=1.0):
    """Particule de fluor « F » (schéma simplifié)."""
    if a <= 0 or r <= 0: return
    glow(ctx, x, y, r * 2.4, FLUO, 0.55 * a)
    circle(ctx, x, y, r * 1.14, LINE, a); circle(ctx, x, y, r, FLUO, a)
    circle(ctx, x - r * 0.35, y - r * 0.35, r * 0.22, WHITE, 0.8 * a)
    text(ctx, "F", x, y, r * 1.15, DARK, a)

def f_hero(ctx, x, y, r, T):
    """Le fluor en super-héros : boule cyan à cape, biceps contractés, emblème « F »."""
    y += 0.05 * r * math.sin(T * 4)
    glow(ctx, x, y, r * 2.6, FLUO, 0.55)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    w1, w2 = 0.10 * r * math.sin(T * 7), 0.10 * r * math.sin(T * 7 + 1.3)
    ctx.new_path(); ctx.move_to(x - 0.70 * r, y - 0.40 * r)
    ctx.curve_to(x - 1.35 * r, y + 0.55 * r, x - 1.30 * r, y + 1.30 * r, x - 1.15 * r + w1, y + 1.62 * r)
    ctx.curve_to(x - 0.40 * r, y + 1.45 * r + w2, x + 0.40 * r, y + 1.70 * r - w2, x + 1.15 * r + w2, y + 1.62 * r)
    ctx.curve_to(x + 1.30 * r, y + 1.30 * r, x + 1.35 * r, y + 0.55 * r, x + 0.70 * r, y - 0.40 * r); ctx.close_path()
    g = cairo.LinearGradient(x - r, 0, x + r, 0); g.add_color_stop_rgb(0, 0.86, 0.10, 0.30); g.add_color_stop_rgb(0.5, *CORAL); g.add_color_stop_rgb(1, 0.86, 0.10, 0.30)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.05 * r); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in (-1, 1):   # bras « muscles »
        fx = x + sgn * 1.38 * r; fy = y - 0.45 * r + 0.06 * r * math.sin(T * 6 + sgn)
        limb(ctx, [(x + sgn * 0.80 * r, y + 0.30 * r), (x + sgn * 1.55 * r, y + 0.25 * r), (fx, fy)], 0.30 * r, FLUO_D)
        circle(ctx, x + sgn * 1.42 * r, y + 0.02 * r, 0.22 * r, LINE, 1); circle(ctx, x + sgn * 1.42 * r, y + 0.02 * r, 0.17 * r, FLUO, 1)
        circle(ctx, fx, fy, 0.24 * r, LINE, 1); circle(ctx, fx, fy, 0.19 * r, FLUO, 1)
    circle(ctx, x, y, r * 1.06, LINE, 1)
    gb = cairo.RadialGradient(x - 0.35 * r, y - 0.40 * r, 0.1 * r, x, y, r); gb.add_color_stop_rgb(0, *mix(FLUO, WHITE, 0.55)); gb.add_color_stop_rgb(0.6, *FLUO); gb.add_color_stop_rgb(1, *FLUO_D)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(gb); ctx.fill()
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.34 * r, y - 0.30 * r, r * 0.95, "open", T, (0, 0), 0.0, FLUO)
        ctx.save(); ctx.translate(x + sgn * 0.34 * r, y - 0.62 * r); ctx.rotate(sgn * 0.30)
        ctx.new_path(); ctx.move_to(-0.15 * r, 0); ctx.line_to(0.15 * r, 0); ctx.set_line_width(0.07 * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke(); ctx.restore()
    mouth(ctx, x, y + 0.06 * r, r, "happy")
    circle(ctx, x, y + 0.62 * r, 0.25 * r, LINE, 1); circle(ctx, x, y + 0.62 * r, 0.21 * r, YEL, 1)
    text(ctx, "F", x, y + 0.62 * r, 0.30 * r, DARK)

def acid(ctx, x, y, r, T, ph=0.0, a=1.0):
    """Goutte d'acide verte et fâchée (schéma simplifié)."""
    if a <= 0: return
    ctx.new_path(); n = 18
    for i in range(n + 1):
        th = 2 * math.pi * i / n
        rr = r * (1 + 0.09 * math.sin(5 * th + T * 7 + ph))
        (ctx.move_to if i == 0 else ctx.line_to)(x + rr * math.cos(th), y + rr * math.sin(th))
    ctx.close_path()
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.3 * r, 0.1 * r, x, y, r * 1.1); g.add_color_stop_rgb(0, *mix(ACID, WHITE, 0.4)); g.add_color_stop_rgb(0.6, *ACID); g.add_color_stop_rgb(1, *ACID_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.09 * r); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, a); ctx.stroke()
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, x + sgn * 0.32 * r, y - 0.06 * r, 0.20 * r, 0.22 * r); rgba(ctx, WHITE, a); ctx.fill_preserve(); ctx.set_line_width(0.05 * r); rgba(ctx, LINE, a); ctx.stroke()
        circle(ctx, x + sgn * 0.26 * r, y - 0.02 * r, 0.09 * r, LINE, a)
        ctx.new_path(); ctx.move_to(x + sgn * 0.58 * r, y - 0.42 * r); ctx.line_to(x + sgn * 0.12 * r, y - 0.24 * r); ctx.set_line_width(0.10 * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, a); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y + 0.52 * r, 0.22 * r, 1.15 * math.pi, 1.85 * math.pi); ctx.set_line_width(0.08 * r); rgba(ctx, LINE, a); ctx.stroke()

ACIDS = [(-2.55, 0.0), (-1.95, 0.45), (-0.60, 0.20), (-0.15, 0.70), (0.55, 0.35), (2.70, 0.85), (3.40, 0.60)]
def acid_attack(ctx, x, cy_, s, T, a=1.0):
    """Les acides foncent sur la dent et rebondissent sur la bulle de fluor (étoile « BONK »)."""
    for i, (ang, ph0) in enumerate(ACIDS):
        ph = (T * 0.75 + ph0) % 1.0
        c, sn = math.cos(ang), math.sin(ang)
        rh = 1.0 / math.sqrt((c / (1.48 * s)) ** 2 + (sn / (1.92 * s)) ** 2) + 0.30 * s
        far = rh + W * 0.50
        d = lerp(far, rh, ease(ph / 0.5)) if ph < 0.5 else lerp(rh, far, ((ph - 0.5) / 0.5) ** 0.8)
        px, py = x + d * c, cy_ + d * sn
        acid(ctx, px, py, 0.30 * s, T, i * 1.7, a)
        if 0.46 < ph < 0.66:
            kb = (ph - 0.46) / 0.20
            star_path(ctx, x + (rh - 0.15 * s) * c, cy_ + (rh - 0.15 * s) * sn, 0.30 * s * (0.6 + 0.6 * kb), 8, 0.5, T * 3)
            rgba(ctx, YEL, a * (1 - kb)); ctx.fill()

# ---- tube de dentifrice, lavabo, bain de bouche, minuteur, dentiste
def tube(ctx, x, y, s, T, rot=0.0):
    """Tube de dentifrice générique (aucune marque) ; s = demi-longueur ; bouchon ouvert, embout vers +x."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    L, h = s, 0.40 * s
    sq = 0.03 * h * math.sin(T * 5)
    def body():
        ctx.new_path(); ctx.move_to(-L, -h * 0.80); ctx.line_to(0.55 * L, -h - sq); ctx.curve_to(0.80 * L, -h * 0.98, 0.86 * L, -h * 0.45, 0.88 * L, -h * 0.30)
        ctx.line_to(0.88 * L, h * 0.30); ctx.curve_to(0.86 * L, h * 0.45, 0.80 * L, h * 0.98, 0.55 * L, h + sq); ctx.line_to(-L, h * 0.80); ctx.close_path()
    body()
    g = cairo.LinearGradient(0, -h, 0, h); g.add_color_stop_rgb(0, 0.86, 0.94, 1.0); g.add_color_stop_rgb(0.30, 1, 1, 1); g.add_color_stop_rgb(1, 0.70, 0.80, 0.96)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.save(); body(); ctx.clip()
    ctx.rectangle(-L, -h * 1.1, 0.42 * L, h * 2.2); rgba(ctx, BRUSH_C, 1); ctx.fill()
    ctx.rectangle(-0.58 * L, -h * 1.1, 0.07 * L, h * 2.2); rgba(ctx, CORAL, 1); ctx.fill()
    ctx.rectangle(-L, -h * 0.62, 2 * L, 0.16 * h); rgba(ctx, WHITE, 0.55); ctx.fill()
    ctx.restore()
    rrect(ctx, -1.08 * L, -h * 0.90, 0.12 * L, h * 1.80, 0.02 * L); rgba(ctx, (0.80, 0.88, 1.0), 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for j in range(7):
        yy = -h * 0.78 + j * h * 0.26
        ctx.new_path(); ctx.move_to(-1.06 * L, yy); ctx.line_to(-0.98 * L, yy + h * 0.13); ctx.set_line_width(0.02 * s); rgba(ctx, LINE, 0.6); ctx.stroke()
    text(ctx, "FLUORIDE", 0.02 * L, 0.0, 0.42 * h, BRUSH_D)
    rrect(ctx, 0.86 * L, -0.20 * h, 0.12 * L, 0.40 * h, 0.03 * L); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.restore()

def sink(ctx, x, y, w, T, swirl=0.0, nparts=0, top=True, ry_k=0.30):
    """Lavabo vu de haut (ou de face si ry_k petit) : plan de toilette, vasque, robinet, bonde ; swirl = tourbillon."""
    rx, ry = w / 2, w * ry_k
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if top:   # plan de toilette
        rrect(ctx, x - w * 0.62, y - ry * 1.55, w * 1.24, ry * 3.4, 50 * U)
        g = cairo.LinearGradient(0, y - ry * 1.55, 0, y + ry * 1.9); g.add_color_stop_rgb(0, 0.96, 0.97, 1.0); g.add_color_stop_rgb(1, 0.78, 0.84, 0.96)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
        # robinet chromé
        fx_, fy_ = x, y - ry * 1.18
        rrect(ctx, fx_ - w * 0.05, fy_ - ry * 0.30, w * 0.10, ry * 0.48, w * 0.03)
        gc = cairo.LinearGradient(fx_ - w * 0.05, 0, fx_ + w * 0.05, 0); gc.add_color_stop_rgb(0, 0.62, 0.68, 0.80); gc.add_color_stop_rgb(0.4, 1, 1, 1); gc.add_color_stop_rgb(1, 0.55, 0.60, 0.72)
        ctx.set_source(gc); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, fx_, fy_ + ry * 0.22, w * 0.035, ry * 0.06); rgba(ctx, (0.35, 0.40, 0.50), 1); ctx.fill()
        for sgn in (-1, 1):
            circle(ctx, fx_ + sgn * w * 0.13, fy_, w * 0.035, LINE, 1); circle(ctx, fx_ + sgn * w * 0.13, fy_, w * 0.028, (0.92, 0.95, 1.0) if sgn < 0 else (0.92, 0.95, 1.0), 1)
            circle(ctx, fx_ + sgn * w * 0.13, fy_, w * 0.010, RED if sgn < 0 else BRUSH_C, 1)
    ctx.new_path(); ell(ctx, x, y, rx, ry)
    g = cairo.LinearGradient(0, y - ry, 0, y + ry); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.86, 0.90, 0.98)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()
    bx, by, brx, bry = x, y + ry * 0.07, rx * 0.86, ry * 0.80
    ctx.new_path(); ell(ctx, bx, by, brx, bry)
    gi = cairo.RadialGradient(bx, by + bry * 0.2, 0, bx, by, brx); gi.add_color_stop_rgb(0, 0.98, 0.99, 1.0); gi.add_color_stop_rgb(0.7, 0.88, 0.92, 0.99); gi.add_color_stop_rgb(1, 0.70, 0.76, 0.90)
    ctx.set_source(gi); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 0.6); ctx.stroke()
    if swirl > 0:
        ctx.save(); ctx.new_path(); ell(ctx, bx, by, brx * 0.98, bry * 0.98); ctx.clip()
        ctx.new_path(); ell(ctx, bx, by, brx, bry); rgba(ctx, (0.40, 0.80, 1.0), 0.45 * swirl); ctx.fill()
        for j in range(4):
            ctx.new_path()
            for i in range(41):
                t_ = i / 40; rad = (1 - t_) * brx * 0.95
                an = t_ * 3.6 * math.pi + T * 6.0 + j * math.pi / 2
                (ctx.move_to if i == 0 else ctx.line_to)(bx + rad * math.cos(an), by + rad * (bry / brx) * math.sin(an))
            ctx.set_line_width(14 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, WHITE, 0.75 * swirl); ctx.stroke()
        ctx.restore()
    dr = brx * 0.12
    ctx.new_path(); ell(ctx, bx, by, dr, dr * bry / brx); rgba(ctx, (0.30, 0.34, 0.44), 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for j in range(3):
        ctx.new_path(); ctx.move_to(bx - dr * 0.7, by + (j - 1) * dr * 0.30 * bry / brx); ctx.line_to(bx + dr * 0.7, by + (j - 1) * dr * 0.30 * bry / brx)
        ctx.set_line_width(5 * U); rgba(ctx, (0.75, 0.80, 0.90), 1); ctx.stroke()
    for i in range(nparts):   # les particules de fluor aspirées par la bonde
        ph = (T * 0.55 + i / nparts) % 1.0
        rad = (1 - ph) ** 1.2 * brx * 0.85
        an = ph * 4.5 * math.pi + i * 2.4 + T * 1.5
        f_dot(ctx, bx + rad * math.cos(an), by + rad * (bry / brx) * math.sin(an), w * 0.028 * (1 - 0.65 * ph), 1 - ph ** 4)

def bottle(ctx, x, y, h, T, col=MWASH, cold=MWASH_D):
    """Flacon de bain de bouche générique (aucune marque) ; x, y = centre, h = hauteur."""
    w = 0.46 * h; ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    by0 = y - 0.28 * h
    rrect(ctx, x - w / 2, by0, w, 0.78 * h, 0.12 * h)
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0); g.add_color_stop_rgb(0, *cold); g.add_color_stop_rgb(0.35, *mix(col, WHITE, 0.30)); g.add_color_stop_rgb(1, *cold)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.03 * h); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.12 * h, y - 0.40 * h, 0.24 * h, 0.14 * h, 0.03 * h); rgba(ctx, mix(col, WHITE, 0.4), 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.17 * h, y - 0.52 * h, 0.34 * h, 0.14 * h, 0.04 * h); rgba(ctx, WHITE, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    for j in range(5):
        xx = x - 0.12 * h + j * 0.06 * h
        ctx.new_path(); ctx.move_to(xx, y - 0.50 * h); ctx.line_to(xx, y - 0.40 * h); ctx.set_line_width(0.012 * h); rgba(ctx, (0.70, 0.75, 0.85), 1); ctx.stroke()
    rrect(ctx, x - 0.17 * h, y - 0.02 * h, 0.34 * h, 0.34 * h, 0.05 * h); rgba(ctx, WHITE, 0.95); ctx.fill()
    tooth_path(ctx, x, y + 0.13 * h, 0.085 * h); rgba(ctx, col, 1); ctx.fill_preserve(); ctx.set_line_width(0.012 * h); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - w / 2 + 0.05 * h, by0 + 0.06 * h, 0.06 * h, 0.55 * h, 0.03 * h); rgba(ctx, WHITE, 0.45); ctx.fill()
    ctx.new_path(); ctx.move_to(x - w / 2 + 0.03 * h, by0 + 0.10 * h + 0.01 * h * math.sin(T * 4))
    for i in range(1, 11): ctx.line_to(x - w / 2 + 0.03 * h + i * (w - 0.06 * h) / 10, by0 + 0.10 * h + 0.012 * h * math.sin(T * 4 + i * 0.9))
    ctx.set_line_width(0.012 * h); rgba(ctx, WHITE, 0.7); ctx.stroke()

def big_timer(ctx, x, y, r, T, kk):
    """Grand minuteur : le secteur vert avance jusqu'à 20 min, la fenêtre 15–20 min s'allume en jaune."""
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(x + sgn * 0.72 * r, y - 0.80 * r); ctx.rotate(sgn * 0.75)
        rrect(ctx, -0.10 * r, -0.10 * r, 0.20 * r, 0.16 * r, 0.04 * r); rgba(ctx, CORAL, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke(); ctx.restore()
    rrect(ctx, x - 0.12 * r, y - 1.30 * r, 0.24 * r, 0.22 * r, 0.05 * r); rgba(ctx, CORAL, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.06 * r, y - 1.12 * r, 0.12 * r, 0.14 * r, 0.02 * r); rgba(ctx, (0.80, 0.85, 0.95), 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    glow(ctx, x, y, r * 1.6, WHITE, 0.35)
    circle(ctx, x, y, r * 1.08, LINE, 1)
    gr = cairo.RadialGradient(x - 0.3 * r, y - 0.3 * r, 0.1 * r, x, y, r); gr.add_color_stop_rgb(0, *mix(BRUSH_C, WHITE, 0.4)); gr.add_color_stop_rgb(1, *BRUSH_D)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(gr); ctx.fill()
    circle(ctx, x, y, r * 0.86, WHITE, 1)
    a0 = -math.pi / 2; a1 = a0 + clamp(kk) * (2 * math.pi / 3)
    ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, 0.84 * r, a0, a1); ctx.close_path(); rgba(ctx, GREEN, 0.80); ctx.fill()
    win = pk(kk, 0.72, 0.15)
    if win > 0:   # la fenêtre 15–20 min
        ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, 0.84 * r, a0 + math.pi / 2, a0 + 2 * math.pi / 3); ctx.close_path(); rgba(ctx, YEL, 0.95 * win); ctx.fill()
    for i in range(12):
        an = a0 + i * math.pi / 6; r0 = r * (0.70 if i % 3 == 0 else 0.76)
        ctx.new_path(); ctx.move_to(x + r0 * math.cos(an), y + r0 * math.sin(an)); ctx.line_to(x + r * 0.84 * math.cos(an), y + r * 0.84 * math.sin(an))
        ctx.set_line_width((12 if i % 3 == 0 else 6) * U); rgba(ctx, LINE, 1); ctx.stroke()
    for (mn, lab) in ((0, "0"), (15, "15"), (20, "20"), (30, "30"), (45, "45")):
        an = a0 + mn / 60 * 2 * math.pi
        text(ctx, lab, x + 0.62 * r * math.cos(an), y + 0.62 * r * math.sin(an), 0.14 * r, LINE)
    ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + 0.46 * r * math.cos(a1), y + 0.46 * r * math.sin(a1)); ctx.set_line_width(0.06 * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, 0.08 * r, LINE, 1); circle(ctx, x, y, 0.05 * r, CORAL, 1)

def head_mirror(ctx, x, y, s):
    """Miroir frontal du dentiste."""
    ctx.new_path(); ctx.arc(x, y + 0.05 * s, 1.0 * s, math.pi * 1.18, math.pi * 1.82); ctx.set_line_width(0.10 * s); rgba(ctx, LINE, 1); ctx.stroke()
    mx_, my_ = x + 0.05 * s, y - 0.80 * s
    circle(ctx, mx_, my_, 0.30 * s, LINE, 1)
    g = cairo.RadialGradient(mx_ - 0.1 * s, my_ - 0.1 * s, 0.02 * s, mx_, my_, 0.28 * s); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.62, 0.70, 0.84)
    ctx.new_path(); ctx.arc(mx_, my_, 0.26 * s, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    circle(ctx, mx_, my_, 0.06 * s, LINE, 1)

def spit_blobs(ctx, x, y0, y1, s, T, n=3, a=1.0):
    """Mousse crachée qui tombe de la bouche (y0) vers le lavabo (y1)."""
    for i in range(n):
        ph = (T * 1.5 + i / n) % 1.0
        yy = lerp(y0, y1, ph ** 1.6)
        foam(ctx, x + 0.04 * s * math.sin(i * 2.1), yy, 0.10 * s * (1 - 0.3 * ph), T + i, a * (1 - pk(ph, 0.80, 0.20)))

def droplets(ctx, x, y, s, T, n=6, a=1.0):
    for i in range(n):
        ph = (T * 1.8 + i / n) % 1.0
        an = -math.pi * (0.15 + 0.7 * ((i * 0.37) % 1))
        d = ph * s * 1.4
        px, py = x + d * math.cos(an), y + d * math.sin(an) + ph * ph * s * 1.2
        ctx.new_path(); ell(ctx, px, py, 0.06 * s * (1 - ph * 0.5), 0.085 * s * (1 - ph * 0.5)); rgba(ctx, (0.45, 0.82, 1.0), a * (1 - ph)); ctx.fill()

def water_wave(ctx, T, front, top, a=0.55):
    """Vague d'eau qui balaie l'image de gauche à droite (front = abscisse du front)."""
    ctx.new_path(); ctx.move_to(-20, H + 20); ctx.line_to(-20, top)
    n = 30
    for i in range(n + 1):
        xx = -20 + (front + 20) * i / n
        ctx.line_to(xx, top + 28 * U * math.sin(xx / (W * 0.10) + T * 7))
    ctx.curve_to(front + W * 0.14, top - H * 0.03, front + W * 0.16, top + H * 0.10, front + W * 0.02, top + H * 0.14)
    ctx.curve_to(front + W * 0.08, top + H * 0.30, front, top + H * 0.50, front + W * 0.04, H + 20); ctx.close_path()
    g = cairo.LinearGradient(0, top, 0, H); g.add_color_stop_rgba(0, 0.55, 0.88, 1.0, a); g.add_color_stop_rgba(1, 0.10, 0.45, 0.95, a + 0.15)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(14 * U); rgba(ctx, WHITE, 0.85); ctx.stroke()
    for i in range(14):
        bx_ = (i * 0.61 % 1) * front; by_ = top + H * 0.05 + ((i * 0.37 + T * 0.4) % 1) * H * 0.45
        circle(ctx, bx_, by_, (8 + 6 * (i % 3)) * U, WHITE, 0.45)

# ================================================================ plans (calés sur les mots de la voix)
def WTm(word, n=0, d=0.05): return WT(word, n) - d
A_wrong = WTm("wrong"); A_its = WTm("it's"); A_two = WTm("two"); A_sec = WTm("seconds")
B_fl = WTm("fluoride"); B_cav = WTm("cavity"); B_paste = WTm("toothpaste"); B_left = WTm("left"); B_enam = WTm("enamel"); B_acid = WTm("acids"); B_cavs = WTm("cavities")
C_but = WTm("but"); C_rinse = WTm("rinse", 0); C_dil = WTm("dilutes"); C_sends = WTm("sends"); C_drain = WTm("drain")
D_that = WTm("that's"); D_dent = WTm("dentists"); D_spit = WTm("spit", 0); D_rinse = WTm("rinse", 1); D_spit2 = WTm("spit", 1); D_leave = WTm("leave")
E_same = WTm("same"); E_mw = WTm("mouthwash"); E_use = WTm("use"); E_after = WTm("after"); E_want = WTm("want"); E_wait = WTm("wait"); E_fif = WTm("fifteen"); E_min = WTm("minutes")
F_spit = WTm("spit", 2); F_dont = WTm("don't", 1); F_send = WTm("send"); F_rinses = WTm("rinses")
SRC = "Advice: NHS · American Dental Association"
SIMPL = "Simplified illustration"

HX, HY, HS = 0.49, 0.47, 0.20
def sh_hook(ctx, T, lt, k):           # image 1 : on se brosse les dents, fier… le gobelet d'eau attend dans l'autre main
    pbg(ctx, T, "sky", 0.48, 0.42, rays=True)
    x, y, s = W * HX, H * HY, W * HS
    glow(ctx, x, y, W * 0.42, WHITE, 0.30)
    wrong = T >= A_wrong
    cx_, cy_ = brusher(ctx, T, x, y, s, "shock" if wrong else "happy", cupx=True)
    if not wrong: sparkles(ctx, x, y - 0.2 * s, W * 0.40, H * 0.10, T, 5, 0.9, 64)
    else:
        ring(ctx, cx_, cy_, 0.62 * s, T, pk(T, A_wrong, 0.35))
        draw_emoji(ctx, "cross", cx_ + 0.10 * s, cy_ - 0.95 * s, 210 * U * pop(T, A_wrong))

def sh_cup(ctx, T, lt, k):            # « It's the last two seconds » : le gobelet monte à la bouche
    pbg(ctx, T, "peach", 0.5, 0.42, rays=True)
    x, y, s = W * 0.46, H * 0.47, W * 0.18
    kid(ctx, x, y, s, T, "smile", "cup", who=1, bottom=H)
    cx_, cy_ = x + 0.32 * s, y + 0.64 * s
    cup(ctx, cx_, cy_, 0.58 * s, T, -1.75, CUPC)
    grip(ctx, "R")
    droplets(ctx, x - 0.10 * s, y + 0.72 * s, s * 0.6, T, 5, 0.9)
    ka = pk(T, A_its + 0.15, 0.35)
    if ka > 0: fat_arrow(ctx, W * 0.88, H * 0.43, lerp(W * 0.88, cx_ + 0.42 * s, ka), lerp(H * 0.43, cy_ - 0.05 * s, ka), RED, 30)
    draw_emoji(ctx, "stopwatch", W * 0.78, H * 0.335 + 8 * U * math.sin(T * 6), 220 * U * pop(T, A_two))

def sh_tube(ctx, T, lt, k):           # « Fluoride… in your toothpaste » : le dentifrice libère des particules de fluor
    _TAG[0] = SIMPL
    pbg(ctx, T, "mint", 0.5, 0.45, rays=True)
    tx, ty, ts, rot = W * 0.38, H * 0.405, W * 0.27, 0.36
    glow(ctx, W * 0.50, H * 0.48, W * 0.45, WHITE, 0.30)
    bx_, by_ = W * 0.67, H * 0.585
    toothbrush(ctx, bx_, by_, W * 0.58, math.pi, paste=1.0, flip=True)
    nx, ny = tx + 0.97 * ts * math.cos(rot), ty + 0.97 * ts * math.sin(rot)
    ctx.new_path(); ctx.move_to(nx, ny); ctx.curve_to(nx + W * 0.04, ny + H * 0.03, bx_ - W * 0.13, by_ - H * 0.06, bx_ - W * 0.11, by_ - 0.094 * W)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(0.040 * W + 12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    ctx.set_line_width(0.040 * W); rgba(ctx, WHITE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.011 * W); rgba(ctx, FLUO, 1); ctx.stroke()
    tube(ctx, tx, ty, ts, T, rot)
    for i in range(12):   # les « F » qui s'échappent du dentifrice
        ph = (T * 0.42 + i / 12) % 1.0
        px = lerp(W * 0.52, W * 0.80, (i * 0.39) % 1) + 22 * U * math.sin(T * 2 + i)
        py = lerp(by_ - H * 0.06, H * 0.27, ph)
        f_dot(ctx, px, py, (28 + 10 * (i % 3)) * U, min(1.0, ph * 5) * (1 - pk(ph, 0.85, 0.15)))

def sh_hero(ctx, T, lt, k):           # « …is the cavity fighter » : le fluor, super-héros des dents
    _TAG[0] = SIMPL
    pbg(ctx, T, "sun", 0.46, 0.46, rays=True)
    x, y, r = W * 0.46, H * 0.47, W * 0.20
    sparkles(ctx, x, y, W * 0.44, H * 0.14, T, 7, 1.0, 80)
    f_hero(ctx, x, y, r, T)
    for i, (dx, dy) in enumerate(((-0.34, -0.13), (0.36, 0.15))):   # deux acides chassés
        ph = clamp(lt * 0.9)
        acid(ctx, x + dx * W * (1 + ph * 0.5), y + dy * H, W * 0.055, T, i * 2.0, 1.0)

def sh_film(ctx, T, lt, k):           # « Left on your teeth » : les « F » se posent sur la dent et la couvrent d'un film
    _TAG[0] = SIMPL
    pbg(ctx, T, "cyan", 0.46, 0.45, rays=True)
    x, y, s = W * 0.46, H * 0.465, W * 0.23
    film = pk(T, B_left + 0.4, 1.0)
    tooth_char(ctx, x, y, s, T, "happy", 0.0, film, (0, -0.6))
    order = [7, 2, 12, 4, 15, 9, 0, 13, 5, 10, 1, 14, 6, 11, 3, 8]
    for j, i in enumerate(order):   # 16 particules qui se posent tout autour de la couronne, dans le désordre
        an = math.pi * (0.78 + 1.44 * i / 15)
        tx_, ty_ = x + 0.98 * s * math.cos(an), y - 0.10 * s + 1.02 * s * math.sin(an)
        kf = pk(T, B_left + j * 0.05, 0.40)
        sx_ = x + (tx_ - x) * 2.2
        f_dot(ctx, lerp(sx_, tx_, kf), lerp(H * 0.20, ty_, kf), lerp(34, 24, kf) * U, min(1.0, kf * 3) * (1 - 0.30 * film))

def sh_shield(ctx, T, lt, k):         # « …helps your enamel » : une bulle de protection se forme
    _TAG[0] = SIMPL
    pbg(ctx, T, "lav", 0.46, 0.46, rays=True)
    x, y, s = W * 0.46, H * 0.47, W * 0.20
    tooth_char(ctx, x, y, s, T, "joy", pk(T, B_enam, 0.45), 1.0)
    for i in range(6):
        an = T * 1.6 + i * math.pi / 3
        f_dot(ctx, x + 1.55 * s * math.cos(an), y + 0.18 * s + 1.98 * s * math.sin(an), 26 * U, 0.9)

def sh_acid(ctx, T, lt, k):           # « …resist the acids that cause cavities » : les acides rebondissent
    _TAG[0] = SIMPL
    pbg(ctx, T, "pink", 0.46, 0.46, rays=True)
    x, y, s = W * 0.46, H * 0.48, W * 0.18
    tooth_char(ctx, x, y, s, T, "joy", 1.0, 1.0)
    acid_attack(ctx, x, y + 0.18 * s, s, T + 0.30)

def sh_gulp(ctx, T, lt, k):           # « But one big rinse of water » : grosse gorgée d'eau
    pbg(ctx, T, "sky", 0.46, 0.42, rays=True)
    x, y, s = W * 0.46, H * 0.47, W * 0.18
    kid(ctx, x, y, s, T, "flat", "cup", who=1, bottom=H)
    cx_, cy_ = x + 0.32 * s, y + 0.64 * s
    cup(ctx, cx_, cy_, 0.58 * s, T, -1.75 - 0.10 * math.sin(T * 6), CUPC)
    grip(ctx, "R")
    droplets(ctx, x - 0.12 * s, y + 0.70 * s, s * 0.9, T, 8, 1.0)
    for i, (dx, dy, sz) in enumerate(((-1.45, 0.20, 200), (1.55, -0.55, 170))):
        draw_emoji(ctx, "splash", x + dx * s, y + dy * s + 10 * U * math.sin(T * 7 + i), sz * U * pop(T, C_but + 0.15 * i))

def sh_dilute(ctx, T, lt, k):         # « …dilutes it » : l'eau emporte le fluor, la bulle s'éteint
    _TAG[0] = SIMPL
    pbg(ctx, T, "lav", 0.46, 0.46, rays=True)
    x, y, s = W * 0.46, H * 0.47, W * 0.20
    front = lerp(-W * 0.25, W * 1.25, prog(T, C_dil, C_sends - 0.05))
    passed = clamp((front - (x - 1.5 * s)) / (3.0 * s))
    tooth_char(ctx, x, y, s, T, "shock" if passed > 0.2 else "happy", 1 - passed, 1 - passed)
    for i in range(10):
        an = math.pi * (1.06 + 0.88 * i / 9)
        px, py = x + 1.02 * s * math.cos(an), y - 0.12 * s + 1.10 * s * math.sin(an)
        dx = max(0.0, front - px) * 0.9
        f_dot(ctx, px + dx, py + 0.10 * dx * math.sin(i * 1.7), 28 * U, (1 - passed * 0.25) * (1 - clamp(dx / (W * 0.6))))
    water_wave(ctx, T, front, H * 0.27, 0.42)

def sh_drain(ctx, T, lt, k):          # « …and sends it down the drain » : tourbillon dans le lavabo
    _TAG[0] = SIMPL
    pbg(ctx, T, "peach", 0.46, 0.46)
    sink(ctx, W * 0.46, H * 0.50, W * 0.80, T, 1.0, 14)

def dentist(ctx, x, y, s, T, arms="pointR"):
    kid(ctx, x, y, s, T, "happy", arms, who=4, bottom=H, coat=True)
    head_mirror(ctx, x, y, s)

def sh_dentist(ctx, T, lt, k):        # « That's why dentists say » : la dentiste montre une dent en pleine forme
    _TAG[0] = SRC
    pbg(ctx, T, "mint", 0.46, 0.45, rays=True)
    dentist(ctx, W * 0.30, H * 0.485, W * 0.15, T)
    tx, ty, ts = W * 0.755, H * 0.445, W * 0.135
    tooth_char(ctx, tx, ty, ts, T, "joy", 0.0, 0.6)
    sparkles(ctx, tx, ty, W * 0.16, H * 0.08, T, 5, 1.0, 60)

def _panel(ctx, x0, y0, w, h, c0, c1):
    rrect(ctx, x0, y0, w, h, 44 * U)
    g = cairo.LinearGradient(0, y0, 0, y0 + h); g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); ctx.set_source(g); ctx.fill()

def sh_split(ctx, T, lt, k):          # « Spit, don't rinse » : à gauche on crache ✅, à droite on rince ❌
    _TAG[0] = SRC
    pbg(ctx, T, "lav", 0.46, 0.45)
    y0, h_ = H * 0.275, H * 0.43
    for (x0, c0, c1, good) in ((W * 0.04, (0.62, 1.0, 0.70), (0.10, 0.62, 0.36), True), (W * 0.47, (1.0, 0.72, 0.68), (0.88, 0.20, 0.30), False)):
        w_ = W * 0.42; cx_ = x0 + w_ / 2
        ctx.save(); rrect(ctx, x0, y0, w_, h_, 44 * U); ctx.clip()
        _panel(ctx, x0, y0, w_, h_, c0, c1)
        s = W * 0.088; hy = y0 + h_ * 0.36
        if good:
            kid(ctx, cx_, hy, s, T, "shock", "down", who=1, bottom=y0 + h_)
            sink(ctx, cx_, y0 + h_ * 0.86, w_ * 0.86, T, 0.0, 0, top=False, ry_k=0.16)
            spit_blobs(ctx, cx_, hy + 0.66 * s, y0 + h_ * 0.86, s, T)
        else:
            kid(ctx, cx_, hy, s, T, "flat", "cup", who=1, bottom=y0 + h_)
            cup(ctx, cx_ + 0.32 * s, hy + 0.64 * s, 0.58 * s, T, -1.75, CUPC); grip(ctx, "R")
            droplets(ctx, cx_ - 0.10 * s, hy + 0.70 * s, s * 0.8, T, 6)
        ctx.restore()
        rrect(ctx, x0, y0, w_, h_, 44 * U); ctx.set_line_width(12 * U); rgba(ctx, WHITE, 1); ctx.stroke()
        t0 = D_spit if good else D_rinse
        draw_emoji(ctx, "check" if good else "cross", x0 + w_ * 0.80, y0 + h_ * 0.14, 170 * U * pop(T, t0))

def sh_spit(ctx, T, lt, k):           # « Spit out the foam » : on crache la mousse dans le lavabo
    _TAG[0] = SRC
    pbg(ctx, T, "peach", 0.46, 0.42, rays=True)
    x, y, s = W * 0.46, H * 0.39, W * 0.17
    kid(ctx, x, y, s, T, "shock", "down", who=1, bottom=H * 0.78)
    foam(ctx, x, y + 0.70 * s, 0.13 * s, T, 1.0)
    sink(ctx, x, H * 0.655, W * 0.84, T, 0.0, 0, top=False, ry_k=0.17)
    spit_blobs(ctx, x, y + 0.80 * s, H * 0.67, s * 1.6, T, 3)

def sh_leave(ctx, T, lt, k):          # « …and leave the rest » : la dent garde son film de fluor
    _TAG[0] = SIMPL
    pbg(ctx, T, "sun", 0.46, 0.46, rays=True)
    x, y, s = W * 0.46, H * 0.47, W * 0.20
    sparkles(ctx, x, y, W * 0.42, H * 0.14, T, 7, 1.0, 80)
    tooth_char(ctx, x, y, s, T, "joy", 1.0, 1.0)
    for i in range(6):
        an = T * 1.6 + i * math.pi / 3
        f_dot(ctx, x + 1.55 * s * math.cos(an), y + 0.18 * s + 1.98 * s * math.sin(an), 26 * U, 0.9)

def holder(ctx, T, x, y, s, expr, obj, who=1, foam_a=0.0):
    """Personnage qui tient un objet dans la main droite (bain de bouche, sandwich, gobelet)."""
    kid(ctx, x, y, s, T, expr, "hold", who=who, bottom=H)
    if foam_a > 0: foam(ctx, x, y + 0.68 * s, 0.16 * s, T, foam_a)
    _, hd, _, _, _ = HANDS["R"]
    if obj == "bottle": bottle(ctx, hd[0], hd[1] - 0.40 * s, 1.9 * s, T)
    elif obj == "cup": cup(ctx, hd[0], hd[1] - 0.22 * s, 0.85 * s, T, 0.0, CUPC, 1.0)
    elif obj == "sandwich": draw_emoji(ctx, "sandwich", hd[0] + 0.05 * s, hd[1] - 0.30 * s, 1.15 * s)
    grip(ctx, "R", fore=False)
    return hd

def sh_mw_no(ctx, T, lt, k):          # « Same for mouthwash » : pas juste après le brossage ❌
    _TAG[0] = SRC
    pbg(ctx, T, "coral", 0.46, 0.45, rays=True)
    x, y, s = W * 0.38, H * 0.46, W * 0.16
    hd = holder(ctx, T, x, y, s, "smile", "bottle", foam_a=1.0)
    draw_emoji(ctx, "cross", hd[0] + 0.85 * s, hd[1] - 1.55 * s, 200 * U * pop(T, E_mw))

def sh_mw_time(ctx, T, lt, k):        # « …use it at another time » : le temps passe
    _TAG[0] = SRC
    pbg(ctx, T, "sky", 0.40, 0.45, rays=True)
    alarm_clock(ctx, W * 0.36, H * 0.46, W * 0.20, T, 14.0)
    bottle(ctx, W * 0.75, H * 0.51, W * 0.30, T)

def sh_lunch(ctx, T, lt, k):          # « …like after lunch » ✅
    _TAG[0] = SRC
    pbg(ctx, T, "sun", 0.50, 0.45, rays=True)
    x, y, s = W * 0.54, H * 0.465, W * 0.15
    holder(ctx, T, x, y, s, "joy", "sandwich")
    bottle(ctx, W * 0.15, H * 0.52, W * 0.27, T)
    draw_emoji(ctx, "check", W * 0.15, H * 0.37, 170 * U * pop(T, E_after + 0.2))

def sh_want(ctx, T, lt, k):           # « Want to rinse? » : on regarde le gobelet, perplexe
    _TAG[0] = SRC
    pbg(ctx, T, "lav", 0.46, 0.45, rays=True)
    x, y, s = W * 0.42, H * 0.47, W * 0.17
    holder(ctx, T, x, y, s, "focus", "cup")
    draw_emoji(ctx, "thinking", x - 0.15 * s, y - 1.55 * s - 10 * U * abs(math.sin(T * 4)), 170 * U * pop(T, E_want))

def sh_timer(ctx, T, lt, k):          # « Wait fifteen to twenty minutes » : le minuteur tourne jusqu'à 20 min
    _TAG[0] = SRC
    pbg(ctx, T, "mint", 0.46, 0.47, rays=True)
    big_timer(ctx, W * 0.46, H * 0.49, W * 0.30, T, prog(T, E_wait, E_min + 0.25))

def sh_final(ctx, T, lt, k):          # « Spit. Don't rinse. » : retour à l'image 1, cette fois sans rincer
    _TAG[0] = SRC
    pbg(ctx, T, "sky", 0.48, 0.42, rays=True)
    x, y, s = W * HX, H * HY, W * HS
    glow(ctx, x, y, W * 0.42, YEL, 0.35)
    cx_, cy_ = brusher(ctx, T, x, y, s, "joy", cupx=True, cup_water=1.0)
    sparkles(ctx, x, y - 0.2 * s, W * 0.40, H * 0.10, T, 6, 1.0, 66)
    ring(ctx, cx_, cy_, 0.62 * s, T, pk(T, F_dont, 0.35))
    draw_emoji(ctx, "cross", cx_ + 0.10 * s, cy_ - 0.95 * s, 190 * U * pop(T, F_dont))
    draw_emoji(ctx, "check", x + 1.55 * s, y - 0.45 * s, 190 * U * pop(T, F_spit))

SHOTS = [
    (0.0,      _zoomed(sh_hook, (1.00, 1.04), 0.48, 0.47)),     # image 1 : on se brosse les dents, le gobelet attend
    (A_wrong,  _zoomed(sh_hook, (1.13, 1.18), 0.36, 0.50)),     # « wrong » : ❌ sur le gobelet
    (A_its,    sh_cup),
    (A_sec,    _zoomed(sh_cup, (1.16, 1.22), 0.50, 0.50, off=1.0)),
    (B_fl,     sh_tube),
    (B_cav,    sh_hero),
    (B_paste,  _zoomed(sh_tube, (1.14, 1.20), 0.56, 0.50, off=1.0)),
    (B_left,   sh_film),
    (B_enam,   sh_shield),
    (B_acid,   sh_acid),
    (B_cavs,   _zoomed(sh_acid, (1.10, 1.16), 0.46, 0.47, off=1.0)),
    (C_but,    sh_gulp),
    (C_rinse,  _zoomed(sh_gulp, (1.16, 1.22), 0.52, 0.50, off=1.0)),
    (C_dil,    sh_dilute),
    (C_sends,  sh_drain),
    (C_drain,  _zoomed(sh_drain, (1.30, 1.45), 0.46, 0.505, off=1.0)),
    (D_that,   sh_dentist),
    (D_spit,   sh_split),
    (D_spit2,  sh_spit),
    (D_leave,  sh_leave),
    (E_same,   sh_mw_no),
    (E_use,    sh_mw_time),
    (E_after,  sh_lunch),
    (E_want,   sh_want),
    (E_wait,   sh_timer),
    (E_min,    _zoomed(sh_timer, (1.08, 1.14), 0.46, 0.49, off=1.0)),
    (F_spit,   sh_final),
    (F_send,   _zoomed(sh_final, (1.08, 1.12), 0.46, 0.50, off=1.0)),
    (F_rinses, _zoomed(sh_final, (1.14, 1.18), 0.40, 0.52, off=2.0)),
]
def draw_shot(ctx, T):
    i = max(j for j, (t0, _) in enumerate(SHOTS) if T >= t0 or j == 0)
    t0, fn = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else S1("lesson") + 3.0
    lt = max(0.0, T - t0); k = clamp(lt / max(t1 - t0, 0.1))
    punch = 1 + (0.07 if i else 0.0) * math.exp(-lt * 9)
    ctx.save(); ctx.translate(CX, CY); ctx.scale(punch, punch); ctx.translate(-CX, -CY)
    fn(ctx, T, lt, k)
    ctx.restore()

# ---------------------------------------------------------------- titres (temps absolu T)
def titles(ctx, T):
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    if e <= 0: return
    Y1, Y2 = H * 0.115, H * 0.195
    def show(a, b): return (1.0 if a <= 0 and T < b - 0.12 else pk(T, a)) * (1 - pk(T, b - 0.12, 0.12)) * e
    title(ctx, "YOU'RE BRUSHING", Y1, 175, WHITE, show(-1, A_its), "brush")
    title(ctx, "WRONG", Y2, 250, CORAL, show(A_wrong, A_its), "cross")
    title(ctx, "THE LAST", Y1, 210, WHITE, show(A_its, B_fl))
    title(ctx, "2 SECONDS", Y2, 210, YEL, show(A_two, B_fl), "stopwatch")
    title(ctx, "FLUORIDE", Y1, 230, CYAN, show(B_fl, B_left))
    title(ctx, "CAVITY FIGHTER", Y2, 160, WHITE, show(B_cav, B_left), "muscle")
    title(ctx, "LEFT ON", Y1, 220, WHITE, show(B_left, B_enam))
    title(ctx, "YOUR TEETH", Y2, 200, YEL, show(WTm("teeth", 1), B_enam), "sparkles")
    title(ctx, "STRONGER", Y1, 220, CYAN, show(B_enam, C_but))
    title(ctx, "ENAMEL", Y2, 210, WHITE, show(B_enam, B_acid), "shield")
    title(ctx, "VS ACIDS", Y2, 210, GREEN, show(B_acid, C_but), "angry")
    title(ctx, "ONE BIG RINSE", Y1, 180, WHITE, show(C_but, C_sends), "splash")
    title(ctx, "DILUTES IT", Y2, 200, CORAL, show(C_dil, C_sends), "drop")
    title(ctx, "DOWN THE", Y1, 210, WHITE, show(C_sends, D_that))
    title(ctx, "DRAIN", Y2, 250, CYAN, show(C_drain, D_that), "cyclone")
    title(ctx, "DENTISTS SAY", Y1, 190, YEL, show(D_that, D_spit), "tooth")
    title(ctx, "SPIT", Y1, 250, GREEN, show(D_spit, D_leave), "check")
    title(ctx, "DON'T RINSE", Y2, 200, CORAL, show(D_rinse, D_leave), "cross")
    title(ctx, "LEAVE", Y1, 240, WHITE, show(D_leave, E_same))
    title(ctx, "THE REST", Y2, 210, YEL, show(WTm("rest"), E_same), "sparkles")
    title(ctx, "MOUTHWASH", Y1, 210, CYAN, show(E_same, E_want), "lotion")
    title(ctx, "NOT RIGHT AFTER", Y2, 150, CORAL, show(E_mw, E_use), "cross")
    title(ctx, "ANOTHER TIME", Y2, 170, YEL, show(E_use, E_after), "clock")
    title(ctx, "AFTER LUNCH", Y2, 180, GREEN, show(E_after, E_want), "sandwich")
    title(ctx, "WANT TO RINSE?", Y1, 170, WHITE, show(E_want, E_wait), "thinking")
    title(ctx, "WAIT", Y1, 250, YEL, show(E_wait, F_spit))
    title(ctx, "15 TO 20 MIN", Y2, 210, CYAN, show(E_fif, F_spit), "hourglass")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "SPIT", Y1, 250, GREEN, show(F_spit, 1e9), "check")
    title(ctx, "DON'T RINSE", Y2, 200, CORAL, show(F_dont, 1e9), "cross")
    if T >= F_send:
        pill(ctx, "SEND THIS TO SOMEONE WHO RINSES", W * 0.46, H * 0.272, CYAN, 40, pk(T, F_send) * e, emoji="point")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = False
    SUNGL[0] = False
    HANDS.clear()
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    if _TAG[0]: tag(ctx, _TAG[0], e)
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "fluor", "rinse", "fix", "bonus", "lesson")}
SHORT_SCENES = ["hook", "fluor", "rinse", "fix", "bonus", "lesson"]

def cover(ctx):
    """Affiche : on se brosse les dents, le gobelet d'eau barré ❌ ; « YOU'RE BRUSHING WRONG ❌ » + bandeau « THE LAST 2 SECONDS ⏱️ ».
    Tout l'essentiel entre 14 % et 86 % de H (grilles Instagram / TikTok)."""
    T = 0.42
    HANDS.clear()
    pbg(ctx, T, "sky", 0.48, 0.50, rays=True)
    x, y, s = W * 0.50, H * 0.535, W * 0.18
    glow(ctx, x, y, W * 0.45, WHITE, 0.35)
    cx_, cy_ = brusher(ctx, T, x, y, s, "shock", cupx=True)
    ring(ctx, cx_, cy_, 0.62 * s, T, 1.0)
    draw_emoji(ctx, "cross", cx_ + 0.05 * s, cy_ - 0.95 * s, 230 * U)
    scrim(ctx, 0.40, 0.62)
    poster_text(ctx, "YOU'RE BRUSHING", W * 0.5, H * 0.200, 150 * U, WHITE, W * 0.92)
    font(ctx, 250 * U); tw = ctx.text_extents("WRONG").width; eh = 230 * U
    ew = emo("cross").get_width() * eh / emo("cross").get_height() + 36 * U
    f = min(1.0, W * 0.92 / (tw + ew)); x0 = W * 0.5 - (tw + ew) * f / 2
    poster_text(ctx, "WRONG", x0 + tw * f / 2, H * 0.290, 250 * U * f, CORAL)
    draw_emoji(ctx, "cross", x0 + tw * f + ew * f - (ew * f - 36 * U * f) / 2, H * 0.285, eh * f)
    pill(ctx, "THE LAST 2 SECONDS", W * 0.5, H * 0.815, YEL, 66, 1.0, emoji="stopwatch")
