exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 068 (Short seul, 9:16, ≈ 33 s) — « Cracking Knuckles Won't Cause Arthritis », en DESSINS MAISON.
# Décision de Nazik (2026-12-13) : pas d'images Runway cette fois (la version réaliste de l'ép. 067 n'a pas marché) ;
# personnages mignons aux grands yeux (repris des ép. 063–064), un plan nouveau toutes les ~1,2 s, fond de couleur différent à chaque plan.
# Voix Jessica (Runway eleven_v4) ; mots horodatés = build/words.json (faster-whisper, corrigés à la main) ; add_words.py les ajoute à timeline.json.
# Faits : D. Unger a craqué les doigts de sa main gauche (au moins 2 fois par jour) pendant plus de 60 ans, jamais la droite :
# aucune arthrose dans l'une ou l'autre (Arthritis & Rheumatism 1998 ; Ig Nobel 2009) ; études plus grandes : pas de lien
# (deWeber et al. 2011, 215 personnes ; Castellanos & Axelrod 1990, 300 personnes) ; le « pop » = formation d'une cavité de gaz
# dans le liquide synovial (IRM, Kawchuk et al. 2015) ; la même articulation ne recraque pas avant ≈ 20 min (Unsworth et al. 1971).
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
    elif style == "short":   # cheveux courts : petite mèche relevée sur le dessus
        ctx.new_path(); ctx.move_to(x - 0.20 * s, y - 0.86 * s); ctx.curve_to(x - 0.10 * s, y - 1.30 * s, x + 0.35 * s, y - 1.28 * s, x + 0.42 * s, y - 1.02 * s)
        ctx.curve_to(x + 0.25 * s, y - 1.08 * s, x + 0.10 * s, y - 0.98 * s, x + 0.05 * s, y - 0.84 * s); ctx.close_path(); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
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
        elif expr == "angry": a0, dy_ = -0.45, -0.12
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
    elif expr == "angry":
        ctx.new_path(); ctx.arc(x, my + 0.10 * s, 0.13 * s, 1.2 * math.pi, 1.8 * math.pi); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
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
    sk, skd, hr, sh, shd, st = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
                                3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "short"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short")}[who]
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

# ======================================================================== ép. 068 : couleurs propres
SKIN5, SKIN5_D, HAIR5 = (1.0, 0.80, 0.66), (0.92, 0.60, 0.50), (0.66, 0.26, 0.12)     # la maman (rousse, pull violet)
SHIRT5, SHIRT5_D = (0.74, 0.42, 1.0), (0.50, 0.22, 0.84)
HAIRW = (0.95, 0.96, 1.0)                                                          # le docteur (cheveux blancs, blouse)
OLD, OLD_D = (0.99, 0.80, 0.66), (0.88, 0.62, 0.50)
SHIRT7, SHIRT7_D = (1.0, 0.80, 0.22), (0.92, 0.56, 0.10)                           # le petit garçon d'autrefois
BONE, BONE_D = (1.0, 0.97, 0.88), (0.84, 0.76, 0.60)
FLUID, CAPS = (1.0, 0.80, 0.26), (1.0, 0.56, 0.66)
GLASS = (0.30, 0.22, 0.58)
PEOPLE = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
          3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "short"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short"),
          5: (SKIN5, SKIN5_D, HAIR5, SHIRT5, SHIRT5_D, "bun"), 6: (OLD, OLD_D, HAIRW, COAT, COAT_D, "short"),
          7: (SKIN3, SKIN3_D, HAIR3, SHIRT7, SHIRT7_D, "short")}
PAL.update({"gold": ((1.0, 0.95, 0.62), (0.95, 0.62, 0.12)), "teal": ((0.50, 0.95, 0.92), (0.05, 0.42, 0.55)),
            "night": ((0.22, 0.38, 0.80), (0.04, 0.08, 0.30)), "rose": ((1.0, 0.82, 0.90), (0.95, 0.36, 0.62))})

# ---------------------------------------------------------------- « POP! »
def pop_burst(ctx, x, y, r, k, col=YEL, word="POP!"):
    """Étoile « POP! » qui jaillit (k : 0 → 1)."""
    if k <= 0 or k >= 1: return
    sc_ = ease(clamp(k * 3.5)) * (1 + 0.18 * k); a = 1 - clamp((k - 0.65) / 0.35)
    star_path(ctx, x, y, r * sc_, 10, 0.64, -math.pi / 2 + 0.2)
    rgba(ctx, LINE, a); ctx.set_line_width(9 * U); ctx.stroke_preserve(); rgba(ctx, col, a); ctx.fill()
    if word: text(ctx, word, x, y + 2 * U, r * 0.50 * sc_, LINE, a)

def pops(ctx, pts, T, r, rate=2.6, dur=0.45, word="POP!", cols=(YEL, CYAN, PINK, GREEN)):
    """Un « POP! » après l'autre sur chaque point (une jointure qui craque toutes les 1/rate s)."""
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        ph = (T * rate - i) % n
        pop_burst(ctx, px, py, r, ph / (dur * rate), cols[i % len(cols)], word)

# ---------------------------------------------------------------- mains
def outline_fill(ctx, col, lw=8):
    rgba(ctx, LINE, 1); ctx.set_line_width(lw * U); ctx.stroke_preserve(); rgba(ctx, col, 1); ctx.fill()

