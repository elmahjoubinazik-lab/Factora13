exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 064 (Short seul, 9:16, ≈ 33 s) — « Peeing standing up sprays your bathroom », en DESSINS MAISON.
# Demande de Nazik (2026-12-05) : reprendre le thème d'une vidéo TikTok française (pipi debout / assis) en anglais, sans gros mots,
# avec le même dynamisme : un plan nouveau toutes les ~1,2 s et un fond de couleur différent à chaque plan. Texte, gags et dessins
# 100 % originaux (rien n'est repris de la vidéo de référence). Voix Jessica (Runway eleven_v4) ; mots horodatés = build/words.json
# (faster-whisper ; add_words.py les ajoute à timeline.json). Personnages et aides de dessin repris de l'ép. 063.
# Faits : le jet se fragmente en gouttes à ~6 pouces (≈ 15 cm) de la sortie et les gouttes rebondissent ; debout, le trajet est
# environ 5 fois plus long qu'assis ; meilleure parade selon les chercheurs : s'asseoir (Hurd & Truscott, BYU Splash Lab, APS DFD
# 2013, urètre simulé + caméras ultra-rapides). Hommes avec symptômes urinaires / prostate augmentée : moins d'urine résiduelle
# en position assise (de Jong et al., PLOS ONE 2014, méta-analyse de 11 études ; aucune différence chez les hommes en bonne santé).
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

# ---------------------------------------------------------------- l'homme vu de dos (debout aux toilettes)
def man_back(ctx, x, y, s, T, yf=None, lean=0.04):
    """Homme vu de dos, tourné vers les toilettes (à droite). y = centre de la tête ; yf = niveau du sol."""
    yf = yf or y + 4.4 * s
    ctx.save(); ctx.translate(x, yf); ctx.rotate(lean); ctx.translate(-x, -yf)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); lw = 0.035 * s
    # jambes (pantalon) + chaussures
    for sgn in (-1, 1):
        lx = x + sgn * 0.46 * s
        rrect(ctx, lx - 0.34 * s, y + 2.15 * s, 0.68 * s, yf - y - 2.35 * s, 0.18 * s)
        g = cairo.LinearGradient(lx - 0.34 * s, 0, lx + 0.34 * s, 0); g.add_color_stop_rgb(0, *PANTS_D); g.add_color_stop_rgb(0.5, *PANTS); g.add_color_stop_rgb(1, *PANTS_D)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, lx + 0.05 * s, yf - 0.10 * s, 0.42 * s, 0.20 * s); rgba(ctx, (0.95, 0.30, 0.25), 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, lx + 0.05 * s, yf - 0.16 * s, 0.25 * s, 0.07 * s); rgba(ctx, WHITE, 0.6); ctx.fill()
    # bras (de dos : on ne voit que le haut des bras, les mains sont devant)
    for sgn in (-1, 1):
        limb(ctx, [(x + sgn * 1.02 * s, y + 1.30 * s), (x + sgn * 1.20 * s, y + 1.85 * s), (x + sgn * 0.98 * s, y + 2.18 * s)], 0.34 * s, SHIRT3)
    # dos du t-shirt
    t0 = y + 0.78 * s; t1 = y + 2.42 * s
    ctx.new_path(); ctx.move_to(x - 0.45 * s, t0)
    ctx.curve_to(x - 0.80 * s, t0 + 0.02 * s, x - 1.12 * s, t0 + 0.20 * s, x - 1.16 * s, t0 + 0.62 * s)
    ctx.line_to(x - 1.02 * s, t1); ctx.line_to(x + 1.02 * s, t1)
    ctx.line_to(x + 1.16 * s, t0 + 0.62 * s); ctx.curve_to(x + 1.12 * s, t0 + 0.20 * s, x + 0.80 * s, t0 + 0.02 * s, x + 0.45 * s, t0); ctx.close_path()
    g = cairo.LinearGradient(x - 1.2 * s, 0, x + 1.2 * s, 0); g.add_color_stop_rgb(0, *SHIRT3_D); g.add_color_stop_rgb(0.5, *SHIRT3); g.add_color_stop_rgb(1, *SHIRT3_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x, t0 + 0.25 * s); ctx.line_to(x, t1 - 0.15 * s); ctx.set_line_width(0.03 * s); rgba(ctx, SHIRT3_D, 0.8); ctx.stroke()
    rrect(ctx, x - 0.30 * s, t0 + 0.30 * s, 0.60 * s, 0.34 * s, 0.08 * s); rgba(ctx, WHITE, 0.92); ctx.fill()     # numéro au dos
    text(ctx, "01", x, t0 + 0.47 * s, 0.26 * s, SHIRT3_D)
    # nuque + oreilles + tête (cheveux de dos)
    ctx.rectangle(x - 0.30 * s, y + 0.55 * s, 0.60 * s, 0.35 * s); rgba(ctx, SKIN3_D, 1); ctx.fill()
    for sgn in (-1, 1):
        circle(ctx, x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, SKIN3_D, 1)
        ctx.new_path(); ctx.arc(x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, 0, 2 * math.pi); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.94 * s); rgba(ctx, SKIN3, 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.save(); ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.94 * s); ctx.clip()
    ctx.new_path(); ctx.move_to(x - 1.1 * s, y - 1.2 * s); ctx.line_to(x + 1.1 * s, y - 1.2 * s); ctx.line_to(x + 1.1 * s, y + 0.30 * s)
    for i in range(6):
        xa = x + (1.0 - (i + 0.5) / 3.0) * s
        ctx.curve_to(xa + 0.10 * s, y + 0.58 * s, xa - 0.20 * s, y + 0.58 * s, xa - 0.33 * s, y + 0.40 * s)
    ctx.line_to(x - 1.1 * s, y + 0.30 * s); ctx.close_path()
    hg = cairo.LinearGradient(0, y - s, 0, y + 0.6 * s); hg.add_color_stop_rgb(0, *mix(HAIR3, WHITE, 0.15)); hg.add_color_stop_rgb(1, *HAIR3)
    ctx.set_source(hg); ctx.fill()
    for i in range(4):   # mèches
        ctx.new_path(); ctx.move_to(x - 0.5 * s + i * 0.3 * s, y - 0.75 * s); ctx.curve_to(x - 0.4 * s + i * 0.3 * s, y - 0.3 * s, x - 0.55 * s + i * 0.3 * s, y, x - 0.45 * s + i * 0.3 * s, y + 0.25 * s)
        ctx.set_line_width(0.03 * s); rgba(ctx, WHITE, 0.18); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.94 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.restore()
    return (x + 0.98 * s, y + 2.32 * s)       # origine (cachée) du jet, côté droit des hanches

