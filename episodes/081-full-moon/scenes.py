# Épisode 081 — « What the Full Moon Really Does to You (Science vs. Myth) » — vidéo longue 16:9, dessins maison (style ép. 080)
exec(open("engine/photo.py", encoding="utf-8").read())

# ================================================================ lib81.py
# ---- bibliothèque de dessin reprise de l'ép. 080 (elle-même issue des ép. 061–079) ----
# Bibliothèque de dessin reprise de l'ép. 079 v1 (personnages, décors d'hiver, boussole).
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

# ---------------------------------------------------------------- la Lune (texture plus riche, visage discret aux yeux en amande)
MOON_W, MOON_W_D = (1.0, 0.98, 0.93), (0.78, 0.80, 0.88)     # Lune haute : blanc argenté
MOON_H, MOON_H_D = (1.0, 0.88, 0.62), (0.90, 0.56, 0.30)     # Lune basse : dorée
MARIA = [(-0.30, -0.24, 0.30, 0.20, 0.4), (0.20, -0.32, 0.22, 0.15, -0.3), (0.30, 0.10, 0.18, 0.25, 0.2),
         (-0.10, 0.34, 0.28, 0.13, 0.1), (-0.52, 0.12, 0.12, 0.10, 0.0), (0.56, -0.12, 0.10, 0.14, 0.3)]
_rc = _rnd.Random(8080)
SMALLC = [(_rc.uniform(-0.78, 0.78), _rc.uniform(-0.78, 0.78), _rc.uniform(0.035, 0.085)) for _ in range(22)]
SMALLC = [(x_, y_, r_) for x_, y_, r_ in SMALLC if x_ * x_ + y_ * y_ < 0.72]

def _blink80(T, ph=2.3):            # 1er clignement à 1,6 s (jamais les yeux fermés sur l'image 1)
    u = (T + ph) % 3.9
    return 0.0 if u > 0.16 else math.sin(math.pi * u / 0.16)

def moon_face(ctx, x, y, r, T, k=1.0, look=(0.0, 0.0)):
    """Visage discret : yeux en amande (paupière, iris brun, reflet), sourire léger ; pas de joues roses."""
    bl = _blink80(T)
    ink = (0.40, 0.25, 0.20)
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.27 * r, y - 0.07 * r
        ew = 0.150 * r; eh = 0.080 * r * (1 - 0.92 * bl)
        def almond():
            ctx.new_path(); ctx.move_to(ex - ew, ey + 0.01 * r)
            ctx.curve_to(ex - 0.45 * ew, ey - 1.35 * eh, ex + 0.45 * ew, ey - 1.35 * eh, ex + ew, ey - sgn * 0.0 * r)
            ctx.curve_to(ex + 0.45 * ew, ey + 1.0 * eh, ex - 0.45 * ew, ey + 1.0 * eh, ex - ew, ey + 0.01 * r); ctx.close_path()
        almond(); rgba(ctx, (1.0, 0.98, 0.94), k); ctx.fill()
        ctx.save(); almond(); ctx.clip()
        ix, iy = ex + look[0] * 0.05 * r, ey + look[1] * 0.025 * r
        g = cairo.RadialGradient(ix - 0.02 * r, iy - 0.02 * r, 0.005 * r, ix, iy, 0.075 * r)
        g.add_color_stop_rgba(0, 0.62, 0.40, 0.24, k); g.add_color_stop_rgba(1, 0.24, 0.13, 0.08, k)
        ctx.new_path(); ctx.arc(ix, iy, 0.072 * r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        circle(ctx, ix, iy, 0.032 * r, (0.07, 0.04, 0.04), k)
        circle(ctx, ix - 0.024 * r, iy - 0.026 * r, 0.018 * r, WHITE, 0.95 * k)
        ctx.restore()
        ctx.new_path(); ctx.move_to(ex - 1.05 * ew, ey + 0.01 * r)                                  # paupière supérieure
        ctx.curve_to(ex - 0.45 * ew, ey - 1.38 * eh, ex + 0.45 * ew, ey - 1.38 * eh, ex + 1.08 * ew, ey - 0.005 * r)
        ctx.set_line_width(0.030 * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, ink, k); ctx.stroke()
        ctx.new_path(); ctx.move_to(ex + sgn * 1.02 * ew, ey - 0.002 * r); ctx.line_to(ex + sgn * 1.22 * ew, ey - 0.045 * r)  # cil au coin
        ctx.set_line_width(0.022 * r); rgba(ctx, ink, k); ctx.stroke()
        ctx.new_path(); ctx.arc(ex, ey + 0.10 * r, 0.20 * r, 1.30 * math.pi, 1.70 * math.pi)                # sourcil doux
        ctx.set_line_width(0.020 * r); rgba(ctx, ink, 0.45 * k); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - 0.095 * r, y + 0.17 * r); ctx.curve_to(x - 0.04 * r, y + 0.225 * r, x + 0.04 * r, y + 0.225 * r, x + 0.095 * r, y + 0.17 * r)
    ctx.set_line_width(0.026 * r); rgba(ctx, ink, k); ctx.stroke()

def moon2(ctx, x, y, r, T, warm=0.0, face_k=0.0, glow_k=1.0, a=1.0, look=(0.0, 0.0)):
    """Pleine Lune dessinée : bord assombri, mers, petits cratères ; warm = 1 → dorée (près de l'horizon)."""
    if a <= 0.01 or r <= 0.5: return
    rd = math.hypot(*ctx.user_to_device_distance(r, 0))          # rayon à l'écran (px)
    c0 = mix(MOON_W, MOON_H, warm); c1 = mix(MOON_W_D, MOON_H_D, warm)
    gcol = mix((0.72, 0.84, 1.0), (1.0, 0.70, 0.40), warm)
    ctx.push_group()
    glow(ctx, x, y, r * 3.2, gcol, 0.20 * glow_k); glow(ctx, x, y, r * 1.7, mix(WHITE, gcol, 0.5), 0.34 * glow_k)
    g = cairo.RadialGradient(x - 0.28 * r, y - 0.32 * r, 0.05 * r, x, y, r)
    g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.40)); g.add_color_stop_rgb(0.72, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    mar = mix(c1, (0.50, 0.50, 0.62), 0.45)
    for (dx, dy, rx, ry, rot) in MARIA:
        ctx.new_path(); ell(ctx, x + dx * r, y + dy * r, rx * r, ry * r, rot); rgba(ctx, mar, 0.30); ctx.fill()
        ctx.new_path(); ell(ctx, x + dx * r, y + dy * r, rx * r * 0.62, ry * r * 0.62, rot); rgba(ctx, mar, 0.16); ctx.fill()
    if rd > 30 * U:
        for (dx, dy, rr) in SMALLC:
            cx_, cy_ = x + dx * r, y + dy * r
            ctx.new_path(); ctx.arc(cx_, cy_, rr * r, 0, 2 * math.pi); rgba(ctx, mar, 0.28); ctx.fill()
            ctx.new_path(); ctx.arc(cx_, cy_, rr * r * 0.92, 0.10 * math.pi, 0.90 * math.pi); ctx.set_line_width(max(1.0, 0.012 * r)); rgba(ctx, WHITE, 0.55); ctx.stroke()
    gl = cairo.LinearGradient(x - r, y - r, x + r, y + r)                     # lumière rasante douce
    gl.add_color_stop_rgba(0, 1, 1, 1, 0.10); gl.add_color_stop_rgba(0.6, 1, 1, 1, 0.0); gl.add_color_stop_rgba(1, 0.2, 0.1, 0.3, 0.12)
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r); ctx.set_source(gl); ctx.fill()
    ctx.restore()
    if face_k > 0.01 and rd > 60 * U: moon_face(ctx, x, y + 0.05 * r, r, T, face_k, look)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---------------------------------------------------------------- le paysage large (Lune basse au-dessus d'un petit village enneigé)
MX, MY, MR = 0.52, 0.475, 0.040          # Lune du plan large : x (W), y (H), rayon (W) ; ≈ 0,5° vue à bout de bras
RIDGE = MY + 0.021                       # ligne de crête (H)
DUSK80 = [(0, (0.04, 0.05, 0.20)), (0.50, (0.22, 0.16, 0.50)), (0.84, (0.74, 0.40, 0.60)), (1, (1.0, 0.66, 0.46))]
NIGHT80 = [(0, (0.02, 0.03, 0.13)), (0.70, (0.09, 0.10, 0.34)), (1, (0.24, 0.22, 0.56))]

def sky80(ctx, T, stops, y1, star_a=0.9):
    g = cairo.LinearGradient(0, 0, 0, H * y1)
    for (p_, c_) in stops: g.add_color_stop_rgb(p_, *c_)
    ctx.rectangle(-W, -H, 3 * W, H * y1 + H + 2); ctx.set_source(g); ctx.fill()
    if star_a > 0: stars(ctx, T, star_a)

def ridge_path(y0, amp, ph, x0=-0.4, x1=1.4):
    ctx_ = _CTX[0]
    ctx_.new_path(); ctx_.move_to(W * x0, H * 1.2)
    n = 60
    for i in range(n + 1):
        fx = x0 + (x1 - x0) * i / n
        ctx_.line_to(W * fx, H * (y0 - amp * (0.55 * math.sin(fx * 7.0 + ph) + 0.45 * math.sin(fx * 15.0 + 2 * ph))))
    ctx_.line_to(W * x1, H * 1.2); ctx_.close_path()
_CTX = [None]

def tiny(ctx, x, y, s, fn):
    """Dessine fn(ctx) à l'échelle s autour de (x, y) (traits compris)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-x, -y); fn(); ctx.restore()

VILLAGE80 = [(0.400, 0.0005, 2), (0.448, -0.001, 0), (0.600, 0.000, 3), (0.652, -0.0015, 1), (0.355, 0.002, 4), (0.700, 0.002, 2)]
PINES80 = [(0.330, 0.000, 0.055), (0.425, 0.001, 0.040), (0.575, 0.0005, 0.045), (0.720, 0.000, 0.060), (0.290, 0.002, 0.035), (0.760, 0.002, 0.040)]
HOOKHOUSES = [(0.497, 0.0035, 1, 0.16), (0.548, 0.003, 3, 0.13)]      # au pied de la Lune (échelle 0,10)
HOOKPINES = [(0.481, 0.004, 0.10), (0.522, 0.0035, 0.075), (0.566, 0.004, 0.11)]
NEAR80 = [(0.20, 0.016, 0.11), (0.86, 0.018, 0.13), (0.06, 0.020, 0.16), (0.98, 0.022, 0.15)]

def landscape(ctx, T, warm=0.9, face_k=1.0, look=(0.0, 0.0), moon_rise=0.0, night=False, moon_xy=None, glow_k=1.0, moon_a=1.0):
    """Plan large : ciel du soir, Lune basse (rayon MR), crête avec un petit village, champ de neige, flocons."""
    _CTX[0] = ctx
    sky80(ctx, T, NIGHT80 if night else DUSK80, RIDGE + 0.01, 0.85)
    mx, my = (moon_xy if moon_xy else (MX, MY + moon_rise))
    glow(ctx, W * mx, H * RIDGE, W * 0.55, (1.0, 0.62, 0.42), 0.0 if night else 0.18)
    moon2(ctx, W * mx, H * my, W * MR, T, warm, face_k, glow_k, moon_a, look)
    ridge_path(RIDGE + 0.004, 0.004, 1.3); rgba(ctx, (0.38, 0.32, 0.66) if not night else (0.16, 0.16, 0.40), 1); ctx.fill()
    for (fx, dy, fh) in PINES80:
        tiny(ctx, W * fx, H * (RIDGE + dy), 0.16, lambda fx=fx, dy=dy, fh=fh: pine(ctx, W * fx, H * (RIDGE + dy), H * fh, (0.10, 0.36, 0.46), 1))
    for (fx, dy, i) in VILLAGE80:
        tiny(ctx, W * fx, H * (RIDGE + dy), 0.16, lambda fx=fx, dy=dy, i=i: cottage(ctx, W * fx, H * (RIDGE + dy), W * 0.15, i, T))
    for (fx, dy, fh) in HOOKPINES:
        tiny(ctx, W * fx, H * (RIDGE + dy), 0.10, lambda fx=fx, dy=dy, fh=fh: pine(ctx, W * fx, H * (RIDGE + dy), H * fh, (0.10, 0.36, 0.46), 1))
    for (fx, dy, i, sz) in HOOKHOUSES:
        tiny(ctx, W * fx, H * (RIDGE + dy), 0.10, lambda fx=fx, dy=dy, i=i, sz=sz: cottage(ctx, W * fx, H * (RIDGE + dy), W * sz, i, T))
    ridge_path(RIDGE + 0.012, 0.003, 4.1)
    g = cairo.LinearGradient(0, H * RIDGE, 0, H)
    g.add_color_stop_rgb(0, *((0.80, 0.78, 0.98) if not night else (0.46, 0.50, 0.80))); g.add_color_stop_rgb(1, *((0.52, 0.54, 0.88) if not night else (0.20, 0.24, 0.52)))
    ctx.set_source(g); ctx.fill()
    ridge_path(RIDGE + 0.012, 0.003, 4.1); ctx.set_line_width(3 * U); rgba(ctx, WHITE, 0.55); ctx.stroke()
    for (fx, dy, fh) in NEAR80:
        pine(ctx, W * fx, H * (RIDGE + dy) + H * fh * 0.9, H * fh, (0.08, 0.28, 0.40) if not night else (0.06, 0.16, 0.30), 1)
    for j in range(16):                                                      # paillettes dans la neige
        fx = (j * 0.618) % 1.0; fy = RIDGE + 0.03 + ((j * 0.37) % 1.0) * (0.95 - RIDGE)
        tw = 0.5 + 0.5 * math.sin(T * 3.0 + j * 1.7)
        star_path(ctx, W * fx, H * fy, 9 * U * tw, 4, 0.35); rgba(ctx, WHITE, 0.55 * tw); ctx.fill()

def cam_zoom(ctx, z, sx, sy, px, py):
    """Caméra : le point (px, py) du décor est affiché en (sx, sy), avec un grossissement z."""
    ctx.translate(sx, sy); ctx.scale(z, z); ctx.translate(-px, -py)

ZH = 10.0                                    # grossissement de l'image 1 (Lune géante : rayon ≈ 0,40 W)
HOOK_SXY = (0.47, 0.40)                      # position de la Lune à l'écran dans l'image 1

def wide(ctx, T, z, k_anchor, **kw):
    """Le paysage large vu avec un grossissement z ; k_anchor = 0 → Lune en HOOK_SXY, 1 → à sa place."""
    sx = lerp(HOOK_SXY[0], MX, k_anchor); sy = lerp(HOOK_SXY[1], MY, k_anchor)
    ctx.save(); cam_zoom(ctx, z, W * sx, H * sy, W * MX, H * MY)
    landscape(ctx, T, **kw)
    ctx.restore()

# ---------------------------------------------------------------- la main vue par le spectateur (manche, poing fermé, auriculaire levé)
SKIN80, SKIN80_D, SKIN80_L = (0.99, 0.80, 0.66), (0.86, 0.58, 0.46), (1.0, 0.90, 0.80)
NAIL80 = (1.0, 0.86, 0.84)
SLEEVE80, SLEEVE80_D = (0.14, 0.56, 0.62), (0.06, 0.32, 0.40)
INK80 = (0.30, 0.16, 0.14)

def capsule_path(ctx, x0, y0, x1, y1, w):
    ang = math.atan2(y1 - y0, x1 - x0); px_, py_ = -math.sin(ang) * w / 2, math.cos(ang) * w / 2
    ctx.new_path(); ctx.move_to(x0 + px_, y0 + py_); ctx.line_to(x1 + px_, y1 + py_)
    ctx.arc_negative(x1, y1, w / 2, ang + math.pi / 2, ang - math.pi / 2)   # bout arrondi (côté ongle)
    ctx.line_to(x0 - px_, y0 - py_)
    ctx.arc_negative(x0, y0, w / 2, ang - math.pi / 2, ang + math.pi / 2); ctx.close_path()

def skin_fill(ctx, x, y, r):
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.4 * r, 0.05 * r, x, y, 1.3 * r)
    g.add_color_stop_rgb(0, *SKIN80_L); g.add_color_stop_rgb(0.55, *SKIN80); g.add_color_stop_rgb(1, *SKIN80_D)
    ctx.set_source(g); ctx.fill_preserve()

def pov_hand(ctx, tx, ty, s, T, a=1.0, curl=0.0):
    """Main droite vue de dos : bout de l'auriculaire (centre du haut de l'ongle) en (tx, ty) ; s = largeur du doigt."""
    if a <= 0.01: return
    lw = 0.055 * s
    ctx.push_group()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # manche (vient du coin en bas à droite) + poignet
    wx, wy = tx - 1.05 * s, ty + 5.55 * s
    ctx.new_path(); ctx.move_to(wx - 1.75 * s, wy - 0.15 * s); ctx.line_to(wx + 1.75 * s, wy - 0.55 * s)
    ctx.line_to(tx + 7.5 * s, ty + 16 * s); ctx.line_to(tx - 0.5 * s, ty + 16 * s); ctx.close_path()
    g = cairo.LinearGradient(wx - 2 * s, 0, wx + 3 * s, 0); g.add_color_stop_rgb(0, *SLEEVE80); g.add_color_stop_rgb(1, *SLEEVE80_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, INK80, 0.9); ctx.stroke()
    for j in range(3):                                                       # plis de la manche
        ctx.new_path(); ctx.move_to(wx - 0.6 * s + j * 0.9 * s, wy + 1.2 * s + j * 0.5 * s); ctx.curve_to(wx + 0.2 * s + j * 0.9 * s, wy + 1.5 * s + j * 0.5 * s, wx + 0.5 * s + j * 0.9 * s, wy + 2.4 * s + j * 0.5 * s, wx + 0.9 * s + j * 0.9 * s, wy + 2.9 * s + j * 0.5 * s)
        ctx.set_line_width(0.6 * lw); rgba(ctx, SLEEVE80_D, 0.8); ctx.stroke()
    ctx.new_path(); rrect(ctx, wx - 1.85 * s, wy - 0.75 * s, 3.7 * s, 0.85 * s, 0.4 * s)   # poignet tricoté
    rgba(ctx, (0.95, 0.93, 0.88), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, INK80, 0.9); ctx.stroke()
    for j in range(9):
        xx = wx - 1.6 * s + j * 0.4 * s
        ctx.new_path(); ctx.move_to(xx, wy - 0.62 * s); ctx.line_to(xx, wy - 0.02 * s); ctx.set_line_width(0.5 * lw); rgba(ctx, (0.80, 0.78, 0.72), 1); ctx.stroke()
    # poing (dos de la main)
    fx0, fy0, fw, fh = tx - 3.35 * s, ty + 2.25 * s, 3.85 * s, 3.0 * s
    def fist():
        ctx.new_path(); rrect(ctx, fx0, fy0, fw, fh, 0.95 * s)
    fist(); skin_fill(ctx, fx0 + fw * 0.5, fy0 + fh * 0.5, fw * 0.6); ctx.set_line_width(lw); rgba(ctx, INK80, 1); ctx.stroke()
    for j, kx in enumerate((-2.80, -1.92, -1.05)):                           # doigts repliés (phalanges)
        cx_ = tx + kx * s; cy_ = fy0 + 0.05 * s
        ctx.new_path(); ell(ctx, cx_, cy_ + 0.25 * s, 0.50 * s, 0.42 * s); skin_fill(ctx, cx_, cy_, 0.5 * s); ctx.set_line_width(lw); rgba(ctx, INK80, 1); ctx.stroke()
        ctx.new_path(); ctx.arc(cx_, cy_ + 0.42 * s, 0.30 * s, 1.15 * math.pi, 1.85 * math.pi); ctx.set_line_width(0.55 * lw); rgba(ctx, SKIN80_D, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(cx_ - 0.1 * s, fy0 + 1.1 * s); ctx.curve_to(cx_, fy0 + 1.6 * s, cx_ + 0.1 * s, fy0 + 2.0 * s, cx_ + 0.05 * s, fy0 + 2.4 * s)   # tendons
        ctx.set_line_width(0.5 * lw); rgba(ctx, SKIN80_D, 0.55); ctx.stroke()
    ctx.new_path(); ctx.move_to(fx0 + 0.25 * s, fy0 + 1.0 * s)               # pouce, replié sur le côté
    ctx.curve_to(fx0 - 0.55 * s, fy0 + 1.2 * s, fx0 - 0.50 * s, fy0 + 2.5 * s, fx0 + 0.35 * s, fy0 + 2.6 * s)
    ctx.curve_to(fx0 + 0.8 * s, fy0 + 2.6 * s, fx0 + 0.85 * s, fy0 + 1.6 * s, fx0 + 0.25 * s, fy0 + 1.0 * s); ctx.close_path()
    skin_fill(ctx, fx0, fy0 + 1.8 * s, 0.9 * s); ctx.set_line_width(lw); rgba(ctx, INK80, 1); ctx.stroke()
    # auriculaire levé (légère courbure possible)
    by = ty + 2.9 * s; bx = tx + 0.02 * s
    capsule_path(ctx, bx, by, tx + curl * 0.6 * s, ty + 0.5 * s, s)
    skin_fill(ctx, tx, ty + 1.4 * s, 1.2 * s); ctx.set_line_width(lw); rgba(ctx, INK80, 1); ctx.stroke()
    for yy in (1.55, 2.25):                                                  # plis des phalanges
        ctx.new_path(); ctx.move_to(tx - 0.28 * s, ty + yy * s); ctx.curve_to(tx - 0.1 * s, ty + (yy + 0.08) * s, tx + 0.1 * s, ty + (yy + 0.08) * s, tx + 0.28 * s, ty + yy * s)
        ctx.set_line_width(0.55 * lw); rgba(ctx, SKIN80_D, 1); ctx.stroke()
    ctx.new_path(); rrect(ctx, tx - 0.31 * s, ty + 0.12 * s, 0.62 * s, 0.78 * s, 0.26 * s)   # ongle
    gn = cairo.LinearGradient(tx - 0.3 * s, ty, tx + 0.3 * s, ty + 0.9 * s); gn.add_color_stop_rgb(0, 1.0, 0.95, 0.93); gn.add_color_stop_rgb(1, *NAIL80)
    ctx.set_source(gn); ctx.fill_preserve(); ctx.set_line_width(0.7 * lw); rgba(ctx, SKIN80_D, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(tx - 0.14 * s, ty + 0.24 * s); ctx.line_to(tx - 0.14 * s, ty + 0.55 * s); ctx.set_line_width(0.10 * s); rgba(ctx, WHITE, 0.6); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

PS = 0.13                                     # largeur du petit doigt à bout de bras (en W) : ≈ 1°, contre ≈ 0,56° pour la Lune
def hand_cover(ctx, T, t_in, t_hit, mx, my, a=1.0, t_out=None, from_dx=0.20):
    """La main monte (t_in → t_hit) jusqu'à cacher la Lune (mx, my en px) sous l'ongle ; redescend après t_out."""
    s = W * PS
    k = ease(clamp((T - t_in) / max(t_hit - t_in, 0.05)))
    tx0, ty0 = mx + from_dx * W, H * 1.15
    tx1, ty1 = mx, my - 0.50 * s
    if t_out is not None and T > t_out:
        k = 1 - ease(clamp((T - t_out) / 0.45))
    tx = lerp(tx0, tx1, k); ty = lerp(ty0, ty1, k)
    wob = 0.004 * W * math.sin(T * 2.3) * (k > 0.98)
    pov_hand(ctx, tx + wob, ty, s, T, a)
    return k

# ---------------------------------------------------------------- la silhouette de profil (bras tendu vers la Lune)
SIL = (0.06, 0.06, 0.18)
def silhouette(ctx, x, y, h, T, arm_k, a=1.0):
    """Personne de profil (vers la droite), en contre-jour ; (x, y) = pieds ; arm_k : 0 bras le long du corps → 1 tendu."""
    ctx.push_group()
    u = h / 10.0
    rim = (1.0, 0.76, 0.52)
    def body():
        ctx.new_path(); ctx.move_to(x - 1.0 * u, y - 0.2 * u)
        ctx.line_to(x - 1.15 * u, y - 4.2 * u)
        ctx.curve_to(x - 1.6 * u, y - 6.6 * u, x - 1.1 * u, y - 7.6 * u, x + 0.1 * u, y - 7.7 * u)
        ctx.curve_to(x + 1.1 * u, y - 7.6 * u, x + 1.45 * u, y - 6.4 * u, x + 1.25 * u, y - 4.2 * u)
        ctx.line_to(x + 1.0 * u, y - 0.2 * u); ctx.close_path()
    body(); rgba(ctx, SIL, 1); ctx.fill()
    for lx in (-0.45, 0.55):                                                 # bottes
        ctx.new_path(); rrect(ctx, x + (lx - 0.45) * u, y - 0.9 * u, 1.25 * u, 0.9 * u, 0.3 * u); rgba(ctx, SIL, 1); ctx.fill()
    hx, hy = x + 0.15 * u, y - 8.75 * u                                       # tête + bonnet à pompon
    circle(ctx, hx, hy, 1.15 * u, SIL, 1)
    ctx.new_path(); ctx.move_to(hx + 1.10 * u, hy - 0.05 * u); ctx.line_to(hx + 1.32 * u, hy + 0.25 * u); ctx.line_to(hx + 1.05 * u, hy + 0.40 * u); ctx.close_path(); rgba(ctx, SIL, 1); ctx.fill()   # nez
    ctx.new_path(); ctx.arc(hx - 0.05 * u, hy - 0.25 * u, 1.22 * u, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); rgba(ctx, (0.62, 0.12, 0.20), 1); ctx.fill()
    circle(ctx, hx - 0.35 * u, hy - 1.75 * u, 0.48 * u, (0.95, 0.92, 0.88), 1)
    ctx.new_path(); ctx.move_to(hx - 0.9 * u, hy + 1.2 * u); ctx.curve_to(hx - 2.2 * u, hy + 1.4 * u + 0.2 * u * math.sin(T * 3), hx - 2.6 * u, hy + 2.4 * u, hx - 2.9 * u, hy + 2.9 * u + 0.3 * u * math.sin(T * 3 + 1))   # écharpe au vent
    ctx.set_line_width(0.75 * u); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.62, 0.12, 0.20), 1); ctx.stroke()
    # bras : de l'épaule vers la Lune
    sx_, sy_ = x + 0.35 * u, y - 6.9 * u
    ang = lerp(math.radians(80), math.radians(-14), ease(arm_k))
    L = 4.6 * u
    ex_, ey_ = sx_ + math.cos(ang) * L, sy_ + math.sin(ang) * L
    ctx.new_path(); ctx.move_to(sx_, sy_); ctx.line_to(ex_, ey_); ctx.set_line_width(1.05 * u); rgba(ctx, SIL, 1); ctx.stroke()
    circle(ctx, ex_, ey_, 0.52 * u, SIL, 1)
    if arm_k > 0.6:                                                          # petit doigt levé
        pa = ang - math.pi / 2
        ctx.new_path(); ctx.move_to(ex_ + math.cos(ang) * 0.2 * u, ey_ + math.sin(ang) * 0.2 * u)
        ctx.line_to(ex_ + math.cos(ang) * 0.2 * u + math.cos(pa) * 0.95 * u, ey_ + math.sin(ang) * 0.2 * u + math.sin(pa) * 0.95 * u)
        ctx.set_line_width(0.30 * u); rgba(ctx, SIL, 1); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    # liseré de lumière côté Lune
    ctx.save(); body(); ctx.clip()
    gr = cairo.LinearGradient(x + 0.6 * u, 0, x + 1.5 * u, 0); gr.add_color_stop_rgba(0, *rim, 0); gr.add_color_stop_rgba(1, *rim, 0.55 * a)
    ctx.rectangle(x - 2 * u, y - 8 * u, 4 * u, 8 * u); ctx.set_source(gr); ctx.fill(); ctx.restore()
    tip = (ex_ + math.cos(ang) * 0.2 * u + math.cos(ang - math.pi / 2) * 0.95 * u, ey_ + math.sin(ang) * 0.2 * u + math.sin(ang - math.pi / 2) * 0.95 * u)
    return (hx + 0.75 * u, hy - 0.15 * u), tip

def dashed_line(ctx, x0, y0, x1, y1, k, col, lw, a=1.0, dash=(22, 16)):
    if k <= 0: return
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(lerp(x0, x1, k), lerp(y0, y1, k))
    ctx.set_dash([d * U for d in dash]); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, a); ctx.stroke(); ctx.set_dash([])

def clock(ctx, x, y, r, T, spin, a=1.0):
    circle(ctx, x, y, r * 1.08, (0.02, 0.03, 0.10), 0.5 * a); circle(ctx, x, y, r, (0.96, 0.96, 1.0), a)
    for i in range(12):
        an = i * math.pi / 6
        ctx.new_path(); ctx.move_to(x + math.cos(an) * r * 0.80, y + math.sin(an) * r * 0.80); ctx.line_to(x + math.cos(an) * r * 0.92, y + math.sin(an) * r * 0.92)
        ctx.set_line_width(4 * U); rgba(ctx, (0.20, 0.22, 0.40), a); ctx.stroke()
    for (L, w_, an) in ((0.48, 9, -math.pi / 2 + spin / 12), (0.74, 6, -math.pi / 2 + spin)):
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + math.cos(an) * r * L, y + math.sin(an) * r * L); ctx.set_line_width(w_ * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.10, 0.12, 0.30), a); ctx.stroke()
    circle(ctx, x, y, r * 0.07, CORAL, a)

def brain80(ctx, x, y, r, T, a=1.0):
    """Cerveau stylisé (profil) qui luit doucement."""
    pulse = 0.85 + 0.15 * math.sin(T * 6)
    glow(ctx, x, y, r * 2.2, (1.0, 0.45, 0.70), 0.35 * a * pulse)
    ctx.new_path(); ell(ctx, x, y, r * 1.15, r * 0.88)
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.35 * r, 0.1 * r, x, y, 1.2 * r); g.add_color_stop_rgb(0, 1.0, 0.78, 0.86); g.add_color_stop_rgb(1, *BRAIN_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.06 * r); rgba(ctx, (0.55, 0.16, 0.32), a); ctx.stroke()
    ctx.save(); ctx.new_path(); ell(ctx, x, y, r * 1.12, r * 0.85); ctx.clip()
    rng = _rnd.Random(31)
    for i in range(9):
        cx_, cy_ = x + rng.uniform(-0.8, 0.8) * r, y + rng.uniform(-0.6, 0.6) * r
        ctx.new_path(); ctx.move_to(cx_ - 0.35 * r, cy_)
        ctx.curve_to(cx_ - 0.15 * r, cy_ - 0.25 * r, cx_ + 0.05 * r, cy_ + 0.25 * r, cx_ + 0.35 * r, cy_ - 0.05 * r)
        ctx.set_line_width(0.05 * r); rgba(ctx, (0.68, 0.22, 0.40), 0.8 * a); ctx.stroke()
    ctx.restore()

def chalk_line(ctx, pts, k, lw, a=1.0, col=(0.94, 0.96, 0.92)):
    """Trait de craie légèrement tremblé, dessiné progressivement (k de 0 à 1)."""
    if k <= 0: return
    n = max(2, int(len(pts) * k))
    for pass_ in range(2):
        ctx.new_path()
        for i, (x_, y_) in enumerate(pts[:n]):
            jx = 2.2 * U * math.sin(i * 1.7 + pass_ * 2.1); jy = 2.2 * U * math.cos(i * 1.3 + pass_)
            (ctx.move_to if i == 0 else ctx.line_to)(x_ + jx, y_ + jy)
        ctx.set_line_width(lw * (1.0 if pass_ == 0 else 0.55)); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        rgba(ctx, col, (0.85 if pass_ == 0 else 0.45) * a); ctx.stroke()

def circle_pts(x, y, r, n=48, a0=0.0, a1=2 * math.pi):
    return [(x + math.cos(lerp(a0, a1, i / n)) * r, y + math.sin(lerp(a0, a1, i / n)) * r) for i in range(n + 1)]

def qmark_pts(x, y, s):
    pts = [(x + math.cos(a_) * 0.55 * s, y - 0.55 * s + math.sin(a_) * 0.55 * s) for a_ in [lerp(math.pi * 1.05, math.pi * 2.35, i / 20) for i in range(21)]]
    pts += [(x + 0.02 * s, y + 0.15 * s), (x, y + 0.45 * s)]
    return pts


# ================================================================ s81_a.py

# ================================================================ ép. 081 : vidéo longue 16:9 « What the Full Moon Really Does to You »
import re as _re
def _nw(w): return _re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
_WN = [w for w, a, b in _W]
def P(phrase, n=0, end=False, d=-0.05):
    """Instant où la voix dit `phrase` (n-ième occurrence) ; end=True → fin du dernier mot."""
    tk = [_nw(t) for t in phrase.split() if _nw(t)]
    L = len(tk); hits = [i for i in range(len(_WN) - L + 1) if _WN[i:i + L] == tk]
    if n >= len(hits): raise KeyError(f"cue introuvable : {phrase!r} #{n}")
    i = hits[n]
    return _W[i + L - 1][2] if end else _W[i][1] + d

TEND = S1("outro") + 0.6
def TT(): return globals().get("TOTAL", TEND)

# ---------------------------------------------------------------- outils communs
def k_in(T, t0, dur=0.45): return ease(clamp((T - t0) / dur))
def pop_s(T, t0, dur=0.32):
    u = clamp((T - t0) / dur)
    return 0.0 if u <= 0 else ease(u) * (1 + 0.18 * math.sin(u * math.pi) * (1 - u))

def push(ctx, T, t0, z0=1.0, z1=1.06, dur=8.0, cx=0.5, cy=0.5):
    """Travelling avant lent (à refermer avec ctx.restore())."""
    z = lerp(z0, z1, ease(clamp((T - t0) / dur)))
    ctx.save(); ctx.translate(W * cx, H * cy); ctx.scale(z, z); ctx.translate(-W * cx, -H * cy)

def vignette(ctx, a=0.55):
    g = cairo.RadialGradient(W * 0.5, H * 0.5, H * 0.35, W * 0.5, H * 0.5, W * 0.62)
    g.add_color_stop_rgba(0, 0, 0, 0.03, 0); g.add_color_stop_rgba(1, 0, 0, 0.03, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def board(ctx, T, c0=(0.14, 0.12, 0.40), c1=(0.02, 0.03, 0.12), cx=0.5, cy=0.42, st=0.5):
    """Fond d'infographie : dégradé profond + étoiles discrètes + halos colorés."""
    g = cairo.RadialGradient(W * cx, H * cy, 10, W * cx, H * cy, W * 0.75)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); ctx.set_source(g); ctx.paint()
    if st > 0: stars(ctx, T, st)
    glow(ctx, W * 0.12, H * 0.20, W * 0.40, PURPLE, 0.10); glow(ctx, W * 0.90, H * 0.85, W * 0.45, CYAN, 0.08)