def finger_hand(ctx, x, y, r, ang, skin=SKIN):
    """Poing avec l'index levé (qui fait « non non » quand ang oscille)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    rrect(ctx, -r * 0.30, -r * 2.15, r * 0.60, r * 1.75, r * 0.30); outline_fill(ctx, skin, 7)
    rrect(ctx, -r * 0.16, -r * 2.02, r * 0.32, r * 0.30, r * 0.12); rgba(ctx, WHITE, 0.55); ctx.fill()   # ongle
    ctx.restore()
    circle(ctx, x, y, r * 1.12, LINE, 1); circle(ctx, x, y, r, skin, 1)
    ctx.new_path(); ctx.arc(x - r * 0.15, y - r * 0.10, r * 0.55, 3.6, 4.6); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.45); ctx.stroke()

def thumb_hand(ctx, x, y, r, skin=SKIN):
    """Pouce levé."""
    rrect(ctx, x - r * 0.28, y - r * 1.85, r * 0.56, r * 1.35, r * 0.28); outline_fill(ctx, skin, 7)
    circle(ctx, x, y, r * 1.12, LINE, 1); circle(ctx, x, y, r, skin, 1)
    for j in range(3):
        ctx.new_path(); ctx.move_to(x + r * 0.15, y - r * 0.45 + j * r * 0.32); ctx.line_to(x + r * 0.75, y - r * 0.45 + j * r * 0.32)
        ctx.set_line_width(4 * U); rgba(ctx, LINE, 0.45); ctx.stroke()

def fist_ball(ctx, x, y, r, skin=SKIN):
    """Petit poing serré (4 jointures)."""
    circle(ctx, x, y, r * 1.12, LINE, 1); circle(ctx, x, y, r, skin, 1)
    for j in range(4):
        ctx.new_path(); ctx.arc(x - r * 0.62 + j * r * 0.42, y - r * 0.45, r * 0.21, math.pi, 2 * math.pi); ctx.set_line_width(4 * U); rgba(ctx, LINE, 0.55); ctx.stroke()
    return [(x - r * 0.62 + j * r * 0.42, y - r * 0.80) for j in range(4)]

def _finger(ctx, rx, ry, tx, ty, w, col, col_d, lw, detail=True):
    """Doigt vu de dos, de la racine (rx, ry) au bout arrondi (tx, ty) ; contour ouvert côté racine."""
    ang = math.atan2(ty - ry, tx - rx); L_ = math.hypot(tx - rx, ty - ry)
    ctx.save(); ctx.translate(rx, ry); ctx.rotate(ang)
    w0, w1 = w * 0.52, w * 0.47
    ctx.new_path(); ctx.move_to(0, -w0); ctx.line_to(L_ - w1, -w1)
    ctx.arc(L_ - w1, 0, w1, -math.pi / 2, math.pi / 2); ctx.line_to(0, w0)
    g = cairo.LinearGradient(0, -w0, 0, w0); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.30)); g.add_color_stop_rgb(0.5, *col); g.add_color_stop_rgb(1, *col_d)
    ctx.set_source(g); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.set_line_width(lw); ctx.stroke()
    rrect(ctx, w * 0.20, -w0 * 0.72, L_ * 0.42, w * 0.14, w * 0.07); rgba(ctx, WHITE, 0.40); ctx.fill()   # reflet
    if detail:
        for (px, rr, aa) in ((0.46, 0.34, 0.55), (0.73, 0.26, 0.38)):     # plis des articulations
            ctx.new_path(); ctx.arc(L_ * px - w * 0.10, 0, w * rr, -0.85, 0.85); ctx.set_line_width(lw * 0.45); rgba(ctx, LINE, aa); ctx.stroke()
            ctx.new_path(); ctx.arc(L_ * px + w * 0.02, 0, w * rr, -0.85, 0.85); ctx.set_line_width(lw * 0.45); rgba(ctx, LINE, aa); ctx.stroke()
    nx = L_ - w1 * 1.05                                                    # ongle
    rrect(ctx, nx - w * 0.42, -w * 0.29, w * 0.66, w * 0.58, w * 0.24); rgba(ctx, mix(col, (1.0, 0.78, 0.82), 0.6), 1); ctx.fill_preserve()
    rgba(ctx, LINE, 0.50); ctx.set_line_width(lw * 0.40); ctx.stroke()
    rrect(ctx, nx - w * 0.32, -w * 0.21, w * 0.28, w * 0.13, w * 0.065); rgba(ctx, WHITE, 0.8); ctx.fill()
    ctx.restore()

def woven(ctx, x, y, s, T, skin=SKIN, skin_d=SKIN_D, squeeze=0.0, thumbs_up=False, detail=True):
    """Deux mains aux doigts entrecroisés, vues de dos (on pousse les paumes vers l'avant pour faire craquer).
    Renvoie les 8 jointures (racines des doigts), en coordonnées écran."""
    sy = -1 if thumbs_up else 1
    p = 1 + 0.04 * squeeze
    def P(u, v): return (x + u * s * p, y + v * s * sy)
    lw = clamp(s * 0.022, 5 * U, 10 * U)
    colR, colR_d = mix(skin, skin_d, 0.20), mix(skin_d, LINE, 0.05)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    BACK = [((-0.04, -0.62),), ((0.02, -0.22), (0.02, 0.24), (-0.05, 0.60)), ((-0.10, 0.72), (-0.22, 0.78), (-0.34, 0.80)),
            ((-0.46, 0.84), (-0.54, 0.92), (-0.62, 1.06)), ((-0.92, 0.80),), ((-0.92, 0.36), (-0.84, -0.34), (-0.62, -0.62)),
            ((-0.46, -0.80), (-0.18, -0.80), (-0.04, -0.62))]
    for side, (c, cd) in ((1, (colR, colR_d)), (-1, (skin, skin_d))):      # dos des mains (droite puis gauche)
        ctx.new_path()
        for seg in BACK:
            pts = [P(-u if side == 1 else u, v) for (u, v) in seg]
            if len(pts) == 1 and seg is BACK[0]: ctx.move_to(*pts[0])
            elif len(pts) == 1: ctx.line_to(*pts[0])
            else: ctx.curve_to(*pts[0], *pts[1], *pts[2])
        ctx.close_path()
        x0, y0 = P(0.9 * side, -0.8); x1, y1 = P(0.2 * side, 1.0)
        g = cairo.LinearGradient(x0, y0, x1, y1); g.add_color_stop_rgb(0, *mix(c, WHITE, 0.30)); g.add_color_stop_rgb(0.65, *c); g.add_color_stop_rgb(1, *cd)
        ctx.set_source(g); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.set_line_width(lw); ctx.stroke()
        hx, hy = P(0.62 * side, -0.30)
        ctx.new_path(); ell(ctx, hx, hy, 0.16 * s, 0.08 * s, -0.9 * side * sy); rgba(ctx, WHITE, 0.32); ctx.fill()
    # pouces croisés
    _finger(ctx, *P(-0.26, 0.70), *P(0.30, 0.98), 0.23 * s, skin, skin_d, lw, detail)
    _finger(ctx, *P(0.26, 0.70), *P(-0.30, 0.98), 0.23 * s, colR, colR_d, lw, detail)
    # doigts : ceux de gauche se posent sur le dos de la main droite, et inversement (de haut en bas : auriculaire → index)
    F = [(-1, -0.595, 0.19, 0.56), (1, -0.425, 0.20, 0.58), (-1, -0.255, 0.215, 0.70), (1, -0.085, 0.215, 0.70),
         (-1, 0.085, 0.22, 0.76), (1, 0.255, 0.22, 0.76), (-1, 0.425, 0.215, 0.70), (1, 0.595, 0.215, 0.70)]
    kn = []
    for (side, yy, w, L_) in F:
        ry = yy * 0.90; rx = side * 0.05
        tx = rx - side * L_
        c, cd = (skin, skin_d) if side < 0 else (colR, colR_d)
        _finger(ctx, *P(rx, ry), *P(tx, yy), w * s, c, cd, lw, detail)
        kn.append((P(rx - side * 0.02, ry), w))
    for ((kx, ky), w) in kn:   # jointures : petite bosse brillante à la racine de chaque doigt
        ctx.new_path(); ell(ctx, kx, ky - w * s * 0.10, w * s * 0.22, w * s * 0.14); rgba(ctx, WHITE, 0.45); ctx.fill()
    return [k_[0] for k_ in kn]

def pov(ctx, T, x, y, s, skin=SKIN, skin_d=SKIN_D, sleeve=SHIRT, sleeve_d=SHIRT_D, rate=3.0, pop=True):
    """Gros plan à la place du spectateur : SES mains entrecroisées qui poussent vers l'avant et craquent (POP! sur les jointures).
    Les craquements tombent aux instants m / rate (un son est calé sur chacun : SFX_EXTRA)."""
    u = (T * rate) % 1.0; push = math.exp(-u * 7) if pop else 0.0       # petit à-coup à chaque craquement
    for sg in (-1, 1):   # avant-bras puis manches, depuis les coins bas de l'image
        wx, wy = x + sg * 0.77 * s, y + 0.93 * s
        limb(ctx, [(wx, wy), (x + sg * 1.00 * s, y + 1.55 * s), (x + sg * 1.16 * s, H * 1.10)], 0.40 * s, skin)
        limb(ctx, [(x + sg * 1.02 * s, y + 1.62 * s), (x + sg * 1.18 * s, H * 1.10)], 0.60 * s, sleeve)
    kn = woven(ctx, x, y - 0.03 * s * push, s, T, skin, skin_d, push)
    if pop: pops(ctx, [kn[0], kn[5], kn[2], kn[7]], T, 0.17 * s, rate)
    return kn

def table(ctx, ytop, T=0.0, col=(0.96, 0.66, 0.36), col_d=(0.70, 0.38, 0.16)):
    """Table en bois au premier plan (coupe le bas du corps des personnages)."""
    ctx.rectangle(0, ytop, W, H - ytop); g = cairo.LinearGradient(0, ytop, 0, H); g.add_color_stop_rgb(0, *col); g.add_color_stop_rgb(1, *col_d); ctx.set_source(g); ctx.fill()
    for i in range(5):
        yy = ytop + (H - ytop) * (0.18 + 0.17 * i)
        ctx.new_path(); ctx.move_to(0, yy); ctx.curve_to(W * 0.3, yy - 12 * U, W * 0.7, yy + 14 * U, W, yy); ctx.set_line_width(5 * U); rgba(ctx, col_d, 0.55); ctx.stroke()
    ctx.rectangle(0, ytop - 12 * U, W, 24 * U); rgba(ctx, LINE, 0.95); ctx.fill()
    ctx.rectangle(0, ytop + 12 * U, W, 14 * U); rgba(ctx, WHITE, 0.25); ctx.fill()

def person(ctx, x, y, s, T, expr="smile", arms="down", who=1, bottom=None, shake=0.0, look=(0, 0), squeeze=0.0, tbl=True):
    """Personnage mignon (repris de l'ép. 063–064). who : 1 la fille au chignon (héroïne), 5 la maman, 6 le docteur (cheveux blancs,
    lunettes, moustache, blouse), 7 le petit garçon d'autrefois. arms : down | crack | wag | thumbs | left (main gauche levée qui craque) | up."""
    sk, skd, hr, sh, shd, st = PEOPLE[who]
    x += shake * 0.035 * s * math.sin(T * 41); y += shake * 0.025 * s * math.sin(T * 57)
    torso(ctx, x, y, s, sh, shd, bottom or y + 3.2 * s, who == 6)
    pts = []
    for sgn in (-1, 1):
        sh_ = (x + sgn * 1.00 * s, y + 1.25 * s)
        if arms == "crack":
            hd = (x + sgn * 0.60 * s, y + 2.28 * s); el = (x + sgn * 1.62 * s, y + 2.12 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh)
        elif arms == "wag" and sgn > 0:
            el = (x + 1.75 * s, y + 1.05 * s); hd = (x + 1.70 * s, y + 0.05 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh)
            finger_hand(ctx, hd[0], hd[1], 0.21 * s, 0.30 * math.sin(T * 12), sk)
            wiggles(ctx, hd[0] + 0.05 * s, hd[1] - 0.48 * s, 0.30 * s, T, -math.pi / 2, 0.9)
        elif arms == "thumbs" or (arms == "up" and False):
            el = (x + sgn * 1.65 * s, y + 1.60 * s); hd = (x + sgn * 1.55 * s, y + 1.05 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); thumb_hand(ctx, hd[0], hd[1], 0.20 * s, sk)
        elif arms == "up":
            w_ = 0.10 * s * math.sin(T * 18)
            el = (x + sgn * 1.62 * s, y + 0.95 * s + sgn * w_); hd = (x + sgn * 1.70 * s, y - 0.15 * s - sgn * w_)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
        elif arms == "left" and sgn > 0:   # sa main GAUCHE (à droite de l'écran quand il nous fait face) levée, qui craque
            el = (x + 1.80 * s, y + 1.55 * s); hd = (x + 1.62 * s, y + 0.55 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); pts = fist_ball(ctx, hd[0], hd[1], 0.24 * s, sk)
        else:
            el = (x + sgn * 1.38 * s, y + 1.95 * s); hd = (x + sgn * 1.32 * s, y + 2.45 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
    if tbl: table(ctx, y + 2.32 * s, T)
    if arms == "crack":
        woven(ctx, x, y + 1.58 * s, 0.78 * s, T, sk, skd, squeeze, detail=0.78 * s > 200 * U)
        pts = [(x - 1.30 * s, y + 1.62 * s), (x - 0.85 * s, y + 1.28 * s), (x + 0.85 * s, y + 1.28 * s), (x + 1.30 * s, y + 1.62 * s)]
    head(ctx, x, y, s, T, expr, look, 0.0, hr, sk, skd, st)
    if who == 6: specs_mustache(ctx, x, y, s)
    return pts

def specs_mustache(ctx, x, y, s):
    """Lunettes rondes + moustache blanche du docteur."""
    for sgn in (-1, 1):
        ctx.new_path(); ctx.arc(x + sgn * 0.40 * s, y + 0.12 * s, 0.31 * s, 0, 2 * math.pi); ctx.set_line_width(0.06 * s); rgba(ctx, GLASS, 1); ctx.stroke()
        ctx.new_path(); ctx.arc(x + sgn * 0.40 * s, y + 0.12 * s, 0.24 * s, 3.5, 4.3); ctx.set_line_width(0.035 * s); rgba(ctx, WHITE, 0.75); ctx.stroke()
        ctx.new_path(); ctx.move_to(x + sgn * 0.71 * s, y + 0.06 * s); ctx.line_to(x + sgn * 0.90 * s, y + 0.02 * s); ctx.set_line_width(0.05 * s); rgba(ctx, GLASS, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - 0.09 * s, y + 0.08 * s); ctx.curve_to(x - 0.03 * s, y + 0.01 * s, x + 0.03 * s, y + 0.01 * s, x + 0.09 * s, y + 0.08 * s)
    ctx.set_line_width(0.05 * s); rgba(ctx, GLASS, 1); ctx.stroke()
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, x + sgn * 0.15 * s, y + 0.47 * s, 0.17 * s, 0.085 * s, sgn * 0.25); rgba(ctx, HAIRW, 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()

def mom_arm(ctx, x, y, r, T, a=1.0):
    """Grand bras de maman (manche violette) qui entre par la droite, index levé qui fait « non non »."""
    limb(ctx, [(W * 1.10, y + r * 3.2), (x + r * 1.6, y + r * 2.4), (x + r * 0.1, y + r * 0.2)], 1.05 * r, SHIRT5)
    finger_hand(ctx, x, y, r, 0.30 * math.sin(T * 12), SKIN5)
    wiggles(ctx, x + 0.05 * r, y - 2.25 * r, 0.80 * r, T, -math.pi / 2, 0.95)

def top_hand(ctx, x, y, s, T, side, curl=0.0, skin=OLD, skin_d=OLD_D, cuff=COAT):
    """Main vue de dessus (doigts vers le haut, avant-bras qui vient du bas). side = -1 main gauche (pouce à droite), +1 main droite."""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); t = -side
    rrect(ctx, x - 0.60 * s, y + 0.40 * s, 1.20 * s, 4 * s, 0.3 * s); outline_fill(ctx, skin_d, 10)
    rrect(ctx, x - 0.82 * s, y + 1.40 * s, 1.64 * s, 4 * s, 0.2 * s); outline_fill(ctx, cuff, 10)
    for j in range(2):
        ctx.new_path(); ctx.move_to(x - 0.82 * s, y + (1.55 + j * 0.10) * s); ctx.line_to(x + 0.82 * s, y + (1.55 + j * 0.10) * s); ctx.set_line_width(4 * U); rgba(ctx, COAT_D, 1); ctx.stroke()
    ctx.save(); ctx.translate(x + t * 0.58 * s, y + 0.20 * s); ctx.rotate(t * 0.62)   # pouce
    rrect(ctx, -0.17 * s, -0.88 * s, 0.34 * s, 0.95 * s, 0.17 * s); outline_fill(ctx, skin, 9); ctx.restore()
    lens = (1.02, 1.16, 1.06, 0.84); xs = (0.46, 0.155, -0.155, -0.46); kn = []
    for i in range(4):
        fx = x + t * xs[i] * s; L = lens[i] * s * (1 - 0.48 * curl)
        y0 = y - 0.40 * s - L
        rrect(ctx, fx - 0.145 * s, y0, 0.29 * s, L + 0.3 * s, 0.145 * s); outline_fill(ctx, skin, 9)
        rrect(ctx, fx - 0.09 * s, y0 + 0.04 * s, 0.18 * s, 0.17 * s, 0.07 * s); rgba(ctx, WHITE, 0.55 * (1 - curl)); ctx.fill()   # ongle
        for j in range(2):   # rides des jointures
            yy = y0 + L * (0.35 + 0.30 * j) + 0.0 * s
            ctx.new_path(); ctx.arc(fx, yy, 0.08 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(3.5 * U); rgba(ctx, LINE, 0.45); ctx.stroke()
        kn.append((fx, y - 0.42 * s))
    rrect(ctx, x - 0.66 * s, y - 0.55 * s, 1.32 * s, 1.30 * s, 0.38 * s); outline_fill(ctx, skin, 10)
    for i in range(4):   # jointures (bosses)
        fx = x + t * xs[i] * s
        ctx.new_path(); ctx.arc(fx, y - 0.36 * s, 0.08 * s, 1.15 * math.pi, 1.85 * math.pi); ctx.set_line_width(4 * U); rgba(ctx, LINE, 0.35); ctx.stroke()
    return kn

def xray_hand(ctx, x, y, s, T, side, a=1.0):
    """Radio d'une main (os en blanc lumineux sur film bleu nuit) ; articulations bien espacées (saines)."""
    t = -side
    rrect(ctx, x - 1.30 * s, y - 1.80 * s, 2.60 * s, 4.0 * s, 0.10 * s); rgba(ctx, (0.03, 0.06, 0.16), a); ctx.fill_preserve()
    ctx.set_line_width(8 * U); rgba(ctx, (0.45, 0.85, 1.0), 0.8 * a); ctx.stroke()
    col = (0.86, 0.95, 1.0)
    def bone(p0, p1, w):
        ctx.new_path(); ctx.move_to(*p0); ctx.line_to(*p1); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(w * 1.8); rgba(ctx, (0.45, 0.80, 1.0), 0.22 * a); ctx.stroke_preserve()
        ctx.set_line_width(w); rgba(ctx, col, 0.95 * a); ctx.stroke()
    bone((x - 0.28 * s, y + 2.1 * s), (x - 0.25 * s, y + 1.28 * s), 0.30 * s); bone((x + 0.25 * s, y + 2.1 * s), (x + 0.24 * s, y + 1.30 * s), 0.24 * s)
    for (dx, dy) in ((-0.36, 1.00), (-0.12, 0.96), (0.12, 0.98), (0.36, 1.04), (-0.26, 0.74), (0.0, 0.72), (0.24, 0.75), (0.44, 0.80)):
        circle(ctx, x + t * dx * s, y + dy * s, 0.11 * s, col, 0.92 * a)
    lens = (1.0, 1.12, 1.04, 0.84); xs = (0.46, 0.16, -0.14, -0.42)
    for i in range(4):
        bx = x + t * xs[i] * s; L = lens[i]
        segs = [(0.58, -0.22), (-0.30, -0.30 - 0.46 * L), (-0.36 - 0.46 * L, -0.36 - 0.74 * L), (-0.42 - 0.74 * L, -0.42 - 0.92 * L)]
        for j, (ya, yb) in enumerate(segs):
            xa = x + t * xs[i] * s * (0.72 if j == 0 else 1.0) + t * (0.0 if j else 0.0)
            bone((xa, y + ya * s), (bx + t * 0.02 * j * s, y + yb * s), (0.17 - 0.025 * j) * s)
    bone((x + t * 0.50 * s, y + 0.62 * s), (x + t * 0.82 * s, y + 0.05 * s), 0.17 * s)
    bone((x + t * 0.86 * s, y - 0.02 * s), (x + t * 1.02 * s, y - 0.38 * s), 0.15 * s)
    bone((x + t * 1.05 * s, y - 0.45 * s), (x + t * 1.12 * s, y - 0.66 * s), 0.13 * s)

def joint(ctx, x, y, s, T, bub=0.0, sleepy=0.0, many=0.0, label=0.0):
    """Schéma simplifié d'une articulation de doigt en coupe : deux bouts d'os, capsule, liquide doré ; la bulle de gaz (mignonne) s'y forme."""
    sep = 0.08 * s * clamp(bub * 1.5)
    R = 1.45 * s
    circle(ctx, x + 14 * U, y + 18 * U, R + 26 * U, (0, 0, 0), 0.30)
    ctx.save(); ctx.new_path(); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.clip()
    g0 = cairo.RadialGradient(x, y, 0.1 * R, x, y, R); g0.add_color_stop_rgb(0, 0.20, 0.10, 0.28); g0.add_color_stop_rgb(1, 0.06, 0.03, 0.12); ctx.set_source(g0); ctx.paint()
    # le doigt autour (peau translucide)
    rrect(ctx, x - 1.05 * s, y - 2.6 * s, 2.1 * s, 5.2 * s, 1.0 * s); rgba(ctx, SKIN, 0.30); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, WHITE, 0.55); ctx.stroke()
    # capsule + liquide
    ctx.new_path(); ell(ctx, x, y, 0.98 * s, 0.78 * s); rgba(ctx, CAPS, 0.55); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, (0.85, 0.25, 0.45), 0.9); ctx.stroke()
    ctx.new_path(); ell(ctx, x, y + 0.02 * s, 0.80 * s, 0.36 * s + sep); rgba(ctx, FLUID, 0.95); ctx.fill()
    for i in range(6):   # reflets du liquide
        ph = (T * 0.6 + i / 6) % 1
        circle(ctx, x - 0.6 * s + 1.2 * s * ((i * 0.37) % 1), y + 0.02 * s + 0.15 * s * math.sin(T * 2 + i), 0.025 * s, WHITE, 0.6 * (1 - ph))
    # os du haut (tête bombée) et du bas (base légèrement creusée)
    def bone_up(yy):
        ctx.new_path(); ctx.move_to(x - 0.46 * s, y - 3.0 * s); ctx.line_to(x - 0.46 * s, yy - 0.50 * s)
        ctx.curve_to(x - 0.70 * s, yy - 0.30 * s, x - 0.62 * s, yy - 0.02 * s, x, yy - 0.02 * s)
        ctx.curve_to(x + 0.62 * s, yy - 0.02 * s, x + 0.70 * s, yy - 0.30 * s, x + 0.46 * s, yy - 0.50 * s)
        ctx.line_to(x + 0.46 * s, y - 3.0 * s); ctx.close_path()
    def bone_dn(yy):
        ctx.new_path(); ctx.move_to(x - 0.46 * s, y + 3.0 * s); ctx.line_to(x - 0.46 * s, yy + 0.42 * s)
        ctx.curve_to(x - 0.72 * s, yy + 0.25 * s, x - 0.66 * s, yy + 0.02 * s, x - 0.50 * s, yy + 0.02 * s)
        ctx.curve_to(x - 0.20 * s, yy + 0.08 * s, x + 0.20 * s, yy + 0.08 * s, x + 0.50 * s, yy + 0.02 * s)
        ctx.curve_to(x + 0.66 * s, yy + 0.02 * s, x + 0.72 * s, yy + 0.25 * s, x + 0.46 * s, yy + 0.42 * s)
        ctx.line_to(x + 0.46 * s, y + 3.0 * s); ctx.close_path()
    for fn, yy in ((bone_up, y - 0.12 * s - sep), (bone_dn, y + 0.16 * s + sep)):
        fn(yy); g = cairo.LinearGradient(x - 0.6 * s, 0, x + 0.6 * s, 0); g.add_color_stop_rgb(0, *BONE_D); g.add_color_stop_rgb(0.45, *BONE); g.add_color_stop_rgb(1, *BONE_D)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()
    # cartilage (liseré bleuté)
    ctx.new_path(); ctx.move_to(x - 0.60 * s, y - 0.30 * s - sep); ctx.curve_to(x - 0.55 * s, y - 0.14 * s - sep, x + 0.55 * s, y - 0.14 * s - sep, x + 0.60 * s, y - 0.30 * s - sep)
    ctx.set_line_width(14 * U); rgba(ctx, (0.70, 0.90, 1.0), 0.9); ctx.stroke()
    # la bulle de gaz mignonne
    if bub > 0:
        r = 0.27 * s * ease(clamp(bub)) * (1 - 0.65 * sleepy) * (1 + 0.04 * math.sin(T * 6))
        cute_bubble(ctx, x, y + 0.02 * s, r, T, "sleepy" if sleepy > 0.5 else "happy")
    if many > 0:
        for i, (dx, dy, rr) in enumerate(((-0.72, -0.92, 0.17), (0.72, -0.82, 0.15), (0.74, 0.92, 0.17), (-0.70, 0.98, 0.15), (0.0, -1.18, 0.13), (0.0, 1.22, 0.13))):
            kk = clamp(many * 3 - i * 0.35)
            if kk > 0: cute_bubble(ctx, x + dx * s, y + dy * s + 0.05 * s * math.sin(T * 3 + i), rr * s * ease(kk), T + i, "happy")
    ctx.restore()
    ctx.new_path(); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.set_line_width(30 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, R, 0, 2 * math.pi); ctx.set_line_width(16 * U); rgba(ctx, WHITE, 1); ctx.stroke()

