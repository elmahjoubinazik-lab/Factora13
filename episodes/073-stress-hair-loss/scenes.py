exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 073 (Short seul, 9:16, ≈ 30 s) — « Stress Makes Hair Fall 3 Months Later 😳 », en DESSINS MAISON (aucune image d'IA).
# Accroche A validée par Nazik (2026-12-17) : « Stress today can make your hair fall out three months later! Here's the hidden timer. »
# Faits (sources dans meta_en.json) : chaque cheveu pousse des années, se repose environ 3 mois puis tombe (DermNet, ISHRS) ;
# perdre 50 à 100 cheveux par jour est normal (DermNet) ; une forte fièvre, un accouchement ou un gros stress font passer beaucoup de
# cheveux au repos en même temps : ils tombent ensemble 2 à 3 mois plus tard et repoussent en général (effluvium télogène, Cleveland Clinic).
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

# ================================================================ les plans (un nouveau plan toutes les ~1 à 2 s)
_TAG = [False]
SIMPL = "Simplified illustration"
WX, WY, WS = W * 0.42, H * 0.48, W * 0.215          # image 1 : la jeune femme et sa brosse pleine de cheveux
CALX, CALY, CALW = W * 0.145, H * 0.355, W * 0.22
def sh_open(ctx, T, lt, k):
    pbg(ctx, T, "sky", 0.46, 0.42, rays=True)
    hair_rain(ctx, T + 3.0, 0.85, 18, 0.30, 7)
    woman(ctx, WX, WY, WS, T, "shock", True, 1.0, look=(0.6, -0.4))
    shed(ctx, WX, WY, WS, T, 6)
BRUSH_P = (WX + 1.45 * WS, WY - 0.75 * WS)

def sh_calbig(ctx, T, lt, k):          # « …three months later! »
    pbg(ctx, T, "peach", 0.46, 0.45, rays=True)
    hair_rain(ctx, T, 0.8, 16, 0.30, 7)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.48, lerp(1.0, 1.06, ease(k)))
    calendar(ctx, W * 0.46, H * 0.48, W * 0.56, T, CAL_PAGES, A(8) + 0.02, 0.17)
    ctx.restore()

def sh_timer(ctx, T, lt, k):           # « Here's the hidden timer. »
    pbg(ctx, T, "lav", 0.46, 0.46, rays=True)
    glow(ctx, W * 0.46, H * 0.48, W * 0.55, YEL, 0.35)
    hourglass(ctx, W * 0.46, H * 0.48 + 0.008 * H * math.sin(T * 3), H * 0.165, T, 0.18 + 0.30 * clamp((T - A(11)) / 1.6), "sly", look=(0.3, 0.2))
    sparkles(ctx, W * 0.46, H * 0.48, W * 0.40, H * 0.20, T, 6, 0.85)
    emo_pop(ctx, "question", W * 0.80, H * 0.34, 140 * U, T, A(13))

SY, BY = H * 0.43, H * 0.610                         # le cuir chevelu en coupe : surface, bulbe
HX, HBR = W * 0.46, W * 0.085
def scalp_bg(ctx, T, name="sky"):
    pbg(ctx, T, name, 0.46, 0.22)
    skin_layer(ctx, T, SY)
    _TAG[0] = SIMPL

def sh_grow(ctx, T, lt, k):            # « Each hair grows for years, »
    scalp_bg(ctx, T, "sky")
    for fx_, L_, ph_ in ((0.83, 0.11, 2.0), (0.10, 0.08, 4.0)):   # les voisins
        follicle(ctx, W * fx_, SY, BY - 0.01 * H, W * 0.05); hair_body(ctx, W * fx_, SY, BY - 0.01 * H, T, H * L_, 0, ph_, W * 0.05)
    follicle(ctx, HX, SY, BY, HBR)
    g_ = pk(T, A(17) - 0.1, A(20) - A(17) + 0.1)
    hair_body(ctx, HX, SY, BY, T, lerp(H * 0.03, H * 0.17, g_), 0, 0, HBR, mood="sing" if 0 < g_ < 1 else "happy")
    pill(ctx, "YOUR SCALP", W * 0.20, SY - 0.040 * H, WHITE, 40, pk(T, A(15), 0.25))

def sh_rest(ctx, T, lt, k):            # « …rests about three months, »
    scalp_bg(ctx, T, "lav")
    follicle(ctx, HX, SY, BY, HBR)
    hair_body(ctx, HX, SY, BY, T, H * 0.17, pk(T, A(20) + 0.05, 0.5), 0, HBR)
    hourglass(ctx, W * 0.76, H * 0.355, H * 0.072, T, clamp((T - A(21)) / 1.6), "happy", a=pk(T, A(21) - 0.1, 0.3))

