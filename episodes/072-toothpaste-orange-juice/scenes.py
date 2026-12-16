exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 072 (Short seul, 9:16, ≈ 34 s) — « Toothpaste Ruins Orange Juice 🤢 », en DESSINS MAISON (aucune image d'IA).
# Accroche A validée par Nazik (2026-12-16) : « Orange juice after brushing tastes awful. It's not the juice. »
# Faits (sources dans meta_en.json) : DeSimone, Heck & Bartoshuk, Chemical Senses 1980 : le laurylsulfate de sodium (SLS, agent
# moussant de beaucoup de dentifrices) atténue le goût sucré et rend l'acide citrique plus amer ; le jus d'orange est riche en acide
# citrique (explication retenue par Live Science, Colgate…) ; le SLS fait aussi mousser beaucoup de shampoings.
# Voix Jessica (Runway eleven_v4) ; mots horodatés = build/words.json (faster-whisper + calage ; add_words.py).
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
       8: (SKIN2, SKIN2_D, (0.30, 0.30, 0.34), SHIRT7, SHIRT7_D, "short")}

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

# ================================================================ ép. 072 : le jus d'orange, le dentifrice et la mousse (SLS)
OJ, OJ_D, OJ_L = (1.0, 0.62, 0.08), (0.95, 0.40, 0.02), (1.0, 0.84, 0.32)
SWEETC, SWEETC_D = (1.0, 0.45, 0.78), (0.85, 0.20, 0.55)
BITC, BITC_D = (0.45, 0.88, 0.25), (0.20, 0.55, 0.10)
FOAMR = (0.55, 0.85, 1.0)
ACID, ACID_D = (1.0, 0.96, 0.35), (0.86, 0.80, 0.04)
SICK = (0.42, 0.86, 0.28)
MOUTH_R = (0.45, 0.08, 0.12)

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

# ---- la mousse SLS : un petit nuage de mousse aux grands yeux (le coupable)
CLOUD = [(0.0, 0.05, 0.62), (-0.50, 0.15, 0.44), (0.50, 0.15, 0.44), (-0.26, -0.40, 0.42), (0.28, -0.42, 0.44),
         (-0.74, 0.34, 0.30), (0.74, 0.34, 0.30), (0.0, 0.40, 0.50), (-0.40, 0.50, 0.34), (0.40, 0.50, 0.34)]
def sls_buddy(ctx, x, y, r, T, mood="sly", look=(0, 0), label=True, a=1.0):
    if a <= 0 or r < 2: return
    ctx.push_group()
    for (dx, dy, rr) in CLOUD: dot(ctx, x + dx * r, y + dy * r, rr * r + 9 * U, LINE, 1)
    for i, (dx, dy, rr) in enumerate(CLOUD):
        cx_, cy_, R = x + dx * r, y + dy * r, rr * r * (1 + 0.03 * math.sin(T * 5 + i))
        ctx.new_path(); ctx.arc(cx_, cy_, R, 0, 2 * math.pi)
        g = cairo.RadialGradient(cx_ - 0.3 * R, cy_ - 0.35 * R, 0.05 * R, cx_, cy_, R)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.7, 0.94, 0.98, 1.0); g.add_color_stop_rgb(1, 0.72, 0.89, 1.0)
        ctx.set_source(g); ctx.fill()
    for (dx, dy, rr) in CLOUD[:5]: dot(ctx, x + dx * r - 0.3 * rr * r, y + dy * r - 0.35 * rr * r, 0.12 * rr * r, WHITE, 0.9)   # reflets
    face(ctx, x, y + 0.02 * r, 0.95 * r, T, mood, look, skin=(0.95, 0.98, 1.0))
    if label: pill(ctx, "SLS", x, y + 0.92 * r, CYAN, 0.16 * r / U)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---- le tube de dentifrice (sans marque)
