exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 063 (Short seul, 9:16, ≈ 31 s) — « You Can't Tickle Yourself » en DESSINS MAISON. Nazik (2026-12-05) : « on ne va pas
# mettre en place d'UGC IA, gardons le format dessins. Refais la même vidéo maison » (l'ép. 062, animatrice IA, n'est pas publié).
# Même texte, même voix (Jessica via Runway, fichiers de l'ép. 062), même musique originale ; mots horodatés = build/words.json
# (faster-whisper, repris de 062 ; add_words.py les ajoute à timeline.json).
# Recette des ép. 059–061 : personnage inventé hyper mignon aux grands yeux, un plan nouveau ≤ ~2 s, gros titres colorés,
# enseignement concret affiché en grand à la fin (« NO SURPRISE = NO TICKLE »), écran de fin automatique du moteur.
# Faits : le cervelet prédit les conséquences sensorielles de nos propres mouvements et atténue la sensation (Blakemore,
# Wolpert & Frith, Nature Neuroscience 1998 ; NeuroReport 2000) ; robot : un délai de 100 à 300 ms entre le mouvement et le
# contact rend l'auto-chatouillement plus chatouilleux (Blakemore, Frith & Wolpert, J. Cogn. Neurosci. 1999).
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
    if a <= 0: return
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