def cute_bubble(ctx, x, y, r, T, mood="happy"):
    """Bulle de gaz aux grands yeux brillants."""
    if r <= 2: return
    g = cairo.RadialGradient(x - 0.35 * r, y - 0.40 * r, 0.05 * r, x, y, r)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.55, 0.78, 0.92, 1.0); g.add_color_stop_rgb(1, 0.45, 0.70, 0.98)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(max(3 * U, 0.07 * r)); rgba(ctx, (0.20, 0.35, 0.75), 1); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, r * 0.78, 3.5, 4.4); ctx.set_line_width(0.09 * r); rgba(ctx, WHITE, 0.9); ctx.stroke()
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.32 * r, y - 0.02 * r
        if mood == "sleepy":
            ctx.new_path(); ctx.arc(ex, ey - 0.05 * r, 0.14 * r, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.07 * r); rgba(ctx, LINE, 1); ctx.stroke()
        else:
            ctx.new_path(); ell(ctx, ex, ey, 0.17 * r, 0.22 * r); rgba(ctx, (0.05, 0.05, 0.15), 1); ctx.fill()
            circle(ctx, ex - 0.05 * r, ey - 0.08 * r, 0.07 * r, WHITE, 1); circle(ctx, ex + 0.05 * r, ey + 0.08 * r, 0.035 * r, WHITE, 0.9)
        ctx.new_path(); ell(ctx, x + sgn * 0.55 * r, y + 0.22 * r, 0.12 * r, 0.07 * r); rgba(ctx, (1.0, 0.45, 0.60), 0.7); ctx.fill()
    ctx.new_path(); ctx.arc(x, y + 0.18 * r, 0.13 * r, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.06 * r); rgba(ctx, LINE, 1); ctx.stroke()