def tube_char(ctx, x, y, s, T, mood="sly", rot=0.0, look=(0, 0), squeeze=0.0):
    """Tube aux grands yeux, embout en bas ; (x, y) = centre, s = demi-hauteur ; squeeze > 0 : la pâte sort."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.translate(-x, -y)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND); lw = 0.035 * s
    sq = 1.0 - 0.06 * clamp(squeeze * 3) * (0.5 + 0.5 * math.sin(T * 14))
    if squeeze > 0:   # ruban de pâte rayée qui sort de l'embout
        L = 0.55 * s * squeeze; y0 = y + 1.0 * s
        ctx.new_path(); ctx.move_to(x, y0); ctx.curve_to(x + 0.05 * s, y0 + L * 0.5, x - 0.05 * s, y0 + L * 0.8, x, y0 + L)
        ctx.set_line_width(0.20 * s + 8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        ctx.set_line_width(0.20 * s); rgba(ctx, WHITE, 1); ctx.stroke_preserve()
        ctx.set_line_width(0.07 * s); rgba(ctx, CYAN, 1); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - 0.13 * s, y + 0.76 * s, 0.26 * s, 0.26 * s, 0.05 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    if squeeze <= 0:   # bouchon
        ctx.new_path(); rrect(ctx, x - 0.24 * s, y + 0.84 * s, 0.48 * s, 0.30 * s, 0.07 * s)
        g = cairo.LinearGradient(x - 0.24 * s, 0, x + 0.24 * s, 0); g.add_color_stop_rgb(0, 0.10, 0.45, 0.95); g.add_color_stop_rgb(0.5, 0.45, 0.82, 1.0); g.add_color_stop_rgb(1, 0.10, 0.45, 0.95)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        for i in range(-2, 3):
            ctx.new_path(); ctx.move_to(x + i * 0.08 * s, y + 0.89 * s); ctx.line_to(x + i * 0.08 * s, y + 1.09 * s); ctx.set_line_width(0.02 * s); rgba(ctx, LINE, 0.5); ctx.stroke()
    hw = 0.62 * s * sq
    def body():
        ctx.new_path(); ctx.move_to(x - 0.16 * s, y + 0.80 * s)
        ctx.curve_to(x - 0.40 * s, y + 0.74 * s, x - 0.52 * s, y + 0.62 * s, x - 0.55 * s * sq, y + 0.45 * s)
        ctx.line_to(x - hw, y - 0.86 * s); ctx.line_to(x + hw, y - 0.86 * s); ctx.line_to(x + 0.55 * s * sq, y + 0.45 * s)
        ctx.curve_to(x + 0.52 * s, y + 0.62 * s, x + 0.40 * s, y + 0.74 * s, x + 0.16 * s, y + 0.80 * s); ctx.close_path()
    body(); g = cairo.LinearGradient(x - hw, 0, x + hw, 0)
    g.add_color_stop_rgb(0, 0.76, 0.85, 1.0); g.add_color_stop_rgb(0.42, 1.0, 1.0, 1.0); g.add_color_stop_rgb(1, 0.68, 0.79, 0.98)
    ctx.set_source(g); ctx.fill()
    ctx.save(); body(); ctx.clip()   # bandes de couleur (aucune marque)
    ctx.new_path(); ctx.move_to(x - s, y + 0.10 * s)
    for i in range(9): ctx.line_to(x - s + i * 0.25 * s, y + 0.10 * s + 0.05 * s * math.sin(i * 1.3 + T * 3))
    ctx.line_to(x + s, y + 0.9 * s); ctx.line_to(x - s, y + 0.9 * s); ctx.close_path(); rgba(ctx, (0.10, 0.55, 1.0), 1); ctx.fill()
    ctx.rectangle(x - s, y + 0.30 * s, 2 * s, 0.10 * s); rgba(ctx, CORAL, 1); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.36 * s, y - 0.30 * s, 0.07 * s, 0.42 * s); rgba(ctx, WHITE, 0.6); ctx.fill()
    ctx.restore()
    body(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - hw - 0.05 * s, y - 1.02 * s, 2 * hw + 0.10 * s, 0.18 * s, 0.03 * s); rgba(ctx, (0.88, 0.92, 0.99), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(1, 12):
        xx = x - hw + i * 2 * hw / 12
        ctx.new_path(); ctx.move_to(xx, y - 0.99 * s); ctx.line_to(xx, y - 0.87 * s); ctx.set_line_width(0.018 * s); rgba(ctx, LINE, 0.45); ctx.stroke()
    face(ctx, x, y - 0.40 * s, 0.78 * s, T, mood, look, skin=WHITE)
    ctx.restore()

# ---- le verre de jus d'orange
def orange_slice(ctx, x, y, r, T):
    dot(ctx, x, y, r + 7 * U, LINE); dot(ctx, x, y, r, OJ_D); dot(ctx, x, y, r * 0.86, (1.0, 0.95, 0.80)); dot(ctx, x, y, r * 0.76, OJ)
    for i in range(8):
        an = i * math.pi / 4 + 0.2
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + r * 0.78 * math.cos(an), y + r * 0.78 * math.sin(an)); ctx.set_line_width(0.07 * r); rgba(ctx, (1.0, 0.95, 0.80), 1); ctx.stroke()
    dot(ctx, x, y, r * 0.12, (1.0, 0.95, 0.80))

_rp = _rnd.Random(7)
PULP = [(_rp.uniform(-0.8, 0.8), _rp.uniform(-1.0, 1.0), _rp.uniform(0.5, 1.0), _rp.random() * 6.28) for _ in range(16)]
GACID = ((-0.22, 0.10), (0.20, -0.16), (0.02, 0.55), (-0.24, 0.72), (0.25, 0.40))
def oj_glass(ctx, x, y, s, T, mood=None, level=0.80, straw=True, slice_=True, acid=0.0, look=(0, 0)):
    """Verre de jus d'orange ; (x, y) = centre, s = demi-hauteur. mood : visage sur le jus ; acid : gouttes d'acide citrique visibles dedans."""
    tw, bw = 0.56 * s, 0.45 * s
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def gp(p=0.0):
        ctx.new_path(); ctx.move_to(x - tw + p, y - s); ctx.line_to(x + tw - p, y - s); ctx.line_to(x + bw - p, y + s - p * 0.5); ctx.line_to(x - bw + p, y + s - p * 0.5); ctx.close_path()
    gp(); rgba(ctx, (0.86, 0.95, 1.0), 0.45); ctx.fill()
    if straw:
        pts = [(x + 0.12 * s, y + 0.70 * s), (x + 0.24 * s, y - 1.20 * s), (x - 0.14 * s, y - 1.50 * s)]
        def sp(): ctx.new_path(); ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.line_to(*pts[2])
        sp(); ctx.set_line_width(0.13 * s + 8 * U); rgba(ctx, LINE, 1); ctx.stroke()
        sp(); ctx.set_line_width(0.13 * s); rgba(ctx, WHITE, 1); ctx.stroke()
        sp(); ctx.set_dash([0.10 * s, 0.10 * s]); ctx.set_line_width(0.13 * s); rgba(ctx, PINK, 1); ctx.stroke(); ctx.set_dash([])
    yt = y + s - 2 * s * level
    ctx.save(); gp(0.05 * s); ctx.clip()
    ctx.new_path(); ctx.move_to(x - s, yt)
    for i in range(13): ctx.line_to(x - s + i * s / 6, yt + 0.025 * s * math.sin(T * 4 + i * 1.1))
    ctx.line_to(x + s, y + 2 * s); ctx.line_to(x - s, y + 2 * s); ctx.close_path()
    g = cairo.LinearGradient(0, yt, 0, y + s); g.add_color_stop_rgb(0, *OJ_L); g.add_color_stop_rgb(0.4, *OJ); g.add_color_stop_rgb(1, *OJ_D)
    ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, x, yt, tw * 0.95, 0.07 * s); rgba(ctx, (1.0, 0.90, 0.50), 0.85); ctx.fill()
    for (fx, fy, fr, ph) in PULP:
        py = lerp(yt + 0.12 * s, y + 0.92 * s, (fy + 1) / 2) + 0.03 * s * math.sin(T * 2 + ph)
        ctx.new_path(); ell(ctx, x + fx * bw, py, 0.05 * s * fr, 0.025 * s * fr, ph); rgba(ctx, (1.0, 0.88, 0.45), 0.85); ctx.fill()
    for i in range(5):
        u = (T * 0.5 + i * 0.21) % 1
        dot(ctx, x + (i - 2) * 0.16 * s, lerp(y + 0.9 * s, yt + 0.05 * s, u), 0.025 * s, WHITE, 0.7 * (1 - u))
    if acid > 0:
        for i, (fx, fy) in enumerate(GACID):
            acid_drop(ctx, x + fx * s + 0.03 * s * math.sin(T * 2.5 + i), y + fy * s + 0.04 * s * math.cos(T * 2 + i * 1.7), 0.15 * s * acid, T, "happy", 0.25 * math.sin(T * 2 + i), ph=i)
    ctx.restore()
    if mood: face(ctx, x, y + 0.22 * s, 0.62 * s, T, mood, look, skin=OJ)
    ctx.new_path(); ctx.move_to(x - tw * 0.80, y - s * 0.80); ctx.line_to(x - bw * 0.80, y + s * 0.75); ctx.set_line_width(0.06 * s); rgba(ctx, WHITE, 0.65); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - tw * 0.55, y - s * 0.80); ctx.line_to(x - tw * 0.53, y - s * 0.58); ctx.set_line_width(0.035 * s); rgba(ctx, WHITE, 0.65); ctx.stroke()
    gp(); ctx.set_line_width(0.055 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x, y - s, tw, 0.06 * s); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
    if slice_: orange_slice(ctx, x + tw * 0.92, y - s * 0.94, 0.30 * s, T)

def acid_drop(ctx, x, y, r, T, mood="happy", rot=0.0, ph=0.0):
    """Goutte d'acide citrique (jaune citron) aux grands yeux."""
    if r < 2: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); ctx.move_to(0, -1.50 * r); ctx.curve_to(0.30 * r, -0.95 * r, r, -0.40 * r, r, 0.15 * r)
    ctx.arc(0, 0.15 * r, r, 0, math.pi); ctx.curve_to(-r, -0.40 * r, -0.30 * r, -0.95 * r, 0, -1.50 * r); ctx.close_path()
    g = cairo.RadialGradient(-0.3 * r, -0.2 * r, 0.05 * r, 0, 0, 1.3 * r); g.add_color_stop_rgb(0, 1, 1, 0.78); g.add_color_stop_rgb(0.6, *ACID); g.add_color_stop_rgb(1, *ACID_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.08 * r); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, -0.48 * r, -0.30 * r, 0.11 * r, 0.24 * r, 0.4); rgba(ctx, WHITE, 0.7); ctx.fill()
    face(ctx, 0, 0.14 * r, 0.80 * r, T, mood, skin=ACID, ph=ph)
    ctx.restore()