def head(ctx, x, y, s, T, expr="smile", look=(0, 0), lid=0.0, hair=HAIR, skin=SKIN, skin_d=SKIN_D, style="bun", goggles=False, tilt=0.0):
    """Tête (x, y = centre, s = rayon). expr : smile | happy | joy | focus | flat | shock. style : bun (chignon) | puffs (2 macarons)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    lw = 0.035 * s
    hg = cairo.LinearGradient(0, y - 1.4 * s, 0, y); hg.add_color_stop_rgb(0, *mix(hair, WHITE, 0.18)); hg.add_color_stop_rgb(1, *mix(hair, (0, 0, 0), 0.2))
    if style == "bun":   # chignon (derrière la tête)
        ctx.new_path(); ctx.arc(x + 0.08 * s, y - 1.02 * s, 0.36 * s, 0, 2 * math.pi); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.arc(x + 0.08 * s, y - 1.02 * s, 0.22 * s, 3.6, 5.4); ctx.set_line_width(0.03 * s); rgba(ctx, WHITE, 0.30); ctx.stroke()
        heart_path(ctx, x + 0.40 * s, y - 0.98 * s, 0.11 * s); rgba(ctx, PINK, 1); ctx.fill()   # petite barrette cœur
    else:                # deux macarons sur les côtés
        for sgn in (-1, 1):
            ctx.new_path(); ctx.arc(x + sgn * 0.88 * s, y - 0.62 * s, 0.32 * s, 0, 2 * math.pi); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in (-1, 1):   # oreilles
        circle(ctx, x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, skin_d, 1)
        ctx.new_path(); ctx.arc(x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, 0, 2 * math.pi); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        circle(ctx, x + sgn * 0.95 * s, y + 0.12 * s, 0.09 * s, mix(skin_d, (1.0, 0.45, 0.45), 0.4), 1)
    ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.94 * s)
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
        ctx.new_path(); ctx.move_to(-0.12 * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s, 0.04 * s, -0.04 * s, 0.12 * s, 0.02 * s)
        ctx.set_line_width(0.05 * s); rgba(ctx, hair, 1); ctx.stroke(); ctx.restore()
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
def kid(ctx, x, y, s, T, expr="smile", arms="tickle", k=0.0, who=1, bottom=None, shake=0.0, look=(0, 0), wig=1.0, coat=False, goggles=False, tgt=None):
    """Personnage mignon (who=1 : chignon, sweat orange ; who=2 : l'ami, macarons, sweat turquoise)."""
    sk, skd, hr, sh, shd, st = (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun") if who == 1 else (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs")
    if coat: sh, shd = COAT, COAT_D
    x += shake * 0.035 * s * math.sin(T * 41); y += shake * 0.025 * s * math.sin(T * 57)
    torso(ctx, x, y, s, sh, shd, bottom, coat)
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
        else:   # bras le long du corps
            el = (x + sgn * 1.38 * s, y + 1.95 * s); hd = (x + sgn * 1.32 * s, y + 2.45 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
    head(ctx, x, y, s, T, expr, look, 0.0, hr, sk, skd, st, goggles)

def feather(ctx, x, y, L, ang, T):
    """Plume rose-violet (tenue en x, y ; pointe dans la direction ang)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    wv = 0.04 * L * math.sin(T * 20)
    ctx.new_path(); ctx.move_to(0.05 * L, 0)
    ctx.curve_to(0.35 * L, -0.30 * L, 0.85 * L, -0.18 * L + wv, 1.05 * L, wv)
    ctx.curve_to(0.85 * L, 0.18 * L + wv, 0.35 * L, 0.26 * L, 0.05 * L, 0); ctx.close_path()
    g = cairo.LinearGradient(0, 0, L, 0); g.add_color_stop_rgb(0, 0.65, 0.35, 1.0); g.add_color_stop_rgb(1, 1.0, 0.45, 0.75)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 0.7); ctx.stroke()
    for i in range(6):
        u = 0.25 + i * 0.12
        ctx.new_path(); ctx.move_to(u * L, 0); ctx.line_to((u + 0.10) * L, -0.15 * L * (1 - abs(u - 0.55))); ctx.set_line_width(3 * U); rgba(ctx, WHITE, 0.6); ctx.stroke()
    ctx.new_path(); ctx.move_to(-0.15 * L, 0); ctx.line_to(1.0 * L, wv); ctx.set_line_width(6 * U); rgba(ctx, WHITE, 0.95); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- le cerveau (schéma simplifié, mignon)
def brain_char(ctx, x, y, s, T, mood="smile", arms=(), look=(0, 0)):
    """Cerveau mignon. mood : smile | smug | focus | mask | shock | joy. arms : [(x, y, 'hand'|'tickle'), …] (mains du cerveau)."""
    if mood == "shock": x += 0.02 * s * math.sin(T * 50)
    for (tx, ty, kind) in arms:
        sgn = 1 if tx > x else -1
        limb(ctx, [(x + sgn * 0.95 * s, y + 0.30 * s), (lerp(x + sgn * 0.95 * s, tx, 0.5), max(y + 0.30 * s, ty) + 0.25 * s), (tx, ty)], 0.16 * s, BRAIN)
        if kind == "tickle": tickle_hand(ctx, tx, ty, 0.12 * s, T, -math.pi / 2, BRAIN)
        else: hand(ctx, tx, ty, 0.13 * s, BRAIN)
    bumps = []
    for i in range(12):
        an = i * 2 * math.pi / 12
        bumps.append((x + 1.02 * s * math.cos(an), y - 0.05 * s + 0.74 * s * math.sin(an), 0.34 * s))
    def shapes():
        ctx.new_path(); ell(ctx, x, y - 0.05 * s, 1.05 * s, 0.78 * s)
        for (bx, by, br) in bumps: ctx.new_sub_path(); ctx.arc(bx, by, br, 0, 2 * math.pi)
    glow(ctx, x, y, 1.6 * s, (1.0, 0.2, 0.2) if mood == "shock" else BRAIN, 0.45)
    shapes(); ctx.set_line_width(0.09 * s); rgba(ctx, LINE, 1); ctx.stroke()
    shapes(); g = cairo.RadialGradient(x - 0.4 * s, y - 0.5 * s, 0.1 * s, x, y, 1.4 * s)
    g.add_color_stop_rgb(0, *mix(BRAIN, WHITE, 0.35)); g.add_color_stop_rgb(1, *BRAIN_D); ctx.set_source(g); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x, y - 0.95 * s); ctx.curve_to(x - 0.08 * s, y - 0.6 * s, x + 0.08 * s, y - 0.4 * s, x, y - 0.30 * s)
    ctx.set_line_width(0.05 * s); rgba(ctx, BRAIN_D, 1); ctx.stroke()
    for (fx, fy, an, ln) in ((-0.65, -0.55, 0.3, 0.35), (0.62, -0.55, -0.3, 0.35), (-0.95, 0.05, 1.2, 0.30), (0.95, 0.05, -1.2, 0.30), (-0.35, -0.75, 0.0, 0.25), (0.35, -0.75, 0.0, 0.25)):
        ctx.save(); ctx.translate(x + fx * s, y + fy * s); ctx.rotate(an)
        ctx.new_path(); ctx.move_to(-ln * s, 0); ctx.curve_to(-ln * 0.4 * s, -0.12 * s, ln * 0.2 * s, 0.12 * s, ln * s, -0.02 * s)
        ctx.set_line_width(0.05 * s); rgba(ctx, BRAIN_D, 1); ctx.stroke(); ctx.restore()
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.36 * s, y + 0.05 * s
        if mood == "shock": eye(ctx, ex, ey, s * 0.95, "shock", T, look)
        elif mood == "joy": eye(ctx, ex, ey, s * 0.95, "joy", T)
        else: eye(ctx, ex, ey, s * 0.95, "open", T, look, lid=0.42 if mood == "smug" else 0.0, skin=BRAIN)
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.38 * s, 0.13 * s, 0.07 * s); rgba(ctx, (1.0, 0.30, 0.45), 0.55); ctx.fill()
    if mood == "mask":   # masque de nuit : il ne voit rien venir
        ctx.new_path(); ctx.move_to(x - 1.05 * s, y - 0.10 * s); ctx.curve_to(x - 0.5 * s, y - 0.30 * s, x + 0.5 * s, y - 0.30 * s, x + 1.05 * s, y - 0.10 * s)
        ctx.line_to(x + 1.0 * s, y + 0.25 * s); ctx.curve_to(x + 0.5 * s, y + 0.38 * s, x - 0.5 * s, y + 0.38 * s, x - 1.0 * s, y + 0.25 * s); ctx.close_path()
        rgba(ctx, (0.30, 0.18, 0.60), 1); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
        for (fx, fy) in ((-0.55, 0.02), (0.0, -0.05), (0.55, 0.02)):
            star_path(ctx, x + fx * s, y + fy * s + 0.05 * s, 0.09 * s); rgba(ctx, YEL, 1); ctx.fill()
    my = y + 0.48 * s
    if mood in ("shock", "mask"):
        ctx.new_path(); ell(ctx, x, my, 0.12 * s, 0.15 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood in ("smug", "joy"):
        ctx.new_path(); ctx.move_to(x - 0.18 * s, my - 0.06 * s); ctx.curve_to(x - 0.12 * s, my + 0.18 * s, x + 0.12 * s, my + 0.18 * s, x + 0.18 * s, my - 0.06 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.08 * s, 0.10 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()

# ---------------------------------------------------------------- objets
def spoiler_sign(ctx, x, y, w, T, a=1.0):
    """Pancarte « SPOILER! » brandie par le cerveau."""
    if a <= 0: return
    h = w * 0.40; rot = -0.10 + 0.04 * math.sin(T * 5)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); sc_ = 0.6 + 0.4 * ease(a); ctx.scale(sc_, sc_)
    rrect(ctx, -w / 2, -h / 2, w, h, h * 0.18); rgba(ctx, LINE, 1); ctx.set_line_width(16 * U); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2); g.add_color_stop_rgb(0, 1.0, 0.25, 0.30); g.add_color_stop_rgb(1, 0.85, 0.05, 0.20); ctx.set_source(g); ctx.fill()
    poster_text(ctx, "SPOILER!", 0, 0, h * 0.50, WHITE, w * 0.86)
    ctx.restore()

def crystal_ball(ctx, x, y, r, T):
    """Boule de cristal : on y voit déjà la main qui va chatouiller (la prédiction)."""
    glow(ctx, x, y, r * 2.2, PURPLE, 0.55)
    ctx.new_path(); ctx.move_to(x - r * 0.75, y + r * 1.25); ctx.line_to(x + r * 0.75, y + r * 1.25); ctx.line_to(x + r * 0.50, y + r * 0.82); ctx.line_to(x - r * 0.50, y + r * 0.82); ctx.close_path()
    rgba(ctx, GOLD, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, r * 1.04, LINE, 1)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.35, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.92, 0.85, 1.0); g.add_color_stop_rgb(0.6, 0.62, 0.40, 1.0); g.add_color_stop_rgb(1, 0.32, 0.12, 0.70)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r * 0.96, 0, 2 * math.pi); ctx.clip()
    for i in range(3):
        ph = (T * 0.6 + i / 3) % 1
        ctx.new_path(); ctx.arc(x, y, r * (0.3 + 0.7 * ph), 0, 2 * math.pi); ctx.set_line_width(8 * U); rgba(ctx, WHITE, 0.35 * (1 - ph)); ctx.stroke()
    tickle_hand(ctx, x - r * 0.05 + r * 0.08 * math.sin(T * 3), y + r * 0.05, r * 0.24, T, -0.5, SKIN, 1.0)
    ctx.restore()
    ctx.new_path(); ell(ctx, x - r * 0.42, y - r * 0.45, r * 0.18, r * 0.10, -0.6); rgba(ctx, WHITE, 0.75); ctx.fill()
    for i in range(4):
        an = T * 1.5 + i * 1.57
        star_path(ctx, x + math.cos(an) * r * 1.35, y + math.sin(an) * r * 1.20, 22 * U); rgba(ctx, YEL, 0.9); ctx.fill()

def feel_panel(ctx, x, y, w, lvl, T, a=1.0):
    """Jauge « FEELING » : 5 barres ; lvl = nombre de barres allumées (5 → 1 quand le cerveau baisse le volume)."""
    if a <= 0: return
    h = w * 0.52
    rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.08); rgba(ctx, LINE, a); ctx.set_line_width(18 * U); ctx.stroke_preserve()
    rgba(ctx, (0.06, 0.06, 0.18), 0.95 * a); ctx.fill()
    text(ctx, "FEELING", x, y - h * 0.30, w * 0.085, WHITE, a)
    for j in range(5):
        on = clamp(lvl - j); col = GREEN if j < 2 else (YEL if j < 4 else CORAL)
        bw = w * 0.12; bh = h * (0.18 + 0.09 * j); bx = x - w * 0.37 + j * w * 0.155
        if on > 0.5: glow(ctx, bx + bw / 2, y + h * 0.36 - bh / 2, bw * 1.2, col, 0.35 * on * a)
        rrect(ctx, bx, y + h * 0.36 - bh, bw, bh, bw * 0.2); rgba(ctx, col, (0.15 + 0.85 * on) * a); ctx.fill()

def knob(ctx, x, y, r, ang, a=1.0):
    """Gros bouton de volume tourné par le cerveau."""
    circle(ctx, x, y, r * 1.08, LINE, a)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.95, 0.95, 1.0); g.add_color_stop_rgb(1, 0.55, 0.58, 0.75); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + r * 0.78 * math.cos(ang), y + r * 0.78 * math.sin(ang)); ctx.set_line_width(r * 0.16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, CORAL, a); ctx.stroke()

def stopwatch(ctx, x, y, r, T, wedge=0.0):
    """Chronomètre ; wedge = part de tour surlignée (le « petit délai »)."""
    rrect(ctx, x - r * 0.18, y - r * 1.38, r * 0.36, r * 0.26, r * 0.06); rgba(ctx, CORAL, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.rectangle(x - r * 0.08, y - r * 1.14, r * 0.16, r * 0.16); rgba(ctx, (0.6, 0.62, 0.72), 1); ctx.fill()
    circle(ctx, x, y, r * 1.08, LINE, 1)
    circle(ctx, x, y, r, (0.20, 0.62, 1.0), 1); circle(ctx, x, y, r * 0.84, WHITE, 1)
    if wedge > 0:
        ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, r * 0.80, -math.pi / 2, -math.pi / 2 + wedge * 2 * math.pi); ctx.close_path(); rgba(ctx, YEL, 0.85); ctx.fill()
    for i in range(12):
        an = i * math.pi / 6
        ctx.new_path(); ctx.move_to(x + r * 0.70 * math.cos(an), y + r * 0.70 * math.sin(an)); ctx.line_to(x + r * 0.80 * math.cos(an), y + r * 0.80 * math.sin(an))
        ctx.set_line_width((10 if i % 3 == 0 else 5) * U); rgba(ctx, LINE, 1); ctx.stroke()
    an = -math.pi / 2 + (T * 1.6 % 1) * 2 * math.pi
    ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + r * 0.72 * math.cos(an), y + r * 0.72 * math.sin(an)); ctx.set_line_width(12 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, CORAL, 1); ctx.stroke()
    circle(ctx, x, y, 16 * U, LINE, 1)

def robot_arm(ctx, bx, by, tx, ty, s, T, tickle=0.0):
    """Robot à chatouilles mignon : socle à écran (visage), bras articulé, embout en mousse qui touche la paume (tx, ty)."""
    ty = ty - s * 0.08 + (0.05 * s * math.sin(T * 30) if tickle > 0 else 0.03 * s * math.sin(T * 4))
    j1 = (bx, by - s * 0.55); el = ((bx + tx) / 2 + s * 0.15, min(j1[1], ty) - s * 0.85)
    for (p, q) in ((j1, el), (el, (tx, ty - s * 0.25))):
        ctx.new_path(); ctx.move_to(*p); ctx.line_to(*q); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(s * 0.30 + 8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(s * 0.30); rgba(ctx, (0.94, 0.95, 1.0), 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(*p); ctx.line_to(*q); ctx.set_line_width(s * 0.07); rgba(ctx, CYAN, 0.9); ctx.stroke()
    for p in (j1, el):
        circle(ctx, p[0], p[1], s * 0.20, LINE, 1); circle(ctx, p[0], p[1], s * 0.16, CYAN, 1); circle(ctx, p[0], p[1], s * 0.06, WHITE, 1)
    # embout en mousse
    rrect(ctx, tx - s * 0.26, ty - s * 0.30, s * 0.52, s * 0.30, s * 0.12); rgba(ctx, LINE, 1); ctx.set_line_width(8 * U); ctx.stroke_preserve()
    rgba(ctx, YEL, 1); ctx.fill()
    for i in range(5): circle(ctx, tx - s * 0.18 + i * s * 0.09, ty - s * 0.16 + (i % 2) * s * 0.07, s * 0.025, ORANGE, 0.8)
    # socle à écran
    rrect(ctx, bx - s * 0.62, by - s * 0.55, s * 1.24, s * 0.95, s * 0.22); rgba(ctx, LINE, 1); ctx.set_line_width(10 * U); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, by - s * 0.55, 0, by + s * 0.4); g.add_color_stop_rgb(0, 0.98, 0.98, 1.0); g.add_color_stop_rgb(1, 0.70, 0.74, 0.88); ctx.set_source(g); ctx.fill()
    rrect(ctx, bx - s * 0.45, by - s * 0.40, s * 0.90, s * 0.55, s * 0.12); rgba(ctx, (0.05, 0.08, 0.20), 1); ctx.fill()
    bl = _blink(T, 0.9)
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, bx + sgn * s * 0.18, by - s * 0.15, s * 0.07, s * 0.10 * (1 - 0.9 * bl)); rgba(ctx, CYAN, 1); ctx.fill()
    ctx.new_path(); ctx.arc(bx, by - s * 0.06, s * 0.10, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(5 * U); rgba(ctx, CYAN, 1); ctx.stroke()

def joystick(ctx, x, y, s, T):
    rrect(ctx, x - s * 0.45, y - s * 0.12, s * 0.90, s * 0.32, s * 0.10); rgba(ctx, LINE, 1); ctx.set_line_width(8 * U); ctx.stroke_preserve()
    rgba(ctx, (0.25, 0.30, 0.65), 1); ctx.fill()
    an = -math.pi / 2 + 0.35 * math.sin(T * 3)
    ex, ey = x + s * 0.48 * math.cos(an), y - s * 0.05 + s * 0.48 * math.sin(an)
    ctx.new_path(); ctx.move_to(x, y - s * 0.05); ctx.line_to(ex, ey); ctx.set_line_width(s * 0.09); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, ex, ey, s * 0.16, LINE, 1); circle(ctx, ex, ey, s * 0.13, CORAL, 1); circle(ctx, ex - s * 0.04, ey - s * 0.04, s * 0.04, WHITE, 0.8)

def table(ctx, y):
    ctx.rectangle(0, y, W, H * 0.025); rgba(ctx, (0.95, 0.96, 1.0), 1); ctx.fill()
    ctx.rectangle(0, y + H * 0.025, W, H - y); g = cairo.LinearGradient(0, y, 0, H); g.add_color_stop_rgb(0, 0.36, 0.40, 0.62); g.add_color_stop_rgb(1, 0.14, 0.15, 0.32); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- plans
_TAG = [False]
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

KX, KY, KS = 0.46, 0.335, 0.27          # personnage en gros plan (image 1)

def sh_try(ctx, T, lt, k, expr="focus"):
    """Image 1 : le personnage essaie de se chatouiller (mains qui gigotent sur les côtes), grand, au centre."""
    bg(ctx, T, (1.0, 0.55, 0.75), (0.45, 0.10, 0.62), 0.46, 0.42, rays=True)
    glow(ctx, W * KX, H * 0.42, W * 0.50, (1.0, 0.92, 0.65), 0.35)
    kid(ctx, W * KX, H * KY, W * KS, T, expr, "tickle", bottom=H)
    s = W * KS
    for sgn in (-1, 1): wiggles(ctx, W * KX + sgn * 0.92 * s, H * KY + 1.85 * s, 0.34 * s, T, 0.0 if sgn > 0 else math.pi, 0.95)

def sh_final(ctx, T, lt, k):
    """Retour à l'image 1 (boucle) : même décor et même geste, personnage un peu plus bas (sous les pastilles « SEND THIS TO »)."""
    bg(ctx, T, (1.0, 0.55, 0.75), (0.45, 0.10, 0.62), 0.46, 0.50, rays=True)
    s = W * 0.22; x, y = W * KX, H * 0.45
    glow(ctx, x, y + 0.6 * s, W * 0.45, (1.0, 0.92, 0.65), 0.35)
    kid(ctx, x, y, s, T, "focus", "tickle", bottom=H)
    for sgn in (-1, 1): wiggles(ctx, x + sgn * 0.92 * s, y + 1.85 * s, 0.34 * s, T, 0.0 if sgn > 0 else math.pi, 0.95)

def sh_feather(ctx, T, lt, k):
    bg(ctx, T, (0.35, 0.95, 1.0), (0.05, 0.25, 0.70), 0.46, 0.40)
    glow(ctx, W * 0.46, H * 0.40, W * 0.50, (0.8, 1.0, 1.0), 0.35)
    s = W * 0.25
    motion_lines(ctx, W * 0.46, H * 0.36, W * 0.36, T, 0.6)
    kid(ctx, W * 0.46, H * 0.36, s, T, "focus", "feather", bottom=H)
    hx, hy = HANDS["feather"]
    feather(ctx, hx, hy, 1.15 * s, -2.50 + 0.15 * math.sin(T * 16), T)
    hand(ctx, hx, hy, 0.19 * s)
    wiggles(ctx, W * 0.46 - 0.05 * s, H * 0.36 + 0.75 * s, 0.35 * s, T, math.pi * 0.6, 0.9)

def sh_nothing(ctx, T, lt, k):
    """« Nothing » : visage blasé, les mains ne font plus rien ; fond gris-bleu terne."""
    bg(ctx, T, (0.62, 0.66, 0.80), (0.22, 0.24, 0.40))
    kid(ctx, W * KX, H * KY, W * KS, T, "flat", "tickle", bottom=H, wig=0.12)
    a = pk(T, T - lt + 0.25, 0.25)
    if a > 0:
        ctx.save(); ctx.translate(W * 0.80, H * 0.25); sc_ = 0.6 + 0.4 * ease(a); ctx.scale(sc_, sc_)
        draw_emoji(ctx, "dots", 0, 0, 170 * U, a); ctx.restore()

def sh_brain(ctx, T, lt, k):
    bg(ctx, T, (1.0, 0.70, 0.85), (0.42, 0.10, 0.55), rays=True)
    brain_char(ctx, W * 0.46, H * 0.42, W * 0.27, T, "smug")
    _TAG[0] = "Simplified illustration"

def sh_spoiler(ctx, T, lt, k):
    bg(ctx, T, (1.0, 0.88, 0.30), (0.95, 0.35, 0.12))
    a = pk(T, T - lt + 0.05, 0.25)
    sx, sy = W * 0.46, H * 0.285
    brain_char(ctx, W * 0.46, H * 0.50, W * 0.21, T, "smug", arms=[(sx - W * 0.16, sy + H * 0.075, "hand"), (sx + W * 0.16, sy + H * 0.075, "hand")])
    spoiler_sign(ctx, sx, sy, W * 0.62, T, a)
    for sgn in (-1, 1): hand(ctx, sx + sgn * W * 0.16, sy + H * 0.075, W * 0.21 * 0.13, BRAIN)
    _TAG[0] = "Simplified illustration"

def sh_move(ctx, T, lt, k):
    """« Every time you move » : la main part vers le ventre ; dans une bulle, le cerveau la regarde déjà."""
    bg(ctx, T, (0.40, 1.0, 0.85), (0.04, 0.40, 0.55))
    s = W * 0.19; x, y = W * 0.36, H * 0.43
    kid(ctx, x, y, s, T, "smile", "move", k=clamp(lt / 1.0), bottom=H)
    ctx.new_path(); ctx.set_dash([26 * U, 18 * U], -T * 120 * U)
    ctx.move_to(x + 1.65 * s, y + 0.30 * s); ctx.curve_to(x + 1.9 * s, y + 1.2 * s, x + 1.2 * s, y + 1.7 * s, x + 0.55 * s, y + 1.65 * s)
    ctx.set_line_width(14 * U); rgba(ctx, WHITE, 0.9); ctx.stroke(); ctx.set_dash([])
    bx, by, br = W * 0.76, H * 0.30, W * 0.17
    for (dx, dy, rr) in ((-0.55, 0.95, 0.10), (-0.40, 0.70, 0.15)):
        circle(ctx, bx + dx * br, by + dy * br, rr * br, WHITE, 0.95)
    circle(ctx, bx, by, br * 1.04, LINE, 1); circle(ctx, bx, by, br, (0.92, 0.96, 1.0), 1)
    brain_char(ctx, bx, by, br * 0.55, T, "focus", look=(-0.8, 0.8))
    _TAG[0] = "Simplified illustration"

def sh_predict(ctx, T, lt, k):
    bg(ctx, T, (0.62, 0.35, 1.0), (0.12, 0.04, 0.35), 0.60, 0.40, rays=True)
    bx, by = W * 0.30, H * 0.50
    cx_, cy_, r = W * 0.64, H * 0.38, W * 0.20
    brain_char(ctx, bx, by, W * 0.16, T, "focus", arms=[(cx_ - r * 0.70, cy_ + r * 0.95, "hand")], look=(0.9, -0.5))
    crystal_ball(ctx, cx_, cy_, r, T)
    _TAG[0] = "Simplified illustration"

def sh_down(ctx, T, lt, k, zoom_panel=False):
    """« …and turns the feeling down » : le cerveau tourne le gros bouton, les barres « FEELING » s'éteignent."""
    bg(ctx, T, (1.0, 0.55, 0.45), (0.45, 0.06, 0.30))
    lvl = 5 - 4 * clamp((T - WT("turns")) / max(WT("down", end=True) - WT("turns"), 0.3))
    feel_panel(ctx, W * 0.46, H * 0.36, W * 0.70, lvl, T)
    kx, ky, kr = W * 0.70, H * 0.55, W * 0.10
    ang = lerp(-0.2, -2.6, 1 - (lvl - 1) / 4)
    brain_char(ctx, W * 0.30, H * 0.57, W * 0.15, T, "smug", arms=[(kx - kr * 0.9, ky + kr * 0.3, "hand")])
    knob(ctx, kx, ky, kr, ang)
    _TAG[0] = "Simplified illustration"

def sh_lab(ctx, T, lt, k):
    lab_bg(ctx, T)
    glow(ctx, W * 0.46, H * 0.42, W * 0.50, (0.8, 1.0, 1.0), 0.30)
    kid(ctx, W * 0.46, H * 0.385, W * 0.21, T, "happy", "down", who=2, bottom=H, coat=True, goggles=True)
    draw_emoji(ctx, "microscope", W * 0.80, H * 0.56, 190 * U)

RX, RY, RS = 0.27, 0.40, 0.17            # personnage du robot (à gauche)
def sh_robot(ctx, T, lt, k, expr="smile", tick=0.0):
    """L'expérience (schéma simplifié) : la main gauche bouge la manette, le robot touche la paume droite avec de la mousse."""
    lab_bg(ctx, T, (0.20, 0.50, 0.85))
    s = W * RS; x, y = W * RX, H * RY; ty_ = y + 2.68 * s
    kid(ctx, x, y, s, T, expr, "reach", shake=0.6 if expr == "joy" else 0.0, bottom=ty_ + 20 * U)
    table(ctx, ty_)
    jx, jy = x - 1.15 * s, y + 2.15 * s
    joystick(ctx, jx, ty_ - s * 0.05, s, T)
    ctx.new_path(); ctx.set_dash([22 * U, 16 * U], -T * 140 * U)   # fil manette → robot
    ctx.move_to(jx, ty_ + s * 0.20); ctx.curve_to(W * 0.40, ty_ + H * 0.07, W * 0.70, ty_ + H * 0.07, W * 0.82, ty_ + s * 0.15)
    ctx.set_line_width(12 * U); rgba(ctx, CYAN, 0.95); ctx.stroke(); ctx.set_dash([])
    hand(ctx, jx, jy, 0.19 * s)
    robot_arm(ctx, W * 0.82, ty_ - s * 0.40, x + 2.00 * s, y + 1.45 * s, s * 1.35, T, tick)
    if tick > 0:
        wiggles(ctx, x + 2.00 * s, y + 1.45 * s, 0.45 * s, T, -math.pi / 2, tick)
    _TAG[0] = "Simplified illustration"

def sh_delay(ctx, T, lt, k):
    bg(ctx, T, (1.0, 0.90, 0.40), (0.95, 0.40, 0.10), rays=True)
    w = clamp((T - WT("delay")) / 0.6) * 0.12
    stopwatch(ctx, W * 0.46, H * 0.45, W * 0.22, T, w)
    if T > WT("fraction") - 0.1:
        pill(ctx, "0.1 – 0.3 SECONDS", W * 0.46, H * 0.61, WHITE, 60, pk(T, WT("fraction") - 0.1))

def sh_giggle(ctx, T, lt, k):
    """Le délai brouille la prédiction : ça chatouille ! Gros plan, fou rire."""
    bg(ctx, T, (0.55, 1.0, 0.45), (0.05, 0.50, 0.35), rays=True)
    kid(ctx, W * 0.46, H * 0.36, W * 0.215, T, "joy", "up", bottom=H, shake=1.0)
    sparkles(ctx, W * 0.46, H * 0.38, W * 0.40, H * 0.16, T, 6, 0.9, 80)

def sh_friend(ctx, T, lt, k):
    """« A tickle only works when… » : quelqu'un d'autre chatouille → surprise → fou rire."""
    bg(ctx, T, (1.0, 0.60, 0.80), (0.60, 0.10, 0.50), rays=True)
    s = W * 0.215; x, y = W * 0.46, H * 0.36
    kid(ctx, x, y, s, T, "joy", "up", bottom=H, shake=1.0)
    for sgn in (-1, 1):   # les mains de l'ami arrivent par les côtés
        hx, hy = x + sgn * 1.12 * s, y + 1.85 * s
        limb(ctx, [(W * 0.5 + sgn * W * 0.62, H * 0.66), (hx + sgn * 0.55 * s, hy + 0.25 * s)], 0.32 * s, SHIRT2)
        tickle_hand(ctx, hx + sgn * 0.20 * s, hy, 0.18 * s, T, math.pi if sgn > 0 else 0.0, SKIN2)
        wiggles(ctx, hx, hy, 0.32 * s, T, 0.0 if sgn > 0 else math.pi, 0.9)
    for i in range(4):
        an = T * 2 + i * 1.57
        draw_emoji(ctx, "joy", x + math.cos(an) * W * 0.40, y + math.sin(an) * H * 0.10 - H * 0.02, 90 * U, 0.9)

def sh_blind(ctx, T, lt, k):
    """« …when your brain can't see it coming » : cerveau au masque de nuit, une main surgit."""
    bg(ctx, T, (0.45, 0.30, 0.85), (0.06, 0.03, 0.22))
    touch = clamp((lt - 0.55) / 0.15)
    brain_char(ctx, W * 0.42, H * 0.44, W * 0.23, T, "shock" if touch > 0.5 else "mask")
    hx = lerp(W * 1.10, W * 0.70, ease(clamp(lt / 0.6)))
    limb(ctx, [(W * 1.2, H * 0.58), (hx + W * 0.06, H * 0.52)], W * 0.07, SHIRT2)
    tickle_hand(ctx, hx, H * 0.51, W * 0.045, T, math.pi, SKIN2)
    if touch > 0:
        motion_lines(ctx, W * 0.42, H * 0.44, W * 0.30, T, touch, YEL)
        draw_emoji(ctx, "spark2", W * 0.66, H * 0.42, 170 * U, touch)
    _TAG[0] = "Simplified illustration"

def sh_send(ctx, T, lt, k, zoom_friend=False):
    """« Send this to the most ticklish person you know » : le personnage chatouille son ami, qui éclate de rire."""
    bg(ctx, T, (1.0, 0.85, 0.45), (0.85, 0.25, 0.45), rays=True)
    s = W * 0.150
    kid(ctx, W * 0.67, H * 0.48, s * 1.05, T, "joy", "up", who=2, bottom=H, shake=1.0)
    tg = (W * 0.67 - 1.10 * s * 1.05, H * 0.48 + 1.85 * s * 1.05)
    kid(ctx, W * 0.27, H * 0.49, s, T, "happy", "other", bottom=H, tgt=tg)
    wiggles(ctx, tg[0], tg[1], 0.40 * s, T, math.pi * 0.75, 0.9)
    for sgn in (-1, 1): draw_emoji(ctx, "rofl" if sgn > 0 else "joy", W * (0.67 + sgn * 0.20), H * 0.40 - 15 * U * math.sin(T * 5 + sgn), 95 * U)

A_ = WT("right", 0) - 0.05          # « Right now. »
B_ = WT("go") - 0.05                # « Go ahead! »
C_ = WT("nothing") - 0.10           # « Nothing, right? »
D_ = WT("right", 1) - 0.05
E_ = WT("that's") - 0.05            # « That's because your brain… »
F_ = WT("spoiler") - 0.10           # « …is a total spoiler. »
G_ = WT("every") - 0.05             # « Every time you move, »
H_ = WT("predicts") - 0.10          # « it predicts what you're about to feel, »
I_ = WT("and", 0) - 0.05            # « and turns the feeling down. »
I2 = WT("feeling") - 0.05
J_ = WT("scientists") - 0.05        # « Scientists even tested it »
K_ = WT("tickle", 1) - 0.10         # « with a tickle robot. »
L_ = WT("add") - 0.05               # « Add a delay of just a fraction of a second, »
L2 = WT("fraction") - 0.10
M_ = WT("and", 1) - 0.05            # « and it starts to tickle! »
M2 = WT("tickle", 2) - 0.10
N_ = WT("a", 5) - 0.05              # « A tickle only works »
O_ = WT("when") - 0.05              # « when your brain can't see it coming. »
P_ = WT("coming") - 0.10
Q_ = WT("send") - 0.05              # « Send this to the most ticklish person you know! »
R_ = WT("ticklish") - 0.05
S_ = WT("know") - 0.05              # retour à l'image 1 (boucle naturelle)

SHOTS = [
    (0.0, _zoomed(sh_try, (1.04, 1.10), 0.46, 0.40)),                 # image 1 : il essaie de se chatouiller
    (A_,  _zoomed(sh_try, (1.45, 1.55), 0.46, 0.52)),                 # gros plan sur les mains
    (B_,  sh_feather),                                                # « Go ahead! » : la plume
    (C_,  sh_nothing),                                                # rien du tout
    (D_,  _zoomed(sh_nothing, (1.55, 1.65), 0.46, 0.36, off=1.0)),    # gros plan visage blasé
    (E_,  _zoomed(sh_brain, (1.0, 1.08), 0.46, 0.42)),                # ton cerveau…
    (F_,  sh_spoiler),                                                # … est un spoiler
    (G_,  sh_move),                                                   # chaque mouvement
    (H_,  sh_predict),                                                # il prédit
    (I_,  sh_down),                                                   # et baisse le volume
    (I2,  _zoomed(sh_down, (1.25, 1.32), 0.46, 0.40)),
    (J_,  sh_lab),                                                    # les scientifiques
    (K_,  sh_robot),                                                  # le robot à chatouilles
    (L_,  sh_delay),                                                  # + un petit délai
    (L2,  _zoomed(sh_delay, (1.14, 1.22), 0.46, 0.45)),               # « a fraction of a second »
    (M_,  _zoomed(lambda c, T, lt, k: sh_robot(c, T, lt, k, "joy", 1.0), (1.28, 1.36), 0.44, 0.52)),   # ça chatouille !
    (M2,  sh_giggle),
    (N_,  sh_friend),                                                 # quelqu'un d'autre : surprise
    (O_,  sh_blind),                                                  # le cerveau ne voit rien venir
    (P_,  _zoomed(sh_nothing, (1.0, 1.06), 0.46, 0.40, off=0.8)),   # pas de surprise = pas de chatouille
    (Q_,  sh_send),                                                   # envoie ça à…
    (R_,  _zoomed(sh_send, (1.22, 1.30), 0.62, 0.50, off=0.9)),       # … ton ami le plus chatouilleux
    (S_,  sh_final),                                                  # retour à l'image 1 (sous les pastilles)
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
    title(ctx, "TICKLE", Y1, 250, YEL, show(-1, A_))
    title(ctx, "YOURSELF", Y2 + 25 * U, 200, WHITE, show(-1, A_), "hush")
    title(ctx, "RIGHT NOW", Y1, 200, WHITE, show(A_, B_), "point")
    title(ctx, "GO!", Y1, 260, GREEN, show(B_, C_))
    title(ctx, "NOTHING?", Y1, 210, CORAL, show(C_, E_), "neutral")
    title(ctx, "YOUR BRAIN", Y1, 190, PINK, show(WT("your", 0) - 0.05, G_), "brain")
    title(ctx, "EVERY MOVE", Y1, 190, CYAN, show(G_, H_), "hand")
    title(ctx, "IT PREDICTS", Y1, 190, PURPLE, show(H_, I_), "crystal")
    title(ctx, "WHAT YOU'LL FEEL", Y2, 120, WHITE, show(WT("what") - 0.05, I_))
    title(ctx, "TURNS IT DOWN", Y1, 170, CORAL, show(I_, J_), "mute")
    title(ctx, "SCIENTISTS TESTED IT", Y1, 140, WHITE, show(J_, K_))
    title(ctx, "TICKLE ROBOT", Y1, 190, CYAN, show(K_, L_), "robot")
    title(ctx, "+ TINY DELAY", Y1, 190, YEL, show(WT("delay") - 0.10, M_), "timer")
    title(ctx, "A SPLIT SECOND", Y2, 120, WHITE, show(WT("fraction") - 0.10, M_))
    title(ctx, "IT TICKLES!", Y1, 210, GREEN, show(M_, N_), "laugh")
    title(ctx, "IT MUST BE", Y1, 180, WHITE, show(N_, P_))
    title(ctx, "A SURPRISE!", Y2, 170, GOLD, show(O_, P_), "surprise")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "NO SURPRISE", Y1, 200, YEL, show(P_, 1e9))
    title(ctx, "= NO TICKLE", Y2, 175, CORAL, show(P_ + 0.35, 1e9), "hush")
    if T >= Q_:
        pill(ctx, "SEND THIS TO", W * 0.46, H * 0.275, CYAN, 54, pk(T, Q_) * e, emoji="phone")
    if T >= R_:
        pill(ctx, "YOUR MOST TICKLISH FRIEND", W * 0.46, H * 0.335, WHITE, 46, pk(T, R_) * e, emoji="rofl")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = False
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    if _TAG[0]: tag(ctx, _TAG[0], e)
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "nothing", "why", "robot", "lesson")}
SHORT_SCENES = ["hook", "nothing", "why", "robot", "lesson"]