def sh_fallout(ctx, T, lt, k):         # « …then falls out. »
    scalp_bg(ctx, T, "mint")
    follicle(ctx, HX, SY, BY, HBR)
    nb = pk(T, A(25) + 0.25, 0.6)      # un nouveau cheveu repart dans le même follicule
    if nb > 0: hair_body(ctx, HX, SY, BY, T, lerp(-(BY - SY) * 0.55, H * 0.025, nb), 0, 1.3, HBR * 0.85, a=clamp(nb * 2.5))
    dx, dy, rot, al = pop_fall(T, A(25), BY, SY)
    mid = (BY - (BY - SY) * 0.30 + SY - H * 0.17) / 2
    ctx.save(); ctx.translate(HX + dx, mid + dy); ctx.rotate(rot); ctx.translate(-HX, -mid)
    hair_body(ctx, HX, SY, BY, T, H * 0.17, 1.0, 0, HBR, mood="joy" if T > A(25) else None, a=al, papilla=False)
    ctx.restore()

def sh_count(ctx, T, lt, k):           # « Losing fifty to a hundred a day is normal. »
    pbg(ctx, T, "sun", 0.46, 0.44, rays=True)
    hair_rain(ctx, T, 0.9, 8, 0.20, 7)
    a1 = pk(T, A(28) - 0.05, 0.35); a2 = pk(T, A(30) - 0.05, 0.45)
    s_ = f"{int(round(50 * a1))}" if a2 <= 0 else f"50–{int(round(lerp(50, 100, a2)))}"
    sc_ = 1.0 + 0.06 * math.sin(math.pi * clamp((T - A(31)) / 0.3))
    ctx.save(); zoom(ctx, W * 0.46, H * 0.41, sc_)
    glow(ctx, W * 0.46, H * 0.41, W * 0.50, WHITE, 0.35)
    poster_text(ctx, s_, W * 0.46, H * 0.41, 290 * U, YEL, W * 0.68)
    poster_text(ctx, "HAIRS", W * 0.46, H * 0.505, 120 * U, WHITE, W * 0.6)
    ctx.restore()
    hairbrush(ctx, W * 0.13, H * 0.635, W * 0.70, H * 0.585, W * 0.045, T, 0.35)
    emo_pop(ctx, "check", W * 0.77, H * 0.500, 150 * U, T, A(35) - 0.05)

def sh_fever(ctx, T, lt, k):           # « But a high fever, »
    pbg(ctx, T, "coral", 0.46, 0.45, rays=True)
    heat_waves(ctx, W * 0.30, H * 0.30, W * 0.22, T)
    thermometer(ctx, W * 0.30, H * 0.46, H * 0.15, T, 0.15 + 0.80 * pk(T, A(37), 0.9))
    emo_pop(ctx, "fever", W * 0.66, H * 0.47, 360 * U, T, A(38) - 0.05)

def sh_baby(ctx, T, lt, k):            # « having a baby, »
    pbg(ctx, T, "pink", 0.46, 0.45, rays=True)
    sc_ = 0.90 + 0.10 * pk(T, A(40), 0.3) + 0.05 * ease(k)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.50, sc_); baby(ctx, W * 0.46, H * 0.42, W * 0.20, T); ctx.restore()
    for i, (fx, fy, s_) in enumerate(((0.16, 0.36, 0.05), (0.78, 0.40, 0.06), (0.20, 0.60, 0.04), (0.76, 0.62, 0.045))):
        heart_path(ctx, W * fx, H * fy - 0.012 * H * math.sin(T * 3 + i), W * s_); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, PINK if i % 2 else RED, 1); ctx.fill()

def sh_stress(ctx, T, lt, k):          # « or big stress, »
    pbg(ctx, T, "lav", 0.46, 0.45)
    jx = 0.006 * W * math.sin(T * 40)
    woman(ctx, W * 0.46 + jx, H * 0.53, W * 0.21, T, "shock", brush=False)
    storm(ctx, W * 0.46, H * 0.305, W * 0.16, T)