# ---- la brosse à dents
def toothbrush(ctx, x0, y0, x1, y1, w, T, paste=0.0):
    """Brosse du bout du manche (x0, y0) jusqu'à la tête (x1, y1) ; poils du côté « gauche » du sens de la brosse."""
    L = math.hypot(x1 - x0, y1 - y0); an = math.atan2(y1 - y0, x1 - x0)
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(an)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    g = cairo.LinearGradient(0, -w / 2, 0, w / 2); g.add_color_stop_rgb(0, 0.78, 0.60, 1.0); g.add_color_stop_rgb(0.5, *PURPLE); g.add_color_stop_rgb(1, 0.35, 0.18, 0.75)
    hx0, hx1 = L * 0.76, L * 1.0
    for wd, src in ((8 * U, None), (0, g)):
        ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(L * 0.70, 0); ctx.set_line_width(w + wd)
        if src is None: rgba(ctx, LINE, 1)
        else: ctx.set_source(src)
        ctx.stroke()
        ctx.new_path(); ctx.move_to(L * 0.66, 0); ctx.line_to(L * 0.80, 0); ctx.set_line_width(0.55 * w + wd)
        if src is None: rgba(ctx, LINE, 1)
        else: ctx.set_source(src)
        ctx.stroke()
    ctx.new_path(); rrect(ctx, hx0, -0.32 * w, hx1 - hx0, 0.64 * w, 0.30 * w); ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(L * 0.06, -0.22 * w); ctx.line_to(L * 0.55, -0.22 * w); ctx.set_line_width(0.16 * w); rgba(ctx, WHITE, 0.55); ctx.stroke()
    for i in range(7):   # touffes de poils
        bx = lerp(hx0 + 0.03 * L, hx1 - 0.03 * L, i / 6)
        ctx.new_path(); rrect(ctx, bx - 0.017 * L, -0.30 * w - 0.95 * w, 0.034 * L, 0.98 * w, 0.015 * L)
        rgba(ctx, WHITE if i % 2 else (0.55, 0.88, 1.0), 1); ctx.fill_preserve(); ctx.set_line_width(4 * U); rgba(ctx, LINE, 0.9); ctx.stroke()
    if paste > 0:   # noisette de pâte rayée sur les poils
        cxp, cyp = (hx0 + hx1) / 2, -1.55 * w
        ctx.new_path(); ell(ctx, cxp, cyp, (hx1 - hx0) * 0.52 * paste, 0.42 * w * paste); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()
        for k_, col in ((-0.4, CYAN), (0.35, CORAL)):
            ctx.new_path(); ell(ctx, cxp + k_ * (hx1 - hx0) * 0.25 * paste, cyp, (hx1 - hx0) * 0.08 * paste, 0.30 * w * paste); rgba(ctx, col, 1); ctx.fill()
    ctx.restore()

# ---- la petite : vient de se brosser les dents, boit son jus… et grimace
def stink(ctx, x, y, h, T, a=1.0, col=SICK):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(3):
        ph = (T * 1.2 + i / 3) % 1
        x0 = x + (i - 1) * 0.28 * h; y0 = y - ph * h * 0.5
        ctx.new_path(); ctx.move_to(x0, y0)
        for j in range(1, 13): ctx.line_to(x0 + 0.08 * h * math.sin(j * 0.9 + T * 6 + i), y0 - j * h / 12)
        ctx.set_line_width(0.075 * h); rgba(ctx, LINE, a * (1 - ph) * 0.9); ctx.stroke_preserve()
        ctx.set_line_width(0.045 * h); rgba(ctx, col, a * (1 - ph)); ctx.stroke()

def kid(ctx, x, y, s, T, expr="gross", pose="hold", foam=1.0, sick=0.0, gmood=None, look=(0, 0)):
    person(ctx, x, y, s, T, 1, expr, arms=pose, look=look, bottom=H)
    my = y + 0.58 * s
    if sick > 0:   # teint verdâtre (nausée) sur le bas du visage
        ctx.save(); ctx.new_path(); ell(ctx, x, y, s, 0.94 * s); ctx.clip()
        g = cairo.LinearGradient(0, y + 0.22 * s, 0, y + 0.95 * s); g.add_color_stop_rgba(0, SICK[0], SICK[1], SICK[2], 0.0); g.add_color_stop_rgba(1, SICK[0], SICK[1], SICK[2], 0.55 * sick)
        ctx.rectangle(x - s, y + 0.22 * s, 2 * s, 0.8 * s); ctx.set_source(g); ctx.fill(); ctx.restore()
    if pose == "hold":
        if foam > 0:   # mousse aux coins des lèvres et sur le menton
            foam_cluster(ctx, x - 0.26 * s, my + 0.02 * s, 0.07 * s, 0.05 * s, 0.065 * s, T, 6, 1.0, 2, foam)
            foam_cluster(ctx, x + 0.27 * s, my, 0.07 * s, 0.05 * s, 0.06 * s, T, 6, 1.0, 9, foam)
            foam_cluster(ctx, x + 0.04 * s, my + 0.27 * s, 0.10 * s, 0.04 * s, 0.05 * s, T, 6, 1.0, 17, foam)
        hx, hy = HANDS[-1]
        toothbrush(ctx, hx + 0.08 * s, hy + 0.32 * s, hx - 0.28 * s, hy - 1.05 * s, 0.13 * s, T)
        hand(ctx, hx, hy, 0.19 * s)
        gx, gy = HANDS[1]
        oj_glass(ctx, gx + 0.02 * s, gy - 0.22 * s, 0.50 * s, T, gmood, level=0.60)
        hand(ctx, gx, gy, 0.19 * s)
    elif pose == "brush":
        hx, hy = HANDS[-1]
        j = 0.10 * s * math.sin(T * 24)
        toothbrush(ctx, hx - 0.17 * s, hy + 0.24 * s, x + 0.10 * s + j, my + 0.02 * s, 0.12 * s, T)
        hand(ctx, hx, hy, 0.19 * s)
        foam_cluster(ctx, x, my + 0.03 * s, 0.30 * s, 0.11 * s, 0.09 * s, T, 16, 1.0, 5, foam)