def card(ctx, x, y, w, h, col=(0.10, 0.12, 0.30), a=1.0, r=28, edge=WHITE, ea=0.35):
    ctx.new_path(); rrect(ctx, x - w / 2 + 8 * U, y - h / 2 + 12 * U, w, h, r * U); rgba(ctx, (0, 0, 0.02), 0.40 * a); ctx.fill()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, r * U)
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgba(0, *mix(col, WHITE, 0.10), a); g.add_color_stop_rgba(1, *col, a)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(3 * U); rgba(ctx, edge, ea * a); ctx.stroke()

def bignum(ctx, s, x, y, size, col, T, t0, a=1.0):
    """Chiffre-clé qui claque (zoom avec rebond)."""
    k = pop_s(T, t0)
    if k <= 0.01: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.translate(-x, -y)
    glow(ctx, x, y, size * 1.6, col, 0.22 * a)
    stext(ctx, s, x, y, size, col, a, W * 0.9, halo=1.2)
    ctx.restore()

def count_str(v, fmt="{:,.0f}"): return fmt.format(v)
def counter(ctx, v0, v1, T, t0, dur, x, y, size, col, pre="", suf="", fmt="{:,.0f}", a=1.0):
    if T < t0: return
    u = ease(clamp((T - t0) / dur)); v = lerp(v0, v1, u)
    k = pop_s(T, t0)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.translate(-x, -y)
    glow(ctx, x, y, size * 1.6, col, 0.20 * a)
    stext(ctx, pre + fmt.format(v) + suf, x, y, size, col, a, W * 0.9, halo=1.2)
    ctx.restore()

def stamp81(ctx, s, x, y, size, col, T, t0, rot=-0.10):
    u = clamp((T - t0) / 0.22)
    if u <= 0: return
    z = lerp(1.9, 1.0, ease(u)); a = ease(u)
    font(ctx, size); tw = ctx.text_extents(s).width
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(z, z)
    ctx.new_path(); rrect(ctx, -tw / 2 - 34 * U, -size * 0.85, tw + 68 * U, size * 1.7, 18 * U)
    rgba(ctx, (0.02, 0.02, 0.08), 0.55 * a); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, col, a); ctx.stroke()
    stext(ctx, s, 0, 0, size, col, a, halo=0.5)
    ctx.restore()

def arrow81(ctx, x0, y0, x1, y1, col, w=10, k=1.0, a=1.0, head=26):
    if k <= 0: return
    x1_, y1_ = lerp(x0, x1, k), lerp(y0, y1, k)
    ang = math.atan2(y1_ - y0, x1_ - x0)
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x1_ - math.cos(ang) * head * 0.6 * U, y1_ - math.sin(ang) * head * 0.6 * U)
    ctx.set_line_width(w * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, a); ctx.stroke()
    ctx.new_path(); ctx.move_to(x1_, y1_)
    ctx.line_to(x1_ - math.cos(ang - 0.45) * head * U, y1_ - math.sin(ang - 0.45) * head * U)
    ctx.line_to(x1_ - math.cos(ang + 0.45) * head * U, y1_ - math.sin(ang + 0.45) * head * U); ctx.close_path(); rgba(ctx, col, a); ctx.fill()

def label81(ctx, s, x, y, size=34, col=WHITE, a=1.0, bg=(0.02, 0.03, 0.12)):
    """Petite étiquette sur cartouche (fait partie du dessin, pas un titre)."""
    if a <= 0.01: return
    font(ctx, size * U); tw = ctx.text_extents(s).width
    ctx.new_path(); rrect(ctx, x - tw / 2 - 22 * U, y - size * 0.80 * U, tw + 44 * U, size * 1.6 * U, size * 0.8 * U)
    rgba(ctx, bg, 0.72 * a); ctx.fill()
    text(ctx, s, x, y, size * U, col, a)

def dotted_arc(ctx, pts, col, lw=5, a=1.0, dash=(10, 16)):
    ctx.new_path()
    for i, (x_, y_) in enumerate(pts): (ctx.move_to if i == 0 else ctx.line_to)(x_, y_)
    ctx.set_dash([d * U for d in dash]); ctx.set_line_width(lw * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, a); ctx.stroke(); ctx.set_dash([])

# ---------------------------------------------------------------- Lune en phase (côté nuit assombri) et Terre
def phase_mask(ctx, x, y, r, f, lit_right=True):
    """Chemin de la partie NON éclairée d'une Lune éclairée à la fraction f (0 = nouvelle, 1 = pleine)."""
    ctx.save(); ctx.translate(x, y)
    if not lit_right: ctx.scale(-1, 1)
    c = r * (1 - 2 * f)
    ctx.new_path(); ctx.arc_negative(0, 0, r, -math.pi / 2, math.pi / 2)        # bord côté nuit (gauche), du haut vers le bas
    for i in range(41):
        ph = math.pi / 2 - math.pi * i / 40
        ctx.line_to(c * math.cos(ph), r * math.sin(ph))
    ctx.close_path(); ctx.restore()

def moon_phase(ctx, x, y, r, T, f=1.0, lit_right=True, face_k=0.0, glow_k=1.0, warm=0.0, a=1.0, look=(0, 0), night=(0.05, 0.05, 0.14)):
    if a <= 0.01: return
    ctx.push_group()
    moon2(ctx, x, y, r, T, warm, face_k if f > 0.97 else 0.0, glow_k * (0.25 + 0.75 * f), 1.0, look)
    if f < 0.995:
        phase_mask(ctx, x, y, r * 1.004, f, lit_right); rgba(ctx, night, 0.93); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def earth81(ctx, x, y, r, T, sun_left=True, a=1.0, spin=0.0):
    """Terre dessinée (océans, continents qui tournent doucement, nuages, atmosphère) + côté nuit opposé au Soleil."""
    if a <= 0.01: return
    ctx.push_group()
    glow(ctx, x, y, r * 1.5, (0.40, 0.70, 1.0), 0.30)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.35 * r, 0.05 * r, x, y, r); g.add_color_stop_rgb(0, 0.30, 0.66, 1.0); g.add_color_stop_rgb(1, 0.06, 0.24, 0.62)
    ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    off = (T * 0.05 + spin) % 2.0
    for (dx, dy, rx, ry, rot) in ((-0.35, -0.30, 0.42, 0.26, 0.4), (0.30, 0.25, 0.30, 0.42, -0.2), (-0.15, 0.50, 0.22, 0.16, 0.1), (0.50, -0.45, 0.22, 0.16, 0.6), (-0.70, 0.20, 0.18, 0.30, 0.0)):
        for sh in (0.0, -2.0, 2.0):
            cx_ = x + (dx + off + sh) * r
            ctx.new_path(); ell(ctx, cx_, y + dy * r, rx * r, ry * r, rot)
            g2 = cairo.LinearGradient(cx_, y + (dy - ry) * r, cx_, y + (dy + ry) * r); g2.add_color_stop_rgb(0, 0.42, 0.82, 0.46); g2.add_color_stop_rgb(1, 0.18, 0.56, 0.30)
            ctx.set_source(g2); ctx.fill()
    for i in range(7):
        cx_ = x + (((i * 0.37 + T * 0.03) % 2.2) - 1.1) * r; cy_ = y + (-0.7 + i * 0.22) * r
        ctx.new_path(); ell(ctx, cx_, cy_, 0.30 * r, 0.05 * r, 0.1); rgba(ctx, WHITE, 0.45); ctx.fill()
    # côté nuit
    gx0 = x + (-r if sun_left else r); gx1 = x + (r if sun_left else -r)
    gn = cairo.LinearGradient(gx0, 0, gx1, 0)
    gn.add_color_stop_rgba(0, 0.01, 0.02, 0.10, 0.0); gn.add_color_stop_rgba(0.48, 0.01, 0.02, 0.10, 0.0); gn.add_color_stop_rgba(0.60, 0.01, 0.02, 0.10, 0.78); gn.add_color_stop_rgba(1, 0.01, 0.02, 0.10, 0.86)
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r); ctx.set_source(gn); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_line_width(max(2.0, 0.03 * r)); rgba(ctx, (0.55, 0.80, 1.0), 0.55); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def sun81(ctx, x, y, r, T, a=1.0):
    if a <= 0.01: return
    ctx.push_group()
    glow(ctx, x, y, r * 3.2, (1.0, 0.55, 0.15), 0.40); glow(ctx, x, y, r * 1.9, (1.0, 0.85, 0.35), 0.55)
    for i in range(18):
        an = i * 2 * math.pi / 18 + T * 0.15
        ctx.new_path(); ctx.move_to(x + math.cos(an - 0.07) * r * 1.06, y + math.sin(an - 0.07) * r * 1.06)
        ctx.line_to(x + math.cos(an) * r * (1.32 + 0.06 * math.sin(T * 3 + i)), y + math.sin(an) * r * (1.32 + 0.06 * math.sin(T * 3 + i)))
        ctx.line_to(x + math.cos(an + 0.07) * r * 1.06, y + math.sin(an + 0.07) * r * 1.06); ctx.close_path(); rgba(ctx, (1.0, 0.86, 0.30), 0.85); ctx.fill()
    sphere(ctx, x, y, r, (1.0, 0.92, 0.45), (1.0, 0.55, 0.08))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def space81(ctx, T, c0=(0.16, 0.10, 0.38), c1=(0.01, 0.02, 0.08), cx=0.5, cy=0.5):
    g = cairo.RadialGradient(W * cx, H * cy, 10, W * cx, H * cy, W * 0.70)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); ctx.set_source(g); ctx.paint()
    glow(ctx, W * 0.18, H * 0.25, W * 0.40, PINK, 0.10); glow(ctx, W * 0.85, H * 0.80, W * 0.45, CYAN, 0.10)
    stars(ctx, T, 0.9)

# ---------------------------------------------------------------- paysage 16:9 (crête, village enneigé, Lune / Soleil)
RG = 0.665            # ligne de crête (fraction de H)
VIL = [(0.30, 0.000, 2), (0.36, -0.002, 0), (0.43, 0.001, 3), (0.585, 0.000, 1), (0.64, -0.002, 4), (0.70, 0.001, 2)]
PIN = [(0.25, 0.001, 0.07), (0.335, 0.0, 0.05), (0.47, 0.002, 0.06), (0.55, 0.0, 0.045), (0.675, 0.001, 0.055), (0.76, 0.002, 0.07)]
NEAR = [(0.03, 0.06, 0.24), (0.12, 0.08, 0.18), (0.91, 0.07, 0.22), (0.985, 0.05, 0.26)]
def scape(ctx, T, moon=None, sun=None, stops=None, night=False, warm=0.8, face_k=0.0, look=(0, 0), glow_k=1.0, moon_f=1.0, hgl=None, snow_a=0.0, village=True, near=True):
    """Plan large 16:9 : ciel, Soleil et/ou Lune (x, y, r en fractions ; r en W), crête avec village, champ de neige."""
    _CTX[0] = ctx
    stops = stops or (NIGHT80 if night else DUSK80)
    g = cairo.LinearGradient(0, 0, 0, H * (RG + 0.01))
    for (p_, c_) in stops: g.add_color_stop_rgb(p_, *c_)
    ctx.rectangle(-W, -H, 3 * W, H * (RG + 0.01) + H + 2); ctx.set_source(g); ctx.fill()
    stars(ctx, T, 0.9 if night else 0.45)
    if hgl: glow(ctx, W * hgl[0], H * RG, W * 0.55, hgl[1], hgl[2])
    if sun: sun81(ctx, W * sun[0], H * sun[1], W * sun[2], T)
    if moon:
        if moon_f >= 0.995: moon2(ctx, W * moon[0], H * moon[1], W * moon[2], T, warm, face_k, glow_k, 1.0, look)
        else: moon_phase(ctx, W * moon[0], H * moon[1], W * moon[2], T, moon_f, True, 0.0, glow_k, warm)
    ridge_path(RG + 0.004, 0.006, 1.3); rgba(ctx, (0.30, 0.26, 0.58) if not night else (0.14, 0.14, 0.38), 1); ctx.fill()
    if village:
        for (fx, dy, fh) in PIN:
            tiny(ctx, W * fx, H * (RG + dy), 0.28, lambda fx=fx, dy=dy, fh=fh: pine(ctx, W * fx, H * (RG + dy), H * fh * 3.2, (0.10, 0.34, 0.44), 1))
        for (fx, dy, i) in VIL:
            tiny(ctx, W * fx, H * (RG + dy), 0.28, lambda fx=fx, dy=dy, i=i: cottage(ctx, W * fx, H * (RG + dy), W * 0.12, i, T))
    ridge_path(RG + 0.016, 0.004, 4.1)
    g = cairo.LinearGradient(0, H * RG, 0, H)
    g.add_color_stop_rgb(0, *((0.80, 0.78, 0.98) if not night else (0.44, 0.48, 0.80))); g.add_color_stop_rgb(1, *((0.50, 0.52, 0.86) if not night else (0.18, 0.22, 0.50)))
    ctx.set_source(g); ctx.fill()
    ridge_path(RG + 0.016, 0.004, 4.1); ctx.set_line_width(3 * U); rgba(ctx, WHITE, 0.5); ctx.stroke()
    if near:
        for (fx, dy, fh) in NEAR:
            pine(ctx, W * fx, H * (RG + dy) + H * fh * 0.9, H * fh, (0.08, 0.28, 0.40) if not night else (0.05, 0.14, 0.28), 1)
    for j in range(22):
        fx = (j * 0.618) % 1.0; fy = RG + 0.04 + ((j * 0.37) % 1.0) * (0.95 - RG)
        tw = 0.5 + 0.5 * math.sin(T * 3.0 + j * 1.7)
        star_path(ctx, W * fx, H * fy, 7 * U * tw, 4, 0.35); rgba(ctx, WHITE, 0.5 * tw); ctx.fill()
    if snow_a > 0: snow(ctx, T, snow_a, 0.04)

# ---------------------------------------------------------------- la chambre (Lune à la fenêtre, lit, réveil 2:47)
WIN = (0.705, 0.385, 0.235, 0.50)       # fenêtre : centre x, y, largeur (W), hauteur (H)
def bedroom(ctx, T, curtain=0.0, face_k=1.0, look=(-0.55, 0.45), beam=1.0, clock_s="2:47", mr=0.085, mdx=0.0, mdy=0.0, lamp=0.0, room_light=1.0):
    wx, wy, ww, wh = W * WIN[0], H * WIN[1], W * WIN[2], H * WIN[3]
    g = cairo.RadialGradient(wx, wy, 10, wx, wy, W * 0.95)
    g.add_color_stop_rgb(0, *mix((0.10, 0.10, 0.26), (0.24, 0.22, 0.52), room_light)); g.add_color_stop_rgb(1, 0.03, 0.03, 0.11); ctx.set_source(g); ctx.paint()
    for j in range(60):                                                   # papier peint : petites étoiles
        px_, py_ = (j % 12) * W / 11.5 + (40 * U if (j // 12) % 2 else 0), (j // 12) * H * 0.15 + 50 * U
        star_path(ctx, px_, py_, 9 * U, 5, 0.45); rgba(ctx, (0.80, 0.80, 1.0), 0.05 * room_light + 0.02); ctx.fill()
    fy = H * 0.80                                                         # plancher
    gf = cairo.LinearGradient(0, fy, 0, H); gf.add_color_stop_rgb(0, 0.18, 0.13, 0.30); gf.add_color_stop_rgb(1, 0.07, 0.05, 0.14)
    ctx.rectangle(0, fy, W, H - fy); ctx.set_source(gf); ctx.fill()
    for j in range(9):
        ctx.new_path(); ctx.move_to(W * (j / 8.0), fy); ctx.line_to(W * (j / 8.0) + (j - 4) * 60 * U, H); ctx.set_line_width(2 * U); rgba(ctx, (0.03, 0.02, 0.06), 0.5); ctx.stroke()
    ctx.rectangle(0, fy - 10 * U, W, 12 * U); rgba(ctx, (0.08, 0.06, 0.16), 1); ctx.fill()
    # dehors (ciel, toits enneigés, Lune)
    ix0, iy0 = wx - ww / 2, wy - wh / 2
    ctx.save(); ctx.new_path(); ctx.rectangle(ix0, iy0, ww, wh); ctx.clip()
    go = cairo.LinearGradient(0, iy0, 0, iy0 + wh); go.add_color_stop_rgb(0, 0.04, 0.05, 0.20); go.add_color_stop_rgb(1, 0.26, 0.24, 0.58)
    ctx.rectangle(ix0, iy0, ww, wh); ctx.set_source(go); ctx.fill()
    stars(ctx, T, 0.9)
    moon2(ctx, wx + mdx * ww, wy - 0.08 * wh + mdy * wh, W * mr, T, 0.12, face_k, 1.4, 1.0, look)
    for (rx_, rw_, rh_) in ((0.12, 0.30, 0.16), (0.48, 0.26, 0.12), (0.80, 0.34, 0.18)):     # toits
        bx = ix0 + rx_ * ww; by = iy0 + wh
        ctx.new_path(); ctx.move_to(bx - rw_ * ww / 2, by); ctx.line_to(bx - rw_ * ww / 2, by - rh_ * wh * 0.55); ctx.line_to(bx, by - rh_ * wh); ctx.line_to(bx + rw_ * ww / 2, by - rh_ * wh * 0.55); ctx.line_to(bx + rw_ * ww / 2, by); ctx.close_path()
        rgba(ctx, (0.10, 0.10, 0.28), 1); ctx.fill()
        ctx.new_path(); ctx.move_to(bx - rw_ * ww / 2, by - rh_ * wh * 0.55); ctx.line_to(bx, by - rh_ * wh); ctx.line_to(bx + rw_ * ww / 2, by - rh_ * wh * 0.55)
        ctx.set_line_width(7 * U); rgba(ctx, (0.92, 0.94, 1.0), 0.9); ctx.stroke()
        circle(ctx, bx + 0.05 * ww, by - rh_ * wh * 0.30, 6 * U, (1.0, 0.80, 0.35), 0.9)
    ctx.restore()
    # cadre de la fenêtre
    fw_ = 16 * U
    ctx.new_path(); ctx.rectangle(ix0 - fw_, iy0 - fw_, ww + 2 * fw_, wh + 2 * fw_); ctx.rectangle(ix0, iy0, ww, wh)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); rgba(ctx, (0.62, 0.62, 0.82), 1); ctx.fill(); ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.new_path(); ctx.move_to(ix0, wy + 0.30 * wh); ctx.line_to(ix0 + ww, wy + 0.30 * wh)          # traverse basse (jamais devant la Lune)
    ctx.set_line_width(9 * U); rgba(ctx, (0.62, 0.62, 0.82), 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(ix0 + 0.08 * ww, iy0 + 0.06 * wh); ctx.line_to(ix0 + 0.20 * ww, iy0 + 0.02 * wh)   # reflet sur la vitre
    ctx.move_to(ix0 + 0.06 * ww, iy0 + 0.13 * wh); ctx.line_to(ix0 + 0.28 * ww, iy0 + 0.05 * wh)
    ctx.set_line_width(5 * U); rgba(ctx, WHITE, 0.18); ctx.stroke()
    ctx.rectangle(ix0 - 34 * U, iy0 + wh + fw_, ww + 68 * U, 16 * U); rgba(ctx, (0.70, 0.70, 0.90), 1); ctx.fill()
    # rayon de Lune (vers le lit)
    if beam > 0:
        ctx.new_path(); ctx.move_to(ix0, iy0 + wh * 0.10); ctx.line_to(ix0 + ww, iy0 + wh); ctx.line_to(W * 0.42, H * 0.98); ctx.line_to(W * 0.02, H * 0.78); ctx.close_path()
        gb = cairo.LinearGradient(wx, wy, W * 0.15, H * 0.85); gb.add_color_stop_rgba(0, 0.80, 0.86, 1.0, 0.20 * beam * (1 - curtain)); gb.add_color_stop_rgba(1, 0.80, 0.86, 1.0, 0.0)
        ctx.set_source(gb); ctx.fill()
    # rideaux
    for sg in (-1, 1):
        open_w = ww * 0.20; cw = lerp(open_w, ww * 0.56, ease(curtain))
        x_edge = wx + sg * (ww / 2 + 30 * U); x_in = x_edge - sg * cw
        ctx.new_path(); ctx.move_to(x_edge + sg * 40 * U, iy0 - 50 * U); ctx.line_to(x_in, iy0 - 50 * U)
        for i in range(13):
            yy = iy0 - 50 * U + (wh + 150 * U) * i / 12
            ctx.line_to(x_in + sg * 14 * U * math.sin(i * 1.4 + T * 0.8), yy)
        ctx.line_to(x_edge + sg * 40 * U, iy0 + wh + 100 * U); ctx.close_path()
        gc = cairo.LinearGradient(x_in, 0, x_edge, 0); gc.add_color_stop_rgb(0, 0.62, 0.22, 0.42); gc.add_color_stop_rgb(1, 0.34, 0.10, 0.26)
        ctx.set_source(gc); ctx.fill()
        for i in range(5):
            xx = lerp(x_in, x_edge, (i + 0.5) / 5)
            ctx.new_path(); ctx.move_to(xx, iy0 - 50 * U); ctx.line_to(xx + 6 * U * math.sin(T + i), iy0 + wh + 100 * U); ctx.set_line_width(4 * U); rgba(ctx, (0.20, 0.04, 0.14), 0.45); ctx.stroke()
    ctx.rectangle(ix0 - 120 * U, iy0 - 64 * U, ww + 240 * U, 14 * U); rgba(ctx, (0.80, 0.68, 0.40), 1); ctx.fill()     # tringle
    # lit (vue de côté) : tête de lit, matelas, couverture avec une silhouette endormie (aucun visage)
    bx0, bx1, by = W * 0.04, W * 0.50, H * 0.66
    ctx.new_path(); rrect(ctx, bx0 - 10 * U, H * 0.44, 60 * U, H * 0.40, 26 * U); rgba(ctx, (0.40, 0.24, 0.20), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, bx0 + 4 * U, H * 0.46, 30 * U, H * 0.36, 14 * U); rgba(ctx, (0.52, 0.32, 0.26), 1); ctx.fill()
    for xx in (bx0 + 30 * U, bx1 - 20 * U):
        ctx.rectangle(xx, by + H * 0.11, 22 * U, H * 0.06); rgba(ctx, (0.30, 0.18, 0.16), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, bx0 + 40 * U, by + H * 0.03, bx1 - bx0 - 30 * U, H * 0.09, 16 * U); rgba(ctx, (0.86, 0.86, 0.96), 1); ctx.fill()
    ctx.new_path(); ell(ctx, bx0 + 150 * U, by - 8 * U, 105 * U, 44 * U, -0.05)                                  # oreiller
    gp = cairo.LinearGradient(0, by - 50 * U, 0, by + 30 * U); gp.add_color_stop_rgb(0, 1, 1, 1); gp.add_color_stop_rgb(1, 0.78, 0.80, 0.94); ctx.set_source(gp); ctx.fill()
    ctx.new_path(); ell(ctx, bx0 + 215 * U, by - 34 * U, 46 * U, 34 * U, 0.3); rgba(ctx, (0.34, 0.20, 0.14), 1); ctx.fill()   # cheveux qui dépassent
    ctx.new_path(); ctx.move_to(bx0 + 190 * U, by + H * 0.10)                                                      # couverture + forme endormie
    ctx.curve_to(bx0 + 200 * U, by - 40 * U, bx0 + 300 * U, by - 70 * U, bx0 + 380 * U, by - 52 * U)
    ctx.curve_to(bx0 + 480 * U, by - 34 * U, bx0 + 560 * U, by - 70 * U, bx0 + 640 * U, by - 58 * U)
    ctx.curve_to(bx0 + 720 * U, by - 46 * U, bx1 - 40 * U, by - 30 * U, bx1 + 10 * U, by + 10 * U)
    ctx.line_to(bx1 + 10 * U, by + H * 0.13); ctx.line_to(bx0 + 190 * U, by + H * 0.13); ctx.close_path()
    gq = cairo.LinearGradient(0, by - 70 * U, 0, by + H * 0.13); gq.add_color_stop_rgb(0, 0.36, 0.62, 0.96); gq.add_color_stop_rgb(1, 0.14, 0.30, 0.66)
    ctx.set_source(gq); ctx.fill_preserve(); ctx.set_line_width(4 * U); rgba(ctx, (0.08, 0.14, 0.36), 1); ctx.stroke()
    breath = 4 * U * math.sin(T * 1.6)
    for j in range(6):                                                    # motif étoiles sur la couverture
        sx_, sy_ = bx0 + (260 + j * 95) * U, by + (8 + 26 * (j % 2)) * U - breath * 0.5
        star_path(ctx, sx_, sy_, 13 * U, 5, 0.45); rgba(ctx, (1.0, 0.86, 0.40), 0.75); ctx.fill()
    # table de nuit + réveil
    nx, ny = W * 0.545, H * 0.70
    ctx.new_path(); rrect(ctx, nx - 70 * U, ny, 140 * U, H * 0.10 + 10 * U, 10 * U); rgba(ctx, (0.36, 0.22, 0.20), 1); ctx.fill()
    ctx.rectangle(nx - 55 * U, ny + 40 * U, 110 * U, 6 * U); rgba(ctx, (0.22, 0.12, 0.12), 1); ctx.fill()
    if clock_s:
        ctx.new_path(); rrect(ctx, nx - 62 * U, ny - 62 * U, 124 * U, 60 * U, 12 * U); rgba(ctx, (0.05, 0.05, 0.10), 1); ctx.fill_preserve(); ctx.set_line_width(3 * U); rgba(ctx, (0.40, 0.40, 0.60), 1); ctx.stroke()
        glow(ctx, nx, ny - 32 * U, 90 * U, (1.0, 0.25, 0.30), 0.30)
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(42 * U)
        e = ctx.text_extents(clock_s); ctx.move_to(nx - e.width / 2 - e.x_bearing, ny - 16 * U); rgba(ctx, (1.0, 0.32, 0.36), 1); ctx.show_text(clock_s)
    if lamp > 0: glow(ctx, nx, ny - 90 * U, 260 * U, (1.0, 0.75, 0.40), 0.25 * lamp)
    vignette(ctx, 0.45)

# ---------------------------------------------------------------- le labo du sommeil (pièce sans fenêtre)
def lab_room(ctx, T, ghost=0.0, eeg_amp=1.0, eeg_k=1.0, shade=1.0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.20, 0.26, 0.40); g.add_color_stop_rgb(1, 0.10, 0.13, 0.24); ctx.set_source(g); ctx.paint()
    for i in range(17):                                                   # carrelage du mur
        ctx.new_path(); ctx.move_to(W * i / 16, 0); ctx.line_to(W * i / 16, H * 0.80); ctx.set_line_width(2 * U); rgba(ctx, WHITE, 0.05); ctx.stroke()
    for j in range(8):
        ctx.new_path(); ctx.move_to(0, H * 0.10 * j); ctx.line_to(W, H * 0.10 * j); ctx.set_line_width(2 * U); rgba(ctx, WHITE, 0.05); ctx.stroke()
    ctx.rectangle(0, H * 0.80, W, H * 0.20); rgba(ctx, (0.12, 0.14, 0.22), 1); ctx.fill()
    ctx.rectangle(0, H * 0.80, W, 8 * U); rgba(ctx, (0.30, 0.34, 0.50), 1); ctx.fill()
    if ghost > 0:                                                         # la Lune « derrière le mur » (en pointillés)
        mx, my, mr = W * 0.32, H * 0.27, W * 0.065
        glow(ctx, mx, my, mr * 2.2, (0.80, 0.86, 1.0), 0.10 * ghost)
        ctx.new_path(); ctx.arc(mx, my, mr, 0, 2 * math.pi); ctx.set_dash([14 * U, 12 * U]); ctx.set_line_width(5 * U); rgba(ctx, (0.85, 0.90, 1.0), 0.75 * ghost); ctx.stroke(); ctx.set_dash([])
        bx_, by_ = mx, my
        ctx.new_path(); ctx.move_to(bx_ - 0.55 * mr, by_ - 0.55 * mr); ctx.line_to(bx_ + 0.55 * mr, by_ + 0.55 * mr); ctx.move_to(bx_ + 0.55 * mr, by_ - 0.55 * mr); ctx.line_to(bx_ - 0.55 * mr, by_ + 0.55 * mr)
        ctx.set_line_width(14 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, CORAL, 0.9 * ghost); ctx.stroke()
    # lit d'hôpital simple + forme endormie (aucun visage)
    bx0, bx1, by = W * 0.08, W * 0.52, H * 0.64
    ctx.new_path(); rrect(ctx, bx0, H * 0.46, 26 * U, H * 0.34, 10 * U); rgba(ctx, (0.75, 0.78, 0.86), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, bx0 + 20 * U, by + 20 * U, bx1 - bx0, H * 0.07, 12 * U); rgba(ctx, (0.92, 0.94, 1.0), 1); ctx.fill()
    for xx in (bx0 + 40 * U, bx1 - 10 * U):
        ctx.rectangle(xx, by + H * 0.09, 14 * U, H * 0.09); rgba(ctx, (0.60, 0.64, 0.74), 1); ctx.fill()
    ctx.new_path(); ell(ctx, bx0 + 120 * U, by + 6 * U, 85 * U, 34 * U); rgba(ctx, WHITE, 1); ctx.fill()
    ctx.new_path(); ell(ctx, bx0 + 170 * U, by - 20 * U, 40 * U, 30 * U, 0.3); rgba(ctx, (0.22, 0.14, 0.10), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(bx0 + 150 * U, by + H * 0.08); ctx.curve_to(bx0 + 170 * U, by - 30 * U, bx0 + 300 * U, by - 50 * U, bx0 + 420 * U, by - 36 * U)
    ctx.curve_to(bx0 + 560 * U, by - 24 * U, bx1, by - 30 * U, bx1 + 20 * U, by + 20 * U); ctx.line_to(bx1 + 20 * U, by + H * 0.09); ctx.close_path()
    gq = cairo.LinearGradient(0, by - 50 * U, 0, by + H * 0.09); gq.add_color_stop_rgb(0, 0.50, 0.80, 0.86); gq.add_color_stop_rgb(1, 0.22, 0.50, 0.60); ctx.set_source(gq); ctx.fill()
    ctx.new_path(); ctx.move_to(bx0 + 175 * U, by - 40 * U); ctx.curve_to(W * 0.30, H * 0.44, W * 0.55, H * 0.42, W * 0.64, H * 0.40)   # fils des électrodes
    ctx.set_line_width(4 * U); rgba(ctx, (0.95, 0.80, 0.30), 0.8); ctx.stroke()
    # moniteur EEG
    mx0, my0, mw, mh = W * 0.62, H * 0.28, W * 0.30, H * 0.30
    ctx.rectangle(mx0 + mw * 0.45, my0 + mh, mw * 0.10, H * 0.22); rgba(ctx, (0.40, 0.44, 0.56), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, mx0, my0, mw, mh, 18 * U); rgba(ctx, (0.06, 0.08, 0.14), 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, (0.50, 0.56, 0.70), 1); ctx.stroke()
    ctx.save(); ctx.new_path(); rrect(ctx, mx0 + 12 * U, my0 + 12 * U, mw - 24 * U, mh - 24 * U, 10 * U); ctx.clip()
    for row, (col, fq) in enumerate(((GREEN, 9.0), (CYAN, 4.0), (PINK, 1.6))):
        yy = my0 + mh * (0.25 + 0.25 * row)
        ctx.new_path()
        for i in range(121):
            xx = mx0 + mw * i / 120
            amp = (mh * 0.09) * (eeg_amp if row == 2 else 0.6)
            v = math.sin(fq * (i / 120 * 6.28) * 3 - T * 4 + row) * amp * (0.7 + 0.3 * math.sin(i * 0.7 + row))
            (ctx.move_to if i == 0 else ctx.line_to)(xx, yy + v)
        ctx.set_line_width(4 * U); rgba(ctx, col, 0.9 * eeg_k); ctx.stroke()
    ctx.restore()
    vignette(ctx, 0.40 * shade)

# ================================================================ s81_b.py

# ---------------------------------------------------------------- silhouettes et objets propres à l'ép. 081 (aucun visage)
SIL2 = (0.04, 0.04, 0.13)
def _poly(ctx, x, y, h, pts):
    """Chemin à partir d'une liste d'ordres en unités de h : ('m', dx, dy), ('l', dx, dy), ('c', dx1, dy1, dx2, dy2, dx, dy)."""
    ctx.new_path()
    for o in pts:
        if o[0] == "m": ctx.move_to(x + o[1] * h, y + o[2] * h)
        elif o[0] == "l": ctx.line_to(x + o[1] * h, y + o[2] * h)
        else: ctx.curve_to(x + o[1] * h, y + o[2] * h, x + o[3] * h, y + o[4] * h, x + o[5] * h, y + o[6] * h)
    ctx.close_path()

def rim_fill(ctx, x0, x1, col, rim, ra=0.55):
    """Remplit le chemin courant d'une couleur sombre + liseré de lumière vers x1."""
    path = ctx.copy_path()
    rgba(ctx, col, 1); ctx.fill()
    ctx.save(); ctx.new_path(); ctx.append_path(path); ctx.clip()
    g = cairo.LinearGradient(x0, 0, x1, 0); g.add_color_stop_rgba(0, *rim, 0); g.add_color_stop_rgba(0.78, *rim, 0); g.add_color_stop_rgba(1, *rim, ra)
    ctx.rectangle(min(x0, x1) - W, -H, 3 * W, 3 * H); ctx.set_source(g); ctx.fill(); ctx.restore()

WOLF = [("m", -0.40, 0.0), ("c", -0.60, -0.01, -0.80, -0.06, -0.74, -0.20), ("c", -0.66, -0.17, -0.54, -0.20, -0.44, -0.30),
        ("c", -0.38, -0.44, -0.22, -0.55, -0.07, -0.62), ("c", -0.02, -0.70, 0.00, -0.80, 0.02, -0.86), ("l", 0.00, -1.00), ("l", 0.09, -0.91),
        ("c", 0.15, -0.94, 0.21, -1.00, 0.29, -1.08), ("l", 0.28, -1.03), ("l", 0.21, -0.98), ("l", 0.27, -0.97),
        ("c", 0.21, -0.91, 0.16, -0.84, 0.12, -0.76), ("c", 0.17, -0.62, 0.21, -0.46, 0.18, -0.32), ("l", 0.20, -0.05),
        ("c", 0.22, -0.01, 0.30, 0.0, 0.30, 0.0), ("l", 0.11, 0.0), ("l", 0.09, -0.20), ("c", 0.02, -0.23, -0.10, -0.21, -0.18, -0.18),
        ("c", -0.21, -0.10, -0.22, -0.03, -0.17, 0.0)]
def wolf(ctx, x, y, h, T, a=1.0, rim=(0.80, 0.86, 1.0)):
    """Loup assis qui hurle (silhouette, vers la droite) ; (x, y) = pattes au sol, h = hauteur jusqu'au museau."""
    ctx.push_group()
    br = 0.006 * math.sin(T * 2.2)
    _poly(ctx, x, y, h * (1 + br), WOLF); rim_fill(ctx, x - 0.6 * h, x + 0.3 * h, SIL2, rim, 0.6)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def rock(ctx, x, y, w, h, col=(0.08, 0.08, 0.20), rim=(0.70, 0.76, 1.0)):
    _poly(ctx, x, y, 1.0, [("m", -0.55 * w, 0.05 * h), ("c", -0.50 * w, -0.40 * h, -0.30 * w, -0.95 * h, -0.05 * w, -h),
                           ("c", 0.25 * w, -1.02 * h, 0.45 * w, -0.70 * h, 0.58 * w, 0.05 * h)])
    rim_fill(ctx, x - 0.5 * w, x + 0.6 * w, col, rim, 0.35)

def person_sil(ctx, x, y, h, col=SIL2, a=1.0, arm=0.0, lean=0.0):
    """Personne debout, simple silhouette (de face) ; (x, y) = pieds."""
    u = h / 10.0
    ctx.save(); ctx.translate(x, y); ctx.rotate(lean); ctx.translate(-x, -y)
    rgba(ctx, col, a)
    ctx.new_path(); ctx.arc(x, y - 8.9 * u, 1.05 * u, 0, 2 * math.pi); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 1.6 * u, y - 4.2 * u); ctx.curve_to(x - 1.7 * u, y - 7.4 * u, x - 0.6 * u, y - 7.7 * u, x, y - 7.7 * u)
    ctx.curve_to(x + 0.6 * u, y - 7.7 * u, x + 1.7 * u, y - 7.4 * u, x + 1.6 * u, y - 4.2 * u); ctx.line_to(x + 1.1 * u, y); ctx.line_to(x + 0.15 * u, y)
    ctx.line_to(x, y - 3.4 * u); ctx.line_to(x - 0.15 * u, y); ctx.line_to(x - 1.1 * u, y); ctx.close_path(); ctx.fill()
    if arm:
        ctx.new_path(); ctx.move_to(x + 1.3 * u, y - 6.9 * u); ctx.line_to(x + 1.3 * u + 2.6 * u * math.cos(-arm), y - 6.9 * u + 2.6 * u * math.sin(-arm))
        ctx.set_line_width(0.9 * u); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.restore()

def seated_sil(ctx, x, y, h, col=SIL2, a=1.0, flip=False):
    """Personne assise (de profil), silhouette ; (x, y) = bas du siège."""
    u = h / 10.0; s = -1 if flip else 1
    rgba(ctx, col, a)
    ctx.new_path(); ctx.arc(x + s * 0.4 * u, y - 8.6 * u, 1.2 * u, 0, 2 * math.pi); ctx.fill()
    ctx.new_path(); ctx.move_to(x - s * 1.4 * u, y); ctx.curve_to(x - s * 1.8 * u, y - 4.0 * u, x - s * 1.2 * u, y - 7.2 * u, x + s * 0.4 * u, y - 7.3 * u)
    ctx.curve_to(x + s * 1.6 * u, y - 7.0 * u, x + s * 1.8 * u, y - 4.5 * u, x + s * 2.0 * u, y - 3.2 * u)
    ctx.line_to(x + s * 4.2 * u, y - 2.6 * u); ctx.line_to(x + s * 4.4 * u, y); ctx.close_path(); ctx.fill()

def lion_sil(ctx, x, y, h, T, a=1.0, rim=(1.0, 0.86, 0.62), crouch=0.0, walk=0.0):
    """Lion de profil (vers la droite), silhouette à crinière ; (x, y) = pattes au sol, h = hauteur au garrot."""
    ctx.push_group()
    u = h; cy = y - (0.62 - 0.22 * crouch) * u
    sw = math.sin(T * 5) * walk
    rgba(ctx, SIL2, 1)
    for (lx, ph) in ((-0.62, 0.0), (-0.48, 3.1), (0.38, 3.1), (0.52, 0.0)):         # pattes
        dx = 0.06 * u * math.sin(T * 5 + ph) * walk
        ctx.new_path(); ctx.move_to(x + lx * u, cy); ctx.line_to(x + lx * u + dx, y - 0.04 * u); ctx.set_line_width(0.16 * u); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.new_path(); ell(ctx, x + lx * u + dx + 0.04 * u, y - 0.04 * u, 0.09 * u, 0.05 * u); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.08 * u, cy - 0.02 * u, 0.78 * u, 0.30 * u, -0.04 * crouch); ctx.fill()     # corps
    ctx.new_path(); ctx.move_to(x - 0.82 * u, cy - 0.08 * u)                                                  # queue + touffe
    ctx.curve_to(x - 1.15 * u, cy + 0.05 * u, x - 1.10 * u, cy + 0.40 * u + 0.04 * u * sw, x - 1.30 * u, cy + 0.45 * u)
    ctx.set_line_width(0.07 * u); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 1.32 * u, cy + 0.47 * u, 0.08 * u, 0.06 * u); ctx.fill()
    hx, hy = x + 0.78 * u, cy - (0.38 - 0.25 * crouch) * u                                                   # crinière + tête
    ctx.new_path()
    for i in range(29):
        an = i * 2 * math.pi / 28; rr = 0.42 * u * (1 + 0.10 * math.sin(i * 2.7 + 0.5))
        (ctx.move_to if i == 0 else ctx.line_to)(hx - 0.08 * u + math.cos(an) * rr, hy + math.sin(an) * rr * 1.08)
    ctx.close_path(); ctx.fill()
    ctx.new_path(); ctx.move_to(hx + 0.10 * u, hy - 0.18 * u); ctx.curve_to(hx + 0.42 * u, hy - 0.20 * u, hx + 0.52 * u, hy - 0.02 * u, hx + 0.54 * u, hy + 0.10 * u)
    ctx.curve_to(hx + 0.50 * u, hy + 0.22 * u, hx + 0.30 * u, hy + 0.24 * u, hx + 0.12 * u, hy + 0.20 * u); ctx.close_path(); ctx.fill()
    ctx.new_path(); ctx.arc(hx + 0.02 * u, hy - 0.30 * u, 0.08 * u, 0, 2 * math.pi); ctx.fill()                    # oreille
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.save(); ctx.new_path(); ell(ctx, hx - 0.08 * u, hy, 0.42 * u, 0.45 * u); ctx.clip()                      # liseré doré côté Lune
    g = cairo.LinearGradient(hx - 0.2 * u, 0, hx + 0.40 * u, 0); g.add_color_stop_rgba(0, *rim, 0); g.add_color_stop_rgba(1, *rim, 0.45 * a)
    ctx.rectangle(hx - u, hy - u, 2 * u, 2 * u); ctx.set_source(g); ctx.fill(); ctx.restore()

