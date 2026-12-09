exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 065 (Short seul, 9:16, ≈ 57 s) — « Time speeds up as you age », en DESSINS MAISON.
# Demande de Nazik (2026-12-08) : « fais une vidéo plus longue et scientifique (60 s max) ». Même dynamisme que l'ép. 064
# (un plan nouveau toutes les ~1,3 s, fond de couleur différent à chaque plan, personnages mignons aux grands yeux).
# Voix Jessica (Runway eleven_v4) ; mots horodatés = build/words.json (faster-whisper ; add_words.py les ajoute à timeline.json).
# Faits : la durée d'une période passée est estimée a posteriori d'après les souvenirs / changements mémorisés (Block & Zakay,
# Psychonomic Bulletin & Review 1997) ; la routine raccourcit la durée jugée après coup (Avni-Babad & Ritov, J Exp Psychol Gen 2003) ;
# enquête sur 499 personnes de 14 à 94 ans : plus on est âgé, plus la dernière décennie semble avoir passé vite (Wittmann & Lehnhoff,
# Psychological Reports 2005) ; « autre idée » : théorie proportionnelle (Paul Janet, 1877) ; « holiday paradox » (Claudia Hammond).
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
    sk, skd, hr, sh, shd, st = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
                                3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "short"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short"),
                                5: (SKIN, SKIN_D, GREYH, SHIRT5, SHIRT5_D, "short"), 6: (SKIN, SKIN_D, HAIR, BLAZ, BLAZ_D, "bun")}[who]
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
        else:   # bras le long du corps
            el = (x + sgn * 1.38 * s, y + 1.95 * s); hd = (x + sgn * 1.32 * s, y + 2.45 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
    head(ctx, x, y, s, T, expr, look, 0.0, hr, sk, skd, st, goggles)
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

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
def beachball(ctx, x, y, r, T):
    rot = T * 3
    for i in range(6):
        ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, r, rot + i * math.pi / 3, rot + (i + 1) * math.pi / 3); ctx.close_path()
        rgba(ctx, (CORAL, WHITE, CYAN, WHITE, YEL, WHITE)[i], 1); ctx.fill()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x - r * 0.35, y - r * 0.35, r * 0.15, WHITE, 0.7)

def summer_scene(ctx, T, lt, k, expr="joy"):
    beach_bg(ctx, T, 0.50)
    sun(ctx, W * 0.83, H * 0.285, W * 0.085, T)
    by = H * 0.62 - abs(math.sin(T * 3.2)) * H * 0.06
    beachball(ctx, W * 0.11, by, W * 0.075, T)
    x, y, s = W * 0.42, H * 0.43, W * 0.19
    kid(ctx, x, y, s, T, expr, "up", who=1, bottom=H)
    hx, hy = x + 1.70 * s, y - 0.15 * s - s * 0.10 * math.sin(T * 18)
    icecream(ctx, hx, hy - W * 0.03, W * 0.075, T); hand(ctx, hx, hy, 0.19 * s, SKIN)
    sparkles(ctx, x, y + 0.3 * s, W * 0.40, H * 0.10, T, 4, 0.7, 70)
def sh_summer(ctx, T, lt, k): summer_scene(ctx, T, lt, k, "joy")
def sh_endless(ctx, T, lt, k):      # « felt endless » : le sablier de l'été n'avance presque pas
    pbg(ctx, T, "sun", 0.5, 0.45, rays=True)
    hourglass(ctx, W * 0.46, H * 0.45, W * 0.19, T, 0.12 + 0.02 * lt)
    draw_emoji(ctx, "snail", W * 0.80 - W * 0.02 * lt, H * 0.62, 170 * U)
    draw_emoji(ctx, "sun", W * 0.14, H * 0.30, 150 * U)
def sh_now(ctx, T, lt, k):          # « Now… » : adulte stupéfaite, les pages du calendrier filent derrière elle
    pbg(ctx, T, "lav", 0.5, 0.42, rays=True)
    for i, (fy, sp) in enumerate(((0.30, 1.0), (0.40, 1.3), (0.50, 0.9), (0.60, 1.2), (0.33, 1.1), (0.55, 1.4), (0.45, 1.05), (0.64, 0.95))):
        fx = ((i * 0.37 - T * 0.55 * sp) % 1.3) - 0.15
        calendar(ctx, W * fx, H * fy, W * 0.16, MONTHS[(i * 5 + 3) % 12], 1 + (i * 9) % 28, PHOTO_COLS[i % 7], 0.35 * math.sin(T * 6 + i))
    motion_lines(ctx, W * 0.46, H * 0.44, W * 0.30, T, 0.6, WHITE, 12)
    kid(ctx, W * 0.46, H * 0.44, W * 0.17, T, "shock", "down", who=6, bottom=H)
def sh_flies(ctx, T, lt, k):        # « a whole year flies by » : le calendrier s'envole à tire-d'aile
    pbg(ctx, T, "sky", 0.5, 0.45, rays=True)
    x = lerp(W * 0.30, W * 0.62, ease(k)); y = lerp(H * 0.52, H * 0.42, ease(k)) + H * 0.012 * math.sin(T * 12)
    for i in range(5):   # pages arrachées qui s'envolent derrière
        ph = (T * 1.8 + i / 5) % 1
        calendar(ctx, x - W * 0.55 * ph, y + H * (0.10 * ph + 0.04 * math.sin(i * 2)) , W * 0.17 * (1 - 0.4 * ph), MONTHS[(i * 5 + 2) % 12], 1 + (i * 7) % 28, PHOTO_COLS[i], 2.5 * ph * (1 if i % 2 else -1), 1 - ph)
    motion_lines(ctx, x, y, W * 0.24, T, 0.7, WHITE, 12)
    calendar(ctx, x, y, W * 0.36, MONTHS[int(T * 14) % 12], 1 + int(T * 37) % 28, CORAL, -0.12 + 0.05 * math.sin(T * 10), 1.0, 1.0, T)
    draw_emoji(ctx, "fast", x - W * 0.30, y + H * 0.02, 170 * U)