# ---- dans la bouche : la langue et ses papilles (schéma simplifié)
TGA = 0.40
_rt = _rnd.Random(9)
PAPS = [(_rt.uniform(0.02, 0.98), _rt.uniform(0.0, 1.0)) for _ in range(90)]
def mouth_bg(ctx, T):
    g = cairo.RadialGradient(W * 0.46, H * 0.30, 10, W * 0.46, H * 0.40, H * 0.75)
    g.add_color_stop_rgb(0, 0.66, 0.12, 0.24); g.add_color_stop_rgb(0.45, 0.42, 0.04, 0.13); g.add_color_stop_rgb(1, 0.16, 0.0, 0.05)
    ctx.set_source(g); ctx.paint()
    for i in range(4):   # stries du palais
        ctx.new_path(); ctx.arc(W * 0.46, -H * 0.05, H * (0.20 + 0.045 * i), 0.25 * math.pi, 0.75 * math.pi); ctx.set_line_width(14 * U); rgba(ctx, (0.90, 0.34, 0.44), 0.35); ctx.stroke()
    ctx.rectangle(0, 0, W, H * 0.035); rgba(ctx, (0.95, 0.45, 0.55), 1); ctx.fill()
    for i in range(-5, 6):   # dents du haut
        tx = W * 0.46 + i * W * 0.125; th = H * (0.088 - 0.004 * abs(i))
        ctx.new_path(); rrect(ctx, tx - W * 0.056, -W * 0.05, W * 0.112, th + W * 0.05, W * 0.045)
        gt = cairo.LinearGradient(0, 0, 0, th); gt.add_color_stop_rgb(0, 1, 1, 1); gt.add_color_stop_rgb(1, 0.86, 0.89, 0.96)
        ctx.set_source(gt); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()

def tongue(ctx, T, apex=TGA):
    cy = (H * apex - 0.26 * H) / 0.75
    def tp():
        ctx.new_path(); ctx.move_to(-W * 0.06, H * 1.04); ctx.curve_to(-W * 0.10, cy, W * 1.02, cy, W * 1.0, H * 1.04); ctx.close_path()
    tp(); g = cairo.LinearGradient(0, H * apex, 0, H); g.add_color_stop_rgb(0, 1.0, 0.64, 0.72); g.add_color_stop_rgb(0.5, *TONGUE); g.add_color_stop_rgb(1, *TONGUE_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(14 * U); rgba(ctx, LINE, 0.9); ctx.stroke()
    ctx.save(); tp(); ctx.clip()
    ctx.new_path(); ctx.move_to(W * 0.47, H * (apex + 0.10)); ctx.curve_to(W * 0.46, H * (apex + 0.3), W * 0.48, H * 0.8, W * 0.47, H * 1.02); ctx.set_line_width(22 * U); rgba(ctx, TONGUE_D, 0.45); ctx.stroke()
    for (fx, fy) in PAPS: dot(ctx, W * fx, lerp(H * apex, H, fy), (5 + 9 * fy) * U, (1.0, 0.80, 0.84), 0.55)
    ctx.new_path(); ell(ctx, W * 0.30, H * (apex + 0.05), W * 0.16, H * 0.018, -0.12); rgba(ctx, WHITE, 0.25); ctx.fill()
    ctx.restore()

BUDS = [(0.28, 0.48, "sweet"), (0.50, 0.46, "bitter"), (0.71, 0.49, "sweet"),
        (0.16, 0.61, "bitter"), (0.40, 0.60, "sweet"), (0.64, 0.61, "bitter"),
        (0.20, 0.80, "sweet"), (0.48, 0.81, "bitter"), (0.76, 0.80, "sweet")]
def bud_r(fy): return W * (0.058 + 0.075 * (fy - 0.46) / 0.35)

def bud(ctx, x, y, r, T, kind="sweet", state="happy", ph=0.0, foam=1.0):
    """Papille gustative : rose = sucré, verte = amer. state : happy | sing | muted | loud | calm | confused."""
    c0, c1 = (SWEETC, SWEETC_D) if kind == "sweet" else (BITC, BITC_D)
    if state == "muted": c0, c1 = mix(c0, (0.72, 0.72, 0.82), 0.6), mix(c1, (0.46, 0.46, 0.56), 0.6)
    if state == "loud": r *= 1.20 + 0.05 * math.sin(T * 22 + ph)
    hop = r * 0.12 * abs(math.sin(T * 5.5 + ph)) if state in ("sing", "happy") else 0.0
    jx = r * 0.05 * math.sin(T * 40 + ph) if state == "loud" else 0.0
    ctx.new_path(); ell(ctx, x, y + 0.78 * r, 0.92 * r, 0.26 * r); rgba(ctx, TONGUE_D, 0.85); ctx.fill()
    bx, by = x + jx, y - hop
    ctx.new_path(); ell(ctx, bx, by, r, 0.95 * r)
    g = cairo.RadialGradient(bx - 0.35 * r, by - 0.40 * r, 0.05 * r, bx, by, r * 1.05); g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.45)); g.add_color_stop_rgb(0.6, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.07 * r); rgba(ctx, LINE, 1); ctx.stroke()
    mood = {"happy": "happy", "sing": "sing", "muted": "sleep", "loud": "shout", "calm": "innocent", "confused": "shock"}[state]
    face(ctx, bx, by - 0.05 * r, 0.85 * r, T, mood, skin=c0, ph=ph)
    if state == "loud": motion_lines(ctx, bx, by, r * 1.05, T + ph, 0.8, WHITE, 8)
    if state == "muted": foam_cluster(ctx, bx, by - 0.72 * r, 0.62 * r, 0.20 * r, 0.30 * r, T, 7, 1.0, int(ph * 5), foam)
    if state == "sing": draw_emoji(ctx, "notes", bx + 0.85 * r, by - 0.95 * r + 0.15 * r * math.sin(T * 4 + ph), 0.75 * r)