def antelope_sil(ctx, x, y, h, T, a=1.0, flip=False, alert=0.0):
    """Antilope (impala) de profil ; (x, y) = sabots ; flip = tournée vers la gauche ; alert = tête levée."""
    u = h; s = -1 if flip else 1
    ctx.save(); ctx.translate(x, y); ctx.scale(s, 1); ctx.translate(-x, -y)
    rgba(ctx, SIL2, a)
    cy = y - 0.62 * u
    for lx in (-0.32, -0.22, 0.24, 0.34):
        ctx.new_path(); ctx.move_to(x + lx * u, cy); ctx.line_to(x + lx * u, y); ctx.set_line_width(0.05 * u); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ctx.new_path(); ell(ctx, x, cy - 0.04 * u, 0.42 * u, 0.17 * u); ctx.fill()
    ny = lerp(0.30, 0.48, alert)
    ctx.new_path(); ctx.move_to(x + 0.30 * u, cy - 0.10 * u); ctx.line_to(x + 0.46 * u, cy - ny * u); ctx.set_line_width(0.10 * u); ctx.stroke()
    ctx.new_path(); ell(ctx, x + 0.53 * u, cy - (ny + 0.03) * u, 0.11 * u, 0.06 * u, 0.4); ctx.fill()
    for dx in (0.0, 0.05):                                                                                       # cornes en lyre
        ctx.new_path(); ctx.move_to(x + (0.46 + dx) * u, cy - (ny + 0.05) * u)
        ctx.curve_to(x + (0.40 + dx) * u, cy - (ny + 0.20) * u, x + (0.52 + dx) * u, cy - (ny + 0.28) * u, x + (0.46 + dx) * u, cy - (ny + 0.38) * u)
        ctx.set_line_width(0.025 * u); ctx.stroke()
    ctx.restore()

def acacia(ctx, x, y, h, col=SIL2, a=1.0):
    rgba(ctx, col, a)
    ctx.new_path(); ctx.move_to(x - 0.04 * h, y); ctx.curve_to(x - 0.03 * h, y - 0.4 * h, x - 0.10 * h, y - 0.62 * h, x - 0.30 * h, y - 0.78 * h)
    ctx.line_to(x - 0.26 * h, y - 0.80 * h); ctx.curve_to(x - 0.06 * h, y - 0.68 * h, x + 0.0 * h, y - 0.62 * h, x + 0.02 * h, y - 0.70 * h)
    ctx.curve_to(x + 0.10 * h, y - 0.74 * h, x + 0.22 * h, y - 0.78 * h, x + 0.30 * h, y - 0.80 * h); ctx.line_to(x + 0.32 * h, y - 0.78 * h)
    ctx.curve_to(x + 0.12 * h, y - 0.66 * h, x + 0.05 * h, y - 0.40 * h, x + 0.05 * h, y); ctx.close_path(); ctx.fill()
    ctx.new_path(); ell(ctx, x, y - 0.86 * h, 0.62 * h, 0.12 * h); ctx.fill()
    for dx in (-0.35, 0.0, 0.32):
        ctx.new_path(); ell(ctx, x + dx * h, y - 0.93 * h, 0.26 * h, 0.08 * h); ctx.fill()

def hut(ctx, x, y, w, col=(0.36, 0.24, 0.20), roof=(0.62, 0.46, 0.24), lit=0.0, T=0.0):
    """Case ronde au toit de chaume conique ; (x, y) = bas du mur."""
    h = 0.55 * w
    ctx.new_path(); ctx.rectangle(x - w / 2, y - h, w, h); rgba(ctx, col, 1); ctx.fill()
    ctx.new_path(); ell(ctx, x, y, w / 2, 0.08 * w); rgba(ctx, col, 1); ctx.fill()
    ctx.new_path(); rrect(ctx, x - 0.10 * w, y - 0.42 * w, 0.20 * w, 0.42 * w, 0.08 * w); rgba(ctx, mix((0.05, 0.04, 0.06), (1.0, 0.62, 0.22), lit), 1); ctx.fill()
    if lit > 0: glow(ctx, x, y - 0.2 * w, 0.4 * w, (1.0, 0.6, 0.2), 0.35 * lit * (0.85 + 0.15 * math.sin(T * 7)))
    ctx.new_path(); ctx.move_to(x - 0.68 * w, y - h + 0.04 * w); ctx.line_to(x, y - h - 0.62 * w); ctx.line_to(x + 0.68 * w, y - h + 0.04 * w); ctx.close_path(); rgba(ctx, roof, 1); ctx.fill()
    for j in range(6):
        fx = -0.55 + j * 0.22
        ctx.new_path(); ctx.move_to(x, y - h - 0.60 * w); ctx.line_to(x + fx * w, y - h + 0.02 * w); ctx.set_line_width(max(1.0, 0.012 * w)); rgba(ctx, mix(roof, (0, 0, 0), 0.35), 0.8); ctx.stroke()

def savanna(ctx, T, stops, y0=0.70, moon=None, moon_f=1.0, warm=0.4, glow_k=1.0, trees=((0.14, 0.26), (0.83, 0.30)), ground=((0.20, 0.16, 0.24), (0.08, 0.06, 0.12))):
    g = cairo.LinearGradient(0, 0, 0, H * y0)
    for (p_, c_) in stops: g.add_color_stop_rgb(p_, *c_)
    ctx.rectangle(-W, -H, 3 * W, H * y0 + H); ctx.set_source(g); ctx.fill()
    stars(ctx, T, 0.7)
    if moon:
        if moon_f >= 0.995: moon2(ctx, W * moon[0], H * moon[1], W * moon[2], T, warm, 0.0, glow_k)
        else: moon_phase(ctx, W * moon[0], H * moon[1], W * moon[2], T, moon_f, False, 0.0, glow_k, warm)
    ctx.new_path(); ctx.move_to(-W * 0.1, H * y0)
    for i in range(41): ctx.line_to(W * (i / 40), H * (y0 - 0.012 * math.sin(i * 0.7) - 0.008 * math.sin(i * 1.9)))
    ctx.line_to(W * 1.1, H * y0); ctx.line_to(W * 1.1, H * 1.1); ctx.line_to(-W * 0.1, H * 1.1); ctx.close_path()
    gg = cairo.LinearGradient(0, H * y0, 0, H); gg.add_color_stop_rgb(0, *ground[0]); gg.add_color_stop_rgb(1, *ground[1]); ctx.set_source(gg); ctx.fill()
    for (fx, fh) in trees: acacia(ctx, W * fx, H * (y0 + 0.01), H * fh)
    for j in range(40):                                                     # herbes hautes
        gx = W * ((j * 0.137) % 1.0); gy = H * (y0 + 0.02 + 0.25 * ((j * 0.61) % 1.0))
        ctx.new_path(); ctx.move_to(gx, gy); ctx.line_to(gx + 6 * U * math.sin(T * 1.5 + j), gy - 26 * U); ctx.set_line_width(3 * U); rgba(ctx, (0.30, 0.24, 0.20), 0.6); ctx.stroke()

def campfire(ctx, x, y, s, T, a=1.0):
    glow(ctx, x, y - 0.4 * s, 3.2 * s, (1.0, 0.55, 0.18), 0.40 * a * (0.9 + 0.1 * math.sin(T * 9)))
    for an in (-0.35, 0.35):
        ctx.save(); ctx.translate(x, y); ctx.rotate(an); ctx.new_path(); rrect(ctx, -0.9 * s, -0.12 * s, 1.8 * s, 0.24 * s, 0.1 * s); rgba(ctx, (0.30, 0.18, 0.10), a); ctx.fill(); ctx.restore()
    for i, col in enumerate(((1.0, 0.36, 0.10), (1.0, 0.66, 0.16), (1.0, 0.92, 0.55))):
        f = 1 - 0.28 * i; wob = 0.08 * s * math.sin(T * 11 + i * 2)
        ctx.new_path(); ctx.move_to(x - 0.55 * s * f, y - 0.05 * s)
        ctx.curve_to(x - 0.60 * s * f, y - 0.70 * s * f, x - 0.10 * s + wob, y - 1.00 * s * f, x + wob, y - 1.55 * s * f)
        ctx.curve_to(x + 0.20 * s + wob, y - 1.0 * s * f, x + 0.62 * s * f, y - 0.6 * s * f, x + 0.55 * s * f, y - 0.05 * s); ctx.close_path(); rgba(ctx, col, a); ctx.fill()
    for j in range(5):
        u_ = (T * 0.8 + j * 0.2) % 1.0
        circle(ctx, x + 0.4 * s * math.sin(j * 2.3 + T), y - (1.2 + 2.0 * u_) * s, 0.06 * s, (1.0, 0.7, 0.3), a * (1 - u_))

def beetle(ctx, x, y, s, T, ang=0.0, push=1.0):
    """Bousier de profil qui pousse sa boule à reculons (tête en bas) ; (x, y) = centre de la boule au sol, s = rayon de la boule."""
    rot = T * 2.0 * push
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    g = cairo.RadialGradient(-0.3 * s, -0.4 * s, 0.1 * s, 0, 0, s); g.add_color_stop_rgb(0, 0.62, 0.44, 0.26); g.add_color_stop_rgb(1, 0.30, 0.18, 0.10)
    ctx.new_path(); ctx.arc(0, 0, s, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for i in range(7):                                                       # grain de la boule (tourne)
        an = rot + i * 0.9; rr = s * (0.35 + 0.08 * (i % 3))
        circle(ctx, math.cos(an) * rr, math.sin(an) * rr, 0.07 * s, (0.22, 0.12, 0.06), 0.8)
    bx, by = -1.25 * s, 0.10 * s                                              # le bousier, à gauche de la boule
    ctx.save(); ctx.translate(bx, by); ctx.rotate(-0.55)
    ink = (0.03, 0.04, 0.08)
    bob = 0.03 * s * math.sin(T * 10)
    for (lx, ly, ex_, ey_) in ((0.20, 0.10, 0.95, -0.45), (0.05, 0.15, 0.80, -0.10), (-0.10, 0.18, -0.30, 0.62), (-0.30, 0.15, -0.70, 0.55)):
        ctx.new_path(); ctx.move_to(lx * s, ly * s); ctx.line_to(lerp(lx, ex_, 0.55) * s, (lerp(ly, ey_, 0.55) - 0.12) * s + bob); ctx.line_to(ex_ * s, ey_ * s)
        ctx.set_line_width(0.07 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, ink, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, 0.05 * s, -0.05 * s, 0.55 * s, 0.36 * s)
    gb = cairo.LinearGradient(0, -0.4 * s, 0, 0.3 * s); gb.add_color_stop_rgb(0, 0.30, 0.34, 0.62); gb.add_color_stop_rgb(1, 0.04, 0.05, 0.12)
    ctx.set_source(gb); ctx.fill()
    ctx.new_path(); ctx.move_to(0.05 * s, -0.40 * s); ctx.line_to(0.05 * s, 0.28 * s); ctx.set_line_width(0.02 * s); rgba(ctx, (0.6, 0.7, 1.0), 0.5); ctx.stroke()
    ctx.new_path(); ell(ctx, -0.18 * s, -0.25 * s, 0.18 * s, 0.06 * s, -0.4); rgba(ctx, WHITE, 0.45); ctx.fill()
    ctx.new_path(); ell(ctx, -0.58 * s, 0.02 * s, 0.20 * s, 0.17 * s); rgba(ctx, ink, 1); ctx.fill()             # tête (pelle)
    ctx.new_path(); ctx.move_to(-0.72 * s, -0.08 * s); ctx.line_to(-0.86 * s, 0.05 * s); ctx.line_to(-0.70 * s, 0.10 * s); ctx.close_path(); ctx.fill()
    ctx.restore(); ctx.restore()

def coral_branch(ctx, x, y, L, ang, depth, col, T, ph=0.0):
    if depth == 0 or L < 3 * U: return
    sway = 0.04 * math.sin(T * 1.2 + ph + depth)
    x1, y1 = x + math.cos(ang + sway) * L, y + math.sin(ang + sway) * L
    ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x1, y1); ctx.set_line_width(max(2.0, L * 0.22)); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, 1); ctx.stroke()
    coral_branch(ctx, x1, y1, L * 0.72, ang - 0.42, depth - 1, mix(col, WHITE, 0.08), T, ph + 1.3)
    coral_branch(ctx, x1, y1, L * 0.70, ang + 0.38, depth - 1, mix(col, WHITE, 0.08), T, ph + 2.1)
    if depth == 1: circle(ctx, x1, y1, max(2.0, L * 0.18), mix(col, WHITE, 0.35), 1)

def brain_coral(ctx, x, y, r, col=(0.95, 0.62, 0.30)):
    ctx.new_path(); ctx.arc(x, y, r, math.pi, 2 * math.pi); ctx.close_path()
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.6 * r, 0.1 * r, x, y - 0.3 * r, r); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.3)); g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.35))
    ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, math.pi, 2 * math.pi); ctx.close_path(); ctx.clip()
    for i in range(7):
        ctx.new_path()
        for j in range(25):
            xx = x - r + 2 * r * j / 24; yy = y - r * (0.15 + 0.13 * i) + 0.05 * r * math.sin(j * 1.3 + i)
            (ctx.move_to if j == 0 else ctx.line_to)(xx, yy)
        ctx.set_line_width(0.03 * r); rgba(ctx, mix(col, (0, 0, 0), 0.45), 0.7); ctx.stroke()
    ctx.restore()

def fan_coral(ctx, x, y, h, T, col=(0.72, 0.36, 0.95)):
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.05 * math.sin(T * 0.9))
    ctx.new_path(); ell(ctx, 0, -0.55 * h, 0.42 * h, 0.50 * h); rgba(ctx, col, 0.35); ctx.fill()
    for i in range(9):
        an = -math.pi / 2 + (i - 4) * 0.16
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(math.cos(an) * 0.4 * h, math.sin(an) * 0.4 * h, math.cos(an) * 0.8 * h, math.sin(an) * 0.9 * h, math.cos(an) * 0.42 * h * 1.9, math.sin(an) * h)
        ctx.set_line_width(4 * U); rgba(ctx, col, 0.95); ctx.stroke()
    ctx.restore()

def reef(ctx, T, spawn=0.0, beams=1.0):
    """Récif de nuit sous la pleine Lune : rayons de lune, coraux, ponte (petites billes roses qui montent)."""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.06, 0.26, 0.46); g.add_color_stop_rgb(0.55, 0.03, 0.12, 0.30); g.add_color_stop_rgb(1, 0.02, 0.05, 0.14)
    ctx.set_source(g); ctx.paint()
    ctx.new_path()                                                            # surface (vue d'en dessous) + reflet de la Lune
    for i in range(41): (ctx.move_to if i == 0 else ctx.line_to)(W * i / 40, H * (0.085 + 0.006 * math.sin(i * 0.9 + T * 1.5)))
    ctx.line_to(W, 0); ctx.line_to(0, 0); ctx.close_path(); rgba(ctx, (0.20, 0.50, 0.72), 0.55); ctx.fill()
    glow(ctx, W * 0.62, H * 0.06, W * 0.12, (0.85, 0.95, 1.0), 0.55)
    for i in range(6):                                                        # rayons de Lune
        x0 = W * (0.50 + 0.05 * i + 0.01 * math.sin(T * 0.7 + i)); wd = W * (0.02 + 0.01 * (i % 2))
        ctx.new_path(); ctx.move_to(x0 - wd, H * 0.08); ctx.line_to(x0 + wd, H * 0.08); ctx.line_to(x0 - W * 0.22 + 3 * wd, H * 0.95); ctx.line_to(x0 - W * 0.22, H * 0.95); ctx.close_path()
        gb = cairo.LinearGradient(0, H * 0.08, 0, H * 0.95); gb.add_color_stop_rgba(0, 0.80, 0.92, 1.0, 0.16 * beams); gb.add_color_stop_rgba(1, 0.80, 0.92, 1.0, 0.0)
        ctx.set_source(gb); ctx.fill()
    ctx.new_path(); ctx.move_to(0, H * 0.80)                                   # fond de sable
    for i in range(41): ctx.line_to(W * i / 40, H * (0.80 - 0.03 * math.sin(i * 0.5) - 0.02 * math.sin(i * 1.3)))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    gs = cairo.LinearGradient(0, H * 0.76, 0, H); gs.add_color_stop_rgb(0, 0.30, 0.34, 0.50); gs.add_color_stop_rgb(1, 0.10, 0.12, 0.24); ctx.set_source(gs); ctx.fill()
    fan_coral(ctx, W * 0.10, H * 0.80, H * 0.36, T)
    brain_coral(ctx, W * 0.30, H * 0.80, W * 0.09)
    coral_branch(ctx, W * 0.47, H * 0.80, H * 0.13, -math.pi / 2, 5, (1.0, 0.42, 0.62), T)
    brain_coral(ctx, W * 0.66, H * 0.81, W * 0.07, (0.40, 0.80, 0.62))
    coral_branch(ctx, W * 0.82, H * 0.80, H * 0.11, -math.pi / 2 - 0.1, 5, (1.0, 0.62, 0.30), T, 1.0)
    fan_coral(ctx, W * 0.95, H * 0.80, H * 0.28, T, (0.30, 0.70, 1.0))
    if spawn > 0:
        rng = _rnd.Random(383)
        for i in range(140):
            x0 = W * rng.uniform(0.05, 0.95); sp = rng.uniform(0.04, 0.10); ph = rng.random()
            u_ = (ph + T * sp) % 1.0
            yy = H * lerp(0.80, 0.10, u_); xx = x0 + 18 * U * math.sin(T * 1.3 + i)
            col = (1.0, 0.56, 0.66) if i % 3 else (1.0, 0.78, 0.40)
            circle(ctx, xx, yy, rng.uniform(4, 8) * U, col, spawn * (0.4 + 0.6 * (1 - u_)))

def hospital(ctx, x, y, w, h, T, flash=1.0):
    """Urgences de nuit : bâtiment aux fenêtres éclairées, croix rouge lumineuse, ambulance au gyrophare."""
    ctx.new_path(); ctx.rectangle(x - w / 2, y - h, w, h)
    g = cairo.LinearGradient(0, y - h, 0, y); g.add_color_stop_rgb(0, 0.66, 0.70, 0.86); g.add_color_stop_rgb(1, 0.40, 0.44, 0.62); ctx.set_source(g); ctx.fill()
    ctx.rectangle(x - w / 2 - 10 * U, y - h - 14 * U, w + 20 * U, 18 * U); rgba(ctx, (0.30, 0.32, 0.46), 1); ctx.fill()
    for r_ in range(4):
        for c_ in range(8):
            wx_ = x - w / 2 + w * (0.08 + 0.115 * c_); wy_ = y - h + h * (0.10 + 0.17 * r_)
            on = (r_ * 8 + c_) % 3 != 1
            ctx.rectangle(wx_, wy_, w * 0.07, h * 0.10); rgba(ctx, (1.0, 0.88, 0.55) if on else (0.18, 0.20, 0.34), 1); ctx.fill()
    ctx.rectangle(x - w * 0.18, y - h * 0.22, w * 0.36, h * 0.22); rgba(ctx, (0.85, 0.95, 1.0), 1); ctx.fill()   # entrée vitrée
    cx_, cy_, cs = x + w * 0.34, y - h * 1.0 - 70 * U, 60 * U                                                     # croix lumineuse sur le toit
    glow(ctx, cx_, cy_, cs * 2.2, (1.0, 0.2, 0.25), 0.40)
    ctx.rectangle(cx_ - cs / 2, cy_ - cs * 0.17, cs, cs * 0.34); ctx.rectangle(cx_ - cs * 0.17, cy_ - cs / 2, cs * 0.34, cs); rgba(ctx, (1.0, 0.24, 0.28), 1); ctx.fill()
    ax, ay = x - w * 0.30, y + 6 * U                                                                               # ambulance
    ctx.new_path(); rrect(ctx, ax - 120 * U, ay - 110 * U, 240 * U, 92 * U, 14 * U); rgba(ctx, (0.96, 0.96, 1.0), 1); ctx.fill()
    ctx.rectangle(ax - 120 * U, ay - 64 * U, 240 * U, 16 * U); rgba(ctx, (1.0, 0.30, 0.30), 1); ctx.fill()
    for wx_ in (-70, 70): circle(ctx, ax + wx_ * U, ay - 16 * U, 24 * U, (0.10, 0.10, 0.16), 1)
    for i, col in enumerate(((1.0, 0.2, 0.25), (0.2, 0.5, 1.0))):
        on = (int(T * 6) + i) % 2
        ctx.rectangle(ax - 40 * U + i * 40 * U, ay - 126 * U, 36 * U, 16 * U); rgba(ctx, col, 1); ctx.fill()
        if on: glow(ctx, ax - 22 * U + i * 40 * U, ay - 118 * U, 160 * U, col, 0.55 * flash)

def paper(ctx, x, y, w, rot=0.0, a=1.0, lines=5, col=WHITE):
    h = 1.30 * w
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); rrect(ctx, -w / 2 + 4 * U, -h / 2 + 6 * U, w, h, 6 * U); rgba(ctx, (0, 0, 0.05), 0.35 * a); ctx.fill()
    ctx.new_path(); rrect(ctx, -w / 2, -h / 2, w, h, 6 * U); rgba(ctx, col, a); ctx.fill()
    for i in range(lines):
        ww = w * (0.70 if i % 3 else 0.48)
        ctx.new_path(); ctx.move_to(-w * 0.35, -h * 0.32 + i * h * 0.14); ctx.line_to(-w * 0.35 + ww, -h * 0.32 + i * h * 0.14)
        ctx.set_line_width(max(1.5, 0.045 * w)); rgba(ctx, (0.45, 0.50, 0.66), 0.8 * a); ctx.stroke()
    ctx.restore()

def bundle(ctx, x, y, s, col=(0.62, 0.80, 1.0), cap=(1.0, 0.70, 0.80)):
    """Nouveau-né emmailloté vu de dos (aucun visage) : couverture + bonnet ; (x, y) = centre."""
    ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.55 * s, -0.1)
    g = cairo.LinearGradient(x, y - 0.5 * s, x, y + 0.5 * s); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.35)); g.add_color_stop_rgb(1, *mix(col, (0, 0, 0.1), 0.25))
    ctx.set_source(g); ctx.fill()
    for k_ in (-0.3, 0.15):
        ctx.new_path(); ctx.arc(x + k_ * s, y + 0.9 * s, 1.0 * s, 1.30 * math.pi, 1.62 * math.pi); ctx.set_line_width(0.05 * s); rgba(ctx, mix(col, (0, 0, 0.2), 0.4), 0.6); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.85 * s, y - 0.12 * s, 0.38 * s, 0.34 * s); rgba(ctx, cap, 1); ctx.fill()                      # bonnet
    circle(ctx, x - 1.18 * s, y - 0.20 * s, 0.10 * s, mix(cap, WHITE, 0.4), 1)

def crib(ctx, x, y, w, T, col=(0.86, 0.80, 0.94)):
    h = 0.42 * w
    ctx.rectangle(x - w / 2, y - h, w, 0.10 * h); rgba(ctx, col, 1); ctx.fill()
    ctx.rectangle(x - w / 2, y - 0.12 * h, w, 0.12 * h); rgba(ctx, col, 1); ctx.fill()
    for i in range(9):
        xx = x - w / 2 + w * i / 8
        ctx.rectangle(xx - 3 * U, y - h, 6 * U, h); rgba(ctx, col, 0.9); ctx.fill()
    for lx in (-0.46, 0.46):
        ctx.rectangle(x + lx * w - 6 * U, y, 12 * U, 0.35 * h); rgba(ctx, mix(col, (0, 0, 0), 0.3), 1); ctx.fill()

def tablet_stone(ctx, x, y, w, h, s, k=1.0):
    """Tablette de pierre gravée (lettres romaines)."""
    ctx.new_path(); rrect(ctx, x - w / 2 + 10 * U, y - h / 2 + 14 * U, w, h, 18 * U); rgba(ctx, (0, 0, 0.05), 0.45); ctx.fill()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 18 * U)
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgb(0, 0.78, 0.74, 0.70); g.add_color_stop_rgb(1, 0.52, 0.48, 0.46); ctx.set_source(g); ctx.fill()
    for i in range(9):
        cx_, cy_ = x + w * (((i * 0.37) % 1) - 0.5) * 0.9, y + h * (((i * 0.61) % 1) - 0.5) * 0.9
        ctx.new_path(); ctx.move_to(cx_, cy_); ctx.line_to(cx_ + 20 * U, cy_ + 9 * U); ctx.set_line_width(2 * U); rgba(ctx, (0.35, 0.32, 0.30), 0.5); ctx.stroke()
    ctx.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(0.46 * h)
    e = ctx.text_extents(s); n = max(1, int(round(len(s) * k)))
    sub = s[:n]; es = ctx.text_extents(sub)
    x0 = x - e.width / 2 - e.x_bearing; y0 = y + e.height / 2 - 6 * U
    ctx.move_to(x0 + 3 * U, y0 + 4 * U); ctx.text_path(sub); rgba(ctx, WHITE, 0.30); ctx.fill()
    ctx.move_to(x0, y0); ctx.text_path(sub); rgba(ctx, (0.26, 0.22, 0.22), 1); ctx.fill()