MXS = [0.10, 0.23, 0.36, 0.49, 0.62, 0.75, 0.88]
MLEN = [0.12, 0.155, 0.115, 0.165, 0.13, 0.145, 0.11]
MSY, MBY, MBR = H * 0.44, H * 0.605, W * 0.047
REST_T = A(51) - 0.10
def many(ctx, T, bgn="cyan", fall_t=None):
    pbg(ctx, T, bgn, 0.46, 0.22); skin_layer(ctx, T, MSY); _TAG[0] = SIMPL
    for fx in MXS: follicle(ctx, W * fx, MSY, MBY, MBR)
    for i, fx in enumerate(MXS):
        r_ = pk(T, REST_T + 0.07 * i, 0.35); L_ = H * MLEN[i]
        if fall_t is None:
            hair_body(ctx, W * fx, MSY, MBY, T, L_, r_, i * 0.9, MBR, mood=None if r_ > 0 else "happy")
            continue
        t0 = fall_t + 0.05 * ((i * 3) % 7)
        dx, dy, rot, al = pop_fall(T, t0, MBY, MSY)
        mid = (MBY - (MBY - MSY) * 0.30 + MSY - L_) / 2
        ctx.save(); ctx.translate(W * fx + dx * (1 if i % 2 else -0.8), mid + dy); ctx.rotate(rot * (1 if i % 2 else -1)); ctx.translate(-W * fx, -mid)
        hair_body(ctx, W * fx, MSY, MBY, T, L_, 1.0, i * 0.9, MBR, mood="shock" if T > t0 else None, a=al, papilla=False)
        ctx.restore()

def sh_many(ctx, T, lt, k):            # « …can send many hairs to rest at once. »
    many(ctx, T, "cyan")

def sh_cal3(ctx, T, lt, k):            # « Three months later, »
    pbg(ctx, T, "sun", 0.46, 0.45, rays=True)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.48, lerp(1.0, 1.06, ease(k)))
    calendar(ctx, W * 0.42, H * 0.46, W * 0.60, T, CAL_PAGES[1:], A(54) + 0.02, 0.17)
    ctx.restore()
    hourglass(ctx, W * 0.84, H * 0.50, H * 0.062, T, 0.96, "shock")

def sh_allfall(ctx, T, lt, k):         # « …they all fall out together! »
    many(ctx, T, "coral", fall_t=A(59) - 0.05)

def sh_together(ctx, T, lt, k):        # « …together! » (la brosse pleine, pluie de cheveux)
    pbg(ctx, T, "sky", 0.46, 0.42, rays=True)
    hair_rain(ctx, T + 3.0, 0.9, 24, 0.42, 8)
    ctx.save(); zoom(ctx, WX, WY + 0.3 * WS, 1.12)
    woman(ctx, WX, WY, WS, T, "shock", True, 1.0, look=(0.6, -0.4))
    shed(ctx, WX, WY, WS, T, 12, 1.0, 1.3)
    ctx.restore()

def sh_regrow(ctx, T, lt, k):          # « Good news: it usually grows back. »
    pbg(ctx, T, "sun", 0.46, 0.22, rays=True); skin_layer(ctx, T, MSY); _TAG[0] = SIMPL
    for fx in MXS: follicle(ctx, W * fx, MSY, MBY, MBR)
    for i, fx in enumerate(MXS):
        g1 = pk(T, A(62) + 0.05 * i, 0.6); g2 = pk(T, A(66) - 0.1 + 0.05 * i, 0.9)
        L_ = lerp(-(MBY - MSY) * 0.35, H * 0.035, g1) + H * (MLEN[i] - 0.06) * g2
        hair_body(ctx, W * fx, MSY, MBY, T, L_, 0, i * 0.9, MBR * 0.9, mood="joy" if g2 > 0.2 else "happy")
    sparkles(ctx, W * 0.46, H * 0.36, W * 0.40, H * 0.06, T, 6, 0.9, 64)

def sh_drain(ctx, T, lt, k):           # « Hair in the drain? »
    shower_floor(ctx, T)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.48, lerp(1.0, 1.07, ease(k)))
    drain(ctx, W * 0.46, H * 0.47, W * 0.24, T, "shock")
    hair_clump(ctx, W * 0.46, H * 0.565, W * 0.17, T)
    ctx.restore()

def sh_think(ctx, T, lt, k):           # « Think back three months. »
    pbg(ctx, T, "mint", 0.46, 0.45, rays=True)
    woman(ctx, W * 0.29, H * 0.57, W * 0.185, T, "smile", brush=False, arms="bulb", look=(0.7, -0.7))
    thought(ctx, W * 0.64, H * 0.385, W * 0.31, H * 0.105, T)
    calendar(ctx, W * 0.55, H * 0.385, W * 0.15, T, list(reversed(CAL_PAGES)), A(72) + 0.10, 0.17)
    for j, (nm, fx, fy) in enumerate((("fever", 0.725, 0.345), ("baby", 0.81, 0.385), ("stressed", 0.73, 0.43))):
        emo_pop(ctx, nm, W * fx, H * fy, 105 * U, T, A(74) + 0.12 * j)