ACIDS = [(0.37, 0.52), (0.60, 0.53), (0.28, 0.70), (0.53, 0.71), (0.70, 0.70), (0.34, 0.91), (0.63, 0.92)]
def tongue_scene(ctx, T, sweet="happy", bitter="calm", mute_t=None, acid_t=None, q=False):
    mouth_bg(ctx, T); tongue(ctx, T)
    _TAG[0] = SIMPL
    for i, (fx, fy, kind) in enumerate(BUDS):
        st, fg = (sweet if kind == "sweet" else bitter), 1.0
        if kind == "sweet" and mute_t is not None:
            tm = mute_t + 0.07 * i
            if T >= tm: st, fg = "muted", pk(T, tm, 0.30)
        bud(ctx, W * fx, H * fy, bud_r(fy), T, kind, st, ph=i * 0.9, foam=fg)
        if st == "muted" and fy > 0.7: emo_pop(ctx, "mute", W * fx + 0.85 * bud_r(fy), H * fy - 0.85 * bud_r(fy), 0.75 * bud_r(fy), T, (mute_t or 0) + 0.07 * i + 0.25)
        if st == "loud" and fy > 0.7: draw_emoji(ctx, "loud", W * fx + 1.15 * bud_r(fy), H * fy - 1.05 * bud_r(fy), 0.80 * bud_r(fy))
        if q: poster_text(ctx, "?", W * fx + 0.75 * bud_r(fy), H * fy - 1.05 * bud_r(fy) + 6 * U * math.sin(T * 5 + i), 1.1 * bud_r(fy), YEL)
    if acid_t is not None:   # gouttes d'acide citrique qui tombent sur la langue
        for j, (fx, fy) in enumerate(ACIDS):
            t0 = acid_t + 0.10 * j; u = clamp((T - t0) / 0.45)
            if T < t0: continue
            r = W * (0.032 + 0.030 * (fy - 0.5) / 0.4)
            yy = lerp(-H * 0.06, H * fy, u * u)
            sq = 1.0 + (0.18 * math.exp(-(T - t0 - 0.45) * 9) if u >= 1 else 0.0)
            ctx.save(); ctx.translate(W * fx, yy); ctx.scale(sq, 1 / sq); acid_drop(ctx, 0, 0, r, T, "happy", 0.15 * math.sin(T * 3 + j), ph=j); ctx.restore()

# ---- jauges « moins sucré / plus amer »
def big_arrow(ctx, x, y, s, d, col, T, a=1.0):
    """Grosse flèche (d = +1 vers le haut, -1 vers le bas) qui rebondit."""
    if a <= 0: return
    yy = y - d * 0.10 * s * math.sin(T * 8)
    ctx.save(); ctx.translate(x, yy); ctx.scale(1, d)
    ctx.new_path(); ctx.move_to(0, -1.0 * s); ctx.line_to(0.62 * s, -0.20 * s); ctx.line_to(0.24 * s, -0.20 * s); ctx.line_to(0.24 * s, 0.85 * s)
    ctx.line_to(-0.24 * s, 0.85 * s); ctx.line_to(-0.24 * s, -0.20 * s); ctx.line_to(-0.62 * s, -0.20 * s); ctx.close_path()
    ctx.restore()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(14 * U); rgba(ctx, LINE, a); ctx.stroke_preserve(); rgba(ctx, col, a); ctx.fill()

def meter(ctx, x, y, w, h, val, c0, c1, T):
    ctx.new_path(); rrect(ctx, x - w / 2 - 12 * U, y - h / 2 - 12 * U, w + 24 * U, h + 24 * U, w * 0.32); rgba(ctx, LINE, 1); ctx.fill()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.26); rgba(ctx, (0.95, 0.96, 1.0), 1); ctx.fill()
    fh = h * clamp(val)
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.26); ctx.clip()
    g = cairo.LinearGradient(0, y + h / 2 - fh, 0, y + h / 2); g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.3)); g.add_color_stop_rgb(1, *c1)
    ctx.new_path(); ctx.move_to(x - w, y + h / 2 + 5)
    for i in range(9): ctx.line_to(x - w / 2 + i * w / 8, y + h / 2 - fh + 0.04 * w * math.sin(T * 6 + i))
    ctx.line_to(x + w, y + h / 2 + 5); ctx.close_path(); ctx.set_source(g); ctx.fill()
    for i in range(1, 5): ctx.rectangle(x - w / 2, y - h / 2 + h * i / 5 - 3 * U, w * 0.28, 6 * U); rgba(ctx, LINE, 0.30); ctx.fill()
    ctx.new_path(); ell(ctx, x - w * 0.26, y, w * 0.08, h * 0.38); rgba(ctx, WHITE, 0.45); ctx.fill()
    ctx.restore()

# ---- le shampoing (sans marque)
def shampoo(ctx, x, y, s, T):
    """Flacon de shampoing ; (x, y) = centre du corps, s = demi-hauteur du corps."""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); lw = 0.03 * s
    def st(col): rgba(ctx, col, 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - 0.07 * s, y - 1.30 * s, 0.14 * s, 0.32 * s, 0.03 * s); st(WHITE)
    ctx.new_path(); rrect(ctx, x - 0.12 * s, y - 1.42 * s, 0.56 * s, 0.14 * s, 0.05 * s); st(WHITE)
    ctx.new_path(); rrect(ctx, x - 0.24 * s, y - 1.06 * s, 0.48 * s, 0.16 * s, 0.04 * s); st((0.92, 0.94, 1.0))
    ctx.new_path(); rrect(ctx, x - 0.58 * s, y - 0.94 * s, 1.16 * s, 1.94 * s, 0.38 * s)
    g = cairo.LinearGradient(x - 0.58 * s, 0, x + 0.58 * s, 0); g.add_color_stop_rgb(0, 0.42, 0.22, 0.88); g.add_color_stop_rgb(0.45, 0.82, 0.62, 1.0); g.add_color_stop_rgb(1, 0.38, 0.18, 0.82)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - 0.40 * s, y - 0.34 * s, 0.80 * s, 0.86 * s, 0.12 * s); rgba(ctx, WHITE, 0.95); ctx.fill_preserve(); ctx.set_line_width(lw * 0.7); rgba(ctx, LINE, 0.5); ctx.stroke()
    for (dx, dy, rr) in ((-0.14, 0.02, 0.16), (0.14, -0.08, 0.11), (0.10, 0.22, 0.12)): bubble(ctx, x + dx * s, y + dy * s + 0.02 * s * math.sin(T * 3 + dx * 9), rr * s)
    ctx.new_path(); ell(ctx, x - 0.42 * s, y - 0.20 * s, 0.05 * s, 0.50 * s); rgba(ctx, WHITE, 0.45); ctx.fill()