def sh_brain(ctx, T, lt, k):        # « Your brain » : le cerveau mignon fait coucou
    pbg(ctx, T, "pink", 0.5, 0.45, rays=True)
    brain_char(ctx, W * 0.46, H * 0.46, W * 0.25, T, "happy", arms="up")
    sparkles(ctx, W * 0.46, H * 0.46, W * 0.42, H * 0.15, T, 5, 0.8, 70)
def sh_noclock(ctx, T, lt, k):      # « has no clock for years » : réveil barré
    pbg(ctx, T, "sun", 0.5, 0.45)
    brain_char(ctx, W * 0.26, H * 0.52, W * 0.15, T, "shock" if lt > 0.5 else "smile", look=(1, -0.3))
    alarm_clock(ctx, W * 0.68, H * 0.44, W * 0.15, T, 4.0)
    a = pk(T, B_no + 0.35, 0.25)
    if a > 0: draw_emoji(ctx, "cross", W * 0.80, H * 0.53, 200 * U * (0.6 + 0.4 * ease(a)), a)
def sh_measure(ctx, T, lt, k):      # « It measures them in memories » : les photos-souvenirs tournent autour du cerveau
    pbg(ctx, T, "mint", 0.5, 0.45, rays=True)
    items = [("beach", CYAN), ("snow", PURPLE), ("bike", GREEN), ("school", YEL), ("cake", PINK), ("plane", CORAL)]
    ph = []
    for i, (e_, c_) in enumerate(items):
        an = T * 1.2 + i * 2 * math.pi / len(items)
        ph.append((math.sin(an), W * 0.46 + W * 0.36 * math.cos(an), H * 0.47 + H * 0.12 * math.sin(an), e_, c_, i))
    for (d_, x_, y_, e_, c_, i) in sorted(ph):
        if d_ < 0: polaroid(ctx, x_, y_, W * 0.17, e_, 0.2 * math.sin(T * 2 + i), pop(T, B_it + 0.10 * i), col=c_)
    brain_char(ctx, W * 0.46, H * 0.47, W * 0.17, T, "joy", arms="hold")
    for (d_, x_, y_, e_, c_, i) in sorted(ph):
        if d_ >= 0: polaroid(ctx, x_, y_, W * 0.20, e_, 0.2 * math.sin(T * 2 + i), pop(T, B_it + 0.10 * i), col=c_)
def sh_kid(ctx, T, lt, k):          # « As a kid » : la même héroïne, petite, qui saute de joie
    pbg(ctx, T, "sun", 0.5, 0.45, rays=True)
    jump = abs(math.sin(T * 6)) * H * 0.02
    kid(ctx, W * 0.46, H * 0.43 - jump, W * 0.19, T, "joy", "up", who=1, bottom=H)
    sparkles(ctx, W * 0.46, H * 0.43, W * 0.42, H * 0.12, T, 6, 0.85, 80)
def sh_new(ctx, T, lt, k):          # « everything is new » : pastilles NEW! qui surgissent partout
    pbg(ctx, T, "coral", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.46, H * 0.47, W * 0.16, T, "shock", "up", who=1, bottom=H)
    for i, (fx, fy, c_) in enumerate(((0.16, 0.33, YEL), (0.78, 0.31, CYAN), (0.12, 0.56, GREEN), (0.82, 0.55, PINK), (0.47, 0.29, PURPLE))):
        burst(ctx, W * fx, H * fy, W * 0.095, "NEW!", c_, clamp((T - C_every - 0.12 * i) / 0.5), T, 0.2 * (i - 2))
def sh_snow(ctx, T, lt, k):         # « first snow »
    vgrad(ctx, (0.40, 0.52, 1.0), (0.80, 0.86, 1.0))
    kid(ctx, W * 0.38, H * 0.42, W * 0.17, T, "joy", "up", who=1, bottom=H)
    snowman(ctx, W * 0.80, H * 0.60, W * 0.10, T)
    ctx.new_path(); ctx.move_to(0, H * 0.66); ctx.curve_to(W * 0.3, H * 0.62, W * 0.7, H * 0.64, W, H * 0.61); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path()
    rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, (0.70, 0.80, 1.0), 1); ctx.stroke()
    snowflakes(ctx, T, 46, 7)