def balance(ctx, x, y, s, T, tilt=0.0, wob=1.0):
    """Balance à plateaux qui oscille ; (x, y) = pied."""
    ang = tilt + 0.12 * wob * math.sin(T * 2.2)
    ctx.new_path(); ctx.move_to(x - 0.5 * s, y); ctx.line_to(x + 0.5 * s, y); ctx.line_to(x + 0.1 * s, y - 0.12 * s); ctx.line_to(x - 0.1 * s, y - 0.12 * s); ctx.close_path(); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.rectangle(x - 0.05 * s, y - 1.5 * s, 0.10 * s, 1.4 * s); rgba(ctx, GOLD, 1); ctx.fill()
    px_, py_ = x, y - 1.5 * s
    circle(ctx, px_, py_, 0.10 * s, mix(GOLD, WHITE, 0.3), 1)
    ends = []
    for sg in (-1, 1):
        ex_, ey_ = px_ + sg * math.cos(ang) * 1.1 * s, py_ + sg * math.sin(ang) * 1.1 * s
        ends.append((ex_, ey_))
    ctx.new_path(); ctx.move_to(*ends[0]); ctx.line_to(*ends[1]); ctx.set_line_width(0.08 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, GOLD, 1); ctx.stroke()
    pans = []
    for (ex_, ey_) in ends:
        for sg in (-1, 1):
            ctx.new_path(); ctx.move_to(ex_, ey_); ctx.line_to(ex_ + sg * 0.32 * s, ey_ + 0.62 * s); ctx.set_line_width(0.025 * s); rgba(ctx, (0.85, 0.78, 0.55), 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(ex_ - 0.40 * s, ey_ + 0.62 * s); ctx.curve_to(ex_ - 0.30 * s, ey_ + 0.82 * s, ex_ + 0.30 * s, ey_ + 0.82 * s, ex_ + 0.40 * s, ey_ + 0.62 * s); ctx.close_path()
        rgba(ctx, GOLD, 1); ctx.fill()
        pans.append((ex_, ey_ + 0.62 * s))
    return pans

def skyline(ctx, T, y0, a=1.0):
    """Silhouette de grande ville la nuit (tours, fenêtres allumées, une tour-aiguille)."""
    rng = _rnd.Random(317)
    x = -20 * U
    while x < W + 20 * U:
        bw = rng.uniform(0.04, 0.09) * W; bh = rng.uniform(0.10, 0.34) * H
        col = mix((0.10, 0.12, 0.30), (0.20, 0.22, 0.46), rng.random())
        ctx.rectangle(x, y0 - bh, bw - 6 * U, bh + 4 * U); rgba(ctx, col, a); ctx.fill()
        for r_ in range(int(bh / (22 * U))):
            for c_ in range(int((bw - 20 * U) / (18 * U))):
                if rng.random() < 0.38:
                    tw = 0.7 + 0.3 * math.sin(T * 2 + r_ + c_ * 3)
                    ctx.rectangle(x + 8 * U + c_ * 18 * U, y0 - bh + 10 * U + r_ * 22 * U, 9 * U, 11 * U); rgba(ctx, (1.0, 0.86, 0.48), 0.75 * tw * a); ctx.fill()
        x += bw
    nx = W * 0.70                                                             # tour-aiguille
    ctx.new_path(); ctx.move_to(nx - 22 * U, y0); ctx.line_to(nx - 6 * U, y0 - H * 0.42); ctx.line_to(nx + 6 * U, y0 - H * 0.42); ctx.line_to(nx + 22 * U, y0); ctx.close_path(); rgba(ctx, (0.16, 0.18, 0.40), a); ctx.fill()
    ctx.new_path(); ell(ctx, nx, y0 - H * 0.43, 70 * U, 16 * U); rgba(ctx, (0.22, 0.24, 0.50), a); ctx.fill()
    ctx.rectangle(nx - 2 * U, y0 - H * 0.52, 4 * U, H * 0.08); rgba(ctx, (0.22, 0.24, 0.50), a); ctx.fill()
    if int(T * 2) % 2: circle(ctx, nx, y0 - H * 0.52, 5 * U, (1.0, 0.3, 0.3), a)

def wrist(ctx, x, y, s, T, wave_a=1.0):
    """Avant-bras (manche) + bracelet d'activité au poignet ; écran avec un tracé de sommeil."""
    ctx.new_path(); ctx.move_to(x - 3.2 * s, y + 0.9 * s); ctx.curve_to(x - 1.0 * s, y + 0.6 * s, x + 1.0 * s, y + 0.55 * s, x + 2.4 * s, y + 0.62 * s)
    ctx.curve_to(x + 2.9 * s, y + 0.2 * s, x + 2.9 * s, y - 0.4 * s, x + 2.4 * s, y - 0.62 * s)
    ctx.curve_to(x + 1.0 * s, y - 0.55 * s, x - 1.0 * s, y - 0.6 * s, x - 3.2 * s, y - 0.9 * s); ctx.close_path()
    skin_fill(ctx, x, y, 2.5 * s); ctx.set_line_width(0.04 * s); rgba(ctx, INK80, 0.8); ctx.stroke()
    ctx.new_path(); ctx.rectangle(x - 4.2 * s, y - 1.2 * s, 1.4 * s, 2.4 * s); rgba(ctx, SLEEVE80, 1); ctx.fill()                # manche
    ctx.new_path(); rrect(ctx, x - 0.45 * s, y - 0.75 * s, 0.9 * s, 1.5 * s, 0.2 * s); rgba(ctx, (0.12, 0.14, 0.22), 1); ctx.fill()  # bracelet
    ctx.new_path(); rrect(ctx, x - 0.62 * s, y - 0.52 * s, 1.24 * s, 1.04 * s, 0.18 * s); rgba(ctx, (0.06, 0.07, 0.12), 1); ctx.fill_preserve()
    ctx.set_line_width(0.05 * s); rgba(ctx, (0.55, 0.60, 0.76), 1); ctx.stroke()
    glow(ctx, x, y, 1.2 * s, CYAN, 0.25 * wave_a)
    ctx.new_path()
    for i in range(41):
        xx = x - 0.50 * s + s * i / 40; yy = y + 0.18 * s * math.sin(i * 0.45 - T * 3) * (0.5 + 0.5 * math.sin(i * 0.12))
        (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
    ctx.set_line_width(0.05 * s); rgba(ctx, CYAN, wave_a); ctx.stroke()

def phase_icon(ctx, x, y, r, i, n=8, T=0.0):
    """i-ème phase d'un cycle de n (0 = nouvelle, n/2 = pleine) ; croissante éclairée à droite."""
    f = (1 - math.cos(2 * math.pi * i / n)) / 2
    moon_phase(ctx, x, y, r, T, f, i <= n / 2, 0.0, 0.3, 0.0, 1.0, night=(0.10, 0.10, 0.22))
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_line_width(2 * U); rgba(ctx, WHITE, 0.25); ctx.stroke()

# ================================================================ s81_c.py

# ================================================================ plans 1/3 : accroche → effet d'opposition (T = temps absolu)
SH, TI, SFXL = [], [], []
SIMPLD = "Simplified diagram, not to scale"
def ttl(t0, t1, s, col=WHITE, size=92): TI.append((t0, t1, s, col, size))
def chap(t0, t1, n, name): TI.append((t0, t1, ("CHAPTER %d" % n, name), WARM, 96))
def shot(t0):
    def deco(fn): SH.append((t0, fn)); return fn
    return deco
def cam(ctx, z, fx, fy, sx=None, sy=None):
    ctx.save(); cam_zoom(ctx, z, W * (fx if sx is None else sx), H * (fy if sy is None else sy), W * fx, H * fy)
MORN = [(0, (0.22, 0.36, 0.72)), (0.62, (0.62, 0.64, 0.92)), (1, (1.0, 0.80, 0.62))]

# ---------------------------------------------------------------- ACCROCHE
@shot(0.0)
def sh_h_window(ctx, T, lt, k):              # « The full moon doesn't make people crazy. But it might be quietly stealing your sleep. »
    tp = P("But it might")
    u = ease(clamp((T - tp) / 0.95))
    mxp, myp = W * WIN[0], H * (WIN[1] - 0.08 * WIN[3])
    z0 = 2.25 * (1 + 0.04 * ease(clamp(T / 2.6)))
    z = math.exp(lerp(math.log(z0), 0.0, u))
    sx, sy = lerp(W * 0.5, mxp, u), lerp(H * 0.50, myp, u)
    zc = 1 + 0.07 * ease(clamp((T - tp - 1.3) / 3.0))
    ctx.save(); cam_zoom(ctx, zc, W * 0.545, H * 0.64, W * 0.545, H * 0.64)
    ctx.save(); cam_zoom(ctx, z, sx, sy, mxp, myp)
    look = (lerp(0.0, -0.6, u), lerp(0.1, 0.5, u))
    bedroom(ctx, T, look=look)
    ctx.restore(); ctx.restore()
    kc = clamp((T - tp - 1.1) / 0.4)                                           # le réveil s'allume : 2:47
    if kc > 0:
        pulse = 0.5 + 0.5 * math.sin((T - tp) * 5)
        glow(ctx, W * 0.545 * 1.0, H * 0.635, 150 * U, (1.0, 0.25, 0.30), 0.28 * kc * pulse)
ttl(-1, P("crazy") - 0.02, "FULL MOON", WARM, 120)
ttl(P("crazy"), P("But it might") + 0.05, "NOT CRAZY…", ICE, 110)
ttl(P("But it might") + 0.10, P("In one lab study") - 0.05, "STEALING YOUR SLEEP?", WHITE, 100)

@shot(P("In one lab study"))
def sh_h_lab(ctx, T, lt, k):                 # « In one lab study, volunteers slept about twenty minutes less around the full moon… »
    push(ctx, T, P("In one lab study"), 1.0, 1.06, 5.0, 0.4, 0.5)
    lab_room(ctx, T)
    ctx.restore()
    bignum(ctx, "−20 MIN", W * 0.30, H * 0.27, 140 * U, CORAL, T, P("twenty minutes less"))
ttl(P("In one lab study") + 0.05, P("twenty minutes less") - 0.05, "ONE LAB STUDY", WHITE, 96)

@shot(P("even though they"))
def sh_h_blind(ctx, T, lt, k):               # « …even though they couldn't see it. »
    t0 = P("even though they")
    push(ctx, T, t0, 1.06, 1.10, 2.0, 0.35, 0.40)
    lab_room(ctx, T, ghost=k_in(T, t0 + 0.2, 0.5))
    ctx.restore()
ttl(P("even though they") + 0.1, P("So let's sort") - 0.05, "NO WINDOWS", ICE, 100)

def myth_card(ctx, x, y, w, h, T, kind, a):
    if a <= 0.01: return
    ctx.push_group()
    col = CORAL if kind == "myth" else CYAN
    card(ctx, x, y, w, h, (0.10, 0.08, 0.26) if kind == "myth" else (0.04, 0.14, 0.28), 1.0, 34, col, 0.85)
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 34 * U); ctx.clip()
    stars(ctx, T, 0.5)
    if kind == "myth":
        moon2(ctx, x + 0.16 * w, y - 0.05 * h, 0.17 * w, T, 0.3, 0.0, 1.0)
        rock(ctx, x - 0.10 * w, y + 0.44 * h, 0.55 * w, 0.20 * h)
        wolf(ctx, x - 0.12 * w, y + 0.25 * h, 0.40 * h, T)
    else:
        moon2(ctx, x, y + 0.02 * h, 0.20 * w, T, 0.0, 0.0, 1.0)
        gx, gy, gr = x + 0.10 * w, y + 0.10 * h, 0.13 * w                      # loupe
        ctx.new_path(); ctx.arc(gx, gy, gr, 0, 2 * math.pi); rgba(ctx, (0.75, 0.92, 1.0), 0.25); ctx.fill_preserve(); ctx.set_line_width(0.03 * w); rgba(ctx, WHITE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(gx + 0.72 * gr, gy + 0.72 * gr); ctx.line_to(gx + 1.5 * gr, gy + 1.5 * gr); ctx.set_line_width(0.05 * w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, GOLD, 1); ctx.stroke()
        for i, hh in enumerate((0.10, 0.17, 0.12, 0.22)):                     # petit graphique
            bx = x - 0.30 * w + i * 0.07 * w
            ctx.rectangle(bx, y + 0.38 * h - hh * h, 0.05 * w, hh * h); rgba(ctx, (CYAN, GREEN, CYAN, GOLD)[i], 0.95); ctx.fill()
    ctx.restore()
    stext(ctx, "MYTH" if kind == "myth" else "SCIENCE", x, y - 0.38 * h, 70 * U, col, 1.0, w * 0.8)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

@shot(P("So let's sort"))
def sh_h_myths(ctx, T, lt, k):               # « So let's sort the myths from the science. »
    board(ctx, T, (0.18, 0.10, 0.36), (0.02, 0.02, 0.10))
    ka, kb = k_in(T, P("the myths") - 0.1, 0.4), k_in(T, P("the science") - 0.1, 0.4)
    ctx.save(); ctx.translate(-(1 - ka) * W * 0.25, 0); myth_card(ctx, W * 0.29, H * 0.49, W * 0.36, H * 0.62, T, "myth", ka); ctx.restore()
    ctx.save(); ctx.translate((1 - kb) * W * 0.25, 0); myth_card(ctx, W * 0.71, H * 0.49, W * 0.36, H * 0.62, T, "science", kb); ctx.restore()
    kv = pop_s(T, P("the science") + 0.15)
    if kv > 0:
        ctx.save(); scaled(ctx, W * 0.5, H * 0.49, kv)
        circle(ctx, W * 0.5, H * 0.49, 62 * U, (0.04, 0.04, 0.14), 1); ctx.new_path(); ctx.arc(W * 0.5, H * 0.49, 62 * U, 0, 2 * math.pi); ctx.set_line_width(5 * U); rgba(ctx, WARM, 1); ctx.stroke()
        stext(ctx, "VS", W * 0.5, H * 0.49, 56 * U, WARM, 1.0, halo=0.3)
        ctx.restore(); ctx.restore()

@shot(P("The real answer"))
def sh_h_wolf(ctx, T, lt, k):                # « The real answer is stranger than any werewolf story. »
    t0 = P("The real answer")
    push(ctx, T, t0, 1.0, 1.07, 4.0, 0.45, 0.55)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.03, 0.03, 0.14); g.add_color_stop_rgb(0.7, 0.16, 0.12, 0.40); g.add_color_stop_rgb(1, 0.30, 0.20, 0.50)
    ctx.set_source(g); ctx.paint(); stars(ctx, T, 1.0)
    moon2(ctx, W * 0.64, H * 0.44, W * 0.15, T, 0.35, 0.0, 1.5)
    _CTX[0] = ctx
    ridge_path(0.72, 0.03, 1.7); rgba(ctx, (0.12, 0.10, 0.30), 1); ctx.fill()
    for (fx, fh) in ((0.06, 0.20), (0.15, 0.15), (0.88, 0.22), (0.96, 0.17)): pine(ctx, W * fx, H * 0.80, H * fh, (0.05, 0.10, 0.24), 1)
    rock(ctx, W * 0.40, H * 0.86, W * 0.34, H * 0.22)
    wolf(ctx, W * 0.40, H * 0.66, H * 0.30, T)
    if T > t0 + 0.6:                                                            # hurlement : ondes vers la Lune
        for i in range(3):
            u_ = ((T - t0) * 0.7 + i / 3) % 1.0
            ctx.new_path(); ctx.arc(W * 0.40 + 0.29 * H * 0.30, H * 0.66 - 1.08 * H * 0.30, (40 + 160 * u_) * U, -1.1, -0.2)
            ctx.set_line_width(5 * U); rgba(ctx, ICE, 0.6 * (1 - u_)); ctx.stroke()
    ctx.restore()
ttl(P("The real answer") + 0.05, S0("opposite") - 0.05, "STRANGER THAN MYTH", WARM, 96)

# ---------------------------------------------------------------- 1 · POURQUOI ELLE EST PLEINE
@shot(S0("opposite"))
def sh_o_rock(ctx, T, lt, k):                # « The Moon makes no light of its own. It's a giant rock, lit by the Sun… »
    space81(ctx, T)
    t_sun = P("lit by the Sun")
    ks = k_in(T, t_sun - 0.3, 0.7)
    sx = lerp(-0.25, 0.07, ks)
    push(ctx, T, S0("opposite"), 1.0, 1.05, 8.0, 0.6, 0.5)
    if ks > 0:
        sun81(ctx, W * sx, H * 0.50, W * 0.11, T)
        g = cairo.LinearGradient(W * sx, 0, W * 0.62, 0); g.add_color_stop_rgba(0, 1.0, 0.85, 0.5, 0.16 * ks); g.add_color_stop_rgba(1, 1.0, 0.85, 0.5, 0.0)
        ctx.new_path(); ctx.move_to(W * sx, H * 0.38); ctx.line_to(W * 0.60, H * 0.28); ctx.line_to(W * 0.60, H * 0.72); ctx.line_to(W * sx, H * 0.62); ctx.close_path(); ctx.set_source(g); ctx.fill()
    f = 0.5 * ks
    mx, my, mr = W * 0.60, H * 0.50, W * 0.16
    moon_phase(ctx, mx, my, mr, T, max(f, 0.001), False, 0.0, 0.2 + 0.8 * ks)
    ctx.new_path(); ctx.arc(mx, my, mr, 0, 2 * math.pi); ctx.set_line_width(3 * U); rgba(ctx, ICE, 0.25 * (1 - ks) + 0.05); ctx.stroke()
    ke = k_in(T, P("we only see the side") + 0.2, 0.4)
    if ke > 0:                                                                  # l'œil voit la face éclairée
        arrow81(ctx, W * 0.30, H * 0.80, mx - mr * 0.75, my + mr * 0.55, WARM, 8, ke)
    ctx.restore()
chap(S0("opposite"), P("The Moon makes no light") - 0.02, 1, "WHY IT'S FULL")
ttl(P("The Moon makes no light"), P("lit by the Sun") - 0.05, "NO LIGHT OF ITS OWN", ICE, 92)
ttl(P("lit by the Sun"), P("Once a month") - 0.05, "LIT BY THE SUN", WARM, 96)

def orbit_scene(ctx, T, th, sun_a=1.0, R=0.30):
    space81(ctx, T, (0.10, 0.08, 0.30), (0.01, 0.01, 0.07))
    ex, ey = W * 0.50, H * 0.50
    sun81(ctx, -W * 0.03, ey, W * 0.12, T, sun_a)
    ctx.new_path(); ctx.arc(ex, ey, H * R, 0, 2 * math.pi); ctx.set_dash([10 * U, 14 * U]); ctx.set_line_width(4 * U); rgba(ctx, ICE, 0.45); ctx.stroke(); ctx.set_dash([])
    earth81(ctx, ex, ey, W * 0.05, T, True)
    mx, my = ex + math.cos(th) * H * R, ey + math.sin(th) * H * R
    moon_phase(ctx, mx, my, W * 0.028, T, 0.5, False, 0.0, 0.8)
    return mx, my

@shot(P("Once a month"))
def sh_o_orbit(ctx, T, lt, k):               # « Once a month, the Moon swings to the far side of Earth, opposite the Sun… That's a full moon. »
    _TAG[0] = SIMPLD
    t0, t1 = P("swings"), P("opposite the Sun", end=True)
    th = math.radians(lerp(150, 0, ease(clamp((T - t0 + 0.6) / (t1 - t0 + 0.6)))))
    mx, my = orbit_scene(ctx, T, th)
    kl = k_in(T, P("From here"), 0.5)
    if kl > 0:
        dashed_line(ctx, W * 0.53, H * 0.50, mx - W * 0.03, my, kl, WARM, 5 * U, 0.9)
        kb = pop_s(T, P("we see its whole") + 0.1)
        if kb > 0:                                                              # bulle : ce qu'on voit depuis la Terre
            bx, by, br = W * 0.82, H * 0.30, W * 0.095
            ctx.new_path(); ctx.move_to(mx + W * 0.02, my - W * 0.02); ctx.line_to(bx - br * 0.7, by + br * 0.7); ctx.set_line_width(4 * U); rgba(ctx, WARM, 0.8 * kb); ctx.stroke()
            ctx.save(); scaled(ctx, bx, by, kb)
            circle(ctx, bx, by, br * 1.12, (0.03, 0.03, 0.12), 0.95)
            moon2(ctx, bx, by, br * 0.88, T, 0.2, 0.0, 1.2)
            ctx.new_path(); ctx.arc(bx, by, br * 1.12, 0, 2 * math.pi); ctx.set_line_width(5 * U); rgba(ctx, WARM, 1); ctx.stroke()
            ctx.restore(); ctx.restore()
    ka = k_in(T, P("Once a month"), 0.4) * (1 - kl)
    if ka > 0:                                                                  # sens de l'orbite
        for j in range(3):
            an = math.radians(140 - 40 * j)
            x_, y_ = W * 0.5 + math.cos(an) * H * 0.36, H * 0.5 + math.sin(an) * H * 0.36
            an2 = an - 0.12
            arrow81(ctx, x_, y_, W * 0.5 + math.cos(an2) * H * 0.36, H * 0.5 + math.sin(an2) * H * 0.36, ICE, 6, 1.0, ka * 0.8, 20)
ttl(P("Once a month") + 0.05, P("opposite the Sun") + 0.4, "OPPOSITE THE SUN", WARM, 92)
ttl(P("That's a full moon") - 0.05, P("And because it sits") - 0.05, "FULL MOON", WARM, 120)

def riseset(ctx, T, morning, u):
    if not morning:
        scape(ctx, T, moon=(0.86, RG - lerp(0.0, 0.11, u), 0.030), sun=(0.12, RG + lerp(-0.03, 0.06, u), 0.032), stops=DUSK80, warm=0.9,
              hgl=(0.12, (1.0, 0.55, 0.30), 0.30))
    else:
        scape(ctx, T, moon=(0.14, RG - lerp(0.11, 0.0, u), 0.030), sun=(0.86, RG + lerp(0.06, -0.03, u), 0.032), stops=MORN, warm=0.5,
              hgl=(0.86, (1.0, 0.70, 0.40), 0.35))
    label81(ctx, "WEST", W * 0.13, H * 0.76, 34, WHITE, 0.9); label81(ctx, "EAST", W * 0.87, H * 0.76, 34, WHITE, 0.9)

@shot(P("And because it sits"))
def sh_o_riseset(ctx, T, lt, k):             # « …a full moon rises around sunset and sets around sunrise. »
    t0, tm = P("And because it sits"), P("and sets around sunrise")
    if T < tm + 0.35:
        riseset(ctx, T, False, ease(clamp((T - t0) / (tm - t0))))
    if T > tm:
        a = ease(clamp((T - tm) / 0.35))
        ctx.push_group(); riseset(ctx, T, True, ease(clamp((T - tm) / 1.5))); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
ttl(P("a full moon rises"), P("and sets around sunrise") - 0.02, "RISES AT SUNSET", WARM, 96)
ttl(P("and sets around sunrise") + 0.05, P("It's the only Moon") - 0.05, "SETS AT SUNRISE", ICE, 96)

@shot(P("It's the only Moon"))
def sh_o_allnight(ctx, T, lt, k):            # « It's the only Moon that keeps you company all night long. »
    t0, t1 = P("It's the only Moon"), S1("opposite")
    u = lerp(0.04, 0.96, ease(clamp((T - t0) / (t1 - t0))))
    mx, my = 0.88 - 0.76 * u, RG - 0.47 * math.sin(math.pi * u)
    scape(ctx, T, night=True, moon=(mx, my, 0.030), warm=0.15, glow_k=1.3)
    pts = [(W * (0.88 - 0.76 * v), H * (RG - 0.47 * math.sin(math.pi * v))) for v in [i / 40 for i in range(41)]]
    dotted_arc(ctx, pts, ICE, 4, 0.40)
    clock(ctx, W * 0.085, H * 0.34, W * 0.050, T, 2 * math.pi * 6 * ease(clamp((T - t0) / (t1 - t0))))
ttl(P("It's the only Moon") + 0.05, S0("instant") - 0.05, "ALL NIGHT LONG", ICE, 100)

# ---------------------------------------------------------------- l'instant de la pleine Lune
@shot(S0("instant"))
def sh_i_align(ctx, T, lt, k):               # « Technically, the Moon is full for only an instant: the exact moment it lines up opposite the Sun. »
    _TAG[0] = SIMPLD
    space81(ctx, T, (0.10, 0.08, 0.30), (0.01, 0.01, 0.07))
    ta, tb = P("Technically"), P("lines up", end=True)
    u = ease(clamp((T - ta) / (tb - ta)))
    sun81(ctx, -W * 0.02, H * 0.52, W * 0.14, T)
    earth81(ctx, W * 0.48, H * 0.52, W * 0.055, T, True)
    mx, my = W * 0.84, H * lerp(0.30, 0.52, u)
    dashed_line(ctx, W * 0.10, H * 0.52, W * 0.97, H * 0.52, 1.0, ICE, 4 * U, 0.35)
    kf = clamp((T - tb) / 0.5)
    if kf > 0:
        ctx.new_path(); ctx.move_to(W * 0.10, H * 0.52); ctx.line_to(W * 0.97, H * 0.52); ctx.set_line_width(7 * U); rgba(ctx, WARM, 0.9); ctx.stroke()
        glow(ctx, mx, my, W * 0.16 * (1 - 0.5 * kf), WARM, 0.6 * (1 - kf * 0.7))
    moon_phase(ctx, mx, my, W * 0.032, T, 0.5, False, 0.0, 1.0)
    if u < 0.98: arrow81(ctx, mx + W * 0.05, H * 0.30, mx + W * 0.05, H * 0.48, ICE, 6, k_in(T, ta, 0.4) * (1 - u), 0.8, 22)
ttl(S0("instant") + 0.05, P("Technically") - 0.05, "A LITTLE-KNOWN DETAIL", WHITE, 84)
ttl(P("only an instant") - 0.1, P("This week, that moment") - 0.05, "FULL FOR AN INSTANT", WARM, 92)

def clock_card(ctx, x, y, w, h, s1, s2, T, a=1.0):
    card(ctx, x, y, w, h, (0.05, 0.06, 0.16), a, 30, WARM, 0.6)
    glow(ctx, x, y - 0.08 * h, w * 0.45, (1.0, 0.30, 0.34), 0.18 * a)
    ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(0.34 * h)
    e = ctx.text_extents(s1); ctx.move_to(x - e.width / 2 - e.x_bearing, y + 0.04 * h); rgba(ctx, (1.0, 0.36, 0.40), a); ctx.show_text(s1)
    stext(ctx, s2, x, y + 0.30 * h, 0.11 * h, WHITE, 0.9 * a, w * 0.85, halo=0.3)

@shot(P("This week, that moment"))
def sh_i_cal(ctx, T, lt, k):                 # « This week, that moment comes on Wednesday, December twenty-third, at eight twenty-eight p.m. Eastern time. »
    board(ctx, T, (0.16, 0.12, 0.40), (0.02, 0.02, 0.10))
    moon2(ctx, W * 0.86, H * 0.18, W * 0.045, T, 0.2, 0.0, 1.0)
    kc = pop_s(T, P("Wednesday") - 0.05)
    if kc > 0:
        ctx.save(); scaled(ctx, W * 0.34, H * 0.50, kc)
        cal_page(ctx, W * 0.34, H * 0.50, W * 0.20, "23", "WED · DEC", CORAL)
        ctx.restore(); ctx.restore()
    kk = pop_s(T, P("eight twenty-eight") - 0.05)
    if kk > 0:
        ctx.save(); scaled(ctx, W * 0.68, H * 0.50, kk)
        clock_card(ctx, W * 0.68, H * 0.50, W * 0.32, H * 0.34, "8:28 PM", "EASTERN TIME", T)
        ctx.restore(); ctx.restore()

@shot(P("To your eyes"))
def sh_i_3days(ctx, T, lt, k):               # « To your eyes, though, it looks full for about three days. »
    board(ctx, T, (0.10, 0.10, 0.34), (0.01, 0.02, 0.09))
    t0 = P("To your eyes")
    for i, (fx, f, lr, lab) in enumerate(((0.24, 0.96, True, "TUE"), (0.50, 1.0, True, "WED"), (0.76, 0.96, False, "THU"))):
        kk = pop_s(T, t0 + 0.15 + 0.28 * i)
        if kk <= 0: continue
        ctx.save(); scaled(ctx, W * fx, H * 0.50, kk)
        moon_phase(ctx, W * fx, H * 0.50, W * 0.095, T, f, lr, 0.0, 1.0)
        label81(ctx, lab, W * fx, H * 0.76, 40, WHITE, 1.0)
        ctx.restore(); ctx.restore()
    kb = k_in(T, P("about three days") - 0.1, 0.5)
    if kb > 0:                                                                  # accolade au-dessus des trois Lunes
        y_ = H * 0.25
        ctx.new_path(); ctx.move_to(W * 0.16, y_ + 26 * U); ctx.line_to(W * 0.16, y_); ctx.line_to(lerp(W * 0.16, W * 0.84, kb), y_)
        if kb > 0.99: ctx.line_to(W * 0.84, y_ + 26 * U)
        ctx.set_line_width(7 * U); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, WARM, 1); ctx.stroke()
ttl(P("To your eyes") + 0.05, P("about three days") - 0.12, "LOOKS FULL…", WHITE, 96)
ttl(P("about three days") - 0.05, S0("tilt") - 0.05, "≈ 3 DAYS", WARM, 120)

# ---------------------------------------------------------------- l'inclinaison et la Lune haute de décembre
def shadow_diagram(ctx, T, tilt=None, mfx=0.80, m_dy=0.0, q=0.0):
    space81(ctx, T, (0.10, 0.08, 0.30), (0.01, 0.01, 0.07))
    ey, ex, er = H * 0.52, W * 0.38, W * 0.05
    sun81(ctx, -W * 0.06, ey, W * 0.16, T)
    tip = W * 0.98                                                              # cône d'ombre (pénombre douce + ombre)
    for (a_, gr) in ((0.22, 1.35), (0.55, 1.0)):
        ctx.new_path(); ctx.move_to(ex, ey - er * gr); ctx.line_to(tip, ey - er * 0.05 * gr); ctx.line_to(tip, ey + er * 0.05 * gr); ctx.line_to(ex, ey + er * gr); ctx.close_path()
        g = cairo.LinearGradient(ex, 0, tip, 0); g.add_color_stop_rgba(0, 0.0, 0.0, 0.03, a_); g.add_color_stop_rgba(1, 0.0, 0.0, 0.03, a_ * 0.4); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.move_to(ex, ey - er); ctx.line_to(tip, ey - er * 0.05); ctx.move_to(ex, ey + er); ctx.line_to(tip, ey + er * 0.05)
    ctx.set_line_width(2 * U); rgba(ctx, ICE, 0.25); ctx.stroke()
    earth81(ctx, ex, ey, er, T, True)
    if tilt is not None:
        dashed_line(ctx, W * 0.06, ey, W * 0.98, ey, 1.0, ICE, 3 * U, 0.35)
        L = W * 0.60; ca, sa = math.cos(tilt), math.sin(tilt)
        ctx.new_path(); ctx.move_to(ex - ca * L * 0.55, ey + sa * L * 0.55); ctx.line_to(ex + ca * L, ey - sa * L); ctx.set_line_width(5 * U); rgba(ctx, WARM, 0.85); ctx.stroke()
    mx = W * mfx; my = ey - (math.tan(tilt) * (mx - ex) if tilt is not None else 0) + m_dy
    moon_phase(ctx, mx, my, W * 0.024, T, 0.5, False, 0.0, 1.0)
    if q > 0:
        stext(ctx, "?", mx, my - W * 0.07, 120 * U * q, WARM, q, halo=0.6)
    return ex, ey, mx, my

@shot(S0("tilt"))
def sh_t_shadow(ctx, T, lt, k):              # « So why don't we get an eclipse every month? »
    _TAG[0] = SIMPLD
    u = ease(clamp(lt / 1.6))
    shadow_diagram(ctx, T, None, lerp(0.92, 0.78, u), 0.0, pop_s(T, S0("tilt") + 1.4))
ttl(S0("tilt") + 0.05, P("Because the Moon's orbit") - 0.05, "NO ECLIPSE EVERY MONTH?", WARM, 88)

@shot(P("Because the Moon's orbit"))
def sh_t_tilt(ctx, T, lt, k):                # « Because the Moon's orbit is tilted by about five degrees… just above or just below Earth's shadow. »
    _TAG[0] = "Simplified diagram, tilt exaggerated"
    t0, tb = P("Because the Moon's orbit"), P("just below")
    kt = ease(clamp((T - t0 - 0.4) / 0.8))
    tl = math.radians(9.0) * kt
    if T > tb - 0.2: tl = math.radians(lerp(9.0, -9.0, ease(clamp((T - tb + 0.2) / 0.7))))
    ex, ey, mx, my = shadow_diagram(ctx, T, tl, 0.80)
    ka = k_in(T, P("five degrees") - 0.1, 0.4) * (1 - k_in(T, P("Most months"), 0.3))
    if ka > 0:
        ctx.new_path(); ctx.arc_negative(ex, ey, W * 0.20, 0, -abs(tl)); ctx.set_line_width(5 * U); rgba(ctx, WHITE, ka); ctx.stroke()
        label81(ctx, "5°", ex + W * 0.25, ey - W * 0.025, 44, WHITE, ka)
    ks = k_in(T, P("Most months"), 0.4)
    if ks > 0:                                                                   # la Lune passe à côté de l'ombre
        glow(ctx, mx, my, W * 0.05, WARM, 0.35 * ks)
ttl(P("Because the Moon's orbit") + 0.05, P("Most months") - 0.05, "TILTED ≈ 5°", WARM, 100)
ttl(P("Most months"), P("And in December") - 0.05, "IT MISSES THE SHADOW", ICE, 88)

def sky_arc(u, apex):
    return 0.90 - 0.80 * u, RG - (RG - apex) * math.sin(math.pi * u)

@shot(P("And in December"))
def sh_t_highpath(ctx, T, lt, k):            # « The winter full moon follows the same high path the Sun takes in June. »
    tp = P("follows the same high path")
    km = k_in(T, P("in June") + 0.3, 0.6)
    um = lerp(0.12, 0.42, ease(clamp((T - P("in June")) / 2.6)))
    mx, my = sky_arc(um, 0.17)
    scape(ctx, T, night=True, moon=(mx, my, 0.028) if km > 0 else None, warm=0.1, glow_k=1.2 * km)
    ka = k_in(T, tp - 0.1, 0.8)
    pts = [(W * sky_arc(v, 0.17)[0], H * sky_arc(v, 0.17)[1]) for v in [i / 50 for i in range(51)]]
    if ka > 0:
        dotted_arc(ctx, pts[:max(2, int(51 * ka))], WARM, 5, 0.75)
        us = lerp(0.05, 0.95, ease(clamp((T - tp) / 2.0)))                      # le Soleil de juin (fantôme)
        sx_, sy_ = sky_arc(us, 0.17)
        a_s = ka * (1 - km)
        if a_s > 0.01:
            sun81(ctx, W * sx_, H * sy_, W * 0.022, T, 0.8 * a_s)