# ================================================================ les plans (un nouveau plan toutes les ~1 à 2 s)
KX, KY, KS = W * 0.46, H * 0.44, W * 0.28          # image 1 : la petite, jus d'orange + mousse de dentifrice, grimace
def sh_open(ctx, T, lt, k):
    pbg(ctx, T, "sky", 0.46, 0.42, rays=True)
    ctx.save(); zoom(ctx, KX, KY, lerp(1.0, 1.05, ease(k)))
    kid(ctx, KX, KY, KS, T, "gross", "hold", 1.0, 1.0)
    ctx.restore()

def sh_innocent(ctx, T, lt, k):        # « It's not the juice. »
    pbg(ctx, T, "lav", 0.46, 0.46, rays=True)
    gx, gy, gs = W * 0.46, H * 0.50, W * 0.32
    ctx.save(); zoom(ctx, gx, gy, lerp(1.0, 1.06, ease(k)))
    glow(ctx, gx, gy, W * 0.55, YEL, 0.35)
    oj_glass(ctx, gx, gy, gs, T, "innocent", level=0.82, straw=False, look=(0, -0.6))
    halo(ctx, gx, gy - gs * 1.20, W * 0.14, T)
    sparkles(ctx, gx, gy, W * 0.38, H * 0.18, T, 6, 0.9)
    ctx.restore()

def sh_tube(ctx, T, lt, k):            # « Your toothpaste… »
    pbg(ctx, T, "coral", 0.46, 0.44, rays=True)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.47, lerp(1.0, 1.07, ease(k)))
    glow(ctx, W * 0.46, H * 0.47, W * 0.55, WHITE, 0.30)
    tube_char(ctx, W * 0.46, H * 0.47, W * 0.30, T, "sly", rot=0.06 * math.sin(T * 3))
    ctx.restore()

def sh_trick(ctx, T, lt, k):           # « …tricks your tongue. »
    ctx.save(); zoom(ctx, W * 0.46, H * 0.60, lerp(1.0, 1.05, ease(k)))
    tongue_scene(ctx, T, "confused", "confused", q=True)
    ctx.restore()
    tube_char(ctx, W * 0.93, H * 0.36 + 0.02 * H * math.sin(T * 3), W * 0.17, T, "sly", rot=-0.55, look=(-0.8, 0.3))

HOW_B = (W * 0.02, H * 0.630, W * 0.54, H * 0.615)
def sh_how(ctx, T, lt, k):             # « Here's how. » : la pâte sur la brosse
    pbg(ctx, T, "sun", 0.46, 0.44, rays=True)
    sq = pk(T, A(15) + 0.05, 0.55)
    toothbrush(ctx, *HOW_B, W * 0.055, T, paste=clamp((sq - 0.6) / 0.4))
    tube_char(ctx, W * 0.46, H * 0.38, W * 0.26, T, "sly", squeeze=sq, look=(0, 0.8))

BRX, BRY, BRS = W * 0.46, H * 0.43, W * 0.30
def sh_brush(ctx, T, lt, k):           # « Many toothpastes foam… »
    pbg(ctx, T, "mint", 0.46, 0.42, rays=True)
    kid(ctx, BRX, BRY, BRS, T, "happy", "brush", 0.35 + 0.65 * pk(T, A(17), 1.2))
    float_bubbles(ctx, BRX, BRY + 0.6 * BRS, W * 0.38, H * 0.40, T, 12, 0.95, 30)

BX_, BY_, BR_ = W * 0.46, H * 0.46, W * 0.29
SLS_T = A(23) + 0.15
def sh_morph(ctx, T, lt, k):           # « …a detergent called S-L-S. » : la mousse devient un personnage
    pbg(ctx, T, "sun", 0.46, 0.44, rays=True)
    kk = pk(T, SLS_T, 0.35)
    if kk < 1: foam_cluster(ctx, BX_, BY_, BR_ * 0.9, BR_ * 0.55, BR_ * 0.36, T, 16, 1 - kk)
    if kk > 0:
        sc_ = 0.3 + 0.7 * kk + 0.15 * math.sin(math.pi * kk)
        ctx.save(); zoom(ctx, BX_, BY_, sc_); sls_buddy(ctx, BX_, BY_, BR_, T, "sly", label=T > A(25) - 0.05, a=clamp(kk * 2)); ctx.restore()
    float_bubbles(ctx, W * 0.46, H * 0.80, W * 0.40, H * 0.60, T, 10, 0.9, 26)

def sh_jump(ctx, T, lt, k):            # S-L-S… il saute, ravi
    pbg(ctx, T, "lav", 0.46, 0.44, rays=True)
    for (fx, fy, fr, ph) in ((0.17, 0.62, 0.075, 1.0), (0.78, 0.64, 0.08, 2.1), (0.80, 0.31, 0.06, 3.3), (0.15, 0.32, 0.055, 0.4)):
        sls_buddy(ctx, W * fx, H * fy - abs(math.sin(T * 6 + ph)) * H * 0.02, W * fr, T + ph, "happy", label=False)
    hop = abs(math.sin(lt * 6.5)) * H * 0.035
    sls_buddy(ctx, W * 0.46, H * 0.47 - hop, W * 0.25, T, "sly", look=(0.5, 0.9))

MUTE_T = A(27) + 0.35
def sh_sweet(ctx, T, lt, k):           # « It mutes your sweet taste. »
    tongue_scene(ctx, T, "sing", "calm", mute_t=MUTE_T)
    if T < MUTE_T + 0.35:
        u = clamp((T - A(26)) / (MUTE_T - A(26)))
        sp = pk(T, MUTE_T, 0.30)
        sls_buddy(ctx, W * 0.46, lerp(H * 0.25, H * 0.44, u * u), W * 0.15 * (1 + 1.0 * sp), T, "sly", look=(0, 0.9), label=False, a=1 - sp)
        if sp > 0: float_bubbles(ctx, W * 0.46, H * 0.62, W * 0.40, H * 0.30, T, 10, 1 - sp, 30, 1.2)

def sh_acid(ctx, T, lt, k):            # « And it makes citric acid… »
    tongue_scene(ctx, T, "muted", "calm", mute_t=-10, acid_t=A(31) + 0.05)
def sh_bitter(ctx, T, lt, k):          # « …taste more bitter. »
    ctx.save(); zoom(ctx, W * 0.46, H * 0.62, lerp(1.0, 1.05, ease(k)))
    tongue_scene(ctx, T, "muted", "loud", mute_t=-10, acid_t=-10)
    ctx.restore()