SHOTS = [
    (0.0, sh_open),
    (A(4), _focus(sh_open, (1.55, 1.65), BRUSH_P, (0.50, 0.46))),
    (A(8), sh_calbig),
    (A(11), sh_timer),
    (A(13), _focus(sh_timer, (1.30, 1.38), (W * 0.46, H * 0.43), (0.46, 0.46))),
    (A(15), sh_grow),
    (A(19), _zoomed(sh_grow, (1.10, 1.16), 0.46, 0.45)),
    (A(20), sh_rest),
    (A(22), _focus(sh_rest, (1.45, 1.55), (HX, BY - 0.06 * H), (0.46, 0.50))),
    (A(24), sh_fallout),
    (A(27), sh_count),
    (A(34), _zoomed(sh_count, (1.08, 1.13), 0.50, 0.42)),
    (A(36), sh_fever),
    (A(40), sh_baby),
    (A(44), sh_stress),
    (A(46), sh_many),
    (A(51) - 0.12, _zoomed(sh_many, (1.10, 1.16), 0.46, 0.55)),
    (A(53) + 0.15, _focus(sh_many, (1.55, 1.65), (W * 0.42, MBY - 0.04 * H), (0.46, 0.50))),
    (A(54), sh_cal3),
    (A(57), sh_allfall),
    (A(61), sh_together),
    (A(62), sh_regrow),
    (A(66), _focus(sh_regrow, (1.30, 1.38), (W * 0.49, MSY), (0.46, 0.40))),
    (A(68), sh_drain),
    (A(72), sh_think),
    (A(74) + 0.05, _zoomed(sh_think, (1.06, 1.10), 0.56, 0.42)),
    (A(76), sh_open),
    (A(80), _focus(sh_open, (1.40, 1.48), BRUSH_P, (0.50, 0.50))),
    (A(81) + 0.45, sh_open),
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
    ttl("3 MONTHS", Y1, 205, YEL, -1, A(11))                      # image 1 : 3 mots
    ttl("LATER", Y2 + 0.008 * H, 210, WHITE, -1, A(11), "scream")
    ttl("THE HIDDEN", Y1, 200, WHITE, A(11), A(15))
    ttl("TIMER", Y2, 212, YEL, A(13), A(15), "hourglass")
    ttl("GROWS", Y1, 212, GREEN, A(15), A(20), "seedling")
    ttl("FOR YEARS", Y2, 205, WHITE, A(19) - 0.15, A(20))
    ttl("RESTS", Y1, 212, CYAN, A(20), A(24), "zzz")
    ttl("~3 MONTHS", Y2, 205, WHITE, A(22) - 0.10, A(24))
    ttl("FALLS OUT", Y1, 230, CORAL, A(24), A(27))
    ttl("EVERY DAY", Y1, 205, WHITE, A(27), A(36))
    ttl("IT'S NORMAL", Y2, 205, GREEN, A(34) - 0.05, A(36), "check")
    ttl("HIGH FEVER", Y1, 220, YEL, A(36), A(40), "fever")
    ttl("HAVING A BABY", Y1, 195, PINK, A(40), A(44), "baby")
    ttl("BIG STRESS", Y1, 225, WHITE, A(44), A(46), "stressed")
    ttl("MANY HAIRS", Y1, 205, WHITE, A(46), A(54))
    ttl("REST AT ONCE", Y2, 200, CYAN, A(51) - 0.12, A(54), "zzz")
    ttl("3 MONTHS LATER", Y1, 190, YEL, A(54), A(57))
    ttl("ALL TOGETHER", Y1, 205, CORAL, A(57), A(62), "scream")
    ttl("GOOD NEWS", Y1, 230, GREEN, A(62), A(64), "seedling")
    ttl("IT USUALLY", Y1, 205, WHITE, A(64), A(68))
    ttl("GROWS BACK", Y2, 205, GREEN, A(66) - 0.10, A(68), "seedling")
    ttl("HAIR IN", Y1, 210, WHITE, A(68), A(72))
    ttl("THE DRAIN?", Y2, 205, CYAN, A(70) - 0.05, A(72), "shower")
    # l'enseignement, en grand, jusqu'à la fin
    ttl("THINK BACK", Y1, 205, YEL, A(72), 1e9, "think")
    ttl("3 MONTHS", Y2, 210, WHITE, A(74) - 0.10, 1e9, "rewind")
    kp = pk(T, A(76) + 0.10, 0.25) * e
    if kp > 0:
        sc_ = 0.6 + 0.4 * ease(clamp((T - A(76) - 0.1) / 0.25)) + 0.10 * math.sin(math.pi * clamp((T - A(76) - 0.1) / 0.35))
        x, y = W * 0.46, H * 0.285
        ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_); ctx.translate(-x, -y)
        pill(ctx, "SEND TO A STRESSED FRIEND", x, y, WHITE, 46, kp, emoji="send")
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
SCENES = {sc: _mk(sc) for sc in ("hook", "cycle", "normal", "shock", "fall", "good", "lesson")}
SHORT_SCENES = ["hook", "cycle", "normal", "shock", "fall", "good", "lesson"]