def cal(ctx, x, y, s, T, n, top="YEAR", flip=0.0):
    """Bloc-calendrier : bande corail, grand nombre, page qui se tourne."""
    rrect(ctx, x - s, y - 1.10 * s, 2 * s, 2.25 * s, 0.16 * s); outline_fill(ctx, WHITE, 12)
    ctx.save(); rrect(ctx, x - s, y - 1.10 * s, 2 * s, 2.25 * s, 0.16 * s); ctx.clip()
    ctx.rectangle(x - s, y - 1.10 * s, 2 * s, 0.58 * s); rgba(ctx, CORAL, 1); ctx.fill(); ctx.restore()
    text(ctx, top, x, y - 0.80 * s, 0.30 * s, WHITE)
    text(ctx, str(n), x, y + 0.30 * s, 1.05 * s, LINE)
    for sgn in (-1, 1):
        circle(ctx, x + sgn * 0.55 * s, y - 1.10 * s, 0.09 * s, LINE, 1)
    if flip > 0:   # pages arrachées qui s'envolent
        for j in range(3):
            ph = (T * 2.6 + j / 3) % 1
            ctx.save(); ctx.translate(x + s * (0.2 + 1.3 * ph), y - s * (0.2 + 1.2 * ph)); ctx.rotate(0.3 + 1.6 * ph); ctx.scale(1 - 0.5 * ph, 1 - 0.5 * ph)
            rrect(ctx, -0.70 * s, -0.55 * s, 1.40 * s, 1.10 * s, 0.10 * s); rgba(ctx, WHITE, 1 - ph); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 0.8 * (1 - ph)); ctx.stroke()
            ctx.restore()