ttl(P("And in December") + 0.05, P("follows the same high path") - 0.05, "DECEMBER", ICE, 100)
ttl(P("follows the same high path"), P("So in the Northern") - 0.05, "THE JUNE SUN'S PATH", WARM, 92)

@shot(P("So in the Northern"))
def sh_t_highest(ctx, T, lt, k):             # « So in the Northern Hemisphere, it climbs higher and stays up longer than any other full moon of the year. »
    t0 = P("So in the Northern")
    push(ctx, T, t0, 1.0, 1.06, 7.0, 0.5, 0.45)
    um = lerp(0.42, 0.55, ease(clamp((T - t0) / 6.0)))
    mx, my = sky_arc(um, 0.17)
    scape(ctx, T, night=True, moon=(mx, my, 0.030), warm=0.1, glow_k=1.4)
    pts = [(W * sky_arc(v, 0.17)[0], H * sky_arc(v, 0.17)[1]) for v in [i / 50 for i in range(51)]]
    dotted_arc(ctx, pts, WARM, 5, 0.75)
    kl = k_in(T, P("climbs higher") - 0.1, 0.6)
    if kl > 0:                                                                  # pour comparer : la trajectoire basse d'une pleine Lune d'été
        lo = [(W * (0.75 - 0.50 * v), H * (RG - (RG - 0.50) * math.sin(math.pi * v))) for v in [i / 40 for i in range(41)]]
        dotted_arc(ctx, lo[:max(2, int(41 * kl))], ICE, 4, 0.45)
        moon2(ctx, W * 0.50, H * 0.50, W * 0.018, T, 0.6, 0.0, 0.5, 0.45 * kl)
    ctx.restore()
ttl(P("So in the Northern") + 0.02, P("climbs higher") - 0.05, "NORTHERN HEMISPHERE", ICE, 88)
ttl(P("climbs higher"), S0("dark") - 0.05, "HIGHER & LONGER", WARM, 104)

# ---------------------------------------------------------------- 2 · LA LUMIÈRE DE LA LUNE
def gray_moon(ctx, x, y, r, T, dk, glow_k=1.0):
    moon2(ctx, x, y, r, T, 0.0, 0.0, glow_k * (1 - 0.6 * dk))
    if dk > 0:
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); rgba(ctx, (0.16, 0.16, 0.20), 0.62 * dk); ctx.fill()

@shot(S0("dark"))
def sh_d_dark(ctx, T, lt, k):                # « But here's where it gets strange. The Moon is actually dark. »
    space81(ctx, T, (0.10, 0.08, 0.26), (0.0, 0.0, 0.05))
    push(ctx, T, S0("dark"), 1.0, 1.08, 4.0)
    gray_moon(ctx, W * 0.5, H * 0.52, W * 0.19, T, k_in(T, P("actually dark") - 0.2, 1.0))
    ctx.restore()
chap(S0("dark") - 0.3, P("The Moon is actually") - 0.02, 2, "MOONLIGHT")
ttl(P("The Moon is actually"), P("Its surface reflects") - 0.05, "THE MOON IS DARK", WHITE, 100)

@shot(P("Its surface reflects"))
def sh_d_albedo(ctx, T, lt, k):              # « Its surface reflects only about twelve percent of the sunlight that hits it. »
    _TAG[0] = "Simplified diagram"
    board(ctx, T, (0.10, 0.08, 0.26), (0.0, 0.0, 0.06))
    t0 = P("Its surface reflects")
    mx, my, mr = W * 0.44, H * 0.52, W * 0.15
    gray_moon(ctx, mx, my, mr, T, 1.0, 0.6)
    for i in range(8):
        yy = my + (i - 3.5) * H * 0.055
        dx = math.sqrt(max(0.0, mr * mr - (yy - my) ** 2))
        ka = clamp((T - t0 - 0.05 * i) / 0.6)
        if ka <= 0: continue
        x1 = mx - dx - 8 * U
        a_ = 1.0 if i == 3 else (1 - 0.7 * k_in(T, P("twelve percent"), 0.6))
        arrow81(ctx, W * 0.04, yy, x1, yy, GOLD, 8, ease(ka), a_, 24)
    kr = clamp((T - P("twelve percent")) / 0.6)
    if kr > 0:                                                                  # 1 rayon sur 8 renvoyé (≈ 12 %)
        y3 = my - 0.5 * H * 0.055
        x3 = mx - math.sqrt(max(0.0, mr * mr - (y3 - my) ** 2))
        arrow81(ctx, x3, y3, W * 0.13, H * 0.22, WHITE, 8, ease(kr), 1.0, 24)
    bignum(ctx, "12%", W * 0.80, H * 0.50, 190 * U, WARM, T, P("twelve percent"))

def swatch_panel(ctx, x, y, w, h, T, kind, a):
    if a <= 0.01: return
    ctx.push_group()
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 30 * U); ctx.clip()
    gray = (0.30, 0.30, 0.32)
    if kind == "road":
        g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgb(0, 0.14, 0.18, 0.30); g.add_color_stop_rgb(0.30, 0.26, 0.30, 0.44); g.add_color_stop_rgb(1, 0.14, 0.16, 0.26)
        ctx.rectangle(x - w / 2, y - h / 2, w, h); ctx.set_source(g); ctx.fill()
        hy = y - h * 0.18
        ctx.new_path(); ctx.move_to(x - 0.04 * w, hy); ctx.line_to(x + 0.04 * w, hy); ctx.line_to(x + 0.60 * w, y + h / 2); ctx.line_to(x - 0.60 * w, y + h / 2); ctx.close_path(); rgba(ctx, gray, 1); ctx.fill()
        rng = _rnd.Random(5)
        for i in range(60):
            px_, py_ = x + rng.uniform(-0.45, 0.45) * w, y + rng.uniform(-0.1, 0.5) * h
            circle(ctx, px_, py_, rng.uniform(1, 3) * U, (0.40, 0.40, 0.42) if i % 2 else (0.20, 0.20, 0.22), 1)
        for j in range(5):                                                      # ligne centrale effacée
            y0_ = lerp(hy, y + h / 2, (j + 0.3) / 5); y1_ = lerp(hy, y + h / 2, (j + 0.7) / 5)
            ww0 = lerp(0.004, 0.025, (j + 0.3) / 5) * w; ww1 = lerp(0.004, 0.025, (j + 0.7) / 5) * w
            ctx.new_path(); ctx.move_to(x - ww0, y0_); ctx.line_to(x + ww0, y0_); ctx.line_to(x + ww1, y1_); ctx.line_to(x - ww1, y1_); ctx.close_path(); rgba(ctx, (0.92, 0.84, 0.50), 0.45); ctx.fill()
        ctx.new_path(); ctx.move_to(x - 0.2 * w, y + 0.2 * h); ctx.line_to(x - 0.12 * w, y + 0.27 * h); ctx.line_to(x - 0.15 * w, y + 0.36 * h); ctx.set_line_width(3 * U); rgba(ctx, (0.12, 0.12, 0.14), 1); ctx.stroke()
    else:
        ctx.rectangle(x - w / 2, y - h / 2, w, h); rgba(ctx, (0.02, 0.02, 0.05), 1); ctx.fill()
        stars(ctx, T, 0.6)
        hy = y - h * 0.18
        ctx.new_path(); ctx.move_to(x - w, hy)
        for i in range(21): ctx.line_to(x - w / 2 + w * i / 20, hy - 0.02 * h * math.sin(i * 1.1))
        ctx.line_to(x + w, y + h); ctx.line_to(x - w, y + h); ctx.close_path(); rgba(ctx, gray, 1); ctx.fill()
        for (cx_, cy_, cr) in ((-0.22, 0.05, 0.10), (0.18, 0.22, 0.14), (-0.05, 0.35, 0.07), (0.30, -0.02, 0.05)):
            ctx.new_path(); ell(ctx, x + cx_ * w, y + cy_ * h, cr * w, cr * w * 0.35); rgba(ctx, (0.20, 0.20, 0.22), 1); ctx.fill()
            ctx.new_path(); ctx.arc(x + cx_ * w, y + cy_ * h, cr * w * 0.98, 0.15 * math.pi, 0.85 * math.pi); ctx.save(); ctx.scale(1, 1); ctx.restore()
            ctx.new_path(); ell(ctx, x + cx_ * w, y + (cy_ + 0.01) * h, cr * w, cr * w * 0.35); ctx.set_line_width(3 * U); rgba(ctx, (0.46, 0.46, 0.48), 0.8); ctx.stroke()
    ctx.restore()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 30 * U); ctx.set_line_width(5 * U); rgba(ctx, WHITE, 0.5); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

@shot(P("That's roughly as dark"))
def sh_d_asphalt(ctx, T, lt, k):             # « That's roughly as dark as an old, worn asphalt road. »
    board(ctx, T, (0.12, 0.10, 0.30), (0.01, 0.01, 0.08), st=0.3)
    t0 = P("That's roughly as dark")
    swatch_panel(ctx, W * 0.27, H * 0.50, W * 0.38, H * 0.56, T, "road", k_in(T, P("asphalt") - 0.4, 0.4))
    swatch_panel(ctx, W * 0.73, H * 0.50, W * 0.38, H * 0.56, T, "moon", k_in(T, t0, 0.4))
    ke = pop_s(T, P("asphalt road"))
    if ke > 0:
        ctx.save(); scaled(ctx, W * 0.5, H * 0.50, ke)
        circle(ctx, W * 0.5, H * 0.50, 58 * U, (0.04, 0.04, 0.14), 0.95)
        stext(ctx, "=", W * 0.5, H * 0.50, 110 * U, WARM, 1.0, halo=0.3)
        ctx.restore(); ctx.restore()
ttl(P("That's roughly as dark") + 0.05, P("Even at its brightest") - 0.05, "AS DARK AS OLD ASPHALT", WHITE, 88)

@shot(P("Even at its brightest"))
def sh_d_dimmer(ctx, T, lt, k):              # « Even at its brightest, a full moon is about four hundred thousand times dimmer than the Sun. »
    space81(ctx, T, (0.10, 0.06, 0.22), (0.0, 0.0, 0.05))
    t0 = P("four hundred thousand")
    sun81(ctx, W * 0.20, H * 0.52, W * 0.15, T)
    moon2(ctx, W * 0.84, H * 0.52, W * 0.030, T, 0.1, 0.0, 1.2)
    counter(ctx, 1, 400000, T, t0, 1.3, W * 0.57, H * 0.43, 132 * U, WARM, suf="×")
    if T > t0 + 0.4: stext(ctx, "DIMMER THAN THE SUN", W * 0.57, H * 0.58, 52 * U, WHITE, k_in(T, t0 + 0.4, 0.4), W * 0.40)

def shadow_blob(ctx, x, y, L, wd, dx, dy, a=0.55):
    """Ombre portée au sol (allongée de (x, y) vers la direction (dx, dy))."""
    nx, ny = -dy, dx
    ctx.new_path(); ctx.move_to(x + nx * wd / 2, y + ny * wd / 2); ctx.line_to(x + dx * L + nx * wd * 0.3, y + dy * L + ny * wd * 0.3)
    ctx.line_to(x + dx * L - nx * wd * 0.3, y + dy * L - ny * wd * 0.3); ctx.line_to(x - nx * wd / 2, y - ny * wd / 2); ctx.close_path()
    rgba(ctx, (0.10, 0.12, 0.34), a); ctx.fill()

@shot(P("And yet, on a clear"))
def sh_d_shadows(ctx, T, lt, k):             # « And yet, on a clear night, it's bright enough to cast shadows. »
    t0 = P("cast shadows")
    push(ctx, T, P("And yet, on a clear"), 1.0, 1.05, 4.5, 0.5, 0.7)
    scape(ctx, T, night=True, moon=(0.80, 0.22, 0.034), warm=0.05, glow_k=1.5, near=False)
    ks = k_in(T, t0 - 0.6, 0.8)
    dx, dy = -0.93, 0.36
    for (fx, fy, fh) in ((0.14, 0.80, 0.24), (0.30, 0.74, 0.16), (0.88, 0.78, 0.22)):
        shadow_blob(ctx, W * fx, H * fy, H * fh * 1.9 * ks, H * fh * 0.40, dx, dy)
        pine(ctx, W * fx, H * fy, H * fh, (0.05, 0.16, 0.30), 1)
    shadow_blob(ctx, W * 0.62, H * 0.79, H * 0.40 * ks, H * 0.05, dx, dy)
    person_sil(ctx, W * 0.62, H * 0.79, H * 0.22, (0.06, 0.07, 0.20))
    ctx.restore()
ttl(P("And yet, on a clear") + 0.05, S0("surge") - 0.05, "BRIGHT ENOUGH FOR SHADOWS", ICE, 84)

# ---------------------------------------------------------------- l'effet d'opposition
@shot(S0("surge"))
def sh_s_halffull(ctx, T, lt, k):            # « A half moon shows you half of the Moon's face. A full moon shows you all of it. »
    board(ctx, T, (0.10, 0.08, 0.30), (0.0, 0.01, 0.07))
    for (fx, f, t_) in ((0.30, 0.5, P("A half moon")), (0.70, 1.0, P("A full moon shows"))):
        kk = pop_s(T, t_ - 0.05)
        if kk <= 0: continue
        ctx.save(); scaled(ctx, W * fx, H * 0.50, kk)
        moon_phase(ctx, W * fx, H * 0.50, W * 0.14, T, f, True, 0.0, 1.0)
        label81(ctx, "HALF" if f < 1 else "FULL", W * fx, H * 0.80, 40, WHITE, 1.0)
        ctx.restore(); ctx.restore()
ttl(S0("surge") - 0.1, P("A half moon") - 0.05, "A REAL PUZZLE", WARM, 100)

@shot(P("So you'd expect"))
def sh_s_ten(ctx, T, lt, k):                 # « So you'd expect it to be twice as bright. It isn't. It's around ten times brighter. »
    board(ctx, T, (0.10, 0.08, 0.30), (0.0, 0.01, 0.07))
    base, unit, bw = H * 0.80, H * 0.052, W * 0.075
    t2, tx, t10 = P("twice as bright"), P("It isn't"), P("ten times brighter")
    moon_phase(ctx, W * 0.17, H * 0.52, W * 0.07, T, 0.5, True, 0.0, 0.8)
    moon_phase(ctx, W * 0.56, H * 0.52, W * 0.07, T, 1.0, True, 0.0, 1.0 + 0.8 * k_in(T, t10, 0.6))
    ctx.new_path(); ctx.move_to(W * 0.08, base); ctx.line_to(W * 0.92, base); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.4); ctx.stroke()
    ctx.new_path(); rrect(ctx, W * 0.30, base - unit, bw, unit, 8 * U); rgba(ctx, ICE, 0.9); ctx.fill()
    k2 = k_in(T, t2 - 0.1, 0.5)
    if k2 > 0 and T < t10 + 0.3:                                               # ce qu'on attendrait : × 2 (pointillés)
        hh = 2 * unit * k2
        ctx.new_path(); rrect(ctx, W * 0.69, base - hh, bw, hh, 8 * U); ctx.set_dash([10 * U, 8 * U]); ctx.set_line_width(5 * U); rgba(ctx, WHITE, 0.8); ctx.stroke(); ctx.set_dash([])
    k10 = ease(clamp((T - t10) / 0.9))
    if k10 > 0:
        hh = unit * lerp(2, 10, k10)
        ctx.new_path(); rrect(ctx, W * 0.69, base - hh, bw, hh, 8 * U)
        g = cairo.LinearGradient(0, base - hh, 0, base); g.add_color_stop_rgb(0, 1.0, 0.92, 0.55); g.add_color_stop_rgb(1, 1.0, 0.62, 0.20); ctx.set_source(g); ctx.fill()
    if T < t10 - 0.1:
        a_ = k_in(T, t2 - 0.05, 0.3)
        if a_ > 0: stext(ctx, "×2?", W * 0.50, H * 0.22, 120 * U, WHITE, a_)
        big_x(ctx, W * 0.50, H * 0.22, 70 * U, clamp((T - tx) / 0.35))
    bignum(ctx, "×10", W * 0.86, H * 0.30, 140 * U, WARM, T, t10 + 0.3)

ROCKS = [(_rnd.Random(70 + i).uniform(0.03, 0.97), _rnd.Random(170 + i).uniform(0.40, 0.95), _rnd.Random(270 + i).uniform(0.4, 1.0)) for i in range(46)]
ROCKS.sort(key=lambda q: q[1])
def regolith(ctx, T, u, bright=0.0, sun_xy=None, heat=0.0):
    """Sol lunaire en gros plan ; u = 0 : Soleil de côté (ombres longues) → 1 : Soleil dans le dos (ombres cachées)."""
    g = cairo.LinearGradient(0, 0, 0, H * 0.34); g.add_color_stop_rgb(0, 0.0, 0.0, 0.03); g.add_color_stop_rgb(1, 0.03, 0.03, 0.10)
    ctx.rectangle(0, 0, W, H * 0.34); ctx.set_source(g); ctx.fill(); stars(ctx, T, 0.8)
    if sun_xy: sun81(ctx, W * sun_xy[0], H * sun_xy[1], W * 0.035, T)
    lum = lerp(0.36, 0.78, u) + 0.12 * bright
    ctx.new_path(); ctx.move_to(0, H * 0.34)
    for i in range(41): ctx.line_to(W * i / 40, H * (0.34 - 0.012 * math.sin(i * 0.8) - 0.006 * math.sin(i * 2.3)))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    g = cairo.LinearGradient(0, H * 0.33, 0, H); g.add_color_stop_rgb(0, lum * 0.80, lum * 0.80, lum * 0.84); g.add_color_stop_rgb(1, lum * 1.05, lum * 1.03, lum); ctx.set_source(g); ctx.fill()
    dx, dy = lerp(1.0, 0.0, u), lerp(0.10, -0.30, u)
    L0 = lerp(2.6, 0.0, u)
    for (fx, fy, fr) in ROCKS:
        p = (fy - 0.30) / 0.70; r = W * 0.030 * fr * (0.35 + 0.9 * p)
        x, y = W * fx, H * (0.34 + 0.64 * (fy - 0.40) / 0.55)
        if L0 > 0.02:
            ctx.new_path(); ell(ctx, x + dx * r * L0 * 0.55, y + dy * r * L0 * 0.5 + 0.25 * r, r * (0.55 + L0 * 0.55), r * 0.30, math.atan2(dy, max(dx, 1e-3)) * 0.3)
            rgba(ctx, (0.04, 0.04, 0.08), 0.85); ctx.fill()
        ctx.new_path(); ell(ctx, x, y, r, r * 0.62)
        gr = cairo.RadialGradient(x - dx * 0.4 * r - 0.1 * r, y - 0.3 * r, 0.1 * r, x, y, r * 1.1)
        gr.add_color_stop_rgb(0, min(1, lum * 1.25), min(1, lum * 1.25), min(1, lum * 1.28)); gr.add_color_stop_rgb(1, lum * lerp(0.45, 0.85, u), lum * lerp(0.45, 0.85, u), lum * lerp(0.50, 0.88, u))
        ctx.set_source(gr); ctx.fill()
    if bright > 0:
        ctx.rectangle(0, H * 0.33, W, H); rgba(ctx, WHITE, 0.10 * bright); ctx.fill()
    if heat > 0:
        for j in range(5): heat_waves(ctx, W * (0.12 + 0.19 * j), H * (0.62 + 0.05 * (j % 2)), W * 0.10, T + j * 0.3, 0.55 * heat)

@shot(P("The reason is shadows"))
def sh_s_pebbles(ctx, T, lt, k):             # « When the Sun is directly behind you, every rock, every pebble… hides its own shadow behind itself… »
    t0, t1 = P("When the Sun is directly"), P("vanish at once", end=True)
    u = ease(clamp((T - t0) / (t1 - t0)))
    br = k_in(T, P("lights up") - 0.2, 0.6)
    sx, sy = lerp(0.06, 0.50, u), lerp(0.18, 1.15, u ** 1.6)
    push(ctx, T, P("The reason is shadows"), 1.0, 1.08, 13.0, 0.5, 0.6)
    regolith(ctx, T, u, br, (sx, sy) if sy < 1.1 else None)
    ctx.restore()
    if 0.15 < u < 0.97:                                                            # le Soleil passe derrière le spectateur
        arrow81(ctx, W * (sx + 0.05), H * (sy - 0.02), W * (sx + 0.10), H * (sy + 0.10), WARM, 6, 1.0, 0.8, 20)
ttl(P("The reason is shadows") - 0.05, P("When the Sun is directly") - 0.05, "SHADOWS", WHITE, 104)
ttl(P("When the Sun is directly") + 0.05, P("every pebble") - 0.05, "SUN BEHIND YOU", WARM, 96)
ttl(P("all those tiny shadows") - 0.05, P("Scientists call it") - 0.05, "ALL SHADOWS VANISH", ICE, 92)

@shot(P("Scientists call it"))
def sh_s_surge(ctx, T, lt, k):               # « Scientists call it the opposition surge. »
    space81(ctx, T, (0.12, 0.08, 0.30), (0.0, 0.0, 0.05))
    t0 = P("opposition surge")
    kb = k_in(T, t0 - 0.1, 0.6)
    fl = math.exp(-((T - t0 - 0.3) * 3.0) ** 2)
    push(ctx, T, P("Scientists call it"), 1.0, 1.06, 3.0)
    glow(ctx, W * 0.5, H * 0.52, W * 0.45, (1.0, 0.95, 0.80), 0.25 * kb + 0.35 * fl)
    moon2(ctx, W * 0.5, H * 0.52, W * 0.17, T, 0.05, 0.0, 1.0 + 1.0 * kb)
    ctx.restore()
ttl(P("Scientists call it") + 0.05, P("And that sunlit ground") - 0.05, "OPPOSITION SURGE", WARM, 104)

@shot(P("And that sunlit ground"))
def sh_s_hot(ctx, T, lt, k):                 # « And that sunlit ground is hot… about two hundred fifty degrees Fahrenheit. »
    push(ctx, T, P("And that sunlit ground"), 1.0, 1.05, 7.0, 0.4, 0.6)
    regolith(ctx, T, 0.85, 0.6, (0.10, 0.14), heat=k_in(T, P("is hot") - 0.1, 0.6))
    ctx.restore()
    t0 = P("two hundred fifty")
    kt = k_in(T, t0 - 0.3, 0.4)
    if kt > 0:
        ctx.save(); ctx.translate(0, (1 - kt) * H * 0.3)
        card(ctx, W * 0.80, H * 0.48, W * 0.13, H * 0.52, (0.05, 0.06, 0.16), 0.85, 26, WARM, 0.4)
        thermometer(ctx, W * 0.80, H * 0.44, H * 0.20, T, lerp(0.2, 0.92, ease(clamp((T - t0) / 1.2))))
        ctx.restore()
    counter(ctx, 0, 250, T, t0, 1.2, W * 0.46, H * 0.46, 150 * U, CORAL, suf="°F")
ttl(P("And that sunlit ground") + 0.05, P("two hundred fifty") - 0.4, "THE GROUND IS HOT", CORAL, 96)

# ================================================================ s81_d.py

# ================================================================ plans 2/3 : superlune → mémoire
# ---------------------------------------------------------------- 3 · SUPERLUNE
@shot(S0("supermoon"))
def sh_m_bigger(ctx, T, lt, k):              # « So the full moon is brighter than it should be. But is it ever bigger? »
    space81(ctx, T, (0.14, 0.10, 0.36), (0.01, 0.01, 0.07))
    tb = P("is it ever bigger")
    kb = ease(clamp((T - tb) / 0.6))
    r = W * 0.15 * (1 + 0.10 * kb * (0.5 + 0.5 * math.sin((T - tb) * 3)))
    moon2(ctx, W * 0.5, H * 0.52, r, T, 0.15, 0.0, 1.3)
    if kb > 0:
        for sg in (-1, 1):
            arrow81(ctx, W * 0.5 + sg * (r + 30 * U), H * 0.52, W * 0.5 + sg * (r + 110 * U), H * 0.52, WARM, 8, kb, 1.0, 24)
chap(S0("supermoon") - 0.2, P("But is it ever") - 0.05, 3, "SUPERMOON")
ttl(P("But is it ever"), P("Sometimes, yes") - 0.05, "EVER BIGGER?", WARM, 110)

EL_C, EL_A, EL_B = (0.56, 0.50), 0.30, 0.27       # ellipse : centre (W, H), demi-axes (W, H)
EARTH_F = (EL_C[0] - 0.55 * EL_A, EL_C[1])
def ell_pt(E):
    return W * (EL_C[0] + math.cos(E) * EL_A), H * (EL_C[1] + math.sin(E) * EL_B)

@shot(P("Sometimes, yes"))
def sh_m_ellipse(ctx, T, lt, k):             # « The Moon's orbit isn't a perfect circle… closest point to Earth, we call it a supermoon. »
    _TAG[0] = "Simplified diagram, shape exaggerated"
    space81(ctx, T, (0.10, 0.08, 0.30), (0.01, 0.01, 0.07))
    km = ease(clamp((T - P("perfect circle")) / 0.8))
    ex, ey = W * EARTH_F[0], H * EARTH_F[1]
    if km < 1:
        ctx.new_path(); ctx.arc(ex, ey, H * 0.30, 0, 2 * math.pi); ctx.set_dash([10 * U, 14 * U]); ctx.set_line_width(5 * U); rgba(ctx, ICE, 0.6 * (1 - km)); ctx.stroke(); ctx.set_dash([])
    if km > 0:
        ctx.new_path()
        for i in range(73):
            x_, y_ = ell_pt(i * 2 * math.pi / 72)
            (ctx.move_to if i == 0 else ctx.line_to)(x_, y_)
        ctx.set_dash([10 * U, 14 * U]); ctx.set_line_width(5 * U); rgba(ctx, ICE, 0.7 * km); ctx.stroke(); ctx.set_dash([])
    earth81(ctx, ex, ey, W * 0.045, T, True)
    t0, t1 = P("When a full moon happens"), P("closest point", end=True)
    E = math.radians(lerp(-60, -180, ease(clamp((T - t0) / (t1 - t0)))))
    if km <= 0:
        mx, my = ex + math.cos(E) * H * 0.30, ey + math.sin(E) * H * 0.30
    else:
        mx, my = ell_pt(E)
    ksup = k_in(T, P("we call it a supermoon"), 0.5)
    if ksup > 0: glow(ctx, mx, my, W * 0.07, WARM, 0.5 * ksup)
    moon2(ctx, mx, my, W * 0.026 * (1 + 0.15 * ksup), T, 0.2, 0.0, 1.0)
    kl = k_in(T, P("closest point") - 0.1, 0.4) * (1 - k_in(T, P("we call it a supermoon") - 0.2, 0.3))
    if kl > 0:
        px_, py_ = ell_pt(math.pi)
        dashed_line(ctx, ex - W * 0.05, ey, px_ + W * 0.03, py_, kl, WARM, 5 * U, 0.9, (10, 8))
        label81(ctx, "CLOSEST POINT", W * 0.26, H * 0.66, 36, WARM, kl)
ttl(P("Sometimes, yes"), P("isn't a perfect circle") - 0.05, "SOMETIMES, YES", WHITE, 100)
ttl(P("isn't a perfect circle"), P("When a full moon happens") - 0.05, "NOT A PERFECT CIRCLE", ICE, 92)
ttl(P("we call it a supermoon") - 0.05, P("This Wednesday's full moon") - 0.05, "SUPERMOON", WARM, 120)

@shot(P("This Wednesday's full moon"))
def sh_m_distance(ctx, T, lt, k):            # « This Wednesday's full moon will be about two hundred twenty-one thousand miles away. »
    _TAG[0] = "Not to scale"
    space81(ctx, T, (0.12, 0.08, 0.30), (0.01, 0.01, 0.07))
    t0 = P("two hundred twenty-one thousand")
    earth81(ctx, W * 0.14, H * 0.55, W * 0.085, T, True)
    moon2(ctx, W * 0.86, H * 0.55, W * 0.032, T, 0.2, 0.0, 1.3)
    kl = ease(clamp((T - t0 + 0.4) / 1.0))
    if kl > 0:
        x0, x1 = W * 0.25, W * 0.82
        xm = lerp(x0, x1, kl)
        ctx.new_path(); ctx.move_to(x0, H * 0.55); ctx.line_to(xm, H * 0.55); ctx.set_line_width(6 * U); rgba(ctx, WARM, 0.9); ctx.stroke()
        arrow81(ctx, x0 + 40 * U, H * 0.55, x0, H * 0.55, WARM, 6, 1.0, 1.0, 24)
        if kl > 0.98: arrow81(ctx, x1 - 40 * U, H * 0.55, x1, H * 0.55, WARM, 6, 1.0, 1.0, 24)
    counter(ctx, 0, 221000, T, t0, 1.4, W * 0.53, H * 0.40, 120 * U, WARM, pre="≈ ")
    if T > t0 + 0.6: stext(ctx, "MILES", W * 0.53, H * 0.68, 64 * U, WHITE, k_in(T, t0 + 0.6, 0.4))

@shot(P("That's the closest full moon"))
def sh_m_2018(ctx, T, lt, k):                # « That's the closest full moon since January twenty eighteen. »
    board(ctx, T, (0.16, 0.10, 0.36), (0.02, 0.02, 0.10))
    t0 = P("twenty eighteen", end=True) + 0.25
    pages = [("2018", "JAN", PURPLE)] + [(str(y), "", (0.25, 0.45, 0.95)) for y in range(2019, 2026)] + [("2026", "DEC 23", CORAL)]
    kc = pop_s(T, P("since January") - 0.1)
    if kc > 0:
        ctx.save(); scaled(ctx, W * 0.5, H * 0.52, kc)
        calendar(ctx, W * 0.5, H * 0.52, W * 0.17, T, pages, t0, 0.13, 0.22)
        ctx.restore(); ctx.restore()
    if T > t0 + 9 * 0.13:
        for sg in (-1, 1): moon2(ctx, W * (0.5 + sg * 0.25), H * 0.50, W * 0.05, T, 0.2, 0.0, 1.2, k_in(T, t0 + 1.2, 0.4))
ttl(P("That's the closest full moon") + 0.05, P("Compared with an average") - 0.05, "CLOSEST SINCE 2018", WARM, 100)

@shot(P("Compared with an average"))
def sh_m_compare(ctx, T, lt, k):             # « …about eight percent wider and about sixteen percent brighter. »
    space81(ctx, T, (0.12, 0.08, 0.30), (0.01, 0.01, 0.07))
    tw, tb = P("eight percent wider"), P("sixteen percent")
    r0 = W * 0.13
    moon2(ctx, W * 0.29, H * 0.50, r0, T, 0.15, 0.0, 0.9)
    kb = k_in(T, tb, 0.6)
    moon2(ctx, W * 0.71, H * 0.50, r0 * 1.08, T, 0.15, 0.0, 0.9 + 0.9 * kb)
    label81(ctx, "AVERAGE", W * 0.29, H * 0.79, 38, WHITE, 1.0)
    label81(ctx, "SUPERMOON", W * 0.71, H * 0.79, 38, WARM, 1.0)
    kw = k_in(T, tw - 0.1, 0.4)
    if kw > 0:                                                                  # la taille moyenne, en pointillés, sur la superlune
        ctx.new_path(); ctx.arc(W * 0.71, H * 0.50, r0, 0, 2 * math.pi); ctx.set_dash([10 * U, 8 * U]); ctx.set_line_width(4 * U); rgba(ctx, CYAN, 0.95 * kw); ctx.stroke(); ctx.set_dash([])
    bignum(ctx, "+8% WIDER", W * 0.5, H * 0.15, 96 * U, CYAN, T, tw) if T < tb - 0.1 else bignum(ctx, "+16% BRIGHTER", W * 0.5, H * 0.15, 96 * U, WARM, T, tb)

@shot(P("That's real"))
def sh_m_notice(ctx, T, lt, k):              # « That's real. But honestly, it's hard to notice with your eyes alone. »
    sw = 1 + 0.08 * (0.5 + 0.5 * math.sin((T - P("That's real")) * 4.0))
    scape(ctx, T, moon=(0.62, RG - 0.12, 0.030 * sw), stops=DUSK80, warm=0.8, hgl=(0.62, (1.0, 0.60, 0.40), 0.20))
    person_sil(ctx, W * 0.30, H * 0.80, H * 0.24, (0.06, 0.06, 0.18))
    kq = pop_s(T, P("hard to notice"))
    if kq > 0: stext(ctx, "?", W * 0.355, H * 0.44, 110 * U * kq, WARM, 1.0, halo=0.6)
ttl(P("That's real"), P("hard to notice") - 0.05, "IT'S REAL…", WHITE, 100)
ttl(P("hard to notice"), S0("illusion") - 0.05, "BUT HARD TO NOTICE", ICE, 96)

# ---------------------------------------------------------------- l'illusion de la Lune
@shot(S0("illusion"))
def sh_l_low(ctx, T, lt, k):                 # « When the Moon is low on the horizon, it looks enormous. »
    push(ctx, T, S0("illusion"), 1.0, 1.08, 4.5, 0.5, 0.62)
    kb = ease(clamp((T - P("looks enormous") + 0.3) / 0.8))
    scape(ctx, T, moon=(0.52, RG - 0.06, lerp(0.05, 0.09, kb)), stops=DUSK80, warm=0.95, hgl=(0.52, (1.0, 0.55, 0.35), 0.30))
    ctx.restore()