# ---------------------------------------------------------------- toilettes (personnage)
def toilet(ctx, x, y, s, T, face=None, look=(0, 0), lid_up=True, target=0.0, seat_drops=0.0):
    """Toilettes vues de face. (x, y) = centre du rebord ; s = demi-largeur de la cuvette. face : None | smile | shock | grimace | joy."""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); lw = 0.035 * s
    # réservoir
    rrect(ctx, x - 0.80 * s, y - 1.58 * s, 1.60 * s, 1.12 * s, 0.16 * s)
    g = cairo.LinearGradient(x - 0.8 * s, 0, x + 0.8 * s, 0); g.add_color_stop_rgb(0, *PORC_D); g.add_color_stop_rgb(0.45, *PORC); g.add_color_stop_rgb(1, *PORC_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.88 * s, y - 1.70 * s, 1.76 * s, 0.20 * s, 0.08 * s); rgba(ctx, PORC, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x + 0.50 * s, y - 1.74 * s, 0.09 * s, LINE, 1); circle(ctx, x + 0.50 * s, y - 1.74 * s, 0.065 * s, (0.75, 0.80, 0.92), 1)
    if face:
        for sgn in (-1, 1):
            eye(ctx, x + sgn * 0.30 * s, y - 1.05 * s, 0.62 * s, "shock" if face == "shock" else ("joy" if face == "joy" else "open"), T, look,
                lid=(0.45 if face == "grimace" else 0.0), skin=PORC)
            ctx.new_path(); ell(ctx, x + sgn * 0.56 * s, y - 0.78 * s, 0.09 * s, 0.05 * s); rgba(ctx, (1.0, 0.45, 0.55), 0.6); ctx.fill()
        my = y - 0.68 * s
        if face == "shock":
            ctx.new_path(); ell(ctx, x, my, 0.10 * s, 0.12 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        elif face == "grimace":   # bouche en zigzag (dégoût)
            ctx.new_path(); ctx.move_to(x - 0.16 * s, my)
            for i in range(1, 7): ctx.line_to(x - 0.16 * s + i * 0.0533 * s, my + (0.05 if i % 2 else -0.03) * s)
            ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
        else:
            ctx.new_path(); ctx.arc(x, my - 0.06 * s, 0.10 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    # couvercle relevé (derrière la cuvette)
    if lid_up:
        rrect(ctx, x - 0.86 * s, y - 0.52 * s, 1.72 * s, 0.30 * s, 0.12 * s); rgba(ctx, PORC_D, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    # corps de la cuvette + pied
    ctx.new_path(); ctx.move_to(x - 1.0 * s, y)
    ctx.curve_to(x - 1.0 * s, y + 0.70 * s, x - 0.55 * s, y + 0.88 * s, x - 0.42 * s, y + 1.00 * s)
    ctx.line_to(x - 0.50 * s, y + 1.22 * s); ctx.line_to(x + 0.50 * s, y + 1.22 * s); ctx.line_to(x + 0.42 * s, y + 1.00 * s)
    ctx.curve_to(x + 0.55 * s, y + 0.88 * s, x + 1.0 * s, y + 0.70 * s, x + 1.0 * s, y); ctx.close_path()
    g = cairo.LinearGradient(x - s, 0, x + s, 0); g.add_color_stop_rgb(0, *PORC_D); g.add_color_stop_rgb(0.4, *PORC); g.add_color_stop_rgb(1, *PORC_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    # abattant (anneau) + eau
    ctx.new_path(); ell(ctx, x, y, 1.04 * s, 0.40 * s); rgba(ctx, PORC, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x, y + 0.02 * s, 0.76 * s, 0.25 * s)
    gw = cairo.RadialGradient(x, y + 0.04 * s, 0.05 * s, x, y + 0.02 * s, 0.8 * s); gw.add_color_stop_rgb(0, *mix(WATER, PEE, 0.25)); gw.add_color_stop_rgb(1, *mix(WATER, (0.1, 0.4, 0.8), 0.35))
    ctx.set_source(gw); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 0.8); ctx.stroke()
    if target > 0:   # cible dans l'eau (« perfect aim »)
        for i, col in enumerate((CORAL, WHITE, CORAL, WHITE)):
            ctx.new_path(); ell(ctx, x, y + 0.03 * s, 0.50 * s * (1 - i * 0.24) * target, 0.16 * s * (1 - i * 0.24) * target); rgba(ctx, col, 0.95); ctx.fill()
    # reflet
    ctx.new_path(); ell(ctx, x - 0.55 * s, y + 0.45 * s, 0.10 * s, 0.22 * s, 0.3); rgba(ctx, WHITE, 0.7); ctx.fill()
    if seat_drops > 0:   # gouttelettes sur l'abattant
        rr = _rnd.Random(7)
        for i in range(14):
            an = rr.uniform(0, 2 * math.pi); vis = clamp(seat_drops * 14 - i)
            if vis <= 0: continue
            dx, dy = 0.92 * s * math.cos(an), 0.34 * s * math.sin(an)
            ctx.new_path(); ell(ctx, x + dx, y + dy, 0.05 * s * vis, 0.035 * s * vis); rgba(ctx, PEE_D, 0.95); ctx.fill()
    return (x, y + 0.03 * s)

def stream(ctx, p0, c, p1, w, T, brk=1.0, a=1.0):
    """Jet doré (courbe de Bézier p0 → p1) ; brk = fraction de la courbe où le jet se brise en gouttes."""
    if a <= 0: return
    def P(t):
        u = 1 - t
        return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])
    n = 60; nb = int(n * clamp(brk))
    if nb >= 2:
        ctx.new_path(); ctx.move_to(*P(0))
        for i in range(1, nb + 1): ctx.line_to(*P(i / n))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(w + 8 * U); rgba(ctx, LINE, 0.85 * a); ctx.stroke_preserve()
        ctx.set_line_width(w); rgba(ctx, PEE, a); ctx.stroke_preserve()
        ctx.set_dash([w * 1.2, w * 1.6], -T * 900 * U); ctx.set_line_width(w * 0.30); rgba(ctx, WHITE, 0.75 * a); ctx.stroke(); ctx.set_dash([])
    if brk < 1:   # gouttes : le jet se brise (perles qui défilent le long de la courbe)
        sp = 0.035; off = (T * 2.2) % sp
        t = brk + off
        while t < 1.0:
            q = P(t); r = w * (0.62 + 0.10 * math.sin(t * 90))
            circle(ctx, q[0], q[1], r + 4 * U, LINE, 0.85 * a); circle(ctx, q[0], q[1], r, PEE, a)
            circle(ctx, q[0] - r * 0.3, q[1] - r * 0.3, r * 0.30, WHITE, 0.8 * a)
            t += sp

def spray(ctx, x, y, T, n=18, spread=1.0, height=1.0, size=1.0, a=1.0, seed=3, rate=1.1, down=False):
    """Gouttelettes qui rebondissent hors de la cuvette (paraboles en boucle)."""
    if a <= 0: return
    rr = _rnd.Random(seed)
    for i in range(n):
        an = rr.uniform(-0.95, 0.95) * spread; v = rr.uniform(0.55, 1.0); ph0 = rr.random(); r0 = rr.uniform(9, 18) * size * U
        ph = (T * rate + ph0) % 1.0
        dx = math.sin(an) * v * W * 0.30 * spread * ph
        dy = -math.cos(an) * v * H * 0.16 * height * ph + H * 0.20 * height * ph * ph
        if down: dy = abs(dy)
        al = a * (1 - ph ** 3)
        circle(ctx, x + dx, y + dy, r0 + 3 * U, LINE, 0.7 * al); circle(ctx, x + dx, y + dy, r0, PEE, al)
        circle(ctx, x + dx - r0 * 0.3, y + dy - r0 * 0.3, r0 * 0.3, WHITE, 0.8 * al)

def puddle_spots(ctx, x0, x1, y0, y1, k, n=16, seed=5, size=1.0):
    rr = _rnd.Random(seed)
    for i in range(n):
        vis = clamp(k * n - i)
        px, py = rr.uniform(x0, x1), rr.uniform(y0, y1); r = rr.uniform(14, 30) * size * U
        if vis <= 0: continue
        ctx.new_path(); ell(ctx, px, py, r * vis * 1.5, r * vis * 0.75); rgba(ctx, PEE_D, 0.95); ctx.fill()
        ctx.new_path(); ell(ctx, px - r * 0.4, py - r * 0.2, r * 0.35 * vis, r * 0.18 * vis); rgba(ctx, WHITE, 0.7); ctx.fill()

# ---------------------------------------------------------------- l'homme assis (vu de face)
def guy_sit(ctx, x, y, s, T, expr="happy", arms="knees", who=3, toilet_s=None, shake=0.0):
    """Homme assis sur les toilettes, vu de face. y = centre de la tête."""
    ts = toilet_s or 1.25 * s
    ty = y + 2.55 * s                    # rebord de la cuvette (au niveau des hanches)
    sk, skd, sh, shd = (SKIN3, SKIN3_D, SHIRT3, SHIRT3_D) if who == 3 else (SKIN2, SKIN2_D, SHIRT4, SHIRT4_D)
    # réservoir derrière les épaules
    rrect(ctx, x - 0.80 * ts, ty - 1.58 * ts, 1.60 * ts, 1.12 * ts, 0.16 * ts); rgba(ctx, PORC, 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * ts); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.88 * ts, ty - 1.70 * ts, 1.76 * ts, 0.20 * ts, 0.08 * ts); rgba(ctx, PORC, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    # cuvette (devant les hanches)
    ctx.new_path(); ctx.move_to(x - 1.0 * ts, ty)
    ctx.curve_to(x - 1.0 * ts, ty + 0.70 * ts, x - 0.55 * ts, ty + 0.88 * ts, x - 0.42 * ts, ty + 1.00 * ts)
    ctx.line_to(x - 0.50 * ts, ty + 1.22 * ts); ctx.line_to(x + 0.50 * ts, ty + 1.22 * ts); ctx.line_to(x + 0.42 * ts, ty + 1.00 * ts)
    ctx.curve_to(x + 0.55 * ts, ty + 0.88 * ts, x + 1.0 * ts, ty + 0.70 * ts, x + 1.0 * ts, ty); ctx.close_path()
    g = cairo.LinearGradient(x - ts, 0, x + ts, 0); g.add_color_stop_rgb(0, *PORC_D); g.add_color_stop_rgb(0.4, *PORC); g.add_color_stop_rgb(1, *PORC_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.035 * ts); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x, ty, 1.04 * ts, 0.30 * ts); rgba(ctx, PORC, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    # torse + bras + tête (kid() avec le personnage n° 3)
    kid(ctx, x, y, s, T, expr, {"knees": "down", "thumbs": "up", "phone": "down"}.get(arms, "down"), who=who, bottom=ty + 0.05 * s, shake=shake)
    # cuisses (vers nous) + jambes + chaussures
    for sgn in (-1, 1):
        kx = x + sgn * 0.55 * s
        ctx.new_path(); ell(ctx, kx, ty + 0.25 * s, 0.50 * s, 0.42 * s); rgba(ctx, PANTS, 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
        rrect(ctx, kx - 0.36 * s, ty + 0.40 * s, 0.72 * s, 1.55 * s, 0.18 * s); rgba(ctx, PANTS_D, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, kx + sgn * 0.08 * s, ty + 2.02 * s, 0.46 * s, 0.22 * s); rgba(ctx, (0.95, 0.30, 0.25), 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, kx + sgn * 0.08 * s, ty + 1.95 * s, 0.26 * s, 0.07 * s); rgba(ctx, WHITE, 0.6); ctx.fill()
    return ty

# ---------------------------------------------------------------- objets
def ruler(ctx, x, y0, y1, a=1.0):
    """Règle verticale « 6 IN » (≈ 15 cm) à côté du jet."""
    if a <= 0: return
    w = W * 0.07
    rrect(ctx, x - w / 2, y0, w, y1 - y0, 10 * U); rgba(ctx, LINE, a); ctx.set_line_width(10 * U); ctx.stroke_preserve(); rgba(ctx, YEL, a); ctx.fill()
    for i in range(25):
        yy = y0 + (y1 - y0) * i / 24
        ctx.new_path(); ctx.move_to(x - w / 2, yy); ctx.line_to(x - w / 2 + (w * 0.55 if i % 4 == 0 else w * 0.28), yy); ctx.set_line_width(5 * U); rgba(ctx, LINE, a); ctx.stroke()
    for i in range(7):
        text(ctx, str(i), x + w * 0.22, y0 + (y1 - y0) * i / 6 + (12 * U if i == 0 else 0) - (12 * U if i == 6 else 0), 26 * U, LINE, a)

def hs_camera(ctx, x, y, s, T, a=1.0):
    """Caméra ultra-rapide sur trépied (objectif vers la droite), voyant REC qui clignote."""
    for dx in (-0.55, 0.0, 0.55):
        ctx.new_path(); ctx.move_to(x, y + 0.45 * s); ctx.line_to(x + dx * s * 1.3, y + 2.2 * s); ctx.set_line_width(0.10 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, a); ctx.stroke()
    rrect(ctx, x - 0.85 * s, y - 0.55 * s, 1.50 * s, 1.05 * s, 0.14 * s); rgba(ctx, LINE, a); ctx.set_line_width(12 * U); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, y - 0.55 * s, 0, y + 0.5 * s); g.add_color_stop_rgb(0, 0.40, 0.44, 0.60); g.add_color_stop_rgb(1, 0.16, 0.18, 0.30); ctx.set_source(g); ctx.fill()
    rrect(ctx, x + 0.62 * s, y - 0.38 * s, 0.42 * s, 0.70 * s, 0.08 * s); rgba(ctx, (0.25, 0.28, 0.40), a); ctx.fill_preserve(); rgba(ctx, LINE, a); ctx.stroke()
    circle(ctx, x + 1.10 * s, y - 0.03 * s, 0.40 * s, LINE, a); circle(ctx, x + 1.10 * s, y - 0.03 * s, 0.33 * s, (0.12, 0.30, 0.60), a)
    circle(ctx, x + 1.10 * s, y - 0.03 * s, 0.18 * s, (0.30, 0.75, 1.0), a); circle(ctx, x + 1.02 * s, y - 0.12 * s, 0.07 * s, WHITE, 0.9 * a)
    on = 1.0 if (T * 2.2) % 1 < 0.6 else 0.25
    circle(ctx, x - 0.60 * s, y - 0.32 * s, 0.09 * s, (1.0, 0.15, 0.20), on * a)
    text(ctx, "REC", x - 0.25 * s, y - 0.32 * s, 0.17 * s, WHITE, a)

def film_frames(ctx, x, y, w, T, a=1.0):
    """Pellicule de 3 images : le jet → les gouttes → le rebond (ralenti)."""
    if a <= 0: return
    h = w * 0.42; fw = w / 3
    rrect(ctx, x - w / 2 - 20 * U, y - h / 2 - 50 * U, w + 40 * U, h + 100 * U, 20 * U); rgba(ctx, (0.08, 0.08, 0.12), a); ctx.fill()
    for i in range(14):
        rrect(ctx, x - w / 2 + i * w / 14 + 8 * U, y - h / 2 - 38 * U, 28 * U, 22 * U, 5 * U); rgba(ctx, WHITE, 0.85 * a); ctx.fill()
        rrect(ctx, x - w / 2 + i * w / 14 + 8 * U, y + h / 2 + 16 * U, 28 * U, 22 * U, 5 * U); rgba(ctx, WHITE, 0.85 * a); ctx.fill()
    for j in range(3):
        fx = x - w / 2 + j * fw
        rrect(ctx, fx + 10 * U, y - h / 2, fw - 20 * U, h, 10 * U); rgba(ctx, (0.75, 0.92, 1.0), a); ctx.fill()
        ctx.save(); rrect(ctx, fx + 10 * U, y - h / 2, fw - 20 * U, h, 10 * U); ctx.clip()
        wy = y + h * 0.28; cx_ = fx + fw / 2
        ctx.rectangle(fx, wy, fw, h); rgba(ctx, (0.20, 0.55, 0.95), a); ctx.fill()
        if j == 0: stream(ctx, (cx_, y - h / 2), (cx_, y), (cx_, wy), 24 * U, T, 1.0, a)
        if j == 1: stream(ctx, (cx_, y - h / 2), (cx_, y), (cx_, wy), 24 * U, T, 0.35, a)
        if j == 2:
            for (dx, dy, r) in ((-0.22, -0.10, 14), (0.18, -0.20, 12), (-0.05, -0.30, 16), (0.28, -0.02, 10), (-0.30, -0.25, 9)):
                circle(ctx, cx_ + dx * fw, wy + dy * h, r * U + 3 * U, LINE, a); circle(ctx, cx_ + dx * fw, wy + dy * h, r * U, PEE, a)
            ctx.new_path(); ctx.move_to(cx_ - fw * 0.25, wy); ctx.curve_to(cx_ - fw * 0.12, wy - h * 0.18, cx_ + fw * 0.12, wy - h * 0.18, cx_ + fw * 0.25, wy)
            ctx.set_line_width(8 * U); rgba(ctx, WHITE, 0.9 * a); ctx.stroke()
        ctx.restore()

def bladder(ctx, x, y, s, T, lvl=0.7, mood="smile", prost=0.0, drip=0.0, squeeze=0.0):
    """Vessie mignonne (schéma simplifié) : ballon avec liquide doré au niveau lvl ; prost = prostate qui grossit autour du canal."""
    # canal (urètre) qui descend
    tw = 0.20 * s * (1 - 0.55 * squeeze)
    ctx.new_path(); ctx.move_to(x, y + 0.85 * s); ctx.line_to(x, y + 2.25 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(0.24 * s + 8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.24 * s); rgba(ctx, BLAD, 1); ctx.stroke()
    if drip > 0:
        ph = (T * 1.8) % 1
        circle(ctx, x, y + 2.35 * s + ph * 0.5 * s, 0.08 * s, PEE, drip * (1 - ph))
    if prost > 0:   # prostate : anneau violet qui serre le canal
        pr = 0.34 * s * (1 + 0.9 * prost)
        glow(ctx, x, y + 1.38 * s, pr * 1.6, PROST, 0.35 * prost)
        ctx.new_path(); ell(ctx, x, y + 1.38 * s, pr, pr * 0.72); rgba(ctx, LINE, 1); ctx.fill()
        ctx.new_path(); ell(ctx, x, y + 1.38 * s, pr - 8 * U, pr * 0.72 - 8 * U)
        g = cairo.RadialGradient(x - pr * 0.3, y + 1.25 * s, pr * 0.1, x, y + 1.38 * s, pr); g.add_color_stop_rgb(0, *mix(PROST, WHITE, 0.35)); g.add_color_stop_rgb(1, *mix(PROST, (0, 0, 0), 0.25))
        ctx.set_source(g); ctx.fill()
        ctx.new_path(); ctx.move_to(x, y + 1.38 * s - pr * 0.72); ctx.line_to(x, y + 1.38 * s + pr * 0.72)
        ctx.set_line_width(tw + 6 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(tw); rgba(ctx, BLAD, 1); ctx.stroke()
        if squeeze > 0:   # flèches qui serrent
            for sgn in (-1, 1):
                ax = x + sgn * (pr + 0.35 * s + 0.05 * s * math.sin(T * 9))
                ctx.new_path(); ctx.move_to(ax + sgn * 0.25 * s, y + 1.38 * s); ctx.line_to(ax, y + 1.38 * s)
                ctx.set_line_width(0.07 * s); rgba(ctx, CORAL, squeeze); ctx.stroke()
                ctx.new_path(); ctx.move_to(ax, y + 1.38 * s); ctx.line_to(ax + sgn * 0.12 * s, y + 1.27 * s); ctx.line_to(ax + sgn * 0.12 * s, y + 1.49 * s); ctx.close_path(); rgba(ctx, CORAL, squeeze); ctx.fill()
    # ballon
    def shape():
        ctx.new_path(); ctx.move_to(x, y - 1.0 * s)
        ctx.curve_to(x + 1.10 * s, y - 1.0 * s, x + 1.15 * s, y + 0.30 * s, x + 0.30 * s, y + 0.88 * s)
        ctx.line_to(x - 0.30 * s, y + 0.88 * s)
        ctx.curve_to(x - 1.15 * s, y + 0.30 * s, x - 1.10 * s, y - 1.0 * s, x, y - 1.0 * s); ctx.close_path()
    glow(ctx, x, y, 1.5 * s, BLAD, 0.40)
    shape(); ctx.set_line_width(0.08 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.RadialGradient(x - 0.4 * s, y - 0.5 * s, 0.1 * s, x, y, 1.3 * s); g.add_color_stop_rgb(0, *mix(BLAD, WHITE, 0.45)); g.add_color_stop_rgb(1, *BLAD_D); ctx.set_source(g); ctx.fill()
    if lvl > 0:   # liquide doré (surface qui ondule)
        ctx.save(); shape(); ctx.clip()
        ly = y + 0.88 * s - lvl * 1.88 * s
        ctx.new_path(); ctx.move_to(x - 1.3 * s, ly)
        for i in range(21):
            xx = x - 1.3 * s + i * 0.13 * s
            ctx.line_to(xx, ly + 0.04 * s * math.sin(T * 6 + i * 0.9))
        ctx.line_to(x + 1.3 * s, y + 1.2 * s); ctx.line_to(x - 1.3 * s, y + 1.2 * s); ctx.close_path(); rgba(ctx, PEE, 0.85); ctx.fill()
        ctx.restore()
    ctx.new_path(); ell(ctx, x - 0.48 * s, y - 0.55 * s, 0.16 * s, 0.09 * s, -0.6); rgba(ctx, WHITE, 0.7); ctx.fill()
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.33 * s, y - 0.20 * s, 0.85 * s, {"shock": "shock", "joy": "joy"}.get(mood, "open"), T, (0, 0), 0.40 if mood == "tired" else 0.0, BLAD)
        ctx.new_path(); ell(ctx, x + sgn * 0.60 * s, y + 0.08 * s, 0.11 * s, 0.06 * s); rgba(ctx, (1.0, 0.30, 0.45), 0.55); ctx.fill()
    my = y + 0.20 * s
    if mood in ("shock", "tired"):
        ctx.new_path(); ell(ctx, x, my, 0.09 * s, 0.11 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood == "joy":
        ctx.new_path(); ctx.move_to(x - 0.16 * s, my - 0.05 * s); ctx.curve_to(x - 0.10 * s, my + 0.16 * s, x + 0.10 * s, my + 0.16 * s, x + 0.16 * s, my - 0.05 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.06 * s, 0.09 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()

def gift(ctx, x, y, s, T, k):
    """Cadeau « BONUS » qui s'ouvre (couvercle qui saute, étoiles)."""
    lift = ease(clamp(k * 2.5)) * 0.9 * s; rot = -0.35 * ease(clamp(k * 2.5))
    if k > 0.15:
        for i in range(10):
            an = -math.pi / 2 + (i - 4.5) * 0.28; ph = clamp((k - 0.15) * 2.2)
            star_path(ctx, x + math.cos(an) * s * 1.6 * ph, y - 0.5 * s + math.sin(an) * s * 1.5 * ph, 26 * U); rgba(ctx, (YEL, CYAN, PINK, GREEN, WHITE)[i % 5], 1 - ph * 0.5); ctx.fill()
    rrect(ctx, x - 0.85 * s, y - 0.40 * s, 1.70 * s, 1.30 * s, 0.10 * s); rgba(ctx, LINE, 1); ctx.set_line_width(12 * U); ctx.stroke_preserve(); rgba(ctx, CORAL, 1); ctx.fill()
    ctx.rectangle(x - 0.14 * s, y - 0.40 * s, 0.28 * s, 1.30 * s); rgba(ctx, YEL, 1); ctx.fill()
    ctx.save(); ctx.translate(x - 0.95 * s, y - 0.40 * s - lift); ctx.rotate(rot)
    rrect(ctx, 0, -0.30 * s, 1.90 * s, 0.34 * s, 0.08 * s); rgba(ctx, LINE, 1); ctx.set_line_width(12 * U); ctx.stroke_preserve(); rgba(ctx, CORAL, 1); ctx.fill()
    ctx.rectangle(0.81 * s, -0.30 * s, 0.28 * s, 0.34 * s); rgba(ctx, YEL, 1); ctx.fill()
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, 0.95 * s + sgn * 0.22 * s, -0.42 * s, 0.24 * s, 0.13 * s, sgn * 0.5); rgba(ctx, YEL, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.restore()

def phone(ctx, x, y, s, T, k=1.0):
    """Téléphone : message « 🚽💦 » envoyé (bulle qui monte)."""
    rrect(ctx, x - 0.55 * s, y - 1.0 * s, 1.10 * s, 2.0 * s, 0.18 * s); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, x - 0.47 * s, y - 0.88 * s, 0.94 * s, 1.76 * s, 0.12 * s); rgba(ctx, (0.92, 0.96, 1.0), 1); ctx.fill()
    by = y + 0.45 * s - 0.55 * s * ease(clamp(k * 1.5))
    rrect(ctx, x - 0.32 * s, by - 0.22 * s, 0.70 * s, 0.44 * s, 0.18 * s); rgba(ctx, (0.20, 0.60, 1.0), 1); ctx.fill()
    draw_emoji(ctx, "toilet", x - 0.10 * s, by, 0.28 * s); draw_emoji(ctx, "sweat", x + 0.18 * s, by, 0.24 * s)
    circle(ctx, x + 0.30 * s, y + 0.70 * s, 0.11 * s, (0.20, 0.60, 1.0), 1)
    ctx.new_path(); ctx.move_to(x + 0.25 * s, y + 0.64 * s); ctx.line_to(x + 0.36 * s, y + 0.70 * s); ctx.line_to(x + 0.25 * s, y + 0.76 * s); ctx.close_path(); rgba(ctx, WHITE, 1); ctx.fill()

# ---------------------------------------------------------------- plans
_TAG = [False]
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

MX, MY, MS = 0.29, 0.290, 0.160      # l'homme debout (image 1)
TX, TY, TS = 0.725, 0.540, 0.195     # les toilettes (image 1)
FLOOR_Y = 0.672

def stand_scene(ctx, T, lt, k, bgname="sky", face=None, brk=1.0, spr=0.0, target=0.0, seat=0.0):
    pbg(ctx, T, bgname, 0.5, 0.45, rays=True)
    floor(ctx, H * FLOOR_Y, T)
    tx, ty = W * TX, H * TY; ts = W * TS
    wx, wy = toilet(ctx, tx, ty, ts, T, face=face, look=(-0.6, 0.3), target=target, seat_drops=seat)
    o = man_back(ctx, W * MX, H * MY, W * MS, T, yf=H * (FLOOR_Y + 0.025))
    stream(ctx, o, (lerp(o[0], wx, 0.55), o[1] - H * 0.07), (wx + 0.05 * ts, wy - 0.02 * ts), 26 * U, T, brk)
    if spr > 0: spray(ctx, wx, wy - 0.05 * ts, T, 20, 1.0, 1.0, 1.0, spr, 3, 1.15)
    if seat > 0: puddle_spots(ctx, W * 0.45, W * 0.98, H * 0.70, H * 0.80, seat, 10, 9)

def sh_open(ctx, T, lt, k):         # image 1 : il vise, ça éclabousse déjà
    stand_scene(ctx, T, lt, k, "sky", None, 0.62, 0.9, 1.0)
def sh_target(ctx, T, lt, k):       # « perfect aim » : la cible dans l'eau, en plein dans le mille
    pbg(ctx, T, "sun", 0.5, 0.45, rays=True)
    tx, ty, ts = W * 0.46, H * 0.535, W * 0.33
    wx, wy = toilet(ctx, tx, ty, ts, T, target=1.0)
    stream(ctx, (W * -0.10, H * 0.22), (W * 0.20, H * 0.20), (wx, wy), 34 * U, T, 1.0)
    draw_emoji(ctx, "target", W * 0.80, H * 0.30, 160 * U, 0.95)
def sh_proud(ctx, T, lt, k):        # « peeing standing up » : de dos, bien droit, petit cœur de fierté
    stand_scene(ctx, T, lt, k, "mint", None, 1.0, 0.0, 1.0)
    draw_emoji(ctx, "cool", W * 0.57, H * 0.27, 130 * U)
def sh_spray(ctx, T, lt, k):        # « sprays your bathroom » : les toilettes ont des yeux… et prennent tout
    pbg(ctx, T, "pink", 0.5, 0.45, rays=True)
    floor(ctx, H * 0.66, T)
    tx, ty, ts = W * 0.46, H * 0.56, W * 0.30
    wx, wy = toilet(ctx, tx, ty, ts, T, face="shock", seat_drops=clamp(lt / 1.2))
    stream(ctx, (W * -0.10, H * 0.30), (W * 0.18, H * 0.28), (wx - 0.1 * ts, wy), 30 * U, T, 0.75)
    spray(ctx, wx, wy - 0.05 * ts, T, 34, 1.6, 1.3, 1.4, 1.0, 11, 1.3)
    puddle_spots(ctx, W * 0.05, W * 0.95, H * 0.70, H * 0.80, clamp(lt / 1.5), 14, 4)
def sh_ruler(ctx, T, lt, k):        # « about six inches out » : règle à côté du jet (encore continu)
    pbg(ctx, T, "lav", 0.5, 0.40)
    x = W * 0.44; y0, y1 = H * 0.24, H * 0.58
    ruler(ctx, W * 0.66, y0, y1)
    stream(ctx, (x, H * 0.18), (x, H * 0.40), (x, H * 0.74), 44 * U, T, lerp(0.75, 0.62, clamp(lt / 1.0)))
    ctx.new_path(); ctx.move_to(W * 0.58, y0); ctx.line_to(W * 0.52, y0); ctx.move_to(W * 0.58, y1); ctx.line_to(W * 0.52, y1)
    ctx.set_line_width(8 * U); rgba(ctx, WHITE, 0.95); ctx.stroke()
    _TAG[0] = "Simplified illustration"
def sh_breakup(ctx, T, lt, k):      # « breaks into drops » : gros plan, le jet se brise en perles
    pbg(ctx, T, "peach", 0.5, 0.40, rays=True)
    x = W * 0.46
    stream(ctx, (x, H * 0.10), (x, H * 0.35), (x, H * 0.70), 70 * U, T, lerp(0.55, 0.32, clamp(lt / 1.2)))
    draw_emoji(ctx, "eyes", W * 0.78, H * 0.34, 150 * U)
    _TAG[0] = "Simplified illustration"
def sh_hit(ctx, T, lt, k):          # « they hit the water » : grosses gouttes, couronne, rebond
    pbg(ctx, T, "cyan", 0.5, 0.40)
    wy = H * 0.52
    ctx.rectangle(0, wy, W, H - wy); g = cairo.LinearGradient(0, wy, 0, H); g.add_color_stop_rgb(0, 0.40, 0.78, 1.0); g.add_color_stop_rgb(1, 0.05, 0.30, 0.75); ctx.set_source(g); ctx.fill()
    ctx.rectangle(0, wy - 6 * U, W, 12 * U); rgba(ctx, WHITE, 0.9); ctx.fill()
    x = W * 0.46
    for i in range(3):
        ph = (T * 1.5 + i / 3) % 1
        yy = H * 0.16 + ph * (wy - H * 0.16)
        circle(ctx, x, yy, 52 * U, LINE, 0.9); circle(ctx, x, yy, 46 * U, PEE, 1); circle(ctx, x - 14 * U, yy - 14 * U, 14 * U, WHITE, 0.8)
    ph = (T * 1.5) % 1   # couronne
    for j in range(11):
        an = math.pi + j * math.pi / 10
        r = W * (0.10 + 0.14 * ph)
        circle(ctx, x + r * math.cos(an), wy + r * 0.45 * math.sin(an) - 40 * U * ph, 26 * U * (1 - ph * 0.5), WHITE, 1 - ph)
    spray(ctx, x, wy - 10 * U, T, 16, 1.0, 0.9, 1.3, 1.0, 51, 1.5)
    for i in range(3):
        pr = (T * 1.2 + i / 3) % 1
        ctx.new_path(); ell(ctx, x, wy + 30 * U, W * 0.10 + W * 0.34 * pr, 30 * U + 70 * U * pr); ctx.set_line_width(9 * U); rgba(ctx, WHITE, 0.6 * (1 - pr)); ctx.stroke()
def sh_bounce(ctx, T, lt, k):       # « …and bounce right back out » : les gouttes sortent de la cuvette, vers nous
    pbg(ctx, T, "coral", 0.5, 0.55, rays=True)
    tx, ty, ts = W * 0.46, H * 0.57, W * 0.33
    wx, wy = toilet(ctx, tx, ty, ts, T, face="shock", look=(0, -0.8))
    spray(ctx, wx, wy - 0.05 * ts, T, 30, 1.5, 1.6, 1.8, 1.0, 21, 1.4)
    for i in range(4):   # grosses gouttes qui « sortent de l'écran », sur les côtés
        ph = (T * 0.9 + i / 4) % 1; sg = -1 if i % 2 else 1
        r = (16 + 80 * ph ** 2) * U; px = wx + sg * W * (0.10 + 0.40 * ph); py = wy - H * 0.12 * ph + H * 0.10 * ph * ph
        circle(ctx, px, py, r + 5 * U, LINE, 0.8 * (1 - ph)); circle(ctx, px, py, r, PEE, 1 - ph * 0.6)
def sh_seat(ctx, T, lt, k):         # « onto the seat » : abattant constellé, toilettes dégoûtées
    pbg(ctx, T, "sun", 0.5, 0.45)
    tx, ty, ts = W * 0.46, H * 0.56, W * 0.36
    toilet(ctx, tx, ty, ts, T, face="grimace", seat_drops=0.2 + clamp(lt / 0.8))
    draw_emoji(ctx, "grimace", W * 0.82, H * 0.30, 150 * U)
def sh_floor(ctx, T, lt, k):        # « the floor » : les taches apparaissent sur le carrelage
    pbg(ctx, T, "mint", 0.5, 0.30)
    floor(ctx, H * 0.47, T)
    toilet(ctx, W * 0.46, H * 0.43, W * 0.22, T, face="shock", look=(0, 0.8))
    puddle_spots(ctx, W * 0.04, W * 0.94, H * 0.53, H * 0.68, clamp(lt / 0.9), 20, 12, 1.5)
    spray(ctx, W * 0.46, H * 0.43, T, 14, 1.8, 0.6, 1.0, 0.9, 33, 1.2, down=True)
def sh_socks(ctx, T, lt, k):        # « even your socks » : chaussettes de sport tachées
    pbg(ctx, T, "lav", 0.5, 0.40)
    floor(ctx, H * 0.60, T)
    for sgn in (-1, 1):
        fx = W * 0.44 + sgn * W * 0.16
        rrect(ctx, fx - W * 0.085, H * 0.10, W * 0.17, H * 0.21, 24 * U); rgba(ctx, PANTS, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
        # jambe de la chaussette + pied (tourné vers l'extérieur)
        ctx.new_path(); ctx.move_to(fx - W * 0.07, H * 0.29); ctx.line_to(fx - W * 0.07, H * 0.55)
        ctx.curve_to(fx - W * 0.07, H * 0.60, fx + sgn * W * 0.02, H * 0.615, fx + sgn * W * 0.10, H * 0.61)
        ctx.curve_to(fx + sgn * W * 0.15, H * 0.605, fx + sgn * W * 0.15, H * 0.565, fx + sgn * W * 0.10, H * 0.555)
        ctx.line_to(fx + W * 0.07, H * 0.55); ctx.line_to(fx + W * 0.07, H * 0.29); ctx.close_path()
        rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
        for j, col in enumerate((CORAL, CYAN)):   # rayures du revers
            ctx.rectangle(fx - W * 0.07 + 4 * U, H * (0.310 + j * 0.022), W * 0.14 - 8 * U, H * 0.012); rgba(ctx, col, 1); ctx.fill()
        puddle_spots(ctx, fx - W * 0.06, fx + W * 0.07, H * 0.37, H * 0.59, clamp(lt / 0.9), 7, 40 + sgn, 1.0)
    spray(ctx, W * 0.44, H * 0.22, T, 12, 1.2, 0.5, 1.0, 0.9, 77, 1.3, down=True)
    draw_emoji(ctx, "scream", W * 0.84, H * 0.40, 170 * U * (0.9 + 0.1 * math.sin(T * 12)))
def sh_lab(ctx, T, lt, k):          # « scientists filmed it » : la chercheuse et sa caméra ultra-rapide
    pbg(ctx, T, "cyan", 0.5, 0.40)
    floor(ctx, H * 0.64, T, (0.95, 0.97, 1.0), (0.70, 0.86, 0.95))
    kid(ctx, W * 0.24, H * 0.33, W * 0.13, T, "happy", "down", who=2, bottom=H * 0.66, coat=True, goggles=True)
    hs_camera(ctx, W * 0.52, H * 0.44, W * 0.09, T)
    toilet(ctx, W * 0.82, H * 0.52, W * 0.13, T)
    stream(ctx, (W * 0.98, H * 0.34), (W * 0.90, H * 0.34), (W * 0.83, H * 0.52), 16 * U, T, 0.55)   # jet simulé (buse)
    rrect(ctx, W * 0.93, H * 0.31, W * 0.10, H * 0.05, 10 * U); rgba(ctx, (0.55, 0.60, 0.75), 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    _TAG[0] = "Simplified illustration"
def sh_slowmo(ctx, T, lt, k):       # « in slow motion » : la pellicule au ralenti
    pbg(ctx, T, "sky", 0.5, 0.42, rays=True)
    film_frames(ctx, W * 0.46, H * 0.44, W * 0.86, T * 0.25)
    draw_emoji(ctx, "turtle", W * 0.80, H * 0.62, 150 * U)
    _TAG[0] = "Simplified illustration"
def sh_think(ctx, T, lt, k):        # « Their best fix? » : la chercheuse réfléchit, ampoule
    pbg(ctx, T, "sun", 0.5, 0.40, rays=True)
    kid(ctx, W * 0.46, H * 0.36, W * 0.20, T, "focus", "down", who=2, bottom=H, coat=True, goggles=True)
    a = pk(T, T - lt + 0.2, 0.25)
    if a > 0: draw_emoji(ctx, "bulb", W * 0.78, H * 0.25, 190 * U * (0.6 + 0.4 * ease(a)), a)
def sit_scene(ctx, T, lt, k, bgname="lime", expr="happy", arms="knees", rays=True, s_=0.165, y_=0.30):
    pbg(ctx, T, bgname, 0.5, 0.42, rays=rays)
    floor(ctx, H * FLOOR_Y, T)
    guy_sit(ctx, W * 0.46, H * y_, W * s_, T, expr, arms)
    sparkles(ctx, W * 0.46, H * (y_ + 0.15), W * 0.40, H * 0.14, T, 5, 0.85, 75)
def sh_sit(ctx, T, lt, k):          # « Sit down. » : assis, détendu, plus d'éclaboussures
    sit_scene(ctx, T, lt, k, "lime", "happy", "knees")
    draw_emoji(ctx, "check", W * 0.80, H * 0.25, 150 * U)
def sh_bonus(ctx, T, lt, k):        # « Bonus: » : le cadeau s'ouvre
    pbg(ctx, T, "pink", 0.5, 0.45, rays=True)
    gift(ctx, W * 0.46, H * 0.46, W * 0.25, T, clamp(lt / 0.8))
def sh_prostate(ctx, T, lt, k):     # « for men with an enlarged prostate » : l'anneau grossit et serre le canal
    pbg(ctx, T, "lav", 0.5, 0.38)
    gr = clamp((T - WT("enlarged")) / 0.8)
    bladder(ctx, W * 0.46, H * 0.33, W * 0.21, T, 0.62, "shock" if gr > 0.6 else "smile", prost=gr, squeeze=gr, drip=1 - gr * 0.7)
    if gr > 0.2: pill(ctx, "PROSTATE", W * 0.46 + W * 0.30, H * 0.33 + W * 0.21 * 1.38, PROST, 40, clamp((gr - 0.2) * 3), fg=WHITE)
    _TAG[0] = "Simplified diagram"
def sh_sitside(ctx, T, lt, k):      # « sitting down helps… » : assis, la vessie (petit schéma) commence à se vider
    sit_scene(ctx, T, lt, k, "sky", "smile", "knees", False, 0.150, 0.33)
    x, y, s = W * 0.80, H * 0.25, W * 0.085
    circle(ctx, x, y + 0.2 * s, 1.75 * s, WHITE, 0.92)
    bladder(ctx, x, y, s, T, 0.6 - 0.2 * clamp(lt), "smile", prost=0.6, drip=1.0)
    _TAG[0] = "Simplified diagram"
def sh_empty(ctx, T, lt, k):        # « …the bladder empty more completely » : le niveau descend presque à zéro
    pbg(ctx, T, "mint", 0.5, 0.38, rays=True)
    lvl = lerp(0.62, 0.06, ease(clamp((T - WT("empty")) / 1.0)))
    bladder(ctx, W * 0.46, H * 0.37, W * 0.21, T, lvl, "joy" if lvl < 0.2 else "smile", prost=0.6, drip=1.0)
    _TAG[0] = "Simplified diagram"
def sh_lesson(ctx, T, lt, k):       # « So sit down: less splash. » : assis, tout propre
    sit_scene(ctx, T, lt, k, "sun", "joy", "thumbs", True, 0.150, 0.37)
def sh_send(ctx, T, lt, k):         # « Send this to a guy who needs it! » : le message part vers l'ami
    pbg(ctx, T, "cyan", 0.5, 0.50, rays=True)
    phone(ctx, W * 0.24, H * 0.55, W * 0.13, T, clamp(lt / 0.6))
    kid(ctx, W * 0.66, H * 0.58, W * 0.20, T, "shock", "down", who=4, bottom=H)
    draw_emoji(ctx, "flushed", W * 0.88, H * 0.47, 120 * U)
def sh_final(ctx, T, lt, k):        # retour à l'image 1 : même décor bleu… mais assis
    pbg(ctx, T, "sky", 0.5, 0.45, rays=True)
    floor(ctx, H * FLOOR_Y, T)
    guy_sit(ctx, W * 0.46, H * 0.40, W * 0.140, T, "joy", "thumbs")
    sparkles(ctx, W * 0.46, H * 0.55, W * 0.40, H * 0.12, T, 5, 0.85, 75)

A_ = WT("perfect") - 0.05
B_ = WT("peeing") - 0.05
C_ = WT("sprays") - 0.05
D_ = WT("about") - 0.05
E_ = WT("breaks") - 0.10
F_ = WT("they") - 0.05
G_ = WT("bounce") - 0.10
H_ = WT("onto") - 0.05
I_ = WT("the", 3) - 0.05          # « the floor »
J_ = WT("even", 1) - 0.05          # « even your socks »
K_ = WT("scientists") - 0.05
L_ = WT("slow") - 0.10
M_ = WT("their") - 0.05
N_ = WT("sit", 0) - 0.10
O_ = WT("bonus") - 0.05
P_ = WT("for") - 0.05
Q_ = WT("sitting") - 0.10
R_ = WT("bladder") - 0.10
S_ = WT("so") - 0.05
T2 = WT("less") - 0.10
U_ = WT("send") - 0.05
V_ = WT("needs") - 0.05

SHOTS = [
    (0.0, _zoomed(sh_open, (1.02, 1.08), 0.50, 0.45)),                 # image 1 : de dos, il vise… ça éclabousse
    (A_,  sh_target),                                                  # « perfect aim » : la cible
    (B_,  _zoomed(sh_proud, (1.20, 1.28), 0.42, 0.42)),                # « peeing standing up »
    (C_,  sh_spray),                                                   # « sprays your bathroom »
    (WT("bathroom") - 0.05, _zoomed(sh_spray, (1.18, 1.24), 0.46, 0.25, off=0.8)),
    (D_,  sh_ruler),                                                   # « about six inches out »
    (WT("the", 0) - 0.05, _zoomed(sh_ruler, (1.18, 1.25), 0.46, 0.45, off=1.0)),
    (E_,  sh_breakup),                                                 # « breaks into drops »
    (F_,  sh_hit),                                                     # « they hit the water »
    (G_,  sh_bounce),                                                  # « …and bounce right back out »
    (WT("back") - 0.05, _zoomed(sh_bounce, (1.25, 1.32), 0.46, 0.48, off=0.7)),
    (H_,  sh_seat),                                                    # « onto the seat »
    (I_,  sh_floor),                                                   # « the floor »
    (J_,  sh_socks),                                                   # « even your socks »
    (WT("socks") - 0.05, _zoomed(sh_socks, (1.18, 1.24), 0.46, 0.40, off=0.6)),
    (K_,  sh_lab),                                                     # « scientists filmed it »
    (L_,  sh_slowmo),                                                  # « in slow motion »
    (M_,  sh_think),                                                   # « their best fix? »
    (N_,  sh_sit),                                                     # « sit down »
    (O_,  sh_bonus),                                                   # « bonus »
    (P_,  sh_prostate),                                                # « men with an enlarged prostate »
    (Q_,  sh_sitside),                                                 # « sitting down helps »
    (R_,  sh_empty),                                                   # « the bladder empty more completely »
    (WT("completely") - 0.05, _zoomed(sh_empty, (1.08, 1.14), 0.46, 0.30, off=1.0)),
    (S_,  sh_lesson),                                                  # « so sit down: less splash »
    (T2,  _zoomed(sh_lesson, (1.14, 1.20), 0.46, 0.50, off=1.0)),
    (U_,  sh_send),                                                    # « send this to a guy… »
    (V_,  sh_final),                                                   # retour au décor de l'image 1, mais assis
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
    title(ctx, "PERFECT AIM", Y1, 210, YEL, show(-1, B_), "target")
    title(ctx, "STANDING UP", Y1, 200, WHITE, show(B_, C_), "man")
    title(ctx, "SPRAYS", Y1, 230, CYAN, show(C_, D_))
    title(ctx, "YOUR BATHROOM", Y2, 140, WHITE, show(WT("your", 0) - 0.05, D_), "sweat")
    title(ctx, "ABOUT 6 INCHES", Y1, 180, YEL, show(D_, E_), "ruler")
    title(ctx, "BREAKS", Y1, 220, CORAL, show(E_, F_))
    title(ctx, "INTO DROPS", Y2, 150, WHITE, show(WT("into") - 0.05, F_), "drop")
    title(ctx, "HITS THE WATER", Y1, 170, WHITE, show(F_, G_), "bang")
    title(ctx, "BOUNCES BACK!", Y1, 180, YEL, show(G_, H_), "sweat")
    title(ctx, "THE SEAT", Y1, 210, CORAL, show(H_, I_), "grimace")
    title(ctx, "THE FLOOR", Y1, 210, WHITE, show(I_, J_), "eyes")
    title(ctx, "YOUR SOCKS", Y1, 210, PINK, show(J_, K_), "socks")
    title(ctx, "SCIENTISTS", Y1, 200, WHITE, show(K_, L_), "microscope")
    title(ctx, "SLOW MOTION", Y1, 190, CYAN, show(L_, M_), "camera")
    title(ctx, "BEST FIX?", Y1, 220, YEL, show(M_, N_), "bulb")
    title(ctx, "SIT DOWN", Y1, 230, GREEN, show(N_, O_), "toilet")
    title(ctx, "BONUS", Y1, 250, YEL, show(O_, P_), "gift")
    title(ctx, "FOR MEN", Y1, 230, CYAN, show(P_, WT("enlarged") - 0.10), "man")
    title(ctx, "ENLARGED", Y1, 200, PURPLE, show(WT("enlarged") - 0.10, Q_))
    title(ctx, "PROSTATE?", Y2, 160, WHITE, show(WT("prostate") - 0.10, Q_))
    title(ctx, "SITTING DOWN", Y1, 190, GREEN, show(Q_, R_), "toilet")
    title(ctx, "BLADDER EMPTIES", Y1, 160, WHITE, show(R_, S_))
    title(ctx, "MORE COMPLETELY", Y2, 140, YEL, show(WT("more") - 0.05, S_), "drop")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "SIT DOWN", Y1, 230, YEL, show(S_, 1e9), "toilet")
    title(ctx, "= LESS SPLASH", Y2, 170, CYAN, show(T2, 1e9), "sweat")
    if T >= U_:
        pill(ctx, "SEND THIS TO", W * 0.46, H * 0.275, CYAN, 54, pk(T, U_) * e, emoji="phone")
    if T >= WT("guy") - 0.05:
        pill(ctx, "A GUY WHO NEEDS IT", W * 0.46, H * 0.335, WHITE, 50, pk(T, WT("guy") - 0.05) * e, emoji="flushed")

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
SCENES = {sc: _mk(sc) for sc in ("hook", "splash", "where", "lab", "bonus", "lesson")}
SHORT_SCENES = ["hook", "splash", "where", "lab", "bonus", "lesson"]

def cover(ctx):
    """Affiche : de dos aux toilettes, les gouttes qui jaillissent ; « PEEING / STANDING UP? 😳 » + « WATCH THE SPLASH 💦 ».
    Tout l'essentiel entre 14 % et 86 % de H (grilles Instagram / TikTok)."""
    T = 0.55
    pbg(ctx, T, "sky", 0.5, 0.50, rays=True)
    floor(ctx, H * 0.80, T)
    tx, ty, ts = W * 0.70, H * 0.635, W * 0.20
    wx, wy = toilet(ctx, tx, ty, ts, T, face="shock", look=(-0.6, 0.2))
    o = man_back(ctx, W * 0.28, H * 0.43, W * 0.150, T, yf=H * 0.82)
    stream(ctx, o, (lerp(o[0], wx, 0.55), o[1] - H * 0.06), (wx + 0.05 * ts, wy - 0.02 * ts), 26 * U, T, 0.62)
    spray(ctx, wx, wy - 0.05 * ts, T, 26, 1.3, 1.2, 1.3, 1.0, 5, 1.0)
    scrim(ctx, 0.36, 0.60)
    poster_text(ctx, "PEEING", W * 0.5, H * 0.200, 220 * U, YEL, W * 0.90)
    font(ctx, 175 * U); tw = ctx.text_extents("STANDING UP?").width; eh = 165 * U
    ew = emo("flushed").get_width() * eh / emo("flushed").get_height() + 36 * U
    f = min(1.0, W * 0.92 / (tw + ew)); x0 = W * 0.5 - (tw + ew) * f / 2
    poster_text(ctx, "STANDING UP?", x0 + tw * f / 2, H * 0.288, 175 * U * f, WHITE)
    draw_emoji(ctx, "flushed", x0 + tw * f + ew * f - (ew * f - 36 * U * f) / 2, H * 0.284, eh * f)
    pill(ctx, "WATCH THE SPLASH", W * 0.5, H * 0.815, YEL, 70, 1.0, emoji="sweat")