GX2, GY2, GS2 = W * 0.46, H * 0.50, W * 0.31
def sh_ojacid(ctx, T, lt, k):          # « Orange juice is full of citric acid. »
    pbg(ctx, T, "sky", 0.46, 0.46, rays=True)
    glow(ctx, GX2, GY2, W * 0.55, YEL, 0.30)
    oj_glass(ctx, GX2, GY2, GS2, T, None, level=0.85, acid=pk(T, A(43) - 0.2, 0.4))
    emo_pop(ctx, "lemon", W * 0.16, H * 0.36, 150 * U, T, A(44))
    emo_pop(ctx, "lemon", W * 0.78, H * 0.62, 130 * U, T, A(44) + 0.2)

def sh_meters(ctx, T, lt, k):          # « Less sweet, more bitter. »
    pbg(ctx, T, "peach", 0.46, 0.44, rays=True)
    w_, h_, y_ = W * 0.15, H * 0.30, H * 0.44
    for (mx, c0, c1, kind, st, v0, v1, ta, d) in ((W * 0.22, SWEETC, SWEETC_D, "sweet", "muted", 0.85, 0.16, A(46), -1),
                                                  (W * 0.60, BITC, BITC_D, "bitter", "loud", 0.28, 0.96, A(48), 1)):
        kk = pk(T, ta + 0.05, 0.8)
        meter(ctx, mx, y_, w_, h_, lerp(v0, v1, kk), c0, c1, T)
        bud(ctx, mx, y_ + h_ / 2 + W * 0.11, W * 0.075, T, kind, st if T >= ta else "calm", ph=mx, foam=1.0)
        big_arrow(ctx, mx + w_ * 1.15, y_, W * 0.10, d, c0, T, pk(T, ta + 0.15, 0.25))

def sh_bleh(ctx, T, lt, k):            # « Bleh! »
    pbg(ctx, T, "lime", 0.46, 0.42, rays=True)
    sh_ = 0.012 * W * math.sin(T * 38) * (1 - pk(T, A(50) + 0.5, 0.3))
    ctx.save(); ctx.translate(sh_, 0); zoom(ctx, KX, KY + 0.4 * KS, 1.22)
    kid(ctx, KX, KY, KS, T, "gross", "hold", 1.0, 1.0)
    ctx.restore()

def sh_fun(ctx, T, lt, k):             # « Fun fact: »
    pbg(ctx, T, "sun", 0.46, 0.44, rays=True)
    sls_buddy(ctx, W * 0.46, H * 0.50, W * 0.26, T, "happy", look=(0, -0.5))
    emo_pop(ctx, "bulb", W * 0.46, H * 0.30, 190 * U, T, A(51) + 0.1)
    sparkles(ctx, W * 0.46, H * 0.42, W * 0.40, H * 0.12, T, 6, 0.9)

SHX, SHY, SHS = W * 0.44, H * 0.50, W * 0.30
def sh_shampoo(ctx, T, lt, k):         # « S-L-S also makes many shampoos foam. »
    pbg(ctx, T, "pink", 0.46, 0.44, rays=True)
    shampoo(ctx, SHX, SHY, SHS, T)
    u = pk(T, A(53) + 0.10, 0.65)
    bx = lerp(W * 0.80, SHX + 0.32 * SHS, u); by = lerp(H * 0.28, SHY - 1.45 * SHS, u) - math.sin(math.pi * u) * H * 0.06
    sls_buddy(ctx, bx, by, W * lerp(0.15, 0.07, u), T, "happy", label=False, a=1 - pk(T, A(53) + 0.70, 0.15))
    fo = pk(T, A(53) + 0.70, 0.5)
    foam_cluster(ctx, SHX + 0.40 * SHS, SHY - 1.50 * SHS, 0.35 * SHS * fo, 0.16 * SHS * fo, 0.14 * SHS, T, 12, 1.0, 11, fo)
    float_bubbles(ctx, SHX + 0.3 * SHS, SHY - 1.4 * SHS, W * 0.30, H * 0.20, T, 8, fo, 24)

HRX, HRY, HRS = W * 0.46, H * 0.48, W * 0.22
def sh_hair(ctx, T, lt, k):            # la mousse du shampoing sur la tête
    pbg(ctx, T, "cyan", 0.46, 0.42, rays=True)
    person(ctx, HRX, HRY, HRS, T, 2, "joy", yawn={"m": 0.0, "e": 0.0, "tear": 0.0, "arm": 0.72 + 0.04 * math.sin(T * 14)}, bottom=H)
    foam_cluster(ctx, HRX, HRY - 0.92 * HRS, 1.05 * HRS, 0.42 * HRS, 0.30 * HRS, T, 24, 1.0, 30, 0.6 + 0.4 * pk(T, A(55), 0.6))
    float_bubbles(ctx, HRX, HRY - 0.9 * HRS, W * 0.38, H * 0.25, T, 12, 0.95, 28)

def sh_lesson(ctx, T, lt, k):          # « It's the foam, not the juice. »
    pbg(ctx, T, "mint", 0.46, 0.45, rays=True)
    glow(ctx, W * 0.25, H * 0.47, W * 0.36, YEL, 0.45)
    sls_buddy(ctx, W * 0.25, H * 0.48, W * 0.20, T, "busted")
    emo_pop(ctx, "check", W * 0.25, H * 0.30, 150 * U, T, A(59) + 0.15)
    oj_glass(ctx, W * 0.69, H * 0.50, W * 0.23, T, "innocent", level=0.80, straw=False, look=(0, -0.6))
    halo(ctx, W * 0.69, H * 0.50 - W * 0.23 * 1.22, W * 0.10, T)
    emo_pop(ctx, "cross", W * 0.69, H * 0.275, 140 * U, T, A(62))