ttl(S0("illusion"), P("When the Moon is low") - 0.05, "WHAT YOU WILL NOTICE", WHITE, 88)
ttl(P("When the Moon is low"), P("looks enormous") - 0.05, "LOW ON THE HORIZON", WARM, 92)
ttl(P("looks enormous"), P("A few hours later") - 0.05, "ENORMOUS!", WARM, 120)

@shot(P("A few hours later"))
def sh_l_high(ctx, T, lt, k):                # « A few hours later, high in the sky, it looks small again. »
    t0 = P("A few hours later")
    u = ease(clamp((T - t0) / 1.6))
    scape(ctx, T, night=True, moon=(lerp(0.52, 0.60, u), lerp(RG - 0.06, 0.22, u), 0.028), warm=lerp(0.9, 0.05, u), glow_k=1.2)
    clock(ctx, W * 0.09, H * 0.34, W * 0.050, T, 2 * math.pi * 3 * u)
ttl(P("high in the sky") - 0.05, P("That one is an illusion") - 0.05, "LOOKS SMALL", ICE, 110)

def photo_panel(ctx, x, y, w, h, T, low, k, ring=0.0):
    if k <= 0: return
    ctx.save(); ctx.translate(0, (1 - ease(k)) * 0.10 * H)
    ctx.new_path(); rrect(ctx, x - w / 2 - 14 * U, y - h / 2 - 14 * U, w + 28 * U, h + 28 * U, 20 * U); rgba(ctx, (0.95, 0.95, 1.0), 1); ctx.fill()
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 12 * U); ctx.clip()
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2)
    for (p_, c_) in (DUSK80 if low else NIGHT80): g.add_color_stop_rgb(p_, *c_)
    ctx.rectangle(x - w / 2, y - h / 2, w, h); ctx.set_source(g); ctx.fill(); stars(ctx, T, 0.7)
    r = W * 0.045; my = y + h * 0.18 if low else y - h * 0.18
    moon2(ctx, x, my, r, T, 0.9 if low else 0.0, 0.0, 1.1)
    if low:
        ctx.new_path(); ctx.move_to(x - w, y + h * 0.30)
        for i in range(21): ctx.line_to(x - w / 2 + w * i / 20, y + h * (0.30 - 0.02 * math.sin(i * 1.3)))
        ctx.line_to(x + w, y + h); ctx.line_to(x - w, y + h); ctx.close_path(); rgba(ctx, (0.30, 0.26, 0.58), 1); ctx.fill()
    else:
        ctx.rectangle(x - w, y + h * 0.36, 2 * w, h); rgba(ctx, (0.12, 0.12, 0.32), 1); ctx.fill()
    ctx.restore()
    if ring > 0:
        yy = my - r - 26 * U
        for sg in (-1, 1):
            ctx.new_path(); ctx.move_to(x + sg * r, my); ctx.line_to(x + sg * r, yy - 10 * U); ctx.set_line_width(4 * U); rgba(ctx, WARM, ring); ctx.stroke()
        ctx.new_path(); ctx.move_to(x - r * ring, yy); ctx.line_to(x + r * ring, yy); ctx.set_line_width(6 * U); rgba(ctx, WARM, ring); ctx.stroke()
    ctx.restore()

@shot(P("That one is an illusion"))
def sh_l_photos(ctx, T, lt, k):              # « Photograph it at both moments, and it's the same size. »
    board(ctx, T, (0.14, 0.10, 0.34), (0.02, 0.02, 0.10))
    tp = P("Photograph it")
    ka, kb = k_in(T, tp - 0.1, 0.4), k_in(T, tp + 0.25, 0.4)
    ring = k_in(T, P("same size") - 0.2, 0.5)
    photo_panel(ctx, W * 0.28, H * 0.52, W * 0.36, H * 0.56, T, True, ka, ring)
    photo_panel(ctx, W * 0.72, H * 0.52, W * 0.36, H * 0.56, T, False, kb, ring)
    fl = math.exp(-((T - tp - 0.1) * 8) ** 2) + math.exp(-((T - tp - 0.45) * 8) ** 2)
    if fl > 0.01: ctx.rectangle(0, 0, W, H); rgba(ctx, WHITE, 0.45 * fl); ctx.fill()
    ke = pop_s(T, P("same size"))
    if ke > 0:
        ctx.save(); scaled(ctx, W * 0.5, H * 0.52, ke)
        circle(ctx, W * 0.5, H * 0.52, 58 * U, (0.04, 0.04, 0.14), 0.95)
        stext(ctx, "=", W * 0.5, H * 0.52, 110 * U, WARM, 1.0, halo=0.3)
        ctx.restore(); ctx.restore()
ttl(P("That one is an illusion"), P("same size") - 0.05, "AN ILLUSION", ICE, 110)
ttl(P("same size"), P("Your brain compares") - 0.05, "SAME SIZE", WARM, 120)

@shot(P("Your brain compares"))
def sh_l_brain(ctx, T, lt, k):               # « Your brain compares it with the trees and houses on the horizon, and blows it up. »
    _TAG[0] = "Simplified illustration"
    t0 = P("Your brain compares")
    g = cairo.LinearGradient(0, 0, 0, H * 0.66)
    for (p_, c_) in DUSK80: g.add_color_stop_rgb(p_, *c_)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); stars(ctx, T, 0.5)
    _CTX[0] = ctx
    mx0, my0 = W * 0.76, H * 0.625
    moon2(ctx, mx0, my0, W * 0.020, T, 0.9, 0.0, 1.0)
    ridge_path(0.645, 0.006, 1.0); rgba(ctx, (0.36, 0.30, 0.64), 1); ctx.fill()
    kh = k_in(T, P("trees and houses") - 0.1, 0.4)
    for (fx, i) in ((0.58, 1), (0.66, 3), (0.86, 2), (0.93, 0)):
        tiny(ctx, W * fx, H * 0.65, 0.45, lambda fx=fx, i=i: cottage(ctx, W * fx, H * 0.65, W * 0.10, i, T))
    for (fx, fh) in ((0.62, 0.10), (0.71, 0.13), (0.81, 0.09), (0.98, 0.12)): pine(ctx, W * fx, H * 0.655, H * fh, (0.10, 0.34, 0.44), 1)
    if kh > 0: glow(ctx, W * 0.78, H * 0.62, W * 0.25, WARM, 0.25 * kh)
    ctx.rectangle(0, H * 0.655, W, H); g0 = cairo.LinearGradient(0, H * 0.65, 0, H); g0.add_color_stop_rgb(0, 0.72, 0.70, 0.96); g0.add_color_stop_rgb(1, 0.38, 0.38, 0.76); ctx.set_source(g0); ctx.fill()
    big = ease(clamp((T - P("blows it up") + 0.2) / 0.7))
    R = W * lerp(0.02, 0.13, big)
    mx, my = lerp(mx0, W * 0.72, big), lerp(my0, H * 0.38, big)
    if big > 0: moon2(ctx, mx, my, R, T, 0.9, 0.0, 0.8, 0.70 * big)
    hx, hy, hr = W * 0.20, H * 0.46, H * 0.20                                   # tête de profil (vers la droite), en contre-jour
    ctx.new_path(); ctx.move_to(hx - 0.80 * hr, hy + 1.3 * hr)
    ctx.curve_to(hx - 0.85 * hr, hy + 2.0 * hr, hx - 1.9 * hr, hy + 2.1 * hr, hx - 2.2 * hr, H * 1.1)
    ctx.line_to(hx + 1.6 * hr, H * 1.1); ctx.curve_to(hx + 1.4 * hr, hy + 2.2 * hr, hx + 0.6 * hr, hy + 2.0 * hr, hx + 0.52 * hr, hy + 1.3 * hr)
    ctx.close_path(); rgba(ctx, SIL, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(hx - 0.85 * hr, hy + 1.6 * hr)
    ctx.curve_to(hx - 1.05 * hr, hy + 0.5 * hr, hx - 0.95 * hr, hy - 0.95 * hr, hx + 0.05 * hr, hy - 1.0 * hr)
    ctx.curve_to(hx + 0.75 * hr, hy - 1.0 * hr, hx + 0.95 * hr, hy - 0.40 * hr, hx + 0.92 * hr, hy - 0.05 * hr)
    ctx.line_to(hx + 1.12 * hr, hy + 0.28 * hr); ctx.line_to(hx + 0.92 * hr, hy + 0.36 * hr)
    ctx.curve_to(hx + 0.95 * hr, hy + 0.60 * hr, hx + 0.88 * hr, hy + 0.80 * hr, hx + 0.62 * hr, hy + 0.85 * hr)
    ctx.line_to(hx + 0.55 * hr, hy + 1.6 * hr); ctx.close_path(); rgba(ctx, SIL, 1); ctx.fill()
    brain80(ctx, hx - 0.05 * hr, hy - 0.30 * hr, 0.52 * hr, T)
    ex_, ey_ = hx + 0.70 * hr, hy - 0.02 * hr
    kb = k_in(T, t0 + 0.3, 0.5)
    if kb > 0:                                                                  # le regard : vers la Lune réelle, puis vers la Lune « gonflée »
        tx, ty, tr = (mx, my, R) if big > 0.05 else (mx0, my0, W * 0.02)
        ctx.new_path(); ctx.move_to(ex_, ey_); ctx.line_to(tx, ty - tr); ctx.line_to(tx, ty + tr); ctx.close_path()
        gb = cairo.LinearGradient(ex_, 0, tx, 0); gb.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.35 * kb); gb.add_color_stop_rgba(1, 1, 0.85, 0.6, 0.05)
        ctx.set_source(gb); ctx.fill()
ttl(P("Your brain compares") + 0.05, P("blows it up") - 0.1, "YOUR BRAIN COMPARES", WHITE, 92)
ttl(P("blows it up") - 0.05, P("Here's a test") - 0.05, "…AND BLOWS IT UP", WARM, 96)

PS = 0.068                                                                     # le petit doigt en 16:9 (largeur ≈ 0,07 W)
@shot(P("Here's a test"))
def sh_l_pinky(ctx, T, lt, k):               # « Hold out your arm, and cover the Moon with your pinky nail. It fits, near the horizon and high in the sky. »
    th = P("high in the sky", 1)
    if T < th:
        mx, my = 0.60, RG - 0.03
        scape(ctx, T, moon=(mx, my, 0.022), stops=DUSK80, warm=0.95, hgl=(0.60, (1.0, 0.55, 0.35), 0.25))
        kk = hand_cover(ctx, T, P("Hold out your arm"), P("pinky nail", end=True), W * mx, H * my)
    else:
        mx, my = 0.56, 0.26
        scape(ctx, T, night=True, moon=(mx, my, 0.022), warm=0.05, glow_k=1.2)
        kk = hand_cover(ctx, T, th - 0.05, th + 0.35, W * mx, H * my)
    for t_ in (P("It fits"), th + 0.4):
        kf = clamp((T - t_) / 0.35)
        if 0 < kf < 1:
            for i in range(8):
                an = i * math.pi / 4 + 0.3; r0, r1 = W * (0.06 + 0.03 * kf), W * (0.08 + 0.05 * kf)
                cx_, cy_ = (W * 0.60, H * (RG - 0.03)) if t_ < th else (W * 0.56, H * 0.26)
                ctx.new_path(); ctx.move_to(cx_ + math.cos(an) * r0, cy_ + math.sin(an) * r0); ctx.line_to(cx_ + math.cos(an) * r1, cy_ + math.sin(an) * r1)
                ctx.set_line_width(5 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, WARM, 0.8 * (1 - kf)); ctx.stroke()
ttl(P("Here's a test"), P("It fits") - 0.05, "PINKY TEST", WARM, 110)
ttl(P("It fits"), S0("lunatic") - 0.05, "IT FITS!", WARM, 120)

# ---------------------------------------------------------------- 4 · LA FOLIE DE LA PLEINE LUNE ?
def night_field(ctx, T, moon=(0.72, 0.26, 0.075), y0=0.72):
    g = cairo.LinearGradient(0, 0, 0, H * y0); g.add_color_stop_rgb(0, 0.03, 0.03, 0.15); g.add_color_stop_rgb(1, 0.24, 0.18, 0.50)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); stars(ctx, T, 1.0)
    if moon: moon2(ctx, W * moon[0], H * moon[1], W * moon[2], T, 0.2, 0.0, 1.5)
    _CTX[0] = ctx
    ridge_path(y0, 0.012, 2.4); g = cairo.LinearGradient(0, H * y0, 0, H); g.add_color_stop_rgb(0, 0.18, 0.16, 0.40); g.add_color_stop_rgb(1, 0.06, 0.05, 0.16); ctx.set_source(g); ctx.fill()

@shot(S0("lunatic"))
def sh_n_crowd(ctx, T, lt, k):               # « Now, the big question. Does the full moon change how we behave? »
    push(ctx, T, S0("lunatic"), 1.0, 1.06, 4.0, 0.5, 0.55)
    night_field(ctx, T)
    for i, (fx, fh, ph) in enumerate(((0.14, 0.30, 0.0), (0.28, 0.34, 1.3), (0.42, 0.31, 2.1), (0.57, 0.35, 0.7), (0.73, 0.30, 2.6), (0.87, 0.33, 1.8))):
        person_sil(ctx, W * fx, H * 0.90, H * fh, (0.04, 0.04, 0.12), 1.0, 0.0, 0.03 * math.sin(T * 1.3 + ph))
        kq = pop_s(T, P("change how we behave") - 0.2 + 0.12 * i)
        if kq > 0:
            ctx.save(); scaled(ctx, W * fx, H * (0.90 - fh - 0.06), kq)
            chalk_line(ctx, qmark_pts(W * fx, H * (0.90 - fh - 0.06), W * 0.035)[:-1], 1.0, 9 * U, 1.0, WARM)
            circle(ctx, W * fx, H * (0.90 - fh - 0.06) + 0.62 * W * 0.035, 7 * U, WARM, 1)
            ctx.restore(); ctx.restore()
    ctx.restore()
chap(S0("lunatic") - 0.2, P("Does the full moon change") - 0.05, 4, "MOON MADNESS?")
ttl(P("Does the full moon change"), P("The idea is old") - 0.05, "DOES IT CHANGE US?", WARM, 96)