def sh_bike(ctx, T, lt, k):         # « first bike » : sans les mains !
    pbg(ctx, T, "lime", 0.5, 0.45, rays=True)
    ry = H * 0.655
    ctx.rectangle(0, ry, W, H - ry); rgba(ctx, (0.40, 0.42, 0.50), 1); ctx.fill()
    for i in range(7):
        xx = ((i / 6 - T * 0.9) % 1.2 - 0.1) * W
        ctx.rectangle(xx, ry + H * 0.03, W * 0.09, H * 0.012); rgba(ctx, WHITE, 0.9); ctx.fill()
    sb = W * 0.12; cx_, cy_ = W * 0.46, ry - sb * 1.0 + H * 0.004 * math.sin(T * 20)
    for i in range(6):
        yy = H * (0.36 + 0.05 * i); ph = (T * 2.5 + i * 0.37) % 1
        ctx.new_path(); ctx.move_to(W * (0.02 + 0.10 * ph), yy); ctx.line_to(W * (0.14 + 0.10 * ph), yy); ctx.set_line_width(12 * U); rgba(ctx, WHITE, 0.8 * (1 - ph)); ctx.stroke()
    seat, bar = bike(ctx, cx_, cy_, sb, T, CORAL)
    sk = W * 0.12; kx, ky = seat[0] + 0.10 * sk, seat[1] - 2.30 * sk
    for sgn in (-1, 1):   # jambes qui pédalent
        an = T * 9 + (0 if sgn > 0 else math.pi); pdx, pdy = cx_ + 0.38 * sb * math.cos(an), cy_ + 0.38 * sb * math.sin(an)
        hip = (kx + sgn * 0.30 * sk, seat[1] - 0.10 * sk); knee = (lerp(hip[0], pdx, 0.5) + 0.45 * sk, lerp(hip[1], pdy, 0.5) - 0.20 * sk)
        limb(ctx, [hip, knee, (pdx, pdy)], 0.30 * sk, PANTS)
        ctx.new_path(); ell(ctx, pdx + 0.10 * sk, pdy + 0.05 * sk, 0.26 * sk, 0.13 * sk); rgba(ctx, CORAL, 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    kid(ctx, kx, ky, sk, T, "joy", "up", who=1, bottom=seat[1] + 0.05 * sk)
def sh_school(ctx, T, lt, k):       # « first day of school »
    pbg(ctx, T, "peach", 0.5, 0.42, rays=True)
    ctx.rectangle(0, H * 0.62, W, H); rgba(ctx, (0.55, 0.85, 0.40), 1); ctx.fill()
    school(ctx, W * 0.40, H * 0.625, W * 0.30, T)
    x, y, s = W * 0.76, H * 0.50, W * 0.11
    rrect(ctx, x - 0.95 * s, y + 1.0 * s, 1.9 * s, 1.6 * s, 0.25 * s); rgba(ctx, PURPLE, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    kid(ctx, x, y, s, T, "happy", "down", who=1, bottom=H)
    for sgn in (-1, 1):
        ctx.new_path(); ctx.move_to(x + sgn * 0.55 * s, y + 0.85 * s); ctx.line_to(x + sgn * 0.70 * s, y + 2.10 * s); ctx.set_line_width(0.16 * s); rgba(ctx, PURPLE, 1); ctx.stroke()
def sh_rich(ctx, T, lt, k):         # « New things become rich memories » : les photos remplissent l'album
    pbg(ctx, T, "lav", 0.5, 0.45, rays=True)
    th = lerp(0.03, 0.10, ease(k))
    album(ctx, W * 0.66, H * 0.54, W * 0.44, th, CORAL, T, "MEMORIES", emoji="beach")
    brain_char(ctx, W * 0.24, H * 0.50, W * 0.13, T, "joy", arms="up")
    for i, (e_, c_) in enumerate((("snow", PURPLE), ("bike", GREEN), ("school", YEL))):
        ph = clamp((lt - 0.25 * i) / 0.7)
        if 0 < ph < 1:
            polaroid(ctx, lerp(W * 0.30, W * 0.66, ease(ph)), lerp(H * 0.32, H * 0.52, ease(ph)) - H * 0.10 * math.sin(math.pi * ph), W * 0.17 * (1 - 0.4 * ph), e_, 1.5 * ph, 1.0, col=c_)
def sh_thick(ctx, T, lt, k):        # « …rich memories » : un album énorme, plein à craquer
    pbg(ctx, T, "pink", 0.5, 0.45, rays=True)
    for i, (e_, c_) in enumerate((("snow", PURPLE), ("bike", GREEN), ("school", YEL), ("beach", CYAN), ("cake", CORAL))):
        an = -math.pi / 2 + (i - 2) * 0.42
        polaroid(ctx, W * 0.46 + W * 0.30 * math.cos(an), H * 0.47 + H * 0.12 * math.sin(an), W * 0.16, e_, (i - 2) * 0.22, pop(T, C_mem + 0.08 * i), col=c_)
    album(ctx, W * 0.46, H * 0.52, W * 0.66, 0.13, CORAL, T, "MEMORIES", emoji="beach")
    sparkles(ctx, W * 0.46, H * 0.50, W * 0.42, H * 0.12, T, 5, 0.85, 75)
def sh_adult(ctx, T, lt, k):        # « As adults » : la même, adulte, en veste de bureau
    pbg(ctx, T, "cyan", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.46, H * 0.43, W * 0.19, T, "smile", "down", who=6, bottom=H)
    draw_emoji(ctx, "coffee", W * 0.84, H * 0.54, 150 * U)
def sh_repeat(ctx, T, lt, k):       # « days repeat » : copier-coller du même lundi
    pbg(ctx, T, "mint", 0.5, 0.45)
    for j in range(2):
        for i in range(3):
            n = j * 3 + i; a = pop(T, D_days + 0.12 * n, 0.22)
            if a <= 0: continue
            x_, y_ = W * (0.19 + 0.27 * i), H * (0.36 + 0.19 * j)
            ctx.save(); ctx.translate(x_, y_); ctx.scale(a, a); ctx.translate(-x_, -y_)
            calendar(ctx, x_, y_, W * 0.23, "MON", col=BLAZ, emoji="coffee"); ctx.restore()
def sh_bus(ctx, T, lt, k):          # « same commute » : trois fois le même bus
    pbg(ctx, T, "sun", 0.5, 0.45)
    for i in range(3):
        a = pop(T, D_same0 + 0.12 * i, 0.22)
        if a <= 0: continue
        x_, y_ = W * 0.46 + W * 0.03 * math.sin(T * 2.0), H * (0.33 + 0.145 * i)
        ctx.save(); ctx.translate(x_, y_); ctx.scale(a, a); ctx.translate(-x_, -y_)
        bus(ctx, x_, y_, W * 0.10, T); ctx.restore()
def sh_desk(ctx, T, lt, k):         # « same desk »
    pbg(ctx, T, "lav", 0.5, 0.42)
    desk_scene(ctx, W * 0.58, H * 0.36, W * 0.14, T, "flat")
def sh_loop(ctx, T, lt, k):         # « same routine » : coincée dans une boucle
    pbg(ctx, T, "peach", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.46, H * 0.44, W * 0.15, T, "flat", "down", who=6, bottom=H)
    loop_arrows(ctx, W * 0.46, H * 0.47, W * 0.33, T, CYAN, 1.0, 3.0)
    draw_emoji(ctx, "zzz", W * 0.72, H * 0.31, 130 * U * (0.9 + 0.1 * math.sin(T * 5)))
def sh_fewer(ctx, T, lt, k):        # « Routine leaves… » : cerveau qui s'ennuie, album tout mince
    pbg(ctx, T, "sky", 0.5, 0.45)
    album(ctx, W * 0.68, H * 0.52, W * 0.42, 0.012, BLAZ, T, "MEMORIES", emoji="coffee", tabs=False)
    brain_char(ctx, W * 0.25, H * 0.50, W * 0.14, T, "bored")
def sh_merge(ctx, T, lt, k):        # « …fewer memories » : des journées identiques qui se fondent en un seul souvenir
    pbg(ctx, T, "coral", 0.5, 0.45, rays=True)
    m = ease(clamp(lt / 0.9))
    for i in range(4):
        dx = (i - 1.5) * W * 0.22 * (1 - m)
        polaroid(ctx, W * 0.46 + dx, H * 0.46, W * 0.22, "coffee", (i - 1.5) * 0.10 * (1 - m), 1.0 if i == 3 else 1 - 0.7 * m, grey=True)
    if m > 0.95: text(ctx, "×1", W * 0.70, H * 0.36, 120 * U, WHITE, pk(T, T - lt + 0.95))
def sh_compare(ctx, T, lt, k):      # « Fewer memories » : album de l'enfant contre album de l'adulte
    pbg(ctx, T, "mint", 0.5, 0.45, rays=True)
    album(ctx, W * 0.25, H * 0.49, W * 0.36, 0.12, CORAL, T, "KID", emoji="bike")
    album(ctx, W * 0.69, H * 0.49, W * 0.36, 0.012, BLAZ, T, "ADULT", emoji="coffee", tabs=False)
    pill(ctx, "1 YEAR", W * 0.25, H * 0.33, YEL, 50, pop(T, E_fewer, 0.25)); pill(ctx, "1 YEAR", W * 0.69, H * 0.33, YEL, 50, pop(T, E_fewer + 0.15, 0.25))
def sh_shorter(ctx, T, lt, k):      # « so the year feels shorter » : la frise de l'année se tasse
    pbg(ctx, T, "coral", 0.5, 0.45, rays=True)
    wtot = lerp(W * 0.84, W * 0.42, ease(clamp(lt / 1.0))); bw = wtot / 12; x0 = W * 0.46 - wtot / 2; y_ = H * 0.47
    rrect(ctx, x0 - 10 * U, y_ - H * 0.06 - 10 * U, wtot + 20 * U, H * 0.12 + 20 * U, 20 * U); rgba(ctx, LINE, 1); ctx.fill()
    for i in range(12):
        ctx.rectangle(x0 + i * bw, y_ - H * 0.06, bw - 3 * U, H * 0.12); rgba(ctx, PHOTO_COLS[i % 7], 1); ctx.fill()
        text(ctx, MONTHS[i][0], x0 + i * bw + bw / 2, y_, min(bw * 0.8, 70 * U), WHITE)
    for sgn in (-1, 1):   # grosses flèches qui compriment
        ex = W * 0.46 + sgn * (wtot / 2 + W * 0.05)
        ctx.new_path(); ctx.move_to(ex, y_); ctx.line_to(ex + sgn * W * 0.08, y_ - H * 0.04); ctx.line_to(ex + sgn * W * 0.08, y_ - H * 0.015); ctx.line_to(ex + sgn * W * 0.20, y_ - H * 0.015)
        ctx.line_to(ex + sgn * W * 0.20, y_ + H * 0.015); ctx.line_to(ex + sgn * W * 0.08, y_ + H * 0.015); ctx.line_to(ex + sgn * W * 0.08, y_ + H * 0.04); ctx.close_path()
        rgba(ctx, YEL, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    pill(ctx, "1 YEAR", W * 0.46, H * 0.35, WHITE, 56, 1.0)
def sh_survey(ctx, T, lt, k):       # « In a survey » : le questionnaire, coche sur FAST
    pbg(ctx, T, "cyan", 0.5, 0.45, rays=True)
    clipboard(ctx, W * 0.46, H * 0.47, W * 0.26, T, clamp((T - WT("survey") - 0.2) / 0.6))
    _TAG[0] = "Wittmann & Lehnhoff, Psychological Reports, 2005"
def sh_crowd(ctx, T, lt, k):        # « nearly five hundred people » : la foule + compteur 499
    pbg(ctx, T, "sun", 0.5, 0.45)
    t0 = T - lt
    for j in range(6):
        for i in range(8):
            n = j * 8 + i
            mini_person(ctx, W * (0.09 + 0.105 * i) + (W * 0.05 if j % 2 else 0), H * (0.295 + 0.062 * j), W * 0.032, n, T, clamp((lt - 0.02 * ((n * 17) % 48)) / 0.35))
    c = int(499 * ease(clamp(lt / 1.2)))
    rrect(ctx, W * 0.24, H * 0.40, W * 0.44, H * 0.11, 30 * U); rgba(ctx, LINE, 0.80); ctx.fill()
    poster_text(ctx, str(c), W * 0.46, H * 0.455, 230 * U, YEL)
    _TAG[0] = "Wittmann & Lehnhoff, Psychological Reports, 2005"
def sh_elder(ctx, T, lt, k):        # « older adults »
    pbg(ctx, T, "pink", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.46, H * 0.43, W * 0.19, T, "happy", "down", who=5, bottom=H)
    draw_emoji(ctx, "fast", W * 0.84, H * 0.36, 140 * U)
def sh_chart(ctx, T, lt, k):        # « the last decade went faster » : graphique simplifié
    pbg(ctx, T, "lav", 0.5, 0.45)
    x0, x1, yb, yt = W * 0.14, W * 0.80, H * 0.585, H * 0.28
    rrect(ctx, x0 - W * 0.04, yt - H * 0.03, x1 - x0 + W * 0.08, yb - yt + H * 0.09, 30 * U); rgba(ctx, WHITE, 0.92); ctx.fill()
    ctx.new_path(); ctx.move_to(x0, yt); ctx.line_to(x0, yb); ctx.line_to(x1, yb); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    g = ease(clamp(lt / 0.9))
    for i, (lab, hgt, col, e_) in enumerate((("YOUNGER", 0.38, CYAN, "baby"), ("OLDER", 0.90, CORAL, "old"))):
        bx = x0 + (x1 - x0) * (0.18 + 0.46 * i); bw = (x1 - x0) * 0.30; bh = (yb - yt - H * 0.03) * hgt * g
        rrect(ctx, bx, yb - bh, bw, bh + 2 * U, 14 * U); rgba(ctx, col, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
        text(ctx, lab, bx + bw / 2, yb + H * 0.024, 46 * U, LINE)
        if g > 0.9: draw_emoji(ctx, e_, bx + bw / 2, yb - bh - 70 * U, 110 * U)
    if g > 0.95: draw_emoji(ctx, "fast", x1 - W * 0.02, yt + H * 0.06, 120 * U, pk(T, T - lt + 0.9))
    text(ctx, "FELT FASTER ↑", x0 + W * 0.02, yt + H * 0.005, 40 * U, LINE, align="l")
    _TAG[0] = "Simplified chart · Wittmann & Lehnhoff, 2005"
def sh_idea(ctx, T, lt, k):         # « Another idea »
    pbg(ctx, T, "sun", 0.5, 0.45, rays=True)
    brain_char(ctx, W * 0.42, H * 0.50, W * 0.19, T, "happy", look=(0.6, -0.6), arms="up")
    a = pop(T, F_another + 0.15, 0.3)
    if a > 0: draw_emoji(ctx, "bulb", W * 0.78, H * 0.32, 220 * U * a)
def sh_five(ctx, T, lt, k):         # « at five » : l'héroïne petite et son gâteau « 5 »
    pbg(ctx, T, "mint", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.28, H * 0.43, W * 0.14, T, "joy", "up", who=1, bottom=H)
    cake(ctx, W * 0.70, H * 0.63, W * 0.18, T, 5)
def sh_pie5(ctx, T, lt, k):         # « one year is a fifth of your life »
    pbg(ctx, T, "sky", 0.5, 0.45, rays=True)
    x, y, r = W * 0.46, H * 0.465, W * 0.29
    life_pie(ctx, x, y, r, 5, T, clamp(lt / 0.5), CYAN, YEL)
    mid = -math.pi / 2 + math.pi / 5
    text(ctx, "1 YEAR", x + r * 0.70 * math.cos(mid) + r * 0.25 * ease(clamp(lt / 0.5)) * math.cos(mid), y + r * 0.62 * math.sin(mid) + r * 0.25 * ease(clamp(lt / 0.5)) * math.sin(mid), 50 * U, LINE)
    _TAG[0] = "Simplified diagram"
def sh_fifty(ctx, T, lt, k):        # « At fifty? »
    pbg(ctx, T, "peach", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.28, H * 0.43, W * 0.14, T, "joy", "up", who=6, bottom=H)
    cake(ctx, W * 0.70, H * 0.63, W * 0.18, T, 50)
def sh_pie50(ctx, T, lt, k):        # « Just two percent » : une toute petite part
    pbg(ctx, T, "lav", 0.5, 0.45, rays=True)
    x, y, r = W * 0.46, H * 0.48, W * 0.28
    life_pie(ctx, x, y, r, 50, T, clamp(lt / 0.5), (0.55, 0.48, 1.0), YEL)
    a = pk(T, F_just + 0.3, 0.25)
    if a > 0:
        mid = -math.pi / 2 + math.pi / 50
        red_arrow(ctx, W * 0.80, H * 0.30, x + r * 1.05 * math.cos(mid) + 20 * U, y + r * 1.05 * math.sin(mid) - 10 * U, 0.25, 22)
    _TAG[0] = "Simplified diagram"
def sh_holiday(ctx, T, lt, k):      # « It's called the holiday paradox »
    pbg(ctx, T, "cyan", 0.5, 0.45, rays=True)
    draw_emoji(ctx, "palm", W * 0.15, H * 0.52, 260 * U)
    suitcase(ctx, W * 0.50, H * 0.48, W * 0.23, T)
    draw_emoji(ctx, "plane", lerp(W * 0.10, W * 0.88, (T * 0.35) % 1), H * 0.31 - H * 0.03 * ((T * 0.35) % 1), 150 * U)
    sun(ctx, W * 0.86, H * 0.60, W * 0.06, T, cool=True)
def sh_trip(ctx, T, lt, k):         # « a weekend trip full of new things »
    pbg(ctx, T, "sun", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.38, H * 0.44, W * 0.15, T, "joy", "up", who=6, bottom=H)
    suitcase(ctx, W * 0.80, H * 0.60, W * 0.11, T, CYAN)
    for i, (e_, fx, fy) in enumerate((("palm", 0.12, 0.34), ("camera", 0.80, 0.33), ("icecream", 0.10, 0.58), ("star", 0.62, 0.27), ("globe", 0.84, 0.46))):
        a = pop(T, WT("full") - 0.1 + 0.14 * i, 0.25)
        if a > 0:
            circle(ctx, W * fx, H * fy, 85 * U * a, WHITE, 0.9); draw_emoji(ctx, e_, W * fx, H * fy, 120 * U * a)
def sh_longer(ctx, T, lt, k):       # « often feels longer » : l'album du week-end est énorme
    pbg(ctx, T, "pink", 0.5, 0.45, rays=True)
    album(ctx, W * 0.46, H * 0.50, W * 0.64, lerp(0.06, 0.13, ease(clamp(lt / 0.8))), CORAL, T, "WEEKEND", emoji="palm")
    pill(ctx, "2 DAYS", W * 0.46, H * 0.32, YEL, 56, pop(T, G_often + 0.1, 0.25), emoji="plane")
def sh_lookback(ctx, T, lt, k):     # « looking back » : elle feuillette l'album, ravie
    pbg(ctx, T, "mint", 0.5, 0.45)
    kid(ctx, W * 0.26, H * 0.44, W * 0.14, T, "happy", "down", who=6, bottom=H, look=(1, 0.6))
    album(ctx, W * 0.70, H * 0.58, W * 0.40, 0.11, CORAL, T, "WEEKEND", emoji="palm")
    for i, (e_, c_) in enumerate((("palm", CYAN), ("camera", PINK), ("icecream", YEL))):
        polaroid(ctx, W * (0.58 + 0.12 * i), H * 0.38 - H * 0.02 * math.sin(T * 3 + i), W * 0.14, e_, (i - 1) * 0.25, pop(T, G_looking + 0.1 * i), col=c_)
def sh_vs(ctx, T, lt, k):           # « than weeks of routine » : gros album contre album tout mince
    pbg(ctx, T, "lav", 0.5, 0.45, rays=True)
    album(ctx, W * 0.25, H * 0.49, W * 0.36, 0.12, CORAL, T, "WEEKEND", emoji="palm")
    album(ctx, W * 0.69, H * 0.49, W * 0.36, 0.012, BLAZ, T, "ROUTINE", emoji="coffee", tabs=False)
    pill(ctx, "2 DAYS", W * 0.25, H * 0.33, YEL, 48, 1.0); pill(ctx, "WEEKS", W * 0.69, H * 0.33, WHITE, 48, pop(T, G_than + 0.1, 0.25))
def sh_hglass(ctx, T, lt, k):       # « Want longer years? »
    pbg(ctx, T, "sky", 0.5, 0.45, rays=True)
    hourglass(ctx, W * 0.46, H * 0.46, W * 0.18, T, 0.45 + 0.05 * lt, rot=0.06 * math.sin(T * 2))
    sparkles(ctx, W * 0.46, H * 0.46, W * 0.40, H * 0.15, T, 6, 0.85, 80)
def sh_fill(ctx, T, lt, k):         # « Fill them with new things » : les nouvelles photos remplissent l'album
    pbg(ctx, T, "lime", 0.5, 0.45, rays=True)
    album(ctx, W * 0.46, H * 0.56, W * 0.60, lerp(0.02, 0.13, ease(k)), CORAL, T, "MY YEAR", emoji="tada")
    items = ("plane", "snow", "bike", "palm", "camera", "star", "icecream", "globe")
    for i in range(8):
        ph = (lt * 0.9 + i / 8) % 1
        polaroid(ctx, W * (0.18 + 0.56 * ((i * 3) % 8) / 7), lerp(H * 0.20, H * 0.50, ph), W * 0.14, items[i], (i - 3.5) * 0.15 + ph, clamp(1.5 - 1.5 * ph) * clamp(lt * 4), col=PHOTO_COLS[i % 7])
def sh_send(ctx, T, lt, k):         # « Send this to someone who says this year flew by! »
    pbg(ctx, T, "cyan", 0.5, 0.50, rays=True)
    phone(ctx, W * 0.24, H * 0.56, W * 0.13, T, clamp(lt / 0.6))
    kid(ctx, W * 0.66, H * 0.58, W * 0.18, T, "shock", "down", who=2, bottom=H)
    draw_emoji(ctx, "flushed", W * 0.88, H * 0.47, 120 * U)
def sh_final(ctx, T, lt, k): summer_scene(ctx, T, lt, k, "joy")   # retour à l'image 1 (boucle)

A_now = WT("now") - 0.05;  A_whole = WT("whole") - 0.05;  A_flies = WT("flies") - 0.08
B_your = WT("your", 0) - 0.05;  B_no = WT("no") - 0.05;  B_years = WT("years", 0) - 0.05;  B_it = WT("it") - 0.05;  B_mem = WT("memories", 0) - 0.05
C_as = WT("as", 0) - 0.05;  C_every = WT("everything") - 0.05;  C_snow = WT("first", 0) - 0.12;  C_bike = WT("first", 1) - 0.05;  C_school = WT("first", 2) - 0.05
C_new = WT("new", 1) - 0.05;  C_mem = WT("memories", 1) - 0.05
D_as = WT("as", 1) - 0.05;  D_days = WT("days") - 0.05;  D_same0 = WT("same", 0) - 0.05;  D_same1 = WT("same", 1) - 0.05;  D_same2 = WT("same", 2) - 0.05
D_rout = WT("routine", 1) - 0.05;  D_fewer = WT("fewer", 0) - 0.05
E_fewer = WT("fewer", 1) - 0.05;  E_so = WT("so") - 0.05;  E_in = WT("in", 1) - 0.05;  E_nearly = WT("nearly") - 0.05;  E_people = WT("people") - 0.05
E_older = WT("older") - 0.05;  E_the = WT("the", 1) - 0.05;  E_went = WT("went") - 0.05
F_another = WT("another") - 0.05;  F_at5 = WT("at", 0) - 0.05;  F_one = WT("one") - 0.05;  F_fifth = WT("fifth") - 0.05;  F_at50 = WT("at", 1) - 0.05;  F_just = WT("just") - 0.05
G_its = WT("it's") - 0.03;  G_paradox = WT("paradox") - 0.05;  G_weekend = WT("weekend") - 0.13;  G_new = WT("new", 2) - 0.05
G_often = WT("often") - 0.05;  G_looking = WT("looking") - 0.05;  G_than = WT("than") - 0.05
H_want = WT("want") - 0.05;  H_fill = WT("fill") - 0.05;  H_send = WT("send") - 0.05;  H_who = WT("who") - 0.05;  H_flew = WT("flew") - 0.05

SHOTS = [
    (0.0,       _zoomed(sh_summer, (1.02, 1.08), 0.45, 0.45)),   # image 1 : l'été sans fin
    (WT("endless") - 0.10, sh_endless),
    (A_now,     sh_now),
    (A_flies,   sh_flies),
    (B_your,    sh_brain),
    (B_no,      sh_noclock),
    (B_years,   _zoomed(sh_noclock, (1.15, 1.22), 0.60, 0.45, off=1.0)),
    (B_it,      sh_measure),
    (B_mem,     _zoomed(sh_measure, (1.18, 1.26), 0.46, 0.47, off=0.7)),
    (C_as,      sh_kid),
    (C_every,   sh_new),
    (C_snow,    sh_snow),
    (C_bike,    sh_bike),
    (C_school,  sh_school),
    (C_new,     sh_rich),
    (C_mem,     sh_thick),
    (D_as,      sh_adult),
    (D_days,    sh_repeat),
    (D_same0,   sh_bus),
    (D_same1,   sh_desk),
    (D_same2,   sh_loop),
    (D_rout,    sh_fewer),
    (D_fewer,   sh_merge),
    (E_fewer,   sh_compare),
    (E_so,      sh_shorter),
    (E_in,      sh_survey),
    (E_nearly,  sh_crowd),
    (E_people,  _zoomed(sh_crowd, (1.12, 1.18), 0.46, 0.45, off=1.0)),
    (E_older,   sh_elder),
    (E_the,     sh_chart),
    (E_went,    _zoomed(sh_chart, (1.08, 1.14), 0.60, 0.40, off=1.0)),
    (F_another, sh_idea),
    (F_at5,     sh_five),
    (F_one,     sh_pie5),
    (F_fifth,   _zoomed(sh_pie5, (1.15, 1.22), 0.55, 0.40, off=1.0)),
    (F_at50,    sh_fifty),
    (F_just,    sh_pie50),
    (G_its,     sh_holiday),
    (G_paradox, _zoomed(sh_holiday, (1.15, 1.22), 0.50, 0.48, off=1.0)),
    (G_weekend, sh_trip),
    (G_often,   sh_longer),
    (G_looking, sh_lookback),
    (G_than,    sh_vs),
    (H_want,    sh_hglass),
    (H_fill,    sh_fill),
    (H_send,    sh_send),
    (H_flew,    sh_final),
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
    title(ctx, "ENDLESS SUMMER", Y1, 190, YEL, show(-1, A_now), "sun")
    title(ctx, "NOW?", Y1, 250, WHITE, show(A_now, A_whole), "flushed")
    title(ctx, "A WHOLE YEAR", Y1, 190, CYAN, show(A_whole, B_your))
    title(ctx, "FLIES BY", Y2, 170, WHITE, show(A_flies, B_your), "fast")
    title(ctx, "YOUR BRAIN", Y1, 210, PINK, show(B_your, B_no), "brain")
    title(ctx, "NO CLOCK", Y1, 220, CORAL, show(B_no, B_it), "clock")
    title(ctx, "FOR YEARS", Y2, 160, WHITE, show(WT("for", 0) - 0.05, B_it), "cross")
    title(ctx, "IT COUNTS", Y1, 210, WHITE, show(B_it, C_as))
    title(ctx, "MEMORIES", Y2, 180, YEL, show(B_mem, C_as), "photo")
    title(ctx, "AS A KID", Y1, 230, YEL, show(C_as, C_every), "baby")
    title(ctx, "EVERYTHING", Y1, 210, CYAN, show(C_every, C_snow))
    title(ctx, "IS NEW!", Y2, 170, YEL, show(WT("is", 0) - 0.05, C_snow), "new")
    title(ctx, "FIRST SNOW", Y1, 210, WHITE, show(C_snow, C_bike), "snow")
    title(ctx, "FIRST BIKE", Y1, 210, GREEN, show(C_bike, C_school), "bike")
    title(ctx, "FIRST DAY", Y1, 210, YEL, show(C_school, C_new))
    title(ctx, "OF SCHOOL", Y2, 170, WHITE, show(WT("of", 0) - 0.05, C_new), "school")
    title(ctx, "NEW THINGS", Y1, 210, CYAN, show(C_new, D_as), "sparkles")
    title(ctx, "= RICH MEMORIES", Y2, 150, YEL, show(WT("rich") - 0.05, D_as), "photo")
    title(ctx, "AS ADULTS", Y1, 220, WHITE, show(D_as, D_days), "coffee")
    title(ctx, "DAYS REPEAT", Y1, 200, CORAL, show(D_days, D_same0), "repeat")
    title(ctx, "SAME COMMUTE", Y1, 180, YEL, show(D_same0, D_same1), "bus")
    title(ctx, "SAME DESK", Y1, 210, CYAN, show(D_same1, D_same2), "desk")
    title(ctx, "SAME ROUTINE", Y1, 190, WHITE, show(D_same2, D_rout), "sleepy")
    title(ctx, "ROUTINE =", Y1, 210, WHITE, show(D_rout, E_fewer))
    title(ctx, "FEWER MEMORIES", Y2, 150, CORAL, show(D_fewer, E_fewer), "photo")
    title(ctx, "FEWER MEMORIES", Y1, 170, CORAL, show(E_fewer, E_so), "photo")
    title(ctx, "THE YEAR FEELS", Y1, 170, WHITE, show(E_so, E_in))
    title(ctx, "SHORTER!", Y2, 200, YEL, show(WT("shorter") - 0.05, E_in), "ruler")
    title(ctx, "A SURVEY", Y1, 230, CYAN, show(E_in, E_nearly), "clipboard")
    title(ctx, "NEARLY 500", Y1, 220, YEL, show(E_nearly, E_older))
    title(ctx, "PEOPLE", Y2, 180, WHITE, show(E_people, E_older), "globe")
    title(ctx, "OLDER ADULTS", Y1, 190, PINK, show(E_older, E_the), "old")
    title(ctx, "LAST 10 YEARS", Y1, 180, WHITE, show(E_the, F_another))
    title(ctx, "FELT FASTER", Y2, 170, CORAL, show(E_went, F_another), "fast")
    title(ctx, "ANOTHER IDEA", Y1, 190, YEL, show(F_another, F_at5), "bulb")
    title(ctx, "AT AGE 5", Y1, 230, GREEN, show(F_at5, F_one), "cake")
    title(ctx, "1 YEAR = 1/5", Y1, 210, YEL, show(F_one, F_at50))
    title(ctx, "OF YOUR LIFE", Y2, 160, WHITE, show(WT("of", 2) - 0.05, F_at50))
    title(ctx, "AT AGE 50", Y1, 230, PINK, show(F_at50, F_just), "cake")
    title(ctx, "JUST 2%", Y1, 260, YEL, show(F_just, G_its), "wow")
    title(ctx, "HOLIDAY", Y1, 240, CYAN, show(G_its, G_weekend))
    title(ctx, "PARADOX", Y2, 190, YEL, show(G_paradox, G_weekend), "palm")
    title(ctx, "WEEKEND TRIP", Y1, 190, YEL, show(G_weekend, G_often), "plane")
    title(ctx, "FULL OF NEW THINGS", Y2, 130, WHITE, show(WT("full") - 0.05, G_often), "sparkles")
    title(ctx, "FEELS LONGER", Y1, 190, GREEN, show(G_often, G_than), "hourglass")
    title(ctx, "LOOKING BACK", Y2, 150, WHITE, show(G_looking, G_than), "eyes")
    title(ctx, "THAN WEEKS", Y1, 210, WHITE, show(G_than, H_want))
    title(ctx, "OF ROUTINE", Y2, 170, CORAL, show(WT("of", 4) - 0.05, H_want), "sleepy")
    title(ctx, "WANT LONGER", Y1, 200, YEL, show(H_want, H_fill))
    title(ctx, "YEARS?", Y2, 190, WHITE, show(WT("years", 1) - 0.05, H_fill), "hourglass")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "NEW THINGS", Y1, 220, YEL, show(H_fill, 1e9), "sparkles")
    title(ctx, "= LONGER YEARS", Y2, 160, CYAN, show(WT("new", 3) - 0.05, 1e9), "hourglass")
    if T >= H_send:
        pill(ctx, "SEND THIS TO SOMEONE", W * 0.46, H * 0.275, CYAN, 50, pk(T, H_send) * e, emoji="phone")
    if T >= H_who:
        pill(ctx, "WHO SAYS IT FLEW BY", W * 0.46, H * 0.335, WHITE, 48, pk(T, H_who) * e, emoji="fast")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = False
    SUNGL[0] = False
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    if _TAG[0]: tag(ctx, _TAG[0], e)
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "brain", "kid", "adult", "study", "math", "trip", "lesson")}
SHORT_SCENES = ["hook", "brain", "kid", "adult", "study", "math", "trip", "lesson"]

def cover(ctx):
    """Affiche : sablier géant + calendriers ailés qui s'envolent ; « TIME SPEEDS UP / AS YOU AGE 😳 » + « HERE'S WHY 🧠 ».
    Tout l'essentiel entre 14 % et 86 % de H (grilles Instagram / TikTok)."""
    T = 0.42
    pbg(ctx, T, "sky", 0.5, 0.52, rays=True)
    for i, (fx, fy, rot, w_) in enumerate(((0.16, 0.45, -0.35, 0.20), (0.82, 0.42, 0.30, 0.22), (0.18, 0.68, 0.25, 0.17), (0.84, 0.68, -0.25, 0.18))):
        calendar(ctx, W * fx, H * fy, W * w_, MONTHS[(i * 3 + 1) % 12], 1 + i * 7, PHOTO_COLS[i], rot, 1.0, 1.0, T + i * 0.13)
    motion_lines(ctx, W * 0.5, H * 0.56, W * 0.26, T, 0.8, WHITE, 14)
    hourglass(ctx, W * 0.5, H * 0.56, W * 0.20, T, 0.62, rot=0.10)
    scrim(ctx, 0.36, 0.60)
    poster_text(ctx, "TIME SPEEDS UP", W * 0.5, H * 0.200, 175 * U, YEL, W * 0.92)
    font(ctx, 170 * U); tw = ctx.text_extents("AS YOU AGE").width; eh = 160 * U
    ew = emo("flushed").get_width() * eh / emo("flushed").get_height() + 36 * U
    f = min(1.0, W * 0.92 / (tw + ew)); x0 = W * 0.5 - (tw + ew) * f / 2
    poster_text(ctx, "AS YOU AGE", x0 + tw * f / 2, H * 0.288, 170 * U * f, WHITE)
    draw_emoji(ctx, "flushed", x0 + tw * f + ew * f - (ew * f - 36 * U * f) / 2, H * 0.284, eh * f)
    pill(ctx, "HERE'S WHY", W * 0.5, H * 0.815, YEL, 70, 1.0, emoji="brain")