def cover(ctx):
    """Affiche = titre = accroche : « STRESS MAKES HAIR FALL 3 MONTHS LATER 😳 » ; la brosse pleine de cheveux + le calendrier « +3 »."""
    T = 2.0
    pbg(ctx, T, "sky", 0.46, 0.55, rays=True)
    calendar(ctx, W * 0.17, H * 0.50, W * 0.23, T, CAL_PAGES, -10)
    hair_rain(ctx, T + 3.0, 0.85, 18, 0.25, 7)
    woman(ctx, W * 0.47, H * 0.585, W * 0.205, T, "shock", True, 1.0, look=(0.6, -0.4))
    shed(ctx, W * 0.47, H * 0.585, W * 0.205, T, 6)
    scrim(ctx, 0.40, 0.60)
    poster_text(ctx, "STRESS MAKES", W * 0.5, H * 0.19, 165 * U, WHITE, W * 0.90)
    poster_text(ctx, "HAIR FALL", W * 0.5, H * 0.268, 215 * U, YEL, W * 0.90)
    size = 160 * U; font(ctx, size); tw = min(ctx.text_extents("3 MONTHS LATER").width, W * 0.74)
    poster_text(ctx, "3 MONTHS LATER", W * 0.5 - 75 * U, H * 0.343, size, PINK, W * 0.74)
    draw_emoji(ctx, "flushed", W * 0.5 - 75 * U + tw / 2 + 90 * U, H * 0.346, 132 * U)
    sz_ = 64 * U; font(ctx, sz_); tw_ = ctx.text_extents("HERE'S WHY").width; ew_ = 1.55 * sz_   # pastille « HERE'S WHY 👀 » (émoji bien séparé)
    w_ = tw_ + ew_ + 70 * U; h_ = 1.75 * sz_; x_, y_ = W * 0.5, H * 0.815
    rrect(ctx, x_ - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0, 0, 0), 0.35); ctx.set_line_width(10 * U); ctx.stroke_preserve(); rgba(ctx, WHITE, 0.97); ctx.fill()
    text(ctx, "HERE'S WHY", x_ - ew_ / 2, y_, sz_, DARK, 1.0)
    draw_emoji(ctx, "eyes", x_ + tw_ / 2 - ew_ / 2 + 1.05 * sz_, y_, 1.05 * sz_)

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("hairfall", 0.0, 0.40)
_f("calendar", 0.20, 0.30)
for i_ in (8, 11, 15, 20, 24, 27, 36, 40, 44, 46, 54, 57, 62, 68, 72, 76): _s("whoosh", A(i_) - 0.08, 0.30)
_f("calendar", A(8), 0.55)
for j_ in range(3): _s("tick", A(13) + 0.28 * j_, 0.55)
_f("sprout", A(17), 0.40)
_f("snore", A(20) + 0.10, 0.55)
_f("hairfall", A(25), 0.45)
_f("sprout", A(25) + 0.30, 0.30)
for j_ in range(6): _s("tick", A(28) + 0.09 * j_, 0.30)
_s("ding", A(35), 0.45)
_s("hit", A(39), 0.30)
_s("shimmer", A(42), 0.55)
_s("thunder", A(45), 0.30)
_f("snore", A(51), 0.65)
_f("calendar", A(54), 0.55)
_f("hairfall", A(59), 0.65); _s("hit", A(59), 0.25)
_f("hairfall", A(61), 0.45)
_s("shimmer", A(62), 0.60); _f("sprout", A(62) + 0.10, 0.45); _f("sprout", A(66), 0.35)
_f("calendar", A(72) + 0.10, 0.40)
_s("ding", A(76) + 0.10, 0.45)