def stext_parts(ctx, parts, x, y, size, a=1.0, track=0.045):
    """Mot en plusieurs couleurs (même style que stext), centré en x."""
    ctx.select_font_face("Inter ExtraBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    def wid(s): return sum(ctx.text_extents(c).x_advance for c in s) + track * size * (len(s) - 1)
    total = sum(wid(s) for s, _ in parts) + track * size * (len(parts) - 1)
    xx = x - total / 2
    for s, col in parts:
        w_ = wid(s); stext(ctx, s, xx + w_ / 2, y, size, col, a, track=track)
        xx += w_ + track * size

@shot(P("The idea is old"))
def sh_n_luna(ctx, T, lt, k):                # « The word lunatic comes from luna, the Latin word for Moon. »
    board(ctx, T, (0.30, 0.18, 0.30), (0.06, 0.03, 0.08), st=0.2)
    t1, t2, t3 = P("The word lunatic"), P("comes from luna"), P("the Latin word for Moon")
    kw = k_in(T, t1 - 0.1, 0.4)
    if kw > 0:
        hl = k_in(T, t2, 0.4)
        stext_parts(ctx, [("LUNA", mix(WHITE, WARM, hl)), ("TIC", WHITE)], W * 0.5, H * 0.30 - (1 - kw) * 30 * U, 150 * U, kw)
    kt = k_in(T, t2 - 0.2, 0.5)
    if kt > 0:
        ctx.save(); ctx.translate(0, (1 - kt) * H * 0.25)
        tablet_stone(ctx, W * 0.5, H * 0.62, W * 0.46, H * 0.28, "LVNA", clamp((T - t2) / 0.6))
        ctx.restore()
    km = pop_s(T, t3 + 0.5)
    if km > 0:
        ctx.save(); scaled(ctx, W * 0.84, H * 0.62, km)
        moon2(ctx, W * 0.84, H * 0.62, W * 0.06, T, 0.3, 0.0, 1.2)
        ctx.restore(); ctx.restore()
        arrow81(ctx, W * 0.75, H * 0.62, W * 0.77, H * 0.62, WARM, 8, km, 1.0, 26)
ttl(P("The idea is old"), P("The word lunatic") - 0.05, "AN OLD IDEA", WARM, 104)

@shot(P("And many nurses"))
def sh_n_er(ctx, T, lt, k):                  # « …nurses, police officers, and emergency room workers will tell you that full-moon nights are wilder. »
    push(ctx, T, P("And many nurses"), 1.0, 1.05, 6.0, 0.5, 0.6)
    night_field(ctx, T, (0.84, 0.22, 0.060), 0.80)
    hospital(ctx, W * 0.46, H * 0.80, W * 0.50, H * 0.40, T)
    for (fx, fh) in ((0.08, 0.20), (0.90, 0.17)): pine(ctx, W * fx, H * 0.82, H * fh, (0.05, 0.12, 0.26), 1)
    ctx.restore()
ttl(P("And many nurses") + 0.05, P("are wilder") - 0.3, "MANY WORKERS SWEAR…", WHITE, 88)
ttl(P("are wilder") - 0.25, P("So scientists checked") - 0.05, "WILDER NIGHTS?", CORAL, 104)

GRID37 = [(0.20 + 0.087 * (i % 8), 0.33 + 0.105 * (i // 8)) for i in range(37)]
def papers37(ctx, T, t0, dim=0.0):
    for i, (fx, fy) in enumerate(GRID37):
        kk = clamp((T - t0 - 0.045 * i) / 0.35)
        if kk <= 0: continue
        e = ease(kk)
        x = lerp(W * (0.5 + 0.6 * math.cos(i * 2.4)), W * fx, e); y = lerp(H * (0.5 + 0.6 * math.sin(i * 2.4)), H * fy, e)
        paper(ctx, x, y, W * 0.045, (1 - e) * 1.5 + 0.04 * math.sin(i), 1.0 - 0.45 * dim, 4)

@shot(P("So scientists checked"))
def sh_n_37(ctx, T, lt, k):                  # « So scientists checked. In nineteen eighty-five, two researchers combined thirty-seven studies… »
    board(ctx, T, (0.10, 0.12, 0.34), (0.01, 0.02, 0.09))
    papers37(ctx, T, P("combined") - 0.2)
    counter(ctx, 0, 37, T, P("thirty-seven studies"), 1.0, W * 0.5, H * 0.17, 100 * U, WARM, suf=" STUDIES")
ttl(P("So scientists checked") + 0.05, P("In nineteen eighty-five") - 0.05, "SCIENTISTS CHECKED", ICE, 96)
ttl(P("In nineteen eighty-five"), P("thirty-seven studies") - 0.1, "1985", WARM, 120)

@shot(P("Their conclusion"))
def sh_n_nolink(ctx, T, lt, k):              # « Their conclusion: no meaningful link. »
    board(ctx, T, (0.10, 0.12, 0.34), (0.01, 0.02, 0.09))
    papers37(ctx, T, -100, k_in(T, P("no meaningful link") - 0.1, 0.3))
    stamp81(ctx, "NO MEANINGFUL LINK", W * 0.5, H * 0.55, 92 * U, CORAL, T, P("no meaningful link"), -0.07)
ttl(P("Their conclusion"), P("no meaningful link") - 0.05, "THEIR CONCLUSION", WHITE, 96)

# ---------------------------------------------------------------- les naissances
def nursery(ctx, T):
    g = cairo.RadialGradient(W * 0.78, H * 0.35, 10, W * 0.6, H * 0.5, W * 0.9); g.add_color_stop_rgb(0, 0.30, 0.24, 0.52); g.add_color_stop_rgb(1, 0.06, 0.05, 0.16)
    ctx.set_source(g); ctx.paint()
    ctx.rectangle(0, H * 0.80, W, H * 0.2); rgba(ctx, (0.16, 0.12, 0.28), 1); ctx.fill()
    wx, wy, ww, wh = W * 0.80, H * 0.36, W * 0.22, H * 0.44
    ctx.save(); ctx.new_path(); ctx.rectangle(wx - ww / 2, wy - wh / 2, ww, wh); ctx.clip()
    go = cairo.LinearGradient(0, wy - wh / 2, 0, wy + wh / 2); go.add_color_stop_rgb(0, 0.04, 0.05, 0.20); go.add_color_stop_rgb(1, 0.24, 0.22, 0.56)
    ctx.rectangle(wx - ww / 2, wy - wh / 2, ww, wh); ctx.set_source(go); ctx.fill(); stars(ctx, T, 0.8)
    moon2(ctx, wx, wy - 0.05 * wh, W * 0.055, T, 0.15, 0.0, 1.4)
    ctx.restore()
    ctx.new_path(); ctx.rectangle(wx - ww / 2 - 14 * U, wy - wh / 2 - 14 * U, ww + 28 * U, wh + 28 * U); ctx.rectangle(wx - ww / 2, wy - wh / 2, ww, wh)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); rgba(ctx, (0.66, 0.64, 0.86), 1); ctx.fill(); ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.new_path(); ctx.move_to(wx - ww / 2, wy + 0.28 * wh); ctx.line_to(wx + ww / 2, wy + 0.28 * wh); ctx.set_line_width(8 * U); rgba(ctx, (0.66, 0.64, 0.86), 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(wx - ww / 2, wy - wh / 2); ctx.line_to(W * 0.10, H * 0.80); ctx.line_to(W * 0.62, H * 0.86); ctx.line_to(wx + ww / 2, wy + wh / 2); ctx.close_path()
    gb = cairo.LinearGradient(wx, wy, W * 0.3, H * 0.8); gb.add_color_stop_rgba(0, 0.8, 0.86, 1.0, 0.14); gb.add_color_stop_rgba(1, 0.8, 0.86, 1.0, 0.0); ctx.set_source(gb); ctx.fill()
    for i, (fx, col, cap) in enumerate(((0.16, (0.62, 0.80, 1.0), (1.0, 0.70, 0.80)), (0.36, (1.0, 0.76, 0.86), (0.70, 0.86, 1.0)), (0.56, (0.70, 0.94, 0.78), (1.0, 0.86, 0.50)))):
        cw = W * 0.17; h = 0.42 * cw
        bundle(ctx, W * fx + 6 * U, H * 0.78 - 0.55 * h + 2 * U * math.sin(T * 1.6 + i), W * 0.040, col, cap)
        crib(ctx, W * fx, H * 0.78, cw, T)

@shot(S0("births"))
def sh_b_babies(ctx, T, lt, k):              # « What about babies? Some people swear that more are born under a full moon. »
    push(ctx, T, S0("births"), 1.0, 1.06, 4.5, 0.4, 0.6)
    nursery(ctx, T)
    ctx.restore()
ttl(S0("births"), P("Some people swear") - 0.05, "WHAT ABOUT BABIES?", WHITE, 96)
ttl(P("Some people swear"), P("One study looked") - 0.05, "MORE BIRTHS?", WARM, 110)

@shot(P("One study looked"))
def sh_b_564k(ctx, T, lt, k):                # « One study looked at five hundred sixty-four thousand births in North Carolina, across sixty-two lunar cycles. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    t0 = P("five hundred sixty-four thousand")
    counter(ctx, 0, 564000, T, t0, 1.4, W * 0.5, H * 0.25, 120 * U, WARM, suf=" BIRTHS")
    kc = k_in(T, P("North Carolina") - 0.1, 0.4)
    if kc > 0: label81(ctx, "NORTH CAROLINA, USA", W * 0.5, H * 0.38, 40, WHITE, kc)
    t1 = P("sixty-two lunar cycles") - 0.2
    for i in range(62):
        kk = pop_s(T, t1 + 0.022 * i, 0.25)
        if kk <= 0: continue
        cx_, cy_ = W * (0.08 + 0.0280 * (i % 31)), H * (0.55 + 0.12 * (i // 31))
        ctx.save(); scaled(ctx, cx_, cy_, kk)
        phase_icon(ctx, cx_, cy_, W * 0.011, i % 8, 8, T)
        ctx.restore(); ctx.restore()
    kl = k_in(T, t1 + 1.5, 0.4)
    if kl > 0: label81(ctx, "62 LUNAR CYCLES", W * 0.5, H * 0.79, 38, ICE, kl)

@shot(P("No effect on the number"))
def sh_b_flat(ctx, T, lt, k):                # « No effect on the number of births. And no effect on complications. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    base, top = H * 0.70, H * 0.38
    t2 = P("no effect on complications")
    k2 = k_in(T, t2 - 0.1, 0.5)
    for i in range(8):
        x = W * (0.18 + 0.09 * i); kb = ease(clamp((T - P("No effect on the number") - 0.04 * i) / 0.5))
        hh = (base - top) * kb * (1 + 0.012 * math.sin(i * 2.1))
        ctx.new_path(); rrect(ctx, x - W * 0.028, base - hh, W * 0.056 * (1 - 0.5 * k2), hh, 8 * U); rgba(ctx, ICE, 0.9); ctx.fill()
        if k2 > 0:
            h2 = (base - top) * 0.45 * k2 * (1 + 0.02 * math.cos(i * 1.7))
            ctx.new_path(); rrect(ctx, x, base - h2, W * 0.028, h2, 8 * U); rgba(ctx, CORAL, 0.9); ctx.fill()
        phase_icon(ctx, x, base + H * 0.06, W * 0.016, i, 8, T)
    if k2 > 0:
        label81(ctx, "BIRTHS", W * 0.30, H * 0.24, 36, ICE, k2); label81(ctx, "COMPLICATIONS", W * 0.62, H * 0.24, 36, CORAL, k2)
    stamp81(ctx, "NO EFFECT", W * 0.5, H * 0.50, 110 * U, CORAL, T, P("No effect on the number") + 0.6, -0.08)

# ---------------------------------------------------------------- la mémoire
@shot(S0("memory"))
def sh_y_brain(ctx, T, lt, k):               # « So why does the myth survive? Because of how memory works. »
    board(ctx, T, (0.24, 0.12, 0.38), (0.03, 0.02, 0.10))
    push(ctx, T, S0("memory"), 1.0, 1.06, 4.0)
    brain80(ctx, W * 0.5, H * 0.52, W * 0.13, T)
    for i in range(6):
        an = T * 0.6 + i * math.pi / 3
        x_, y_ = W * 0.5 + math.cos(an) * W * 0.24, H * 0.52 + math.sin(an) * H * 0.26
        phase_icon(ctx, x_, y_, W * 0.022, (i * 2) % 8 if i != 2 else 4, 8, T)
    ctx.restore()
ttl(S0("memory"), P("Because of how memory") - 0.05, "WHY THE MYTH SURVIVES", WHITE, 92)
ttl(P("Because of how memory"), P("A wild night") - 0.05, "MEMORY", (1.0, 0.72, 0.84), 120)

def bubble81(ctx, x, y, r, s, col, a=1.0):
    if a <= 0.01: return
    ctx.new_path(); ell(ctx, x, y, r, r * 0.75); ctx.move_to(x - 0.3 * r, y + 0.6 * r); ctx.line_to(x - 0.55 * r, y + 1.1 * r); ctx.line_to(x - 0.05 * r, y + 0.7 * r)
    rgba(ctx, WHITE, 0.95 * a); ctx.fill()
    stext(ctx, s, x, y, r * 0.95, col, a, halo=0.0)

@shot(P("A wild night"))
def sh_y_nights(ctx, T, lt, k):              # « A wild night under a full moon gets noticed, and retold. A quiet full-moon night is simply forgotten. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    tn, tr, tq, tf = P("gets noticed"), P("and retold"), P("A quiet full-moon night"), P("simply forgotten")
    cw, ch, x0, y0 = W * 0.074, H * 0.086, W * 0.13, H * 0.24
    for d in range(60):
        cx_, cy_ = x0 + cw * (d % 10) + cw / 2, y0 + ch * (d // 10) + ch / 2
        ph = ((d - 12) / 29.53) % 1.0
        f = (1 + math.cos(2 * math.pi * ph)) / 2
        wild, quiet = d == 12, d == 42
        a = 1.0
        if quiet: a = 1.0 - 0.85 * k_in(T, tf, 0.9)
        ctx.new_path(); rrect(ctx, cx_ - cw * 0.44, cy_ - ch * 0.42, cw * 0.88, ch * 0.84, 10 * U)
        hl = k_in(T, tn - 0.2, 0.4) if wild else (k_in(T, tq - 0.1, 0.4) * (1 - k_in(T, tf, 0.6)) if quiet else 0.0)
        rgba(ctx, mix((0.10, 0.10, 0.26), (0.50, 0.40, 0.16) if wild else (0.24, 0.36, 0.60), hl), a); ctx.fill()
        moon_phase(ctx, cx_, cy_, ch * 0.28, T, max(f, 0.02), ph > 0.5, 0.0, 0.3, 0.0, a, night=(0.12, 0.12, 0.26))
    wx, wy = x0 + cw * 2.5, y0 + ch * 1.5
    kn = k_in(T, tn, 0.3)
    if kn > 0: glow(ctx, wx, wy, cw * 1.2, WARM, 0.45 * kn)
    for j in range(5):                                                          # les « ! » qui se répètent
        kb = pop_s(T, (tn if j == 0 else tr) + 0.18 * j)
        if kb <= 0: continue
        an = -2.2 + j * 0.55; rr = cw * (0.9 + 0.25 * j)
        bubble81(ctx, wx + math.cos(an) * rr, wy + math.sin(an) * rr * 0.8, 34 * U * kb, "!", CORAL, 1.0)
ttl(P("A wild night"), P("A quiet full-moon night") - 0.05, "NOTICED & RETOLD", WARM, 96)
ttl(P("simply forgotten") - 0.1, P("One study even found") - 0.05, "FORGOTTEN", ICE, 110)

def note_stack(ctx, x, y, n, T, t0, col=WHITE):
    for i in range(n):
        kk = clamp((T - t0 - 0.10 * i) / 0.25)
        if kk <= 0: continue
        yy = y - i * 16 * U - (1 - ease(kk)) * 120 * U
        ctx.save(); ctx.translate(x + 4 * U * math.sin(i * 1.9), yy); ctx.rotate(0.03 * math.sin(i * 2.7))
        ctx.new_path(); rrect(ctx, -W * 0.07, -12 * U, W * 0.14, 18 * U, 4 * U); rgba(ctx, mix(col, (0.7, 0.72, 0.85), 0.15 * (i % 2)), ease(kk)); ctx.fill()
        ctx.restore()

@shot(P("One study even found"))
def sh_y_notes(ctx, T, lt, k):               # « …nurses who believed in the lunar effect wrote more notes about strange behavior than nurses who didn't. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    t0 = P("wrote more notes") - 0.3
    ctx.rectangle(W * 0.10, H * 0.70, W * 0.80, H * 0.03); rgba(ctx, (0.60, 0.44, 0.30), 1); ctx.fill()
    note_stack(ctx, W * 0.32, H * 0.68, 18, T, t0, WHITE)
    note_stack(ctx, W * 0.68, H * 0.68, 7, T, t0 + 0.3, WHITE)
    for (fx, lab, col, t_) in ((0.32, "BELIEVERS", WARM, P("who believed")), (0.68, "NON-BELIEVERS", ICE, P("than nurses who"))):
        kk = k_in(T, t_ - 0.1, 0.4)
        if kk > 0:
            label81(ctx, lab, W * fx, H * 0.79, 38, col, kk)
            cx_, cy_ = W * fx, H * 0.22                                          # coiffe d'infirmière
            ctx.save(); scaled(ctx, cx_, cy_, pop_s(T, t_ - 0.1))
            ctx.new_path(); ctx.move_to(cx_ - 60 * U, cy_ + 26 * U); ctx.curve_to(cx_ - 60 * U, cy_ - 30 * U, cx_ + 60 * U, cy_ - 30 * U, cx_ + 60 * U, cy_ + 26 * U); ctx.close_path(); rgba(ctx, WHITE, 1); ctx.fill()
            ctx.rectangle(cx_ - 8 * U, cy_ - 20 * U, 16 * U, 40 * U); ctx.rectangle(cx_ - 20 * U, cy_ - 8 * U, 40 * U, 16 * U); rgba(ctx, CORAL, 1); ctx.fill()
            ctx.restore(); ctx.restore()
ttl(P("One study even found"), P("who believed") - 0.1, "ONE STUDY EVEN FOUND…", WHITE, 88)

# ================================================================ s81_e.py

# ================================================================ plans 3/3 : sommeil → fin
# ---------------------------------------------------------------- 5 · VOTRE SOMMEIL (labo 2013)
@shot(S0("sleep_lab"))
def sh_z_story(ctx, T, lt, k):               # « But sleep is a different story. »
    push(ctx, T, S0("sleep_lab"), 1.0, 1.08, 3.0, 0.55, 0.62)
    bedroom(ctx, T, 0.0, 1.0, (-0.55, 0.45), 1.0, "2:47")
    ctx.restore()
chap(S0("sleep_lab") - 0.2, P("Remember that lab study") - 0.05, 5, "YOUR SLEEP")

@shot(P("Remember that lab study"))
def sh_z_lab(ctx, T, lt, k):                 # « In twenty thirteen, researchers in Switzerland… thirty-three volunteers… a lab with no windows. »
    push(ctx, T, P("Remember that lab study"), 1.0, 1.06, 9.0, 0.5, 0.5)
    lab_room(ctx, T, 0.0, 1.0, 1.0, 1.0)
    ctx.restore()
ttl(P("Remember that lab study"), P("In twenty thirteen") - 0.05, "THAT LAB STUDY", WHITE, 96)
ttl(P("In twenty thirteen"), P("thirty-three volunteers") - 0.05, "2013 · SWITZERLAND", WARM, 96)
ttl(P("thirty-three volunteers"), P("no windows") - 0.05, "33 VOLUNTEERS", ICE, 104)
ttl(P("no windows"), P("They couldn't see the Moon") - 0.05, "NO WINDOWS", WARM, 110)

@shot(P("They couldn't see the Moon"))
def sh_z_ghost(ctx, T, lt, k):               # « They couldn't see the Moon, and nobody was studying it at the time. »
    lab_room(ctx, T, k_in(T, P("They couldn't see the Moon"), 0.8), 1.0, 1.0, 1.0)
ttl(P("They couldn't see the Moon"), P("and nobody was studying") - 0.05, "THEY COULDN'T SEE IT", WHITE, 92)
ttl(P("and nobody was studying"), P("Yet around the full moon") - 0.05, "NOBODY WAS LOOKING", ICE, 96)

def night_bar(ctx, y, T, awake, sleep, a=1.0, lab="", col_s=(0.36, 0.52, 1.0)):
    """Une nuit au lit : en corail le temps pour s'endormir, en bleu le sommeil (minutes → largeur)."""
    x0, sc = W * 0.16, W * 0.68 / 480.0
    if a > 0.01:
        ctx.push_group()
        ctx.new_path(); rrect(ctx, x0, y - 34 * U, awake * sc, 68 * U, 16 * U); rgba(ctx, CORAL, 1); ctx.fill()
        ctx.new_path(); rrect(ctx, x0 + awake * sc + 6 * U, y - 34 * U, sleep * sc - 6 * U, 68 * U, 16 * U)
        g = cairo.LinearGradient(x0, 0, x0 + 480 * sc, 0); g.add_color_stop_rgb(0, *col_s); g.add_color_stop_rgb(1, *mix(col_s, (0.70, 0.50, 1.0), 0.6))
        ctx.set_source(g); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
        if lab: label81(ctx, lab, x0 - 10 * U, y - 70 * U, 32, WHITE, a, (0.02, 0.03, 0.12))
    return x0 + (awake + sleep) * sc, x0 + awake * sc

@shot(P("Yet around the full moon"))
def sh_z_bars(ctx, T, lt, k):                # « Yet around the full moon, they took about five minutes longer to fall asleep, and slept about twenty minutes less. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    t5, t20 = P("five minutes longer"), P("slept about twenty minutes less", 1)
    ka = k_in(T, P("Yet around the full moon"), 0.5)
    night_bar(ctx, H * 0.36, T, 15, 420, ka)
    label81(ctx, "OTHER NIGHTS", W * 0.25, H * 0.27, 32, ICE, ka)
    kb = k_in(T, P("Yet around the full moon") + 0.4, 0.5)
    aw = lerp(15, 20, ease(clamp((T - t5) / 0.8)))
    sl = lerp(415, 395, ease(clamp((T - t20) / 0.9)))
    xe, xa = night_bar(ctx, H * 0.62, T, aw, sl, kb)
    label81(ctx, "AROUND THE FULL MOON", W * 0.30, H * 0.53, 32, WARM, kb)
    moon2(ctx, W * 0.09, H * 0.62, W * 0.030, T, 0.2, 0.0, 1.0, kb)
    k20 = k_in(T, t20 + 0.5, 0.4)
    if k20 > 0:                                                                  # le morceau de nuit perdu, en pointillés
        x1 = W * 0.16 + 435 * W * 0.68 / 480.0
        ctx.new_path(); rrect(ctx, xe + 6 * U, H * 0.62 - 34 * U, x1 - xe - 6 * U, 68 * U, 16 * U); ctx.set_dash([10 * U, 8 * U]); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.8 * k20); ctx.stroke(); ctx.set_dash([])
ttl(P("five minutes longer") - 0.1, P("slept about twenty minutes less", 1) - 0.05, "+5 MIN TO FALL ASLEEP", CORAL, 92)
ttl(P("slept about twenty minutes less", 1), P("Their deep-sleep brain") - 0.05, "−20 MIN OF SLEEP", ICE, 100)

def eeg_wave(ctx, x0, x1, y, amp, T, col, lw=7, a=1.0, ph=0.0):
    ctx.new_path()
    n = 160
    for i in range(n + 1):
        u = i / n; x = lerp(x0, x1, u)
        v = math.sin(u * 22 + ph + T * 2.0) * 0.75 + 0.25 * math.sin(u * 61 + ph * 2 + T * 3.1)
        (ctx.move_to if i == 0 else ctx.line_to)(x, y + v * amp)
    ctx.set_line_width(lw * U); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, col, a); ctx.stroke()

@shot(P("Their deep-sleep brain"))
def sh_z_eeg(ctx, T, lt, k):                 # « Their deep-sleep brain activity dropped by about thirty percent. »
    board(ctx, T, (0.08, 0.16, 0.30), (0.01, 0.03, 0.08))
    _TAG[0] = "Simplified illustration"
    card(ctx, W * 0.50, H * 0.48, W * 0.80, H * 0.52, (0.03, 0.06, 0.12), 1.0, 30, CYAN, 0.45)
    for i in range(1, 8):
        ctx.new_path(); ctx.move_to(W * (0.10 + 0.10 * i), H * 0.23); ctx.line_to(W * (0.10 + 0.10 * i), H * 0.73); ctx.set_line_width(2 * U); rgba(ctx, CYAN, 0.10); ctx.stroke()
    kd = ease(clamp((T - P("dropped by about") + 0.1) / 1.0))
    amp = H * 0.16 * (1 - 0.30 * kd)
    ctx.new_path(); ctx.move_to(W * 0.12, H * 0.48 - H * 0.16); ctx.line_to(W * 0.88, H * 0.48 - H * 0.16)
    ctx.set_dash([10 * U, 10 * U]); ctx.set_line_width(3 * U); rgba(ctx, WHITE, 0.35 * kd); ctx.stroke(); ctx.set_dash([])
    glow(ctx, W * 0.5, H * 0.48, W * 0.3, CYAN, 0.12)
    eeg_wave(ctx, W * 0.12, W * 0.88, H * 0.48, amp, T, (0.50, 1.0, 0.80), 7)
    label81(ctx, "DEEP SLEEP", W * 0.22, H * 0.28, 32, (0.50, 1.0, 0.80), 1.0, (0.03, 0.06, 0.12))
    bignum(ctx, "−30%", W * 0.78, H * 0.30, 90 * U, CORAL, T, P("thirty percent"))
ttl(P("Their deep-sleep brain"), P("And their melatonin") - 0.05, "DEEP-SLEEP BRAIN WAVES", WHITE, 88)

@shot(P("And their melatonin"))
def sh_z_mel(ctx, T, lt, k):                 # « And their melatonin, the hormone that tells your body it's night, was lower. »
    board(ctx, T, (0.16, 0.10, 0.36), (0.02, 0.02, 0.10))
    lvl = lerp(0.82, 0.55, ease(clamp((T - P("was lower") + 0.1) / 0.9)))
    gauge(ctx, W * 0.36, H * 0.58, W * 0.13, H * 0.40, lvl, "MELATONIN", PURPLE, T, k_in(T, P("And their melatonin") - 0.1, 0.4))
    kn = k_in(T, P("tells your body") - 0.2, 0.5)
    if kn > 0:                                                                  # « c'est la nuit » : Lune + étoiles
        moon_phase(ctx, W * 0.66, H * 0.46, W * 0.07, T, 0.22, True, 0.0, 1.0, 0.3, kn)
        for i, (fx, fy) in enumerate(((0.76, 0.36), (0.58, 0.62), (0.74, 0.64), (0.80, 0.50))):
            star_path(ctx, W * fx, H * fy, 16 * U * (1 + 0.15 * math.sin(T * 3 + i)), 5, 0.45); rgba(ctx, WARM, kn); ctx.fill()
    kd = k_in(T, P("was lower") + 0.2, 0.4)
    if kd > 0: arrow81(ctx, W * 0.47, H * 0.36, W * 0.47, H * 0.64, CORAL, 14, kd, 1.0, 40)
ttl(P("And their melatonin"), P("tells your body") - 0.05, "MELATONIN", (0.80, 0.62, 1.0), 110)
ttl(P("tells your body"), P("was lower") - 0.05, "THE \"IT'S NIGHT\" HORMONE", WHITE, 86)
ttl(P("was lower"), P("It was a small study") - 0.05, "LOWER", CORAL, 120)

@shot(P("It was a small study"))
def sh_z_small(ctx, T, lt, k):               # « It was a small study, and later studies didn't all agree. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    tl_ = P("later studies")
    tilt = 0.20 * math.sin((T - tl_) * 3.2) if T > tl_ else -0.12 * ease(clamp((T - P("It was a small study")) / 0.8))
    pans = balance(ctx, W * 0.5, H * 0.80, H * 0.30, T, tilt, 1.0)
    try:
        (lx, ly), (rx, ry) = pans[0], pans[1]
        paper(ctx, lx, ly - 30 * U, W * 0.05, -0.1, 1.0, 4)
        for j in range(3): paper(ctx, rx + (j - 1) * 18 * U, ry - 30 * U - j * 10 * U, W * 0.05, 0.08 * (j - 1), k_in(T, tl_ + 0.15 * j, 0.3), 4)
    except Exception:
        pass
ttl(P("It was a small study"), P("later studies") - 0.05, "A SMALL STUDY", WARM, 104)
ttl(P("later studies"), S0("sleep_field") - 0.05, "STILL DEBATED", ICE, 104)

# ---------------------------------------------------------------- l'étude de terrain (2021)
@shot(S0("sleep_field"))
def sh_f_wrist(ctx, T, lt, k):               # « Then, in twenty twenty-one, a team from the University of Washington tried again, in real life. »
    board(ctx, T, (0.10, 0.14, 0.34), (0.01, 0.02, 0.09))
    push(ctx, T, S0("sleep_field"), 1.0, 1.08, 6.0, 0.5, 0.5)
    wrist(ctx, W * 0.50, H * 0.52, H * 0.30, T, 1.0)
    ctx.restore()
ttl(S0("sleep_field"), P("tried again") - 0.05, "2021 · UNIVERSITY OF WASHINGTON", WARM, 80)
ttl(P("tried again"), P("They gave wrist monitors") - 0.05, "IN REAL LIFE", WHITE, 110)

def adobe(ctx, x, y, w, T, lit=0.0):
    """Petite maison rurale basse (murs de terre, toit de tôle en pente) ; (x, y) = milieu du bas des murs."""
    h = 0.42 * w
    ctx.new_path(); ctx.rectangle(x - w / 2, y - h, w, h)
    g = cairo.LinearGradient(0, y - h, 0, y); g.add_color_stop_rgb(0, 0.66, 0.48, 0.36); g.add_color_stop_rgb(1, 0.42, 0.28, 0.22); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 0.60 * w, y - h + 0.02 * w); ctx.line_to(x + 0.60 * w, y - h - 0.14 * w); ctx.line_to(x + 0.60 * w, y - h - 0.06 * w); ctx.line_to(x - 0.60 * w, y - h + 0.10 * w); ctx.close_path()
    rgba(ctx, (0.56, 0.60, 0.70), 1); ctx.fill()
    for i in range(12):                                                      # ondulations de la tôle
        xx = x - 0.58 * w + i * 0.105 * w; yy = y - h + 0.06 * w - (i * 0.105 / 1.2) * 0.16 * w
        ctx.new_path(); ctx.move_to(xx, yy - 0.04 * w); ctx.line_to(xx, yy + 0.04 * w); ctx.set_line_width(0.012 * w); rgba(ctx, (0.36, 0.40, 0.50), 0.8); ctx.stroke()
    ctx.rectangle(x - 0.30 * w, y - 0.62 * h, 0.16 * w, 0.62 * h); rgba(ctx, (0.16, 0.10, 0.10), 1); ctx.fill()
    ctx.rectangle(x + 0.10 * w, y - 0.72 * h, 0.20 * w, 0.30 * h)
    rgba(ctx, mix((0.14, 0.10, 0.14), (1.0, 0.66, 0.30), lit * (0.85 + 0.15 * math.sin(T * 7))), 1); ctx.fill()
    if lit > 0: glow(ctx, x + 0.20 * w, y - 0.57 * h, 0.35 * w, (1.0, 0.60, 0.25), 0.35 * lit)

CHACO = [(0, (0.06, 0.06, 0.22)), (0.55, (0.30, 0.20, 0.48)), (0.86, (0.86, 0.48, 0.42)), (1, (1.0, 0.70, 0.42))]
@shot(P("They gave wrist monitors"))
def sh_f_village(ctx, T, lt, k):             # « …ninety-eight people in Toba-Qom communities in Argentina, some of them living without electricity. »
    push(ctx, T, P("They gave wrist monitors"), 1.0, 1.06, 9.0, 0.5, 0.7)
    savanna(ctx, T, CHACO, 0.70, (0.78, 0.30, 0.040), 0.80, 0.6, 1.2, ((0.08, 0.22), (0.92, 0.26)), ((0.30, 0.22, 0.24), (0.10, 0.07, 0.12)))
    for (fx, w_, lit) in ((0.27, 0.15, 0.7), (0.50, 0.18, 0.0), (0.71, 0.14, 0.9)):
        adobe(ctx, W * fx, H * 0.75, W * w_, T, lit)
    campfire(ctx, W * 0.42, H * 0.86, H * 0.09, T)
    for (fx, fl) in ((0.36, False), (0.48, True)): seated_sil(ctx, W * fx, H * 0.88, H * 0.13, SIL2, 1.0, fl)
    ctx.restore()
    kx = k_in(T, P("without electricity") - 0.1, 0.4)
    if kx > 0:                                                                  # pas de pylône : poteau barré
        px_, py_ = W * 0.88, H * 0.40
        ctx.new_path(); ctx.move_to(px_, py_ + 90 * U); ctx.line_to(px_, py_ - 70 * U); ctx.move_to(px_ - 40 * U, py_ - 50 * U); ctx.line_to(px_ + 40 * U, py_ - 50 * U)
        ctx.set_line_width(10 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.80, 0.82, 0.95), kx); ctx.stroke()
        big_x(ctx, px_, py_, 80 * U, kx)
ttl(P("They gave wrist monitors"), P("ninety-eight people") - 0.05, "WRIST MONITORS", WHITE, 96)
ttl(P("ninety-eight people"), P("some of them living") - 0.05, "ARGENTINA · 98 PEOPLE", WARM, 92)
ttl(P("some of them living"), P("Then they looked at") - 0.05, "NO ELECTRICITY", CORAL, 104)

@shot(P("Then they looked at"))
def sh_f_seattle(ctx, T, lt, k):             # « Then they looked at four hundred sixty-four college students in Seattle. »
    push(ctx, T, P("Then they looked at"), 1.0, 1.06, 5.0, 0.5, 0.6)
    g = cairo.LinearGradient(0, 0, 0, H * 0.8); g.add_color_stop_rgb(0, 0.04, 0.05, 0.18); g.add_color_stop_rgb(1, 0.30, 0.22, 0.50)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); stars(ctx, T, 0.4)
    moon2(ctx, W * 0.80, H * 0.22, W * 0.030, T, 0.2, 0.0, 1.0)
    skyline(ctx, T, H * 0.80, 1.0)
    ctx.rectangle(0, H * 0.80, W, H * 0.2); rgba(ctx, (0.04, 0.05, 0.14), 1); ctx.fill()
    for i in range(14):                                                         # reflets des fenêtres dans l'eau
        x_ = W * (0.04 + 0.07 * i); ctx.new_path(); ctx.move_to(x_, H * (0.83 + 0.02 * (i % 3))); ctx.line_to(x_ + 30 * U, H * (0.83 + 0.02 * (i % 3)))
        ctx.set_line_width(4 * U); rgba(ctx, (1.0, 0.86, 0.50), 0.25 + 0.15 * math.sin(T * 2 + i)); ctx.stroke()
    ctx.restore()
ttl(P("four hundred sixty-four"), P("In both groups") - 0.05, "SEATTLE · 464 STUDENTS", ICE, 92)

def sleep_chart(ctx, T, t0, hl=0.0, a=1.0):
    """Durée de sommeil selon la nuit du cycle (courbe simplifiée) : creux 3 à 5 nuits avant la pleine Lune."""
    x0, x1, yb, yt = W * 0.14, W * 0.88, H * 0.70, H * 0.26
    card(ctx, W * 0.51, H * 0.51, W * 0.86, H * 0.62, (0.04, 0.05, 0.16), a, 28, WHITE, 0.18)
    ctx.new_path(); ctx.move_to(x0, yt); ctx.line_to(x0, yb); ctx.line_to(x1, yb); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.6 * a); ctx.stroke()
    def fx(n): return lerp(x0 + 40 * U, x1 - 20 * U, (n + 14) / 28.0)
    if hl > 0:
        ctx.rectangle(fx(-5), yt, fx(-3) - fx(-5), yb - yt); rgba(ctx, CORAL, 0.22 * hl * a); ctx.fill()
    for i, n in enumerate((-14, -7, 0, 7, 14)):
        phase_icon(ctx, fx(n), yb + 42 * U, W * 0.016, (i * 2) % 8, 8, T)
    kd = ease(clamp((T - t0) / 1.6))
    ctx.new_path(); m = int(120 * kd)
    for i in range(m + 1):
        n = -14 + 28 * i / 120
        v = 0.62 - 0.22 * math.exp(-((n + 4) / 2.2) ** 2) + 0.03 * math.sin(n * 1.3)
        (ctx.move_to if i == 0 else ctx.line_to)(fx(n), lerp(yb, yt, v))
    ctx.set_line_width(8 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, ICE, a); ctx.stroke()
    label81(ctx, "HOURS OF SLEEP", x0 + 150 * U, yt - 10 * U, 30, ICE, a, (0.04, 0.05, 0.16))
    label81(ctx, "FULL MOON", fx(0), yb + 92 * U, 28, WARM, a, (0.04, 0.05, 0.16))

@shot(P("In both groups"))
def sh_f_chart(ctx, T, lt, k):               # « In both groups, the pattern was the same. In the three to five nights before a full moon, people went to bed later, and slept less. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    _TAG[0] = "Simplified chart"
    sleep_chart(ctx, T, P("In both groups"), k_in(T, P("In the three to five") - 0.1, 0.5))
ttl(P("In both groups"), P("In the three to five") - 0.05, "SAME PATTERN", WHITE, 104)
ttl(P("In the three to five"), P("people went to bed") - 0.05, "3–5 NIGHTS BEFORE", CORAL, 104)
ttl(P("people went to bed"), P("Their idea") - 0.05, "LATER TO BED, LESS SLEEP", ICE, 88)

@shot(P("Their idea"))
def sh_f_evening(ctx, T, lt, k):             # « Their idea: before a full moon, the Moon is already high and bright in the evening, right after sunset. »
    u = ease(clamp((T - P("already high") + 0.4) / 1.4))
    scape(ctx, T, moon=(0.66, lerp(RG - 0.05, 0.24, u), 0.034), stops=DUSK80, warm=lerp(0.8, 0.2, u), moon_f=0.82, hgl=(0.30, (1.0, 0.58, 0.36), 0.35))
    person_sil(ctx, W * 0.22, H * 0.86, H * 0.22, SIL2, 1.0, 0.0, 0.0)
ttl(P("Their idea"), P("already high") - 0.05, "THEIR IDEA", WHITE, 104)
ttl(P("already high"), P("For our ancestors") - 0.05, "BRIGHT EVENINGS", WARM, 110)

@shot(P("For our ancestors"))
def sh_f_fire(ctx, T, lt, k):                # « For our ancestors, those were extra hours of light. »
    savanna(ctx, T, NIGHT80, 0.72, (0.70, 0.22, 0.045), 0.85, 0.3, 1.5, ((0.10, 0.26), (0.90, 0.22)), ((0.22, 0.20, 0.34), (0.06, 0.06, 0.14)))
    glow(ctx, W * 0.46, H * 0.84, W * 0.30, (1.0, 0.60, 0.30), 0.30)
    campfire(ctx, W * 0.46, H * 0.88, H * 0.10, T)
    for (fx, fl, h) in ((0.36, False, 0.15), (0.56, True, 0.15), (0.28, False, 0.13)): seated_sil(ctx, W * fx, H * 0.90, H * h, SIL2, 1.0, fl)
    person_sil(ctx, W * 0.66, H * 0.91, H * 0.26, SIL2, 1.0, 0.0, 0.02 * math.sin(T))
ttl(P("For our ancestors"), P("extra hours") - 0.05, "OUR ANCESTORS", WHITE, 104)
ttl(P("extra hours"), P("Our sleep may still") - 0.05, "EXTRA HOURS OF LIGHT", WARM, 100)

@shot(P("Our sleep may still"))
def sh_f_rhythm(ctx, T, lt, k):              # « Our sleep may still follow that ancient rhythm. »
    board(ctx, T, (0.20, 0.12, 0.40), (0.02, 0.02, 0.10))
    rot = (T - P("Our sleep may still")) * 0.5
    for i in range(8):
        an = rot + i * math.pi / 4 - math.pi / 2
        phase_icon(ctx, W * 0.5 + math.cos(an) * H * 0.27, H * 0.52 + math.sin(an) * H * 0.27, W * 0.030, i, 8, T)
    for j in range(3):                                                          # « z z z »
        kz = (T * 0.6 + j / 3) % 1.0
        stext(ctx, "z", W * (0.49 + 0.03 * j) + 20 * U * math.sin(kz * 6), H * (0.60 - 0.16 * kz), (40 + 22 * j) * U, ICE, math.sin(kz * math.pi), halo=0.3)
    ctx.new_path(); ctx.arc(W * 0.5, H * 0.52, H * 0.27, 0, 2 * math.pi); ctx.set_dash([6 * U, 14 * U]); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.3); ctx.stroke(); ctx.set_dash([])
ttl(P("Our sleep may still"), P("So if you sleep") - 0.05, "AN ANCIENT RHYTHM?", (0.80, 0.62, 1.0), 104)

@shot(P("So if you sleep"))
def sh_f_curtain(ctx, T, lt, k):             # « So if you sleep a little worse this week, you may not be imagining it. And if you're a light sleeper… close the curtains. »
    tc = P("close the curtains")
    bedroom(ctx, T, ease(clamp((T - tc + 0.2) / 1.2)), 1.0, (-0.55, 0.45), 1.0, "2:47")
ttl(P("So if you sleep"), P("you may not be imagining") - 0.05, "SLEEPING WORSE?", WHITE, 104)
ttl(P("you may not be imagining"), P("And if you're a light") - 0.05, "NOT IMAGINING IT", ICE, 104)
ttl(P("close the curtains") - 0.3, S0("tides") - 0.05, "CLOSE THE CURTAINS", WARM, 104)

# ---------------------------------------------------------------- 6 · QUI RÉAGIT VRAIMENT
@shot(S0("tides"))
def sh_w_planet(ctx, T, lt, k):              # « So the Moon barely changes how we behave… But for the rest of the planet, the full moon is a big deal. »
    space81(ctx, T, (0.10, 0.10, 0.32), (0.01, 0.01, 0.07))
    tb = P("But for the rest")
    z = lerp(1.0, 1.15, ease(clamp((T - tb) / 3.0)))
    earth81(ctx, W * 0.42, H * 0.54, W * 0.17 * z, T, True, 1.0, (T - S0("tides")) * 0.06)
    moon2(ctx, W * 0.80, H * 0.36, W * 0.040, T, 0.15, 0.0, 1.3)
ttl(S0("tides"), P("and it may nudge") - 0.05, "BARELY CHANGES US", ICE, 100)
ttl(P("and it may nudge"), P("But for the rest") - 0.05, "MAY NUDGE OUR SLEEP", WHITE, 96)
chap(P("But for the rest"), P("Start with the oceans") - 0.05, 6, "A BIG DEAL FOR NATURE")

def tide_diagram(ctx, T, bulge, sun_a=0.0, moon_x=0.82):
    """Vue du dessus : Terre, enveloppe d'océan étirée vers la Lune (et du côté opposé)."""
    ex, ey, r = W * 0.46, H * 0.52, H * 0.17
    if sun_a > 0:
        sun81(ctx, W * 0.06, ey, H * 0.11, T, sun_a)
        for i in range(3): arrow81(ctx, W * 0.17, ey + (i - 1) * 40 * U, W * 0.27, ey + (i - 1) * 40 * U, WARM, 5, 1.0, 0.5 * sun_a, 18)
    ctx.save(); ctx.translate(ex, ey)
    ctx.new_path(); ell(ctx, 0, 0, r * (1.08 + 0.42 * bulge), r * (1.08 - 0.06 * bulge))
    g = cairo.RadialGradient(0, 0, r * 0.9, 0, 0, r * (1.1 + 0.42 * bulge)); g.add_color_stop_rgba(0, 0.30, 0.66, 1.0, 0.85); g.add_color_stop_rgba(1, 0.30, 0.66, 1.0, 0.35)
    ctx.set_source(g); ctx.fill()
    ctx.restore()
    earth81(ctx, ex, ey, r, T, True)
    moon2(ctx, W * moon_x, ey, W * 0.032, T, 0.15, 0.0, 1.2)
    for i in range(3): arrow81(ctx, W * (moon_x - 0.07), ey + (i - 1) * 36 * U, W * (moon_x - 0.15), ey + (i - 1) * 36 * U, ICE, 5, 1.0, 0.6, 18)

@shot(P("Start with the oceans"))
def sh_w_bulge(ctx, T, lt, k):               # « Start with the oceans. The Moon's gravity pulls on Earth's water. »
    space81(ctx, T, (0.08, 0.10, 0.30), (0.01, 0.01, 0.07))
    _TAG[0] = "Simplified diagram, not to scale"
    tide_diagram(ctx, T, 0.5 * ease(clamp((T - P("pulls on Earth's water") + 0.3) / 1.2)))
ttl(P("Start with the oceans"), P("The Moon's gravity", 0) - 0.05, "THE OCEANS", ICE, 110)
ttl(P("The Moon's gravity", 0), P("At full moon and new") - 0.05, "GRAVITY PULLS THE WATER", WHITE, 88)

@shot(P("At full moon and new"))
def sh_w_align(ctx, T, lt, k):               # « At full moon and new moon, the Sun and the Moon line up, and their pulls add together. »
    space81(ctx, T, (0.08, 0.10, 0.30), (0.01, 0.01, 0.07))
    _TAG[0] = "Simplified diagram, not to scale"
    ks = k_in(T, P("the Sun and the Moon line up") - 0.1, 0.6)
    tide_diagram(ctx, T, 0.5 + 0.35 * ease(clamp((T - P("add together") + 0.2) / 0.9)), ks)
ttl(P("At full moon and new"), P("the Sun and the Moon line up") - 0.05, "FULL MOON & NEW MOON", WHITE, 90)
ttl(P("the Sun and the Moon line up"), P("add together") - 0.05, "SUN & MOON LINE UP", WARM, 96)
ttl(P("add together"), P("The result is spring") - 0.05, "THE PULLS ADD UP", WARM, 104)

def beach(ctx, T, level, moon=None):
    """Plage de profil : mer dont le niveau (0 = marée basse moyenne, 1 = haute) monte et descend."""
    g = cairo.LinearGradient(0, 0, 0, H * 0.6); g.add_color_stop_rgb(0, 0.03, 0.04, 0.16); g.add_color_stop_rgb(1, 0.28, 0.22, 0.52)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); stars(ctx, T, 0.7)
    if moon: moon2(ctx, W * moon[0], H * moon[1], W * moon[2], T, 0.15, 0.0, 1.5)
    ctx.new_path(); ctx.move_to(W * 0.30, H * 1.1); ctx.line_to(W * 0.42, H * 0.80); ctx.curve_to(W * 0.60, H * 0.62, W * 0.80, H * 0.56, W * 1.1, H * 0.52); ctx.line_to(W * 1.1, H * 1.1); ctx.close_path()
    gs = cairo.LinearGradient(0, H * 0.5, 0, H); gs.add_color_stop_rgb(0, 0.80, 0.68, 0.52); gs.add_color_stop_rgb(1, 0.46, 0.36, 0.30); ctx.set_source(gs); ctx.fill()
    wy = H * lerp(0.90, 0.58, level)
    ctx.new_path(); ctx.move_to(-W * 0.1, H * 1.1)
    for i in range(61):
        x_ = W * (-0.1 + 1.2 * i / 60); ctx.line_to(x_, wy + 8 * U * math.sin(i * 0.9 + T * 2.2))
    ctx.line_to(W * 1.1, H * 1.1); ctx.close_path()
    gw = cairo.LinearGradient(0, wy, 0, H); gw.add_color_stop_rgba(0, 0.30, 0.58, 0.96, 0.92); gw.add_color_stop_rgba(1, 0.06, 0.16, 0.40, 0.96); ctx.set_source(gw); ctx.fill()
    ctx.new_path()
    for i in range(61):
        x_ = W * (-0.1 + 1.2 * i / 60); (ctx.move_to if i == 0 else ctx.line_to)(x_, wy + 8 * U * math.sin(i * 0.9 + T * 2.2))
    ctx.set_line_width(5 * U); rgba(ctx, (0.85, 0.94, 1.0), 0.8); ctx.stroke()
    return wy

def tide_marks(ctx, ys, labs, cols, a):
    for (y_, lab, col) in zip(ys, labs, cols):
        ctx.new_path(); ctx.move_to(W * 0.04, y_); ctx.line_to(W * 0.30, y_); ctx.set_dash([12 * U, 10 * U]); ctx.set_line_width(4 * U); rgba(ctx, col, a); ctx.stroke(); ctx.set_dash([])
        label81(ctx, lab, W * 0.17, y_ - 34 * U, 28, col, a)

@shot(P("The result is spring"))
def sh_w_beach(ctx, T, lt, k):               # « The result is spring tides: higher high tides, and lower low tides. »
    t0 = P("The result is spring")
    amp = lerp(0.30, 0.48, ease(clamp((T - P("higher high") + 0.2) / 1.0)))
    lvl = 0.5 + amp * math.sin((T - t0) * 1.3)
    beach(ctx, T, lvl, (0.80, 0.20, 0.040))
    km = k_in(T, P("higher high") - 0.1, 0.4)
    if km > 0: tide_marks(ctx, (H * lerp(0.90, 0.58, 0.98), H * lerp(0.90, 0.58, 0.02)), ("HIGHER HIGH", "LOWER LOW"), (WARM, ICE), km)
ttl(P("The result is spring"), P("higher high") - 0.05, "SPRING TIDES", (0.50, 0.86, 1.0), 116)
ttl(P("higher high"), P("And the name") - 0.05, "HIGHER HIGHS, LOWER LOWS", WHITE, 88)

def flower(ctx, x, y, s, T, a=1.0):
    ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x - 0.1 * s, y - 0.6 * s, x + 0.1 * s, y - 1.0 * s, x, y - 1.4 * s); ctx.set_line_width(0.08 * s); rgba(ctx, (0.30, 0.72, 0.40), a); ctx.stroke()
    ell(ctx, x + 0.22 * s, y - 0.65 * s, 0.22 * s, 0.09 * s, -0.5); rgba(ctx, (0.30, 0.72, 0.40), a); ctx.fill()
    for i in range(6):
        an = i * math.pi / 3 + 0.2 * math.sin(T)
        ctx.new_path(); ell(ctx, x + math.cos(an) * 0.30 * s, y - 1.4 * s + math.sin(an) * 0.30 * s, 0.24 * s, 0.15 * s, an); rgba(ctx, (1.0, 0.62, 0.78), a); ctx.fill()
    circle(ctx, x, y - 1.4 * s, 0.16 * s, (1.0, 0.84, 0.30), a)

@shot(P("And the name"))
def sh_w_name(ctx, T, lt, k):                # « And the name has nothing to do with the season. It comes from the idea of water springing up. »
    board(ctx, T, (0.10, 0.20, 0.40), (0.01, 0.03, 0.10))
    ts = P("It comes from the idea")
    if T < ts - 0.05:
        kf = pop_s(T, P("And the name"))
        if kf > 0:
            ctx.save(); scaled(ctx, W * 0.5, H * 0.66, kf)
            for (fx, s_) in ((0.40, 0.14), (0.50, 0.18), (0.60, 0.13)): flower(ctx, W * fx, H * 0.76, H * s_, T)
            ctx.restore(); ctx.restore()
        big_x(ctx, W * 0.5, H * 0.52, H * 0.26, k_in(T, P("nothing to do with") , 0.35))
    else:
        u = T - ts                                                               # l'eau qui jaillit
        kw = k_in(T, ts, 0.4)
        glow(ctx, W * 0.5, H * 0.55, W * 0.30, (0.40, 0.75, 1.0), 0.25 * kw)
        ctx.new_path(); ell(ctx, W * 0.5, H * 0.78, W * 0.26, H * 0.06)
        gp = cairo.RadialGradient(W * 0.5, H * 0.78, 10, W * 0.5, H * 0.78, W * 0.26); gp.add_color_stop_rgb(0, 0.50, 0.80, 1.0); gp.add_color_stop_rgb(1, 0.12, 0.36, 0.80); ctx.set_source(gp); ctx.fill()
        jet = H * 0.48 * kw
        ctx.new_path(); ctx.move_to(W * 0.5 - 22 * U, H * 0.78); ctx.curve_to(W * 0.5 - 10 * U, H * 0.78 - jet * 0.6, W * 0.5 - 6 * U, H * 0.78 - jet, W * 0.5, H * 0.78 - jet)
        ctx.curve_to(W * 0.5 + 6 * U, H * 0.78 - jet, W * 0.5 + 10 * U, H * 0.78 - jet * 0.6, W * 0.5 + 22 * U, H * 0.78); ctx.close_path()
        gj = cairo.LinearGradient(0, H * 0.78 - jet, 0, H * 0.78); gj.add_color_stop_rgba(0, 0.85, 0.95, 1.0, 0.95); gj.add_color_stop_rgba(1, 0.40, 0.72, 1.0, 0.9); ctx.set_source(gj); ctx.fill()
        for i in range(90):
            ph = (u * 0.8 + i / 90.0) % 1.0
            an = -math.pi / 2 + ((i * 7) % 13 - 6) * 0.075
            v = H * 1.6
            x_ = W * 0.5 + math.cos(an) * v * ph * 0.55; y_ = H * 0.78 - jet * 0.98 + math.sin(an) * v * ph * 0.25 + 1.1 * H * ph * ph
            if y_ < H * 0.78: circle(ctx, x_, y_, (12 - 6 * ph) * U, (0.70, 0.90, 1.0), 0.9 * (1 - ph) * kw)
ttl(P("And the name"), P("nothing to do with") - 0.05, "THE NAME?", WHITE, 110)
ttl(P("nothing to do with"), P("It comes from the idea") - 0.05, "NOT THE SEASON", CORAL, 104)
ttl(P("It comes from the idea"), P("When a full moon is also") - 0.05, "WATER \"SPRINGING\" UP", (0.50, 0.86, 1.0), 96)