def timer(ctx, x, y, r, k, T, n=20):
    """Chrono circulaire 0 → n minutes."""
    circle(ctx, x, y, r * 1.08, (0.03, 0.06, 0.18), 0.85)
    ctx.new_path(); ctx.arc(x, y, r * 0.86, 0, 2 * math.pi); ctx.set_line_width(0.17 * r); rgba(ctx, WHITE, 0.22); ctx.stroke()
    if k > 0:
        ctx.new_path(); ctx.arc(x, y, r * 0.86, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(k)); ctx.set_line_width(0.17 * r)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, YEL, 1); ctx.stroke()
    poster_text(ctx, str(int(round(n * clamp(k)))), x, y - 0.08 * r, 0.80 * r, WHITE)
    text(ctx, "MIN", x, y + 0.48 * r, 0.26 * r, YEL)

def bars(ctx, x, y, w, h, k, T):
    """Graphique simplifié : arthrose chez ceux qui craquent vs ceux qui ne craquent pas → pareil."""
    rrect(ctx, x - w / 2, y - h / 2, w, h, 40 * U); rgba(ctx, WHITE, 0.92); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()
    text(ctx, "HAND ARTHRITIS", x, y - h * 0.40, 50 * U, LINE)
    base = y + h * 0.26; bh = h * 0.46 * ease(clamp(k))
    for sgn, col, lab, em in ((-1, CORAL, "CRACKERS", "fist"), (1, CYAN, "NON-CRACKERS", "hand")):
        bx = x + sgn * w * 0.22
        rrect(ctx, bx - w * 0.15, base - bh, w * 0.30, bh, 16 * U); outline_fill(ctx, col, 8)
        text(ctx, lab, bx, base + h * 0.10, 40 * U, LINE)
        if k > 0.3: draw_emoji(ctx, em, bx, base - bh - 60 * U, 100 * U, clamp((k - 0.3) * 3))
    ctx.new_path(); ctx.move_to(x - w * 0.45, base); ctx.line_to(x + w * 0.45, base); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    if k > 0.5:
        a = clamp((k - 0.5) * 3); poster_text(ctx, "=", x, base - bh * 0.5, 230 * U * a, GREEN)

def phone_comments(ctx, x, y, s, T, k):
    """Téléphone : les commentaires « je viens de craquer les miens » arrivent."""
    rrect(ctx, x - 0.62 * s, y - 1.10 * s, 1.24 * s, 2.2 * s, 0.18 * s); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, x - 0.54 * s, y - 0.98 * s, 1.08 * s, 1.96 * s, 0.12 * s); rgba(ctx, (0.94, 0.96, 1.0), 1); ctx.fill()
    rows = (("fist", CORAL), ("sweat", CYAN), ("bang", YEL), ("grin", PINK))
    for i, (em, col) in enumerate(rows):
        kk = clamp(k * 4 - i * 0.6)
        if kk <= 0: continue
        yy = y - 0.70 * s + i * 0.45 * s + (1 - ease(kk)) * 0.2 * s
        circle(ctx, x - 0.38 * s, yy, 0.12 * s, col, kk)
        rrect(ctx, x - 0.20 * s, yy - 0.10 * s, 0.50 * s, 0.08 * s, 0.04 * s); rgba(ctx, (0.55, 0.60, 0.72), kk); ctx.fill()
        rrect(ctx, x - 0.20 * s, yy + 0.03 * s, 0.32 * s, 0.07 * s, 0.035 * s); rgba(ctx, (0.75, 0.80, 0.88), kk); ctx.fill()
        draw_emoji(ctx, em, x + 0.40 * s, yy, 0.22 * s, kk)

def old_frame(ctx, T):
    """Cadre « vieille photo » (sépia + bord blanc) pour le souvenir de la maman du docteur."""
    ctx.rectangle(0, 0, W, H); rgba(ctx, (0.55, 0.35, 0.10), 0.22); ctx.fill()
    m = W * 0.045
    rrect(ctx, m, H * 0.228, W - 2 * m, H * 0.44, 10 * U); ctx.set_line_width(26 * U); rgba(ctx, (0.98, 0.95, 0.86), 1); ctx.stroke()

# ---------------------------------------------------------------- plans
_TAG = [False]
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

def crack_kid(ctx, T, x=0.46, y=0.36, s=0.165, expr="joy", rate=2.6, pop=True, shake=0.0):
    pts = person(ctx, W * x, H * y, W * s, T, expr, "crack", 1, shake=shake, squeeze=0.5 + 0.5 * math.sin(T * 16))
    if pop: pops(ctx, pts, T, W * s * 0.36, rate)
    return pts

def sh_open(ctx, T, lt, k):        # image 1 : elle fait craquer ses doigts (POP!), le doigt de maman fait « non non »
    pbg(ctx, T, "sky", 0.45, 0.45, rays=True)
    crack_kid(ctx, T, 0.42, 0.355, 0.19, "joy")
    mom_arm(ctx, W * 0.87, H * 0.37, W * 0.072, T)