def cover(ctx):
    """Affiche : le personnage qui se chatouille, concentré (langue sortie), « YOU CAN'T / TICKLE / YOURSELF 🤭 » + « HERE'S WHY 🧠 ».
    Tout l'essentiel entre 14 % et 86 % de H (grilles Instagram / TikTok)."""
    T = 0.40
    bg(ctx, T, (1.0, 0.55, 0.75), (0.45, 0.10, 0.62), 0.46, 0.55, rays=True)
    glow(ctx, W * 0.5, H * 0.55, W * 0.55, (1.0, 0.92, 0.65), 0.45)
    s = W * 0.25; x, y = W * 0.5, H * 0.50
    kid(ctx, x, y, s, T, "focus", "tickle", bottom=H)
    for sgn in (-1, 1): wiggles(ctx, x + sgn * 0.92 * s, y + 1.85 * s, 0.30 * s, 0.22 + 0.13 * sgn, 0.0 if sgn > 0 else math.pi, 1.0)
    scrim(ctx, 0.40, 0.62)
    poster_text(ctx, "YOU CAN'T", W * 0.5, H * 0.170, 190 * U, WHITE, W * 0.90)
    poster_text(ctx, "TICKLE", W * 0.5, H * 0.262, 235 * U, YEL, W * 0.90)
    font(ctx, 200 * U); tw = ctx.text_extents("YOURSELF").width; eh = 190 * U
    ew = emo("hush").get_width() * eh / emo("hush").get_height() + 40 * U
    f = min(1.0, W * 0.92 / (tw + ew)); x0 = W * 0.5 - (tw + ew) * f / 2
    poster_text(ctx, "YOURSELF", x0 + tw * f / 2, H * 0.352, 200 * U * f, CORAL)
    draw_emoji(ctx, "hush", x0 + tw * f + ew * f - (ew * f - 40 * U * f) / 2, H * 0.348, eh * f)
    pill(ctx, "HERE'S WHY", W * 0.5, H * 0.848, YEL, 78, 1.0, emoji="brain")