@shot(P("When a full moon is also"))
def sh_w_super(ctx, T, lt, k):               # « When a full moon is also a supermoon, like this week's, those tides can climb a little higher still. »
    t0 = P("When a full moon is also")
    hi = ease(clamp((T - P("climb a little higher") + 0.2) / 1.2))
    lvl = lerp(0.70, 0.98 + 0.08 * hi, ease(clamp((T - t0) / 2.5)))
    beach(ctx, T, lvl, (0.74, 0.20, 0.050))
    tide_marks(ctx, (H * lerp(0.90, 0.58, 0.98),), ("SPRING TIDE",), (ICE,), k_in(T, t0 + 1.0, 0.4) * (1 - 0.4 * hi))
ttl(P("When a full moon is also"), P("climb a little higher") - 0.05, "+ SUPERMOON", WARM, 110)
ttl(P("climb a little higher"), S0("corals") - 0.05, "A LITTLE HIGHER", WARM, 110)

# ---------------------------------------------------------------- coraux et bousiers
@shot(S0("corals"))
def sh_c_reef(ctx, T, lt, k):                # « Then there are corals. On Australia's Great Barrier Reef, many corals release their eggs in the same few nights… »
    push(ctx, T, S0("corals"), 1.0, 1.08, 9.0, 0.5, 0.6)
    reef(ctx, T, k_in(T, P("release their eggs") - 0.2, 1.5), 1.0)
    ctx.restore()
ttl(S0("corals"), P("On Australia's") - 0.05, "CORALS", (1.0, 0.62, 0.78), 116)
ttl(P("On Australia's"), P("release their eggs") - 0.05, "GREAT BARRIER REEF", (0.50, 0.94, 0.90), 100)
ttl(P("release their eggs"), P("usually one to six") - 0.05, "THE SAME FEW NIGHTS", WHITE, 96)

@shot(P("usually one to six"))
def sh_c_strip(ctx, T, lt, k):               # « …usually one to six nights after a full moon in late spring. »
    reef(ctx, T, 0.4, 0.6)
    ctx.rectangle(0, 0, W, H); rgba(ctx, (0.01, 0.03, 0.10), 0.55); ctx.fill()
    n0 = P("usually one to six")
    for i in range(9):
        x_ = W * (0.10 + 0.10 * i); y_ = H * 0.50
        kk = pop_s(T, n0 + 0.06 * i, 0.25)
        if kk <= 0: continue
        on = 1 <= i <= 6
        ctx.save(); scaled(ctx, x_, y_, kk)
        card(ctx, x_, y_, W * 0.086, H * 0.24, (0.06, 0.10, 0.24) if not on else (0.30, 0.12, 0.30), 1.0, 18, (1.0, 0.62, 0.78) if on else WHITE, 0.5 if on else 0.2)
        f = (1 + math.cos(2 * math.pi * i / 29.53)) / 2
        moon_phase(ctx, x_, y_ - H * 0.035, W * 0.020, T, max(f, 0.02), False, 0.0, 0.4, 0.0, 1.0, night=(0.10, 0.10, 0.24))
        if on:
            for j in range(4):
                ph = (T * 0.5 + j * 0.25 + i * 0.13) % 1.0
                circle(ctx, x_ + (j - 1.5) * 14 * U, y_ + H * 0.07 - ph * H * 0.05, 6 * U, (1.0, 0.62, 0.78), 1 - ph)
        ctx.restore(); ctx.restore()
    label81(ctx, "FULL MOON", W * 0.10, H * 0.70, 28, WARM, k_in(T, n0 + 0.3, 0.4))
    kb = k_in(T, n0 + 0.7, 0.5)
    if kb > 0:
        ctx.new_path(); ctx.move_to(W * 0.16, H * 0.68); ctx.line_to(W * 0.16, H * 0.71); ctx.line_to(W * 0.74, H * 0.71); ctx.line_to(W * 0.74, H * 0.68)
        ctx.set_line_width(5 * U); rgba(ctx, (1.0, 0.62, 0.78), kb); ctx.stroke()
ttl(P("usually one to six"), P("The trigger is") - 0.05, "1–6 NIGHTS AFTER", (1.0, 0.62, 0.78), 104)

@shot(P("The trigger is"))
def sh_c_trigger(ctx, T, lt, k):             # « The trigger is a mix of warm water and the lunar cycle. »
    reef(ctx, T, 0.8, 1.0)
    ctx.rectangle(0, 0, W, H); rgba(ctx, (0.01, 0.03, 0.10), 0.40); ctx.fill()
    kt = pop_s(T, P("warm water") - 0.1)
    if kt > 0:
        ctx.save(); scaled(ctx, W * 0.30, H * 0.50, kt)
        thermometer(ctx, W * 0.30, H * 0.46, H * 0.24, T, 0.8)
        ctx.restore(); ctx.restore()
    kp = pop_s(T, P("the lunar cycle", 0) - 0.1) if T > P("warm water") else 0
    if kp > 0:
        stext(ctx, "+", W * 0.50, H * 0.52, 120 * U * kp, WHITE, 1.0, halo=0.4)
        for i in range(8):
            an = (T - P("warm water")) * 0.4 + i * math.pi / 4
            phase_icon(ctx, W * 0.70 + math.cos(an) * H * 0.15, H * 0.52 + math.sin(an) * H * 0.15, W * 0.020 * kp, i, 8, T)
ttl(P("The trigger is"), P("warm water") - 0.05, "THE TRIGGER", WHITE, 104)
ttl(P("warm water"), P("On land") - 0.05, "WARM WATER + MOON CYCLE", WARM, 92)

@shot(P("On land"))
def sh_c_beetle(ctx, T, lt, k):              # « On land, some African dung beetles roll their balls of dung at night in a perfectly straight line, guided by moonlight. »
    savanna(ctx, T, NIGHT80, 0.56, (0.80, 0.18, 0.035), 1.0, 0.2, 1.4, ((0.08, 0.22),), ((0.36, 0.30, 0.42), (0.14, 0.12, 0.20)))
    t0 = P("On land")
    u = clamp((T - t0) / 9.0)
    gy = H * 0.74
    bx = lerp(W * 0.80, W * 0.36, u)
    ks = k_in(T, P("perfectly straight") - 0.1, 0.6)
    if ks > 0: dashed_line(ctx, W * 1.02, gy + 10 * U, bx + 100 * U, gy + 10 * U, ks, WARM, 6 * U, 0.85, (14, 12))
    kg = k_in(T, P("guided by moonlight") - 0.1, 0.6)
    if kg > 0:
        ctx.new_path(); ctx.move_to(W * 0.80, H * 0.18); ctx.line_to(bx - 110 * U, gy); ctx.line_to(bx + 110 * U, gy); ctx.close_path()
        gb = cairo.LinearGradient(W * 0.80, H * 0.18, bx, gy); gb.add_color_stop_rgba(0, 1.0, 0.94, 0.80, 0.30 * kg); gb.add_color_stop_rgba(1, 1.0, 0.94, 0.80, 0.05 * kg); ctx.set_source(gb); ctx.fill()
    ctx.new_path(); ell(ctx, bx, gy + 8 * U, 120 * U, 16 * U); rgba(ctx, (0.0, 0.0, 0.05), 0.35); ctx.fill()
    beetle(ctx, bx, gy - 90 * U, 90 * U, T, 0.0, 1.0)
ttl(P("On land"), P("roll their balls") - 0.05, "DUNG BEETLES", (0.62, 0.94, 0.62), 110)
ttl(P("perfectly straight"), P("guided by moonlight") - 0.05, "A STRAIGHT LINE", WHITE, 104)
ttl(P("guided by moonlight"), P("When researchers put") - 0.05, "GUIDED BY MOONLIGHT", WARM, 100)

def beetle_top(ctx, x, y, s, ang, T):
    """Bousier vu de dessus avec sa boule (devant lui)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    circle(ctx, 0, -1.6 * s, 0.9 * s, (0.46, 0.34, 0.24), 1)
    for sg in (-1, 1):
        for j in range(3):
            w_ = 0.25 * math.sin(T * 9 + j * 2.1 + (sg > 0) * 1.5)
            ctx.new_path(); ctx.move_to(sg * 0.35 * s, (j - 1) * 0.40 * s); ctx.line_to(sg * 0.95 * s, (j - 1) * 0.50 * s + w_ * s)
            ctx.set_line_width(0.14 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.10, 0.10, 0.16), 1); ctx.stroke()
    ctx.new_path(); ell(ctx, 0, 0.15 * s, 0.50 * s, 0.70 * s); g = cairo.RadialGradient(-0.15 * s, -0.1 * s, 0.05 * s, 0, 0.15 * s, 0.8 * s); g.add_color_stop_rgb(0, 0.36, 0.42, 0.62); g.add_color_stop_rgb(1, 0.06, 0.07, 0.14); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, 0, -0.62 * s, 0.38 * s, 0.24 * s); rgba(ctx, (0.08, 0.09, 0.18), 1); ctx.fill()
    ctx.restore()

@shot(P("When researchers put"))
def sh_c_filter(ctx, T, lt, k):              # « When researchers put a special filter above them and turned the pattern of the moonlight by ninety degrees, the beetles turned by ninety degrees too. »
    board(ctx, T, (0.18, 0.16, 0.26), (0.05, 0.04, 0.08))
    _TAG[0] = "Simplified illustration, seen from above"
    tr, tb = P("turned the pattern"), P("the beetles turned")
    rot = math.pi / 2 * ease(clamp((T - tr - 0.3) / 0.9))
    turn = ease(clamp((T - tb) / 0.8))
    kf = k_in(T, P("special filter") - 0.2, 0.6)
    cx_, cy_, R = W * 0.50, H * 0.50, H * 0.33
    if kf > 0:                                                                   # le filtre : disque à rayures (lumière polarisée)
        ctx.save(); ctx.new_path(); ctx.arc(cx_, cy_, R, 0, 2 * math.pi); ctx.clip()
        ctx.rectangle(0, 0, W, H); rgba(ctx, (0.40, 0.50, 0.90), 0.22 * kf); ctx.fill()
        ctx.translate(cx_, cy_); ctx.rotate(rot)
        for i in range(-9, 10):
            ctx.new_path(); ctx.move_to(i * R / 8, -R); ctx.line_to(i * R / 8, R); ctx.set_line_width(5 * U); rgba(ctx, (0.80, 0.88, 1.0), 0.45 * kf); ctx.stroke()
        ctx.restore()
        ctx.new_path(); ctx.arc(cx_, cy_, R, 0, 2 * math.pi); ctx.set_line_width(8 * U); rgba(ctx, ICE, 0.8 * kf); ctx.stroke()
    t0 = P("When researchers put")
    u = (T - t0) * 0.06
    if T < tb:
        bx, by, ang = cx_, cy_ + R * 0.75 - min(u, 0.55) * R, 0.0
    else:
        by = cy_ + R * 0.75 - 0.55 * R
        bx, ang = cx_ + (T - tb) * 0.08 * R * turn, math.pi / 2 * turn
    pts = [(cx_, cy_ + R * 0.95), (cx_, by)]
    if T >= tb: pts.append((bx, by))
    ctx.new_path(); ctx.move_to(*pts[0])
    for p_ in pts[1:]: ctx.line_to(*p_)
    ctx.set_dash([12 * U, 10 * U]); ctx.set_line_width(5 * U); rgba(ctx, WARM, 0.8); ctx.stroke(); ctx.set_dash([])
    beetle_top(ctx, bx, by, 44 * U, ang, T)
    if T > tr:
        arc_k = clamp((T - tr - 0.3) / 0.9)
        ctx.new_path(); ctx.arc(cx_, cy_, R + 34 * U, -math.pi / 2, -math.pi / 2 + rot); ctx.set_line_width(8 * U); rgba(ctx, WARM, 0.9 * arc_k); ctx.stroke()
        if arc_k > 0.95: label81(ctx, "90°", cx_ + R * 0.95, cy_ - R * 0.95, 40, WARM, 1.0)
ttl(P("When researchers put"), P("turned the pattern") - 0.05, "A SPECIAL FILTER", ICE, 100)
ttl(P("turned the pattern"), P("the beetles turned") - 0.05, "MOONLIGHT TURNED 90°", WHITE, 92)
ttl(P("the beetles turned"), S0("lions") - 0.05, "BEETLES TURN 90° TOO", WARM, 96)

# ---------------------------------------------------------------- les lions
@shot(S0("lions"))
def sh_r_lion(ctx, T, lt, k):                # « And then, there are lions. »
    push(ctx, T, S0("lions"), 1.0, 1.08, 3.0, 0.55, 0.6)
    savanna(ctx, T, NIGHT80, 0.72, (0.76, 0.22, 0.045), 1.0, 0.25, 1.4, ((0.10, 0.24),), ((0.24, 0.22, 0.32), (0.06, 0.06, 0.12)))
    rock(ctx, W * 0.52, H * 0.80, W * 0.36, H * 0.16)
    lion_sil(ctx, W * 0.50, H * 0.66, H * 0.22, T, 1.0, (1.0, 0.90, 0.70), 0.0, 0.0)
    ctx.restore()
ttl(S0("lions") + 0.3, P("In Tanzania") - 0.05, "LIONS", WARM, 130)

@shot(P("In Tanzania"))
def sh_r_tanz(ctx, T, lt, k):                # « In Tanzania, scientists studied hundreds of lion attacks on people over more than twenty years. »
    push(ctx, T, P("In Tanzania"), 1.0, 1.06, 8.0, 0.5, 0.7)
    savanna(ctx, T, CHACO, 0.70, None, 1.0, 0.4, 1.0, ((0.06, 0.24), (0.94, 0.28)), ((0.34, 0.24, 0.22), (0.10, 0.07, 0.10)))
    for (fx, w_, lit) in ((0.28, 0.14, 0.7), (0.46, 0.17, 0.0), (0.66, 0.13, 0.5)): hut(ctx, W * fx, H * 0.74, W * w_, (0.42, 0.28, 0.20), (0.66, 0.50, 0.26), lit, T)
    lion_sil(ctx, W * 0.84, H * 0.86, H * 0.12, T, 0.85, (1.0, 0.72, 0.50), 0.6, 0.0)
    ctx.restore()
ttl(P("In Tanzania"), P("over more than") - 0.05, "TANZANIA", WARM, 116)
ttl(P("over more than"), P("Attacks were") - 0.05, "20+ YEARS OF RECORDS", WHITE, 92)

@shot(P("Attacks were"))
def sh_r_bars(ctx, T, lt, k):                # « Attacks were two to four times more frequent in the ten days after a full moon than in the ten days before. »
    board(ctx, T, (0.24, 0.10, 0.18), (0.05, 0.02, 0.06))
    base = H * 0.74
    t0 = P("Attacks were")
    for (fx, hmax, col, lab, tt) in ((0.34, 0.12, ICE, "10 DAYS BEFORE", P("ten days before")), (0.66, 0.40, CORAL, "10 DAYS AFTER", P("ten days after"))):
        kb = ease(clamp((T - min(tt, t0 + 1.2) + 0.2) / 0.7))
        hh = H * hmax * kb
        ctx.new_path(); rrect(ctx, W * fx - W * 0.09, base - hh, W * 0.18, hh, 14 * U); rgba(ctx, col, 0.95); ctx.fill()
        label81(ctx, lab, W * fx, base + 44 * U, 32, col, k_in(T, t0, 0.4))
    moon2(ctx, W * 0.50, base + 44 * U, W * 0.020, T, 0.2, 0.0, 1.0, k_in(T, t0, 0.4))
    bignum(ctx, "2–4×", W * 0.66, H * 0.24, 110 * U, CORAL, T, P("two to four times"))
ttl(P("Attacks were"), P("two to four times") - 0.05, "LION ATTACKS", WHITE, 104)

def rise_strip(ctx, T, t0, n_on):
    """Quatre soirs de suite à la même heure : la Lune se lève chaque soir plus tard (plus bas à l'horizon)."""
    for i in range(4):
        x_ = W * (0.16 + 0.225 * i); y_ = H * 0.50
        kk = pop_s(T, t0 + 0.35 * i, 0.3) if i < n_on else 0
        if kk <= 0: continue
        ctx.save(); scaled(ctx, x_, y_, kk)
        ctx.save(); ctx.new_path(); rrect(ctx, x_ - W * 0.10, y_ - H * 0.22, W * 0.20, H * 0.44, 18 * U); ctx.clip()
        g = cairo.LinearGradient(0, y_ - H * 0.22, 0, y_ + H * 0.22)
        dk = i / 3.0
        g.add_color_stop_rgb(0, *mix((0.10, 0.10, 0.34), (0.02, 0.02, 0.08), dk)); g.add_color_stop_rgb(1, *mix((0.80, 0.46, 0.50), (0.08, 0.06, 0.16), dk))
        ctx.rectangle(x_ - W * 0.1, y_ - H * 0.22, W * 0.2, H * 0.44); ctx.set_source(g); ctx.fill()
        my = y_ + H * (0.02 + 0.10 * i)
        moon_phase(ctx, x_ + W * 0.03, my, W * 0.022, T, 1.0 - 0.07 * i, False, 0.0, 0.8 * (1 - 0.3 * i), 0.5)
        ctx.rectangle(x_ - W * 0.1, y_ + H * 0.10, W * 0.2, H * 0.2); rgba(ctx, (0.05, 0.04, 0.10), 1); ctx.fill()
        ctx.restore()
        ctx.new_path(); rrect(ctx, x_ - W * 0.10, y_ - H * 0.22, W * 0.20, H * 0.44, 18 * U); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.4); ctx.stroke()
        label81(ctx, "8 PM", x_, y_ - H * 0.17, 28, WHITE, 1.0)
        label81(ctx, ("NIGHT %d" % (i + 1)), x_, y_ + H * 0.27, 28, ICE, 1.0)
        ctx.restore(); ctx.restore()

@shot(P("Why after"))
def sh_r_why(ctx, T, lt, k):                 # « Why after? Because after a full moon, the Moon rises later each night. »
    board(ctx, T, (0.12, 0.10, 0.34), (0.01, 0.02, 0.09))
    rise_strip(ctx, T, P("Because after a full") - 0.1, 4)
ttl(P("Why after"), P("Because after a full") - 0.05, "WHY AFTER?", WARM, 116)
ttl(P("the Moon rises later"), P("So the early evening") - 0.05, "IT RISES LATER EACH NIGHT", WHITE, 88)

@shot(P("So the early evening"))
def sh_r_dark(ctx, T, lt, k):                # « So the early evening, when people are still outside, becomes pitch dark. »
    dk = ease(clamp((T - P("becomes pitch dark") + 0.2) / 1.0))
    savanna(ctx, T, [(0, mix((0.06, 0.06, 0.24), (0.01, 0.01, 0.04), dk)), (1, mix((0.40, 0.26, 0.46), (0.04, 0.03, 0.08), dk))], 0.70, None, 1.0, 0.3, 1.0, ((0.08, 0.24), (0.92, 0.26)), ((0.16, 0.12, 0.18), (0.04, 0.03, 0.06)))
    for (fx, w_, lit) in ((0.30, 0.15, 1.0), (0.56, 0.16, 0.8)): hut(ctx, W * fx, H * 0.74, W * w_, (0.30, 0.22, 0.18), (0.50, 0.38, 0.22), lit, T)
    campfire(ctx, W * 0.44, H * 0.88, H * 0.08, T)
    glow(ctx, W * 0.44, H * 0.86, W * 0.18, (1.0, 0.60, 0.30), 0.25)
    for (fx, fl) in ((0.38, False), (0.50, True)): seated_sil(ctx, W * fx, H * 0.90, H * 0.12, SIL2, 1.0, fl)
    ctx.rectangle(0, 0, W, H); rgba(ctx, (0.0, 0.0, 0.03), 0.45 * dk); ctx.fill()
    for i, (fx, fy) in enumerate(((0.80, 0.80), (0.86, 0.79))):                  # deux reflets d'yeux dans l'herbe, au loin
        bl = 1.0 if (T * 0.7 + i * 0.1) % 2.0 > 0.15 else 0.0
        circle(ctx, W * fx, H * fy, 5 * U, (1.0, 0.86, 0.40), 0.9 * dk * bl)
        circle(ctx, W * fx + 16 * U, H * fy, 5 * U, (1.0, 0.86, 0.40), 0.9 * dk * bl)
ttl(P("So the early evening"), P("becomes pitch dark") - 0.05, "PEOPLE STILL OUTSIDE", WHITE, 96)
ttl(P("becomes pitch dark"), P("And the lions are") - 0.05, "PITCH-DARK EVENINGS", CORAL, 100)

@shot(P("And the lions are"))
def sh_r_prey(ctx, T, lt, k):                # « And the lions are hungry: on bright moonlit nights, their prey can see them coming. »
    tb = P("on bright moonlit")
    if T < tb:
        savanna(ctx, T, [(0, (0.01, 0.01, 0.05)), (1, (0.05, 0.04, 0.10))], 0.70, None, 1.0, 0.3, 1.0, ((0.12, 0.24),), ((0.10, 0.08, 0.12), (0.03, 0.02, 0.05)))
        lion_sil(ctx, W * 0.40, H * 0.86, H * 0.18, T, 1.0, (0.60, 0.50, 0.40), 0.3, 0.6)
    else:
        savanna(ctx, T, NIGHT80, 0.70, (0.74, 0.20, 0.045), 1.0, 0.2, 1.6, ((0.12, 0.24),), ((0.30, 0.30, 0.42), (0.10, 0.10, 0.18)))
        lion_sil(ctx, W * 0.30, H * 0.88, H * 0.18, T, 1.0, (0.92, 0.94, 1.0), 0.8, 0.0)
        ka = k_in(T, P("can see them") - 0.2, 0.4)
        for i, fx in enumerate((0.66, 0.76, 0.86)):
            antelope_sil(ctx, W * fx, H * 0.84, H * 0.15, T, 1.0, True, ka)
ttl(P("And the lions are"), P("on bright moonlit") - 0.05, "HUNGRY LIONS", CORAL, 110)
ttl(P("on bright moonlit"), P("can see them") - 0.05, "BRIGHT MOONLIT NIGHTS", WHITE, 92)
ttl(P("can see them"), P("As the scientists") - 0.05, "PREY CAN SEE THEM", WARM, 100)

@shot(P("As the scientists"))
def sh_r_quote(ctx, T, lt, k):               # « As the scientists put it, the full moon is not dangerous in itself. It's a warning of the darkness to come. »
    push(ctx, T, P("As the scientists"), 1.0, 1.06, 6.0, 0.6, 0.4)
    u = ease(clamp((T - P("It's a warning") + 0.3) / 1.6))
    savanna(ctx, T, [(0, mix((0.04, 0.05, 0.20), (0.01, 0.01, 0.05), u)), (1, mix((0.22, 0.20, 0.50), (0.04, 0.03, 0.10), u))], 0.72, (0.66, 0.30, 0.050), lerp(1.0, 0.62, u), 0.2, lerp(1.5, 0.6, u), ((0.12, 0.24), (0.88, 0.20)), ((0.18, 0.16, 0.26), (0.05, 0.05, 0.10)))
    lion_sil(ctx, W * 0.30, H * 0.86, H * 0.16, T, 1.0, (0.80, 0.82, 1.0), 0.0, 0.0)
    ctx.restore()
ttl(P("not dangerous") - 0.1, P("It's a warning") - 0.05, "\u201cNOT DANGEROUS IN ITSELF\u201d", WHITE, 86)
ttl(P("It's a warning"), S0("outro") - 0.05, "\u201cA WARNING OF THE DARKNESS TO COME\u201d", WARM, 76)

# ---------------------------------------------------------------- fin
@shot(S0("outro"))
def sh_e_east(ctx, T, lt, k):                # « So this Wednesday, December twenty-third, step outside around sunset, and look east. »
    t0 = S0("outro")
    u = ease(clamp((T - t0) / 6.0))
    scape(ctx, T, moon=(0.52, lerp(RG + 0.02, RG - 0.10, u), 0.042), stops=DUSK80, warm=0.95, face_k=0.0, hgl=(0.52, (1.0, 0.56, 0.36), 0.35))
    kc = k_in(T, P("and look east") - 0.2, 0.5)
    if kc > 0: compass(ctx, W * 0.12, H * 0.30, H * 0.09, T, math.pi / 2 * ease(clamp((T - P("and look east")) / 0.8)), kc)
ttl(S0("outro"), P("step outside") - 0.05, "WEDNESDAY, DEC 23", WARM, 100)
ttl(P("step outside"), P("and look east") - 0.05, "AROUND SUNSET", WHITE, 100)
ttl(P("and look east"), P("Almanacs call") - 0.05, "LOOK EAST", WARM, 120)

@shot(P("Almanacs call"))
def sh_e_names(ctx, T, lt, k):               # « Almanacs call December's full moon the Cold Moon, or the Long Night Moon. And this year, it's a supermoon. »
    t0 = P("Almanacs call")
    push(ctx, T, t0, 1.0, 1.12, 12.0, 0.52, 0.45)
    scape(ctx, T, night=True, moon=(0.52, 0.40, 0.085), warm=0.10, glow_k=1.6, snow_a=0.8)
    ctx.restore()
ttl(P("Almanacs call"), P("the Cold Moon") - 0.05, "DECEMBER'S FULL MOON", WHITE, 92)
ttl(P("the Cold Moon"), P("the Long Night Moon") - 0.05, "THE COLD MOON", ICE, 116)
ttl(P("the Long Night Moon"), P("And this year") - 0.05, "THE LONG NIGHT MOON", (0.80, 0.70, 1.0), 104)
ttl(P("And this year"), P("Now, tell me") - 0.05, "AND A SUPERMOON", WARM, 110)

@shot(P("Now, tell me"))
def sh_e_ask(ctx, T, lt, k):                 # « Now, tell me. Do you sleep worse around the full moon? Let me know in the comments. »
    push(ctx, T, P("Now, tell me"), 1.0, 1.06, 5.0, 0.6, 0.5)
    bedroom(ctx, T, 0.0, 1.0, (-0.55, 0.45), 1.0, "2:47")
    ctx.restore()
ttl(P("Do you sleep worse"), P("Let me know") - 0.05, "DO YOU SLEEP WORSE?", WARM, 104)
ttl(P("Let me know"), P("And subscribe to") - 0.05, "TELL US IN THE COMMENTS", WHITE, 92)

CTA_T0 = P("And subscribe to") - 0.3
CTA_OFF = S1("outro") - 5.6                     # le bouton s'efface : place libre pour l'écran de fin YouTube
@shot(CTA_T0)
def sh_e_cta(ctx, T, lt, k):                 # « And subscribe to Factora, so you never miss a fascinating fact. » (+ fin muette pour l'écran de fin)
    scape(ctx, T, night=True, moon=(0.84, 0.20, 0.040), warm=0.10, glow_k=1.3)
    ctx.rectangle(0, 0, W, H); rgba(ctx, (0.0, 0.0, 0.05), 0.72 * (1 - k_in(T, CTA_OFF, 1.0))); ctx.fill()
    a = 1 - k_in(T, CTA_OFF, 0.6)
    if a > 0.01:
        ctx.push_group()
        cta(ctx, T - CTA_T0, 4.6, "SLEEP WORSE AT FULL MOON?", "TELL US IN THE COMMENTS", H * 0.48)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ================================================================ s81_z.py
import bisect as _bis

# ================================================================ montage : plans, titres, scènes, miniature, bruitages
SH.sort(key=lambda e: e[0])
_SH_T = [t for t, _ in SH]

def draw_shot(ctx, T):
    i = max(0, _bis.bisect_right(_SH_T, T) - 1)
    t0, fn = SH[i]
    t1 = SH[i + 1][0] if i + 1 < len(SH) else TT()
    fn(ctx, T, T - t0, clamp((T - t0) / max(t1 - t0, 0.1)))

TI.sort(key=lambda e: e[0])
_TI = []
for i, (t0, t1, s, col, size) in enumerate(TI):
    if i + 1 < len(TI): t1 = min(t1, TI[i + 1][0] - 0.02)
    if t1 - t0 > 0.25: _TI.append((t0, t1, s, col, size))

def titles(ctx, T):
    for (t0, t1, s, col, size) in _TI:
        if T < t0 - 0.01 or T > t1 + 0.01: continue
        kin = ease(clamp((T - t0) / 0.28)); kout = ease(clamp((t1 - T) / 0.18))
        a = min(kin, kout)
        dy = (1 - kin) * 22 * U
        if isinstance(s, tuple):                                                # chapitre : « CHAPTER n » + nom
            stext(ctx, s[0], W * 0.5, H * 0.072 + dy, 40 * U, col, a, track=0.20, halo=0.6)
            stext(ctx, s[1], W * 0.5, H * 0.145 + dy, size * U, WHITE, a, W * 0.90)
        else:
            stext(ctx, s, W * 0.5, H * 0.105 + dy, size * U, col, a, W * 0.90)

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    _TAG[0] = False
    _CTX[0] = ctx
    draw_shot(ctx, T)
    scrim(ctx, 0.24, 0.42)
    if _TAG[0]: tag(ctx, _TAG[0])
    titles(ctx, T)

SCENE_IDS = [s["scene"] for s in _TLL]
SCENES = {sc: (lambda sc_: (lambda ctx, t, d: sc_all(ctx, t, d, sc_)))(sc) for sc in SCENE_IDS}
SHORT_SCENES = list(SCENE_IDS)

# ---------------------------------------------------------------- miniature 1280×720 : la Lune à la fenêtre, le réveil à 2:47
def thumbnail(c):
    T = 3.0
    c.save(); c.translate(-W * 0.10, -H * 0.06); c.scale(1.16, 1.16)
    bedroom(c, T, 0.0, 1.0, (-0.55, 0.45), 1.0, "", 0.095, 0.0, 0.0, 0.0, 1.0)
    c.restore()
    g = cairo.LinearGradient(0, 0, W * 0.62, 0); g.add_color_stop_rgba(0, 0.0, 0.01, 0.06, 0.78); g.add_color_stop_rgba(1, 0.0, 0.01, 0.06, 0.0)
    c.rectangle(0, 0, W * 0.62, H); c.set_source(g); c.fill()
    x0 = W * 0.27
    if __import__("os").environ.get("THUMB81") == "b":                          # variante B (test A/B dans Studio)
        stext(c, "STEALING", x0, H * 0.25, 132 * U, WARM, 1.0, W * 0.50, halo=1.3)
        stext(c, "YOUR SLEEP?", x0, H * 0.47, 120 * U, WHITE, 1.0, W * 0.50, halo=1.3)
    else:
        stext(c, "FULL MOON", x0, H * 0.22, 128 * U, WARM, 1.0, W * 0.50, halo=1.3)
        stext(c, "vs", x0, H * 0.37, 72 * U, WHITE, 1.0, halo=1.2)
        stext(c, "YOUR SLEEP", x0, H * 0.52, 120 * U, WHITE, 1.0, W * 0.50, halo=1.3)
    bx, by, bw, bh = W * 0.27, H * 0.79, 380 * U, 150 * U                     # le réveil : gros chiffres rouges
    glow(c, bx, by, 300 * U, (1.0, 0.20, 0.20), 0.40)
    for sg in (-1, 1):
        c.new_path(); rrect(c, bx + sg * bw * 0.32 - 22 * U, by + bh / 2 - 6 * U, 44 * U, 22 * U, 8 * U); rgba(c, (0.10, 0.10, 0.16), 1); c.fill()
    c.new_path(); rrect(c, bx - bw / 2, by - bh / 2, bw, bh, 34 * U)
    gc = cairo.LinearGradient(0, by - bh / 2, 0, by + bh / 2); gc.add_color_stop_rgb(0, 0.22, 0.22, 0.32); gc.add_color_stop_rgb(1, 0.06, 0.06, 0.12)
    c.set_source(gc); c.fill_preserve(); c.set_line_width(4 * U); rgba(c, (0.55, 0.55, 0.75), 1); c.stroke()
    c.new_path(); rrect(c, bx - bw / 2 + 22 * U, by - bh / 2 + 20 * U, bw - 44 * U, bh - 40 * U, 18 * U); rgba(c, (0.03, 0.02, 0.05), 1); c.fill()
    c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(96 * U)
    e = c.text_extents("2:47"); c.move_to(bx - e.width / 2 - e.x_bearing, by - e.height / 2 - e.y_bearing)
    rgba(c, (1.0, 0.26, 0.26), 1); c.show_text("2:47")

# ---------------------------------------------------------------- bruitages
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
def _try(ph, n=0, end=False):
    try: return P(ph, n, end)
    except KeyError: return None

for i, (t0, fn) in enumerate(SH):
    if i == 0 or t0 > TT() - 1: continue
    _s("whoosh", t0 - 0.10, 0.10 if i % 2 else 0.13)
for ph, n in (("twenty minutes less", 0), ("twelve percent", 0), ("four hundred thousand", 0), ("ten times brighter", 0),
              ("two hundred fifty degrees", 0), ("two hundred twenty-one thousand", 0), ("eight percent wider", 0), ("sixteen percent", 0),
              ("thirty-seven studies", 0), ("five hundred sixty-four thousand", 0), ("thirty percent", 0), ("two to four times", 0),
              ("same size", 0), ("It fits", 0), ("we call it a supermoon", 0)):
    t_ = _try(ph, n)
    if t_ is not None: _f("pop", t_, 0.45)
for t_ in (_try("no meaningful link"), (_try("No effect on the number") or 0) + 0.6):
    if t_: _f("stamp", t_, 0.55)
t_ = _try("twenty eighteen", 0, True)
if t_:
    for j in range(9): _f("page", t_ + 0.25 + 0.13 * j, 0.22)
for ph in ("Photograph it",):
    t_ = _try(ph)
    if t_: _s("shimmer", t_ + 0.05, 0.35)
for ph in ("close the curtains", "becomes pitch dark"):
    t_ = _try(ph)
    if t_: _s("whoosh", t_, 0.18)
t_ = _try("And subscribe to")
if t_: _s("ding", CTA_T0 + 4.6 * 0.45, 0.30)