def sh_pov(ctx, T, lt, k):         # image 1 : « cracking your knuckles » : TES mains entrecroisées qui craquent (POP! + son)
    pbg(ctx, T, "sun", 0.46, 0.45, rays=True)
    pov(ctx, T, W * 0.5, H * 0.468, W * 0.39)
def sh_wrong(ctx, T, lt, k):       # « won't give you arthritis » : maman sous le choc, la petite craque tranquillement
    pbg(ctx, T, "rose", 0.5, 0.45, rays=True)
    person(ctx, W * 0.64, H * 0.34, W * 0.125, T, "shock", "wag", 5, bottom=H * 1.02, tbl=False)
    crack_kid(ctx, T, 0.28, 0.47, 0.115, "happy")
def sh_doctor(ctx, T, lt, k):      # « one doctor » : le docteur aux cheveux blancs
    pbg(ctx, T, "mint", 0.5, 0.42, rays=True)
    person(ctx, W * 0.46, H * 0.38, W * 0.18, T, "happy", "thumbs", 6, bottom=H * 1.02)
    sparkles(ctx, W * 0.46, H * 0.40, W * 0.40, H * 0.12, T, 5, 0.85, 70)
def sh_years(ctx, T, lt, k):       # « spent sixty years » : le calendrier défile jusqu'à 60
    pbg(ctx, T, "lav", 0.5, 0.45, rays=True)
    u = clamp((T - WT("sixty", 0) + 0.25) / 1.2); v = 60 * ease(u)
    cal(ctx, W * 0.46, H * 0.46, W * 0.27, T, int(v), "YEARS", (v % 1.0) if u < 1 else 0.0)
    if u >= 1: sparkles(ctx, W * 0.46, H * 0.46, W * 0.36, H * 0.17, T, 6, 0.9, 80)
def sh_photo(ctx, T, lt, k):       # « his mom warned him too » : vieille photo, sa maman le gronde, petit garçon
    pbg(ctx, T, "gold", 0.5, 0.45)
    person(ctx, W * 0.64, H * 0.36, W * 0.12, T, "angry", "wag", 5, bottom=H * 1.02, tbl=False)
    pts = person(ctx, W * 0.28, H * 0.48, W * 0.105, T, "happy", "crack", 7, squeeze=0.5 + 0.5 * math.sin(T * 16))
    pops(ctx, pts, T, W * 0.04, 2.6)
    old_frame(ctx, T)
def sh_everyday(ctx, T, lt, k):    # « so every day » : le docteur, main gauche levée qui craque ; les jours défilent
    pbg(ctx, T, "teal", 0.5, 0.45, rays=True)
    pts = person(ctx, W * 0.40, H * 0.40, W * 0.15, T, "happy", "left", 6, bottom=H * 1.02)
    pops(ctx, pts, T, W * 0.05, 3.0)
    n = 1 + int(lt * 9)
    cal(ctx, W * 0.80, H * 0.31, W * 0.10, T, n, "DAY", (lt * 9) % 1.0)
def sh_hands(ctx, T, lt, k):       # « he cracked only his left hand » : ses deux mains vues d'en haut ; la gauche craque
    pbg(ctx, T, "peach", 0.5, 0.40)
    ctx.rectangle(0, H * 0.30, W, H); g = cairo.LinearGradient(0, H * 0.30, 0, H); g.add_color_stop_rgb(0, 0.62, 0.38, 0.22); g.add_color_stop_rgb(1, 0.40, 0.22, 0.12); ctx.set_source(g); ctx.fill()
    for i in range(6):
        ctx.new_path(); ctx.move_to(0, H * (0.36 + i * 0.07)); ctx.curve_to(W * 0.3, H * (0.35 + i * 0.07), W * 0.7, H * (0.38 + i * 0.07), W, H * (0.36 + i * 0.07)); ctx.set_line_width(5 * U); rgba(ctx, (0.30, 0.16, 0.08), 0.35); ctx.stroke()
    curl = 0.5 + 0.5 * math.sin(T * 9)
    kl = top_hand(ctx, W * 0.27, H * 0.50, W * 0.17, T, -1, curl)
    top_hand(ctx, W * 0.67, H * 0.50, W * 0.17, T, 1, 0.0)
    pops(ctx, [(px, py - W * 0.10) for (px, py) in kl], T, W * 0.065, 2.8)
    pill(ctx, "LEFT", W * 0.27, H * 0.59, GREEN, 58)
    pill(ctx, "RIGHT", W * 0.67, H * 0.59, WHITE, 58)
def sh_right(ctx, T, lt, k):       # « never the right » : la main droite, jamais
    pbg(ctx, T, "coral", 0.5, 0.40)
    ctx.rectangle(0, H * 0.30, W, H); g = cairo.LinearGradient(0, H * 0.30, 0, H); g.add_color_stop_rgb(0, 0.62, 0.38, 0.22); g.add_color_stop_rgb(1, 0.40, 0.22, 0.12); ctx.set_source(g); ctx.fill()
    top_hand(ctx, W * 0.46, H * 0.50, W * 0.26, T, 1, 0.0)
    a = pk(T, WT("right") - 0.10, 0.25)
    draw_emoji(ctx, "stop", W * 0.46, H * 0.43, 560 * U * (0.7 + 0.3 * ease(a)), 0.85 * a)
def sh_later(ctx, T, lt, k):       # « sixty years later » : le docteur, bien plus âgé, pouces levés ; sablier
    pbg(ctx, T, "sun", 0.5, 0.42, rays=True)
    person(ctx, W * 0.42, H * 0.39, W * 0.165, T, "joy", "thumbs", 6, bottom=H * 1.02)
    draw_emoji(ctx, "hourglass", W * 0.84, H * 0.31, 170 * U * (1 + 0.05 * math.sin(T * 5)))
def sh_xray(ctx, T, lt, k):        # « no arthritis in either hand » : les deux radios, ✅ ✅
    vgrad(ctx, (0.10, 0.20, 0.42), (0.02, 0.04, 0.14))
    rrect(ctx, W * 0.05, H * 0.25, W * 0.90, H * 0.44, 30 * U); rgba(ctx, (0.75, 0.92, 1.0), 0.30); ctx.fill()
    xray_hand(ctx, W * 0.27, H * 0.47, W * 0.13, T, -1)
    xray_hand(ctx, W * 0.69, H * 0.47, W * 0.13, T, 1)
    for i, xx in enumerate((0.27, 0.69)):
        a = pk(T, WT("arthritis", 1) + 0.05 + i * 0.25, 0.25)
        if a > 0: draw_emoji(ctx, "check", W * xx, H * 0.33, 190 * U * (0.6 + 0.4 * ease(a)), a)
    _TAG[0] = "Illustration"
def sh_crowd(ctx, T, lt, k):       # « bigger studies agree » : des centaines de personnes
    pbg(ctx, T, "cyan", 0.5, 0.45, rays=True)
    cols = ((SKIN, HAIR, "bun"), (SKIN2, HAIR2, "puffs"), (SKIN3, HAIR3, "short"), (OLD, HAIRW, "short"), (SKIN5, HAIR5, "bun"))
    n = 0
    for r in range(4):
        for c in range(4):
            kk = clamp((lt - (r * 4 + c) * 0.04) / 0.25)
            if kk <= 0: continue
            sk, hr, st = cols[(r * 4 + c * 3) % 5]
            x_, y_ = W * (0.15 + 0.21 * c + (0.05 if r % 2 else 0.0)), H * (0.315 + 0.105 * r)
            head(ctx, x_, y_, W * 0.068 * ease(kk), T + c, "happy" if (r + c) % 2 else "smile", (0, 0), 0.0, hr, sk, mix(sk, (0.6, 0.3, 0.2), 0.25), st)
            if (r + c) % 2 == 0: pop_burst(ctx, x_ + W * 0.07, y_ - W * 0.06, W * 0.04, ((T * 1.4 + r * 0.3 + c * 0.17) % 1.0), YEL, "")
    _TAG[0] = "Illustration"