SHOTS = [
    (0.0, sh_open),
    (A(4), _focus(sh_open, (1.45, 1.55), (KX, KY + 0.40 * KS), (0.46, 0.47))),
    (A(6), sh_innocent),
    (A(10), sh_tube),
    (A(12), sh_trick),
    (A(15), sh_how),
    (A(17), sh_brush),
    (A(20), _focus(sh_brush, (1.85, 1.95), (BRX, BRY + 0.58 * BRS), (0.46, 0.47))),
    (A(23), sh_morph),
    (A(25) + 0.10, _focus(sh_morph, (1.22, 1.30), (BX_, BY_ + 0.10 * BR_), (0.46, 0.48))),
    (A(25) + 0.85, sh_jump),
    (A(26), sh_sweet),
    (MUTE_T, _zoomed(sh_sweet, (1.10, 1.16), 0.46, 0.70)),
    (MUTE_T + 0.85, _focus(sh_sweet, (1.75, 1.85), (W * 0.20, H * 0.78), (0.42, 0.52))),
    (A(31), sh_acid),
    (A(36), sh_bitter),
    (A(38), _focus(sh_bitter, (1.70, 1.80), (W * 0.48, H * 0.78), (0.46, 0.50))),
    (A(39), sh_ojacid),
    (A(43), _focus(sh_ojacid, (1.55, 1.65), (GX2, GY2 + 0.25 * GS2), (0.46, 0.50))),
    (A(46), sh_meters),
    (A(48), _zoomed(sh_meters, (1.07, 1.11), 0.62, 0.45)),
    (A(50), sh_bleh),
    (A(51), sh_fun),
    (A(53), sh_shampoo),
    (A(55), sh_hair),
    (A(58), _focus(sh_hair, (1.45, 1.55), (HRX, HRY - 0.6 * HRS), (0.46, 0.45))),
    (A(59), sh_lesson),
    (A(62), _focus(sh_lesson, (1.25, 1.31), (W * 0.62, H * 0.46), (0.52, 0.53))),
    (A(65), sh_open),
    (A(70), _focus(sh_open, (1.40, 1.50), (KX, KY + 0.40 * KS), (0.46, 0.47))),
    (A(73) + 0.15, sh_open),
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
    def ttl(s, y, size, col, a, b, emoji=None, halo=False): title(ctx, s, y, size, col, show(a, b), emoji, halo=halo)
    ttl("OJ + TOOTHPASTE", Y1, 190, YEL, -1, A(6))                  # image 1 : 3 mots
    ttl("= YUCK", Y2, 230, WHITE, -1, A(6), "nausea")
    ttl("NOT THE JUICE", Y1, 205, YEL, A(6), A(10), "orange")
    ttl("IT'S YOUR", Y1, 215, WHITE, A(10), A(12))
    ttl("TOOTHPASTE", Y2, 210, YEL, A(10), A(12), "brush")
    ttl("IT TRICKS", Y1, 220, WHITE, A(12), A(15))
    ttl("YOUR TONGUE", Y2, 205, PINK, A(12), A(15), "tongue")
    ttl("HERE'S HOW", Y1, 225, YEL, A(15), A(17), "eyes")
    ttl("THE FOAM", Y1, 240, WHITE, A(17), A(23), "bubbles")
    ttl("A DETERGENT", Y1, 215, CYAN, A(23), A(26))
    ttl("S.L.S.", Y2, 250, YEL, A(25), A(26))
    k_ = show(A(25) + 0.15, A(26))
    if k_ > 0: text(ctx, "sodium lauryl sulfate", W * 0.46, H * 0.268, 52 * U, WHITE, k_)
    ttl("SWEET TASTE", Y1, 215, PINK, A(26), A(31), "candy")
    ttl("MUTED", Y2, 230, WHITE, MUTE_T - 0.05, A(31), "mute")
    ttl("CITRIC ACID", Y1, 215, YEL, A(31), A(36), "lemon")
    ttl("MORE BITTER", Y1, 215, GREEN, A(36), A(39), "confounded")
    ttl("ORANGE JUICE", Y1, 200, ORANGE, A(39), A(46), "orange")
    ttl("FULL OF ACID", Y2, 200, YEL, A(43), A(46), "lemon")
    ttl("LESS SWEET", Y1, 215, PINK, A(46), A(50))
    ttl("MORE BITTER", Y2, 215, GREEN, A(48), A(50))
    ttl("BLEH!", Y1, 290, GREEN, A(50), A(51), "vomit")
    ttl("FUN FACT", Y1, 240, YEL, A(51), A(53), "bulb")
    ttl("SLS IS ALSO IN", Y1, 185, WHITE, A(53), A(59))
    ttl("SHAMPOO", Y2, 230, CYAN, A(57) - 0.1, A(59), "lotion")
    # l'enseignement, en grand, jusqu'à la fin
    ttl("IT'S THE FOAM,", Y1, 200, YEL, A(59), 1e9, "bubbles")
    ttl("NOT THE JUICE", Y2, 200, WHITE, A(62), 1e9, "orange")
    kp = pk(T, A(65) + 0.10, 0.25) * e
    if kp > 0:
        sc_ = 0.6 + 0.4 * ease(clamp((T - A(65) - 0.1) / 0.25)) + 0.10 * math.sin(math.pi * clamp((T - A(65) - 0.1) / 0.35))
        x, y = W * 0.46, H * 0.285
        ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_); ctx.translate(-x, -y)
        pill(ctx, "SEND TO A JUICE LOVER", x, y, WHITE, 50, kp, emoji="send")
        ctx.restore()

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
SCENES = {sc: _mk(sc) for sc in ("hook", "foam", "sweet", "bitter", "yuck", "bonus", "lesson")}
SHORT_SCENES = ["hook", "foam", "sweet", "bitter", "yuck", "bonus", "lesson"]

def cover(ctx):
    """Affiche = titre = accroche : « TOOTHPASTE RUINS OJ 🤢 » ; la petite qui grimace (jus + mousse). Essentiel entre 14 % et 86 % de H."""
    T = 0.4
    pbg(ctx, T, "sky", 0.46, 0.52, rays=True)
    kid(ctx, W * 0.47, H * 0.52, W * 0.27, T, "gross", "hold", 1.0, 1.0)
    scrim(ctx, 0.33, 0.55)
    poster_text(ctx, "TOOTHPASTE", W * 0.5, H * 0.185, 215 * U, YEL, W * 0.90)
    size = 205 * U; font(ctx, size); tw = min(ctx.text_extents("RUINS OJ").width, W * 0.70)
    poster_text(ctx, "RUINS OJ", W * 0.5 - 85 * U, H * 0.268, size, WHITE, W * 0.70)
    draw_emoji(ctx, "nausea", W * 0.5 - 85 * U + tw / 2 + 110 * U, H * 0.268, 175 * U)
    pill(ctx, "HERE'S WHY", W * 0.5, H * 0.815, WHITE, 64, 1.0, emoji="eyes")

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("slurp", 0.0, 0.22)
for i_ in (6, 10, 12, 23, 26, 31, 39, 46, 51, 53, 59, 65): _s("whoosh", A(i_) - 0.08, 0.35)
_s("ping", A(15) + 0.35, 0.35)
_f("brushing", A(17), 0.80)
_f("foam", A(17) + 0.30, 0.45)
_f("foam", SLS_T - 0.10, 0.45); _s("ping", SLS_T + 0.15, 0.45)
_f("mute", MUTE_T, 0.35)
for j_ in (0, 2, 4, 6): _s("tick", A(31) + 0.05 + 0.10 * j_ + 0.45, 0.45)
_s("hit", A(36), 0.50)
_s("ding", A(48) + 0.2, 0.35)
_f("yuck_b", A(50) + 0.38, 0.40)
_s("shimmer", A(51), 0.55)
_f("foam", A(53) + 0.70, 0.45)
_s("ding", A(59) + 0.15, 0.50)
_s("hit", A(62), 0.35)