def sh_bars(ctx, T, lt, k):        # « no link » : arthrose : même niveau chez ceux qui craquent et les autres
    pbg(ctx, T, "lime", 0.5, 0.45, rays=True)
    bars(ctx, W * 0.46, H * 0.47, W * 0.82, H * 0.38, clamp(lt / 0.6), T)
    _TAG[0] = "Simplified chart"
def sh_pop(ctx, T, lt, k):         # « that pop? » : gros plan, énorme POP
    pbg(ctx, T, "pink", 0.46, 0.45, rays=True)
    kn = pov(ctx, T, W * 0.5, H * 0.45, W * 0.38, pop=False)
    pop_burst(ctx, kn[4][0], kn[4][1], W * 0.22, clamp(lt / 0.75) * 0.85, YEL, "POP!")
    motion_lines(ctx, kn[4][0], kn[4][1], W * 0.20, T, 0.9)
def sh_joint(ctx, T, lt, k):       # « it's a gas bubble forming… » : schéma de l'articulation, la bulle apparaît
    pbg(ctx, T, "night", 0.5, 0.45, rays=True)
    b = clamp((T - WT("bubble") + 0.15) / 0.6)
    joint(ctx, W * 0.46, H * 0.47, W * 0.25, T, b)
    if b > 0.4: pill(ctx, "GAS BUBBLE", W * 0.46, H * 0.47 + W * 0.25 * 0.78, CYAN, 46, clamp((b - 0.4) * 3))
    _TAG[0] = "Simplified diagram"
def sh_fluid(ctx, T, lt, k):       # « …in the fluid inside your joint » : étiquettes FLUID / JOINT
    pbg(ctx, T, "teal", 0.5, 0.45, rays=True)
    joint(ctx, W * 0.46, H * 0.47, W * 0.25, T, 1.0)
    a = pk(T, WT("fluid") - 0.05, 0.25); b = pk(T, WT("joint") - 0.10, 0.25)
    if a > 0:
        pill(ctx, "FLUID", W * 0.17, H * 0.40, YEL, 46, a)
        ctx.new_path(); ctx.move_to(W * 0.20, H * 0.415); ctx.line_to(W * 0.33, H * 0.465); ctx.set_line_width(8 * U); rgba(ctx, YEL, a); ctx.stroke()
    if b > 0:
        pill(ctx, "JOINT", W * 0.79, H * 0.55, PINK, 46, b)
        ctx.new_path(); ctx.move_to(W * 0.75, H * 0.535); ctx.line_to(W * 0.66, H * 0.49); ctx.set_line_width(8 * U); rgba(ctx, PINK, b); ctx.stroke()
    _TAG[0] = "Simplified diagram"
def sh_again(ctx, T, lt, k):       # « that's why the same knuckle… » : elle réessaie : pas de POP
    pbg(ctx, T, "lav", 0.5, 0.45, rays=True)
    crack_kid(ctx, T, 0.46, 0.37, 0.17, "focus", pop=False, shake=0.6)
    a = pk(T, WT("knuckle") - 0.1, 0.3)
    draw_emoji(ctx, "thinking", W * 0.82, H * 0.30, 170 * U, a)
def sh_nope(ctx, T, lt, k):        # « …won't crack again » : elle force, rien ; « … »
    pbg(ctx, T, "coral", 0.5, 0.45, rays=True)
    crack_kid(ctx, T, 0.46, 0.40, 0.20, "shock", pop=False, shake=1.0)
    draw_emoji(ctx, "speech", W * 0.80, H * 0.33, 170 * U)
def sh_timer(ctx, T, lt, k):       # « for about twenty minutes » : chrono 0 → 20 min ; la bulle s'endort et rétrécit
    pbg(ctx, T, "night", 0.5, 0.40, rays=True)
    u = clamp((T - WT("twenty") + 0.25) / 1.0)
    timer(ctx, W * 0.46, H * 0.39, W * 0.24, u, T)
    cute_bubble(ctx, W * 0.46, H * 0.595, W * 0.13 * (1 - 0.5 * u), T, "sleepy")
    if u > 0.2: draw_emoji(ctx, "zzz", W * 0.62, H * 0.54, 110 * U * clamp((u - 0.2) * 3))
    _TAG[0] = "Simplified illustration"
def sh_try(ctx, T, lt, k):         # « try it! »
    pbg(ctx, T, "gold", 0.45, 0.45, rays=True)
    crack_kid(ctx, T, 0.46, 0.38, 0.17, "joy", rate=3.2)
    sparkles(ctx, W * 0.46, H * 0.48, W * 0.40, H * 0.14, T, 5, 0.85, 70)
def sh_notarth(ctx, T, lt, k):     # « not arthritis » : le docteur ravi, les radios saines derrière lui
    pbg(ctx, T, "mint", 0.5, 0.45, rays=True)
    person(ctx, W * 0.46, H * 0.40, W * 0.16, T, "joy", "thumbs", 6, bottom=H * 1.02)
    draw_emoji(ctx, "check", W * 0.82, H * 0.30, 160 * U)
def sh_bubbles(ctx, T, lt, k):     # « just bubbles » : l'articulation, plein de bulles mignonnes
    pbg(ctx, T, "rose", 0.5, 0.45, rays=True)
    joint(ctx, W * 0.46, H * 0.47, W * 0.21, T, 1.0, many=clamp(lt / 0.8))
    _TAG[0] = "Simplified diagram"
def sh_comment(ctx, T, lt, k):     # « comment if you just cracked yours! »
    pbg(ctx, T, "cyan", 0.5, 0.50, rays=True)
    phone_comments(ctx, W * 0.27, H * 0.55, W * 0.17, T, clamp(lt / 0.8))
    pts = person(ctx, W * 0.70, H * 0.50, W * 0.12, T, "joy", "crack", 1, squeeze=0.5 + 0.5 * math.sin(T * 16))
    pops(ctx, pts, T, W * 0.045, 2.6)
def sh_final(ctx, T, lt, k):       # retour à l'image 1 (boucle) : les mains qui craquent, sous les bandeaux
    pbg(ctx, T, "sun", 0.46, 0.50, rays=True)
    pov(ctx, T, W * 0.5, H * 0.505, W * 0.32)

A1 = WT("cracking", 0) - 0.05
A2 = WT("won't", 0) - 0.05
A4 = WT("one") - 0.05
A5 = WT("spent") - 0.05
B0 = WT("his", 0) - 0.05
B1 = WT("so") - 0.05
B2 = WT("he") - 0.05
B3 = WT("never") - 0.05
C0 = WT("sixty", 1) - 0.05
C1 = WT("no", 0) - 0.05
C3 = WT("bigger") - 0.05
C4 = WT("no", 1) - 0.05
D0 = WT("that") - 0.05
D1 = WT("it's") - 0.05
D2 = WT("fluid") - 0.15
E0 = WT("that's") - 0.05
E1 = WT("won't", 1) - 0.05
E2 = WT("for") - 0.05
E3 = WT("try") - 0.05
F0 = WT("not") - 0.05
F1 = WT("just", 0) - 0.05
F2 = WT("comment") - 0.05
F3 = WT("cracked", 1) - 0.05

SHOTS = [
    (0.0, sh_pov),                                                   # image 1 : « cracking your knuckles » : tes mains qui craquent
    (WT("knuckles") - 0.05, _zoomed(sh_pov, (1.14, 1.20), 0.50, 0.29, off=0.3)),
    (A2,  sh_wrong),                                                 # « won't give you arthritis »
    (WT("arthritis", 0) - 0.05, _zoomed(sh_wrong, (1.15, 1.22), 0.62, 0.36, off=0.7)),
    (A4,  sh_doctor),                                                # « one doctor »
    (A5,  sh_years),                                                 # « spent sixty years »
    (WT("proving") - 0.05, _zoomed(sh_years, (1.20, 1.28), 0.46, 0.48, off=1.5)),
    (B0,  sh_photo),                                                 # « his mom warned him too »
    (B1,  sh_everyday),                                              # « so every day »
    (B2,  sh_hands),                                                 # « he cracked only his left hand »
    (WT("left") - 0.10, _zoomed(sh_hands, (1.25, 1.32), 0.38, 0.50, off=1.4)),
    (B3,  sh_right),                                                 # « never the right »
    (C0,  sh_later),                                                 # « sixty years later »
    (C1,  sh_xray),                                                  # « no arthritis in either hand »
    (WT("either") - 0.05, _zoomed(sh_xray, (1.12, 1.18), 0.48, 0.42, off=1.1)),
    (C3,  sh_crowd),                                                 # « bigger studies agree »
    (C4,  sh_bars),                                                  # « no link »
    (D0,  sh_pop),                                                   # « that pop? »
    (D1,  sh_joint),                                                 # « it's a gas bubble »
    (D2,  _zoomed(sh_fluid, (1.00, 1.06), 0.46, 0.50)),              # « …in the fluid inside your joint »
    (E0,  sh_again),                                                 # « that's why the same knuckle »
    (E1,  sh_nope),                                                  # « won't crack again »
    (E2,  sh_timer),                                                 # « for about twenty minutes »
    (E3,  sh_try),                                                   # « try it! »
    (F0,  sh_notarth),                                               # « not arthritis »
    (F1,  sh_bubbles),                                               # « just bubbles »
    (F2,  sh_comment),                                               # « comment if you… »
    (F3,  sh_final),                                                 # « …just cracked yours » : retour à l'image 1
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
    title(ctx, "CRACKING KNUCKLES", Y1, 185, CYAN, show(-1, A4))         # image 1 : le fait, lisible sans le son (≤ 3 mots)
    title(ctx, "≠ ARTHRITIS", Y2, 205, CORAL, show(-1, A4))
    title(ctx, "ONE DOCTOR", Y1, 220, WHITE, show(A4, A5), "doctor")
    title(ctx, "60 YEARS", Y1, 250, YEL, show(A5, B0), "calendar")
    title(ctx, "PROVING IT", Y2, 150, WHITE, show(WT("proving") - 0.05, B0), "lab")
    title(ctx, "MOM WARNED HIM", Y1, 190, PINK, show(B0, B1), "mom")
    title(ctx, "EVERY DAY", Y1, 230, YEL, show(B1, B2), "calendar")
    title(ctx, "ONLY HIS LEFT", Y1, 190, GREEN, show(B2, B3), "fist")
    title(ctx, "NEVER THE RIGHT", Y1, 175, CORAL, show(B3, C0), "stop")
    title(ctx, "60 YEARS LATER", Y1, 180, YEL, show(C0, C1), "hourglass")
    title(ctx, "NO ARTHRITIS", Y1, 200, GREEN, show(C1, C3), "check")
    title(ctx, "IN EITHER HAND", Y2, 150, WHITE, show(WT("either") - 0.05, C3), "hands")
    title(ctx, "BIGGER STUDIES", Y1, 185, CYAN, show(C3, C4), "chart")
    title(ctx, "NO LINK", Y1, 250, GREEN, show(C4, D0), "link")
    title(ctx, "THAT POP?", Y1, 250, YEL, show(D0, D1), "bang")
    title(ctx, "GAS BUBBLE", Y1, 225, CYAN, show(D1, E0), "bubble")
    title(ctx, "IN YOUR JOINT", Y2, 150, WHITE, show(WT("inside") - 0.05, E0))
    title(ctx, "SAME KNUCKLE", Y1, 195, WHITE, show(E0, E2), "fist")
    title(ctx, "WON'T CRACK", Y2, 160, CORAL, show(E1, E2), "cross")
    title(ctx, "FOR 20 MINUTES", Y1, 180, YEL, show(E2, E3), "stopwatch")
    title(ctx, "TRY IT!", Y1, 260, PINK, show(E3, F0), "fist")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "NOT ARTHRITIS", Y1, 195, WHITE, show(F0, 1e9), "cross")
    title(ctx, "JUST BUBBLES", Y2, 175, CYAN, show(F1, 1e9), "bubble")
    if T >= F2:
        pill(ctx, "COMMENT IF YOU", W * 0.46, H * 0.275, CYAN, 54, pk(T, F2) * e, emoji="speech")
    if T >= WT("just", 1) - 0.05:
        pill(ctx, "JUST CRACKED YOURS", W * 0.46, H * 0.335, WHITE, 50, pk(T, WT("just", 1) - 0.05) * e, emoji="sweat")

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
SCENES = {sc: _mk(sc) for sc in ("hook", "story", "result", "pop", "bonus", "lesson")}
SHORT_SCENES = ["hook", "story", "result", "pop", "bonus", "lesson"]

def cover(ctx):
    """Affiche = titre = accroche : « CRACKING KNUCKLES » / « WON'T CAUSE ARTHRITIS ❌ » + « MOM WAS WRONG 😳 » ;
    elle fait craquer ses doigts (POP!), le doigt de maman fait « non non ». Essentiel entre 14 % et 86 % de H."""
    T = 0.30
    pbg(ctx, T, "sky", 0.45, 0.45, rays=True)
    crack_kid(ctx, T, 0.42, 0.425, 0.145, "joy")
    mom_arm(ctx, W * 0.87, H * 0.44, W * 0.058, T)
    scrim(ctx, 0.33, 0.55)
    poster_text(ctx, "CRACKING", W * 0.5, H * 0.165, 205 * U, YEL, W * 0.90)
    poster_text(ctx, "KNUCKLES", W * 0.5, H * 0.243, 205 * U, WHITE, W * 0.90)
    ctx.rectangle(0, H * 0.625, W, H * 0.24); rgba(ctx, (0.10, 0.04, 0.02), 0.35); ctx.fill()
    poster_text(ctx, "WON'T CAUSE", W * 0.5, H * 0.668, 165 * U, WHITE, W * 0.88)
    size = 185 * U; font(ctx, size); tw = min(ctx.text_extents("ARTHRITIS").width, W * 0.70)
    poster_text(ctx, "ARTHRITIS", W * 0.5 - 95 * U, H * 0.742, size, CORAL, W * 0.70)
    draw_emoji(ctx, "cross", W * 0.5 - 95 * U + tw / 2 + 105 * U, H * 0.742, 170 * U)
    pill(ctx, "MOM WAS WRONG", W * 0.5, H * 0.828, YEL, 58, 1.0, emoji="flushed")

# ---------------------------------------------------------------- craquements sonores (demande de Nazik, 2026-12-13 : « un crack sonore pour les doigts »)
# Un vrai son de craquement (bruitage original généré, découpé en 6 craquements : build/rw/sfx/k1–k6.wav) sur les « POP! » :
# pops() fait craquer une jointure à chaque instant m / rate ; on cale un son sur ces instants dans les plans clés.
# Silence voulu quand la jointure « ne craque plus » (« won't crack again ») et sur « never the right ».
def _cracks(t0, t1, rate, every=1):
    out, m = [], math.ceil(t0 * rate - 1e-6)
    while m / rate < t1:
        if m % every == 0: out.append(m / rate)
        m += 1
    return out
SFX_EXTRA = []
def _add(ts, vol):
    for t_ in ts: SFX_EXTRA.append({"type": "file", "file": "rw/sfx/k%d.wav" % (len(SFX_EXTRA) % 6 + 1), "t": max(0.0, t_), "vol": vol})
_add([0.0], 0.95)                                         # image 1 : CRACK ! avant même la 1re syllabe
_add(_cracks(0.05, A2, 3.0), 0.60)                       # tes mains qui craquent (POP! sur les jointures)
_add(_cracks(A2, A4, 2.6, every=2), 0.35)                 # la petite craque tranquillement devant maman
_add(_cracks(B1, B2, 3.0), 0.50)                          # le docteur, main gauche, chaque jour
_add(_cracks(B2, B3, 2.8, every=2), 0.45)                 # seulement la gauche
_add([D0 + 0.03], 0.95)                                   # « That pop? » : le gros POP
_add(_cracks(E3, F0, 3.2), 0.60)                          # « Try it! »
_add(_cracks(F2, F3, 2.6, every=2), 0.35)                 # « Comment if you… »
_add(_cracks(F3, S1("lesson") + 0.1, 3.0), 0.60)          # « …just cracked yours » : retour à l'image 1
