exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 075 (Short seul, 9:16, ≈ 32 s) — « 4 Foods Your Hair Roots Need 🥚 », en DESSINS MAISON (aucune image d'IA).
# D'après une vidéo TikTok envoyée par Nazik (2026-12-19), affirmations vérifiées et corrigées ; accroche C et titre 3 validés par Nazik :
# « Losing hair? Your plate might be missing one of these. »
# Faits (sources dans meta_en.json) : la tige visible est morte, seul le bulbe vit, nourri par le sang de la papille (Leeds histology) ;
# le cheveu est surtout de la protéine (kératine) ; une carence en fer ou en zinc peut faire tomber les cheveux (AAD ; Guo & Katta 2017) ;
# la vitamine C aide à absorber le fer végétal (NIH ODS) ; sans carence, les compléments n'ont pas fait leurs preuves, et trop de
# vitamine A ou de sélénium peut faire tomber les cheveux (Guo & Katta 2017 ; Almohanna 2018). Biotine et oméga-3 de la vidéo d'origine écartés.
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
_TAG = [False]
SIMPL = "Simplified illustration"
WX, WY, WS = W * 0.42, H * 0.48, W * 0.215          # image 1 : la jeune femme, sa brosse pleine de cheveux, l'assiette vide
OPX, OPY, OPR = W * 0.215, H * 0.618, W * 0.165

def sh_open(ctx, T, lt, k):            # « Losing hair? »
    pbg(ctx, T, "sky", 0.46, 0.42, rays=True)
    hair_rain(ctx, T + 3.0, 0.85, 18, 0.30, 7)
    woman(ctx, WX, WY, WS, T, "shock", True, 1.0, look=(0.6, -0.4))
    shed(ctx, WX, WY, WS, T, 6)
    oy = OPY + 0.006 * H * math.sin(T * 2.4)
    plate(ctx, OPX, oy, OPR, T)
    qslot(ctx, OPX, oy + 0.01 * H, 0.50 * OPR, T, 1.0 + 0.05 * math.sin(T * 5))
BRUSH_P = (WX + 1.45 * WS, WY - 0.75 * WS)

PX, PY, PR = W * 0.46, H * 0.475, W * 0.40
def sh_plate(ctx, T, lt, k):           # « Your plate might be missing one of these. »
    pbg(ctx, T, "peach", 0.46, 0.46, rays=True)
    ctx.save(); zoom(ctx, PX, PY, lerp(1.0, 1.06, ease(k)))
    ctx.new_path(); ell(ctx, PX, PY + 0.02 * H, 1.18 * PR, 0.80 * PR); rgba(ctx, (0.96, 0.30, 0.40), 0.95); ctx.fill()   # set de table
    ctx.new_path(); ell(ctx, PX, PY + 0.02 * H, 1.10 * PR, 0.73 * PR); ctx.set_dash([18 * U, 14 * U]); ctx.set_line_width(7 * U); rgba(ctx, WHITE, 0.7); ctx.stroke(); ctx.set_dash([])
    plate(ctx, PX, PY, PR, T)
    for j, (fx, fy) in enumerate(SLOTS):
        qslot(ctx, PX + fx * PR, PY + fy * PR, 0.21 * PR, T, popk(T, A(6 + j)))
    ctx.restore()
    sparkles(ctx, PX, PY, W * 0.42, H * 0.16, T, 6, 0.8)

SY2, BY2, HX, HBR = H * 0.40, H * 0.555, W * 0.46, W * 0.085   # le cuir chevelu en coupe : surface, bulbe
PAPY = BY2 + 0.95 * HBR
def scalp75(ctx, T, name="sky", mood="happy", L=H * 0.14):
    pbg(ctx, T, name, 0.46, 0.22)
    skin_layer(ctx, T, SY2)
    for fx_, L_, ph_ in ((0.84, 0.10, 2.0), (0.10, 0.085, 4.0)):   # les voisins
        follicle(ctx, W * fx_, SY2, BY2 - 0.01 * H, W * 0.05); hair_body(ctx, W * fx_, SY2, BY2 - 0.01 * H, T, H * L_, 0, ph_, W * 0.05)
    _TAG[0] = SIMPL

def sh_dead(ctx, T, lt, k):            # « The hair you see is dead. »
    scalp75(ctx, T, "sky")
    follicle(ctx, HX, SY2, BY2, HBR)
    hair_body(ctx, HX, SY2, BY2, T, H * 0.14, 0, 0, HBR)
    bx = HX + 0.13 * W
    bracket(ctx, bx, SY2 - H * 0.135, SY2 - 0.01 * H, CORAL, pk(T, A(12), 0.35))
    sc_ = popk(T, A(15))
    if sc_ > 0:
        scaled(ctx, bx + 0.15 * W, SY2 - 0.075 * H, sc_); pill(ctx, "DEAD", bx + 0.15 * W, SY2 - 0.075 * H, CORAL, 58, 1.0, WHITE, emoji="skull"); ctx.restore()

def sh_alive(ctx, T, lt, k):           # « Only the root is alive, »
    scalp75(ctx, T, "mint")
    glow(ctx, HX, BY2, W * 0.24, YEL, 0.55 * pk(T, A(18), 0.3))
    follicle(ctx, HX, SY2, BY2, HBR)
    hair_body(ctx, HX, SY2, BY2, T, H * 0.14, 0, 0, HBR, mood="joy" if T > A(19) else "happy")
    bx = HX + 0.15 * W
    bracket(ctx, bx, SY2 + 0.01 * H, BY2 + HBR, GREEN, pk(T, A(17), 0.35))
    sc_ = popk(T, A(20))
    if sc_ > 0:
        scaled(ctx, bx + 0.16 * W, (SY2 + BY2) / 2 + 0.03 * H, sc_); pill(ctx, "ALIVE", bx + 0.16 * W, (SY2 + BY2) / 2 + 0.03 * H, GREEN, 58, 1.0, DARK, emoji="heart"); ctx.restore()
    sparkles(ctx, HX, BY2, W * 0.13, H * 0.05, T, 5, pk(T, A(19), 0.3), 52)

def sh_blood(ctx, T, lt, k):           # « …fed by your blood. »
    scalp75(ctx, T, "lav")
    follicle(ctx, HX, SY2, BY2, HBR)
    blood_vessel(ctx, T, HX, PAPY + 0.045 * H, 0.045 * H, pk(T, A(21) - 0.05, 0.6))
    hair_body(ctx, HX, SY2, BY2, T, H * 0.14, 0, 0, HBR, mood="sing")
    emo_pop(ctx, "blood", W * 0.80, PAPY - 0.06 * H, 120 * U, T, A(24))
    sparkles(ctx, HX, BY2, W * 0.12, H * 0.05, T, 5, 0.8, 52)

def sh_egg(ctx, T, lt, k):             # « Number one: eggs. »
    pbg(ctx, T, "sun", 0.46, 0.46, rays=True)
    glow(ctx, W * 0.48, H * 0.47, W * 0.45, WHITE, 0.45)
    sc_ = popk(T, A(25) + 0.05, 0.32)
    if sc_ > 0:
        scaled(ctx, W * 0.48, H * 0.47, sc_ * lerp(1.0, 1.05, ease(k)))
        egg_char(ctx, W * 0.48, H * 0.47 + 0.008 * H * math.sin(T * 4), W * 0.20, T, "joy" if T > A(27) else "happy")
        ctx.restore()
    badge(ctx, W * 0.17, H * 0.31, W * 0.085, 1, CORAL, T, A(25))
    sparkles(ctx, W * 0.48, H * 0.47, W * 0.34, H * 0.17, T, 6, 0.9)

def helix(ctx, cx, y0, y1, amp, T, cols, r):
    """Chaîne de protéine (kératine) en hélice : perles colorées, celles de derrière plus sombres."""
    n = int((y1 - y0) / (1.15 * r)); beads = []
    for c_i, col in enumerate(cols):
        for i in range(n):
            ph_ = i * 0.55 + c_i * 2 * math.pi / len(cols) + T * 2.0
            beads.append((math.cos(ph_), cx + amp * math.sin(ph_), y0 + i * (y1 - y0) / n, col))
    for z, x_, y_, col in sorted(beads):
        rr = r * (0.80 + 0.20 * z)
        sphere(ctx, x_, y_, rr, mix(col, (0, 0, 0), 0.25 * (1 - z) / 2), mix(col, (0, 0, 0), 0.45), 0.12 * rr)

MGX, MGY, MGR = W * 0.56, H * 0.45, W * 0.235
def sh_protein(ctx, T, lt, k):         # « Hair is mostly protein! »
    pbg(ctx, T, "lav", 0.50, 0.45, rays=True)
    strand(ctx, [(W * 0.10, H * 0.70), (W * 0.30, H * 0.52), (W * 0.40, H * 0.40), (W * 0.62, H * 0.22)], W * 0.075)
    hx_, hy_ = MGX + 0.78 * MGR, MGY + 0.78 * MGR       # la loupe
    for col, lw in ((LINE, 0.24 * MGR), ((0.55, 0.32, 0.12), 0.15 * MGR)):
        ctx.new_path(); ctx.move_to(hx_, hy_); ctx.line_to(hx_ + 0.40 * MGR, hy_ + 0.40 * MGR); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, 1); ctx.stroke()
    sc_ = popk(T, A(28), 0.30)
    if sc_ > 0:
        scaled(ctx, MGX, MGY, sc_)
        circle(ctx, MGX, MGY, MGR + 0.10 * MGR, LINE, 1); circle(ctx, MGX, MGY, MGR + 0.05 * MGR, (0.80, 0.84, 0.92), 1)
        ctx.save(); ctx.new_path(); ctx.arc(MGX, MGY, MGR, 0, 2 * math.pi); ctx.clip()
        ctx.set_source_rgb(1.0, 0.95, 0.88); ctx.paint()
        for j_, dx_ in enumerate((-0.48, 0.0, 0.48)):
            helix(ctx, MGX + dx_ * MGR, MGY - 1.05 * MGR, MGY + 1.05 * MGR, 0.16 * MGR, T + j_ * 0.7, [PINK, PURPLE] if j_ != 1 else [CYAN, PINK], 0.075 * MGR)
        ctx.restore()
        ctx.new_path(); ctx.arc(MGX, MGY, MGR * 0.86, 3.6, 4.4); ctx.set_line_width(0.06 * MGR); rgba(ctx, WHITE, 0.7); ctx.stroke()
        ctx.restore()
    sc2 = popk(T, A(31), 0.28)
    if sc2 > 0:
        scaled(ctx, MGX, MGY + 1.20 * MGR, sc2); pill(ctx, "KERATIN = PROTEIN", MGX - 0.04 * W, MGY + 1.20 * MGR, YEL, 52); ctx.restore()
    egg_char(ctx, W * 0.17, H * 0.56, W * 0.075, T, "joy", a=pk(T, A(28) + 0.15, 0.3))

def sh_lentils(ctx, T, lt, k):         # « Number two: lentils. »
    pbg(ctx, T, "mint", 0.46, 0.46, rays=True)
    sc_ = popk(T, A(32) + 0.05, 0.32)
    if sc_ > 0:
        scaled(ctx, W * 0.47, H * 0.47, sc_ * lerp(1.0, 1.05, ease(k)))
        lentil_bowl(ctx, W * 0.47, H * 0.465, W * 0.32, T, "joy" if T > A(34) else "happy")
        ctx.restore()
    for j, (fx, fy) in enumerate(((0.30, 0.335), (0.48, 0.300), (0.66, 0.335))):
        nutrient(ctx, W * fx, H * fy + 0.008 * H * math.sin(T * 4 + j), W * 0.055 * popk(T, A(34) + 0.25 + 0.12 * j), "Fe", FE_C)
    badge(ctx, W * 0.15, H * 0.30, W * 0.085, 2, (0.10, 0.62, 0.45), T, A(32))

def sh_lowiron(ctx, T, lt, k):         # « Low iron can make hair shed. »
    pbg(ctx, T, "coral", 0.50, 0.42, rays=True)
    hair_rain(ctx, T, 0.8, 14, 0.32, 7)
    woman(ctx, W * 0.56, WY, WS, T, "shock", False, 1.0, look=(-0.6, -0.3))
    shed(ctx, W * 0.56, WY, WS, T, 9, 1.0, 1.1)
    gauge(ctx, W * 0.15, H * 0.475, W * 0.15, H * 0.20, lerp(0.75, 0.16, pk(T, A(35), 0.6)), "IRON", RED, T, 1.0, blink=T > A(36) + 0.4)
    emo_pop(ctx, "warning", W * 0.15, H * 0.61, 95 * U, T, A(37))

def sh_lemon(ctx, T, lt, k):           # « Number three: lemon. »
    pbg(ctx, T, "pink", 0.46, 0.46, rays=True)
    sc_ = popk(T, A(41) + 0.05, 0.32)
    if sc_ > 0:
        scaled(ctx, W * 0.48, H * 0.47, sc_ * lerp(1.0, 1.06, ease(k)))
        lemon_char(ctx, W * 0.48, H * 0.47 + 0.008 * H * math.sin(T * 4), W * 0.235, T, "joy" if T > A(43) else "happy")
        ctx.restore()
    badge(ctx, W * 0.15, H * 0.31, W * 0.085, 3, (0.95, 0.62, 0.0), T, A(41))
    sparkles(ctx, W * 0.48, H * 0.47, W * 0.36, H * 0.14, T, 6, 0.9)

DROPX, BOWLX, BOWLY, BLX, BLY = W * 0.30, W * 0.33, H * 0.565, W * 0.74, H * 0.43
def sh_absorb(ctx, T, lt, k):          # « Its vitamin C helps you absorb plant iron. »
    pbg(ctx, T, "sky", 0.46, 0.45, rays=True)
    sq = 0.5 + 0.5 * math.sin(T * 7) if T > A(45) else 0.0
    for j in range(5):   # les gouttes de citron tombent dans le bol
        u = (T * 1.6 + j / 5) % 1.0
        if T > A(45): drop(ctx, DROPX + 0.02 * W * math.sin(j * 2.1), lerp(H * 0.395, BOWLY - 0.02 * H, u), 15 * U, LEMON, clamp(4 * (1 - u)))
    lentil_bowl(ctx, BOWLX, BOWLY, W * 0.22, T, "joy" if T > A(47) else "happy")
    lemon_char(ctx, W * 0.29, H * 0.345, W * 0.105, T, "joy", sq=sq, ph=1.0)
    # la goutte de sang (le corps) qui reçoit le fer
    by_ = BLY + 0.008 * H * math.sin(T * 3)
    glow(ctx, BLX, by_, W * 0.20, BLOODC, 0.35)
    drop(ctx, BLX, by_ + 0.02 * H, W * 0.10, BLOODC)
    face(ctx, BLX, by_ + 0.035 * H, W * 0.085, T, "joy" if T > A(50) else "happy", skin=BLOODC)
    for j in range(3):   # le fer + la vitamine C passent dans le sang
        t0 = A(49) + 0.22 * j; u = clamp((T - t0) / 0.75)
        if T < A(47): continue
        x0, y0 = BOWLX + (j - 1) * 0.08 * W, BOWLY - 0.07 * H
        x_ = lerp(x0, BLX - 0.02 * W, ease(u)); y_ = lerp(y0, by_ + 0.01 * H, ease(u)) - 0.10 * H * math.sin(math.pi * u)
        a_ = clamp((1 - u) * 6) if u > 0 else pk(T, A(47) + 0.1 * j, 0.25)
        nutrient(ctx, x_, y_, W * 0.045, "Fe", FE_C, a_)
        nutrient(ctx, x_ + 0.05 * W, y_ - 0.035 * H, W * 0.030, "C", VC_C, a_)
    _TAG[0] = SIMPL

PKX, PKY = W * 0.64, H * 0.465
def sh_seeds(ctx, T, lt, k):           # « Number four: pumpkin seeds, for zinc. »
    pbg(ctx, T, "cyan", 0.46, 0.46, rays=True)
    sc_ = popk(T, A(52) + 0.05, 0.32)
    if sc_ > 0:
        scaled(ctx, W * 0.46, H * 0.52, sc_)
        pumpkin_char(ctx, PKX, PKY + 0.006 * H * math.sin(T * 3), W * 0.19, T, "happy", ph=0.6)
        seed_pile(ctx, W * 0.44, H * 0.655, W * 0.34)
        pseed(ctx, W * 0.28, H * 0.50 + 0.008 * H * math.sin(T * 4), W * 0.105, -0.25, T, "joy" if T > A(54) else "happy")
        ctx.restore()
    for j, (fx, fy) in enumerate(((0.20, 0.36), (0.80, 0.30), (0.86, 0.56))):
        nutrient(ctx, W * fx, H * fy + 0.008 * H * math.sin(T * 4 + j), W * 0.052 * popk(T, A(57) + 0.10 * j), "Zn", ZN_C)
    badge(ctx, W * 0.15, H * 0.30, W * 0.085, 4, PUMP_D, T, A(52))

def sh_notlow(ctx, T, lt, k):          # « But if you're not low, »
    pbg(ctx, T, "mint", 0.50, 0.42, rays=True)
    woman(ctx, W * 0.56, WY, WS, T, "joy", False, 1.0)
    sparkles(ctx, W * 0.56, WY - 0.6 * WS, W * 0.30, H * 0.10, T, 6, 0.9)
    gauge(ctx, W * 0.15, H * 0.475, W * 0.15, H * 0.20, lerp(0.30, 0.92, pk(T, A(58), 0.5)), "IRON", GREEN, T)
    sc_ = popk(T, A(62))
    if sc_ > 0: scaled(ctx, W * 0.15, H * 0.63, sc_); tick_mark(ctx, W * 0.15, H * 0.63, 110 * U); ctx.restore()

def sh_pills(ctx, T, lt, k):           # « …pills aren't proven to help. »
    pbg(ctx, T, "lav", 0.46, 0.46, rays=True)
    for j in range(8):   # gélules qui sautillent autour du flacon
        an = j * 2 * math.pi / 8 + T * 0.6
        capsule(ctx, W * 0.46 + W * 0.36 * math.cos(an), H * 0.46 + H * 0.16 * math.sin(an), W * 0.085, an * 1.7 + T, [CORAL, CYAN, YEL, GREEN][j % 4], WHITE, pk(T, A(63) + 0.04 * j, 0.25))
    sc_ = popk(T, A(63), 0.30)
    if sc_ > 0:
        scaled(ctx, W * 0.46, H * 0.47, sc_ * lerp(1.0, 1.05, ease(k)))
        pill_bottle(ctx, W * 0.46, H * 0.47 + 0.006 * H * math.sin(T * 5), W * 0.165, T, "sly", "HAIR PILLS", tilt=0.06 * math.sin(T * 6))
        ctx.restore()
    emo_pop(ctx, "question", W * 0.80, H * 0.31, 130 * U, T, A(65))

def sh_toomuch(ctx, T, lt, k):         # « And too much vitamin A or selenium… »
    pbg(ctx, T, "sun", 0.46, 0.46, rays=True)
    for j in range(22):   # avalanche de gélules
        u = (T * 0.55 + (j * 0.37) % 1.0) % 1.0
        capsule(ctx, W * (0.06 + 0.88 * ((j * 0.61) % 1.0)), lerp(-0.05 * H, 0.70 * H, u), W * 0.065, j + T * 3 * (1 if j % 2 else -1), [CORAL, CYAN, PURPLE, GREEN][j % 4], WHITE, clamp(4 * (1 - u)))
    sa = popk(T, A(71), 0.30)
    if sa > 0:
        scaled(ctx, W * 0.30, H * 0.47, sa); pill_bottle(ctx, W * 0.30, H * 0.48, W * 0.150, T, "shock", "VITAMIN A", CORAL, (0.70, 0.10, 0.20), tilt=-0.18); ctx.restore()
    sb = popk(T, A(74), 0.30)
    if sb > 0:
        scaled(ctx, W * 0.64, H * 0.47, sb); pill_bottle(ctx, W * 0.65, H * 0.48, W * 0.150, T, "shock", "SELENIUM", (0.25, 0.80, 0.55), (0.05, 0.42, 0.25), tilt=0.18, ph=0.8); ctx.restore()
    if T < A(71):   # avant les flacons : un tas de gélules au centre
        for j in range(9):
            capsule(ctx, W * (0.30 + 0.05 * (j % 6)), H * (0.50 + 0.035 * (j // 6)) - 0.02 * H * (j % 3), W * 0.09, j * 0.9, [CORAL, CYAN, PURPLE][j % 3], WHITE, popk(T, A(68) + 0.05 * j) / 1.2)

def sh_hairfall(ctx, T, lt, k):        # « …can make hair fall! »
    pbg(ctx, T, "coral", 0.46, 0.42, rays=True)
    hair_rain(ctx, T, 1.0, 24, 0.42, 8)
    woman(ctx, WX, WY, WS, T, "shock", True, 1.0, look=(0.6, -0.4))
    shed(ctx, WX, WY, WS, T, 10, 1.0, 1.3)
    emo_pop(ctx, "warning", W * 0.16, H * 0.36, 130 * U, T, A(77))

LPX, LPY, LPR = W * 0.215, H * 0.318, W * 0.165
SHX, SHY, SHS = W * 0.78, H * 0.318, W * 0.072
def sh_lesson(ctx, T, lt, k):          # « Feed the root, not the bottle! »
    scalp75(ctx, T, "mint")
    follicle(ctx, HX, SY2, BY2, HBR)
    blood_vessel(ctx, T, HX, PAPY + 0.045 * H, 0.045 * H)
    glow(ctx, HX, BY2, W * 0.22, YEL, 0.45)
    hair_body(ctx, HX, SY2, BY2, T, H * 0.14, 0, 0, HBR, mood="sing")
    plate(ctx, LPX, LPY, LPR, T); plate_foods(ctx, LPX, LPY, LPR, T, 4, mood="joy")
    arrow(ctx, LPX + 0.02 * W, LPY + 0.07 * H, HX - 0.075 * W, BY2 - 0.01 * H, GREEN, 30, pk(T, A(79) + 0.1, 0.5))
    for j, (sym, col) in enumerate((("Fe", FE_C), ("Zn", ZN_C), ("C", VC_C))):   # les nutriments descendent vers la racine
        u = ((T - A(80)) * 0.9 + j / 3) % 1.0
        if T < A(80): continue
        nutrient(ctx, lerp(LPX + 0.02 * W, HX - 0.07 * W, u), lerp(LPY + 0.07 * H, BY2 - 0.01 * H, u), W * 0.032, sym, col, clamp(5 * u) * clamp(5 * (1 - u)))
    sc_ = popk(T, A(82) - 0.1, 0.3)
    if sc_ > 0:
        scaled(ctx, SHX, SHY, sc_)
        shampoo(ctx, SHX, SHY, SHS, T, "innocent" if T > A(84) else "sly")
        foam_cluster(ctx, HX + 0.04 * W, SY2 - 0.12 * H, 0.05 * W, 0.02 * H, 18 * U, T, 8, 0.95)
        big_x(ctx, SHX, SHY - 0.010 * H, 0.10 * W, pk(T, A(84), 0.35))
        ctx.restore()

SHELF = [SHAMP, (0.30, 0.70, 1.0), (0.45, 0.88, 0.45), (1.0, 0.70, 0.20), (0.70, 0.50, 1.0)]
MOODS = ["sly", "joy", "happy", "innocent", "sing"]
def sh_shelf(ctx, T, lt, k):           # « Send this to someone with ten shampoos! »
    pbg(ctx, T, "pink", 0.46, 0.45, rays=True)
    BS = W * 0.074
    for row, y_ in enumerate((H * 0.425, H * 0.590)):
        ctx.new_path(); rrect(ctx, W * 0.03, y_ + 1.40 * BS, W * 0.88, 0.022 * H, 8 * U); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WOOD, 1); ctx.fill()
        for i in range(5):
            j = row * 5 + i; x_ = W * (0.115 + 0.175 * i)
            sc_ = popk(T, A(85) + 0.07 * j, 0.25)
            if sc_ <= 0: continue
            col = SHELF[(i + 2 * row) % 5]
            scaled(ctx, x_, y_, sc_)
            shampoo(ctx, x_, y_ + 0.006 * H * math.sin(T * 5 + j), BS, T, MOODS[(i + row) % 5], col, mix(col, (0, 0, 0), 0.35), ph=j * 0.7)
            ctx.restore()
    sc2 = popk(T, A(90), 0.3)
    if sc2 > 0: scaled(ctx, W * 0.875, H * 0.285, sc2); burst(ctx, W * 0.875, H * 0.285, W * 0.075, T, YEL, CORAL); poster_text(ctx, "×10", W * 0.875, H * 0.285, 84 * U, WHITE); ctx.restore()

SHOTS = [
    (0.0, sh_open),
    (A(2), sh_plate),
    (A(10), sh_dead),
    (A(16), sh_alive),
    (A(19) + 0.05, _focus(sh_alive, (1.32, 1.40), (HX + 0.05 * W, BY2 - 0.03 * H), (0.46, 0.47))),
    (A(21), sh_blood),
    (A(25), sh_egg),
    (A(28), sh_protein),
    (A(32), sh_lentils),
    (A(35), sh_lowiron),
    (A(41), sh_lemon),
    (A(44), sh_absorb),
    (A(49), _zoomed(sh_absorb, (1.10, 1.16), 0.56, 0.44)),
    (A(52), sh_seeds),
    (A(56), _zoomed(sh_seeds, (1.10, 1.16), 0.42, 0.48)),
    (A(58), sh_notlow),
    (A(63), sh_pills),
    (A(68), sh_toomuch),
    (A(75), sh_hairfall),
    (A(79), sh_lesson),
    (A(82) - 0.12, _zoomed(sh_lesson, (1.07, 1.11), 0.50, 0.42)),
    (A(85), sh_shelf),
    (A(91) + 0.62, sh_open),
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
    ttl("LOSING", Y1, 230, WHITE, -1, A(2))                       # image 1 : 2 mots
    ttl("HAIR?", Y2 + 0.008 * H, 235, YEL, -1, A(2), "flushed")
    ttl("YOUR PLATE", Y1, 215, WHITE, A(2), A(10), "plate")
    ttl("MISSING ONE?", Y2, 200, YEL, A(6), A(10), "think")
    ttl("THE HAIR YOU SEE", Y1, 180, WHITE, A(10), A(16))
    ttl("IS DEAD", Y2, 225, CORAL, A(14), A(16), "skull")
    ttl("ONLY THE ROOT", Y1, 195, WHITE, A(16), A(21))
    ttl("IS ALIVE", Y2, 225, GREEN, A(19), A(21), "heart")
    ttl("FED BY", Y1, 225, WHITE, A(21), A(25))
    ttl("YOUR BLOOD", Y2, 215, CORAL, A(23), A(25), "blood")
    ttl("1. EGGS", Y1, 235, YEL, A(25), A(32), "egg")
    ttl("PROTEIN", Y2, 220, WHITE, A(28), A(32), "muscle")
    ttl("2. LENTILS", Y1, 225, (1.0, 0.62, 0.25), A(32), A(35))
    ttl("IRON", Y2, 215, WHITE, A(33) + 0.15, A(35))
    ttl("LOW IRON", Y1, 230, WHITE, A(35), A(41))
    ttl("HAIR SHEDS", Y2, 215, CORAL, A(38), A(41), "scream")
    ttl("3. LEMON", Y1, 230, YEL, A(41), A(47), "lemon")
    ttl("VITAMIN C", Y2, 215, WHITE, A(45), A(47))
    ttl("HELPS ABSORB", Y1, 200, WHITE, A(47), A(52))
    ttl("PLANT IRON", Y2, 215, GREEN, A(50), A(52), "seedling")
    ttl("4. PUMPKIN SEEDS", Y1, 180, (1.0, 0.66, 0.20), A(52), A(58))
    ttl("ZINC", Y2, 230, WHITE, A(57), A(58), "sparkles")
    ttl("NOT LOW?", Y1, 230, WHITE, A(58), A(63), "think")
    ttl("PILLS", Y1, 240, PINK, A(63), A(68), "pill")
    ttl("NOT PROVEN", Y2, 215, WHITE, A(65), A(68), "shrug")
    ttl("TOO MUCH", Y1, 230, WHITE, A(68), A(79), "warning")
    ttl("VITAMIN A", Y2, 215, CORAL, A(71), A(74))
    ttl("SELENIUM", Y2, 215, GREEN, A(74), A(75))
    ttl("= HAIR FALLS", Y2, 210, CORAL, A(75), A(79), "scream")
    # l'enseignement, en grand, jusqu'à la fin
    ttl("FEED THE ROOT", Y1, 200, GREEN, A(79), 1e9, "seedling")
    ttl("NOT THE BOTTLE", Y2, 195, WHITE, A(82) - 0.10, 1e9, "lotion")
    kp = pk(T, A(85) + 0.10, 0.25) * e
    if kp > 0:
        sc_ = 0.6 + 0.4 * ease(clamp((T - A(85) - 0.1) / 0.25)) + 0.10 * math.sin(math.pi * clamp((T - A(85) - 0.1) / 0.35))
        x, y = W * 0.46, H * 0.285
        ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_); ctx.translate(-x, -y)
        pill(ctx, "SEND THIS TO A FRIEND", x, y, WHITE, 48, kp, emoji="send")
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
SCENES = {sc: _mk(sc) for sc in ("hook", "root", "protein", "iron", "vitc", "zinc", "twist", "lesson")}
SHORT_SCENES = ["hook", "root", "protein", "iron", "vitc", "zinc", "twist", "lesson"]

def cover(ctx):
    """Affiche = titre : « 4 FOODS YOUR HAIR ROOTS NEED 🥚 » ; l'assiette avec l'œuf, les lentilles, le citron et un 4e « ? »."""
    T = 2.0
    pbg(ctx, T, "sky", 0.50, 0.58, rays=True)
    hair_rain(ctx, T + 3.0, 0.55, 12, 0.25, 7)
    glow(ctx, W * 0.50, H * 0.60, W * 0.55, WHITE, 0.45)
    cx_, cy_, r_ = W * 0.50, H * 0.615, W * 0.44
    ctx.new_path(); ell(ctx, cx_, cy_ + 0.02 * H, 1.12 * r_, 0.74 * r_); rgba(ctx, (0.96, 0.30, 0.40), 0.95); ctx.fill()
    plate(ctx, cx_, cy_, r_, T)
    lentil_bowl(ctx, W * 0.69, H * 0.555, W * 0.155, T, "joy", ph=0.5)
    egg_char(ctx, W * 0.31, H * 0.545, W * 0.085, T, "joy", ph=0.2)
    lemon_char(ctx, W * 0.32, H * 0.672, W * 0.085, T, "joy", ph=1.2)
    qslot(ctx, W * 0.67, H * 0.680, W * 0.105, T, 1.0)
    sparkles(ctx, cx_, cy_, W * 0.44, H * 0.16, T, 6, 0.9)
    scrim(ctx, 0.42, 0.60)
    poster_text(ctx, "4 FOODS", W * 0.5, H * 0.195, 215 * U, YEL, W * 0.90)
    poster_text(ctx, "YOUR HAIR ROOTS", W * 0.5, H * 0.272, 158 * U, WHITE, W * 0.90)
    size = 200 * U; font(ctx, size); tw = ctx.text_extents("NEED").width
    poster_text(ctx, "NEED", W * 0.5 - 70 * U, H * 0.350, size, GREEN, W * 0.74)
    draw_emoji(ctx, "egg", W * 0.5 - 70 * U + tw / 2 + 95 * U, H * 0.352, 150 * U)
    sz_ = 60 * U; lab = "CAN YOU GUESS #4?"; font(ctx, sz_); tw_ = ctx.text_extents(lab).width; ew_ = 1.55 * sz_
    w_ = tw_ + ew_ + 70 * U; h_ = 1.75 * sz_; x_, y_ = W * 0.5, H * 0.815
    rrect(ctx, x_ - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0, 0, 0), 0.35); ctx.set_line_width(10 * U); ctx.stroke_preserve(); rgba(ctx, WHITE, 0.97); ctx.fill()
    text(ctx, lab, x_ - ew_ / 2, y_, sz_, DARK, 1.0)
    draw_emoji(ctx, "eyes", x_ + tw_ / 2 - ew_ / 2 + 1.05 * sz_, y_, 1.05 * sz_)

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("hairfall", 0.0, 0.40)
for i_ in (2, 10, 16, 21, 25, 28, 32, 35, 41, 44, 52, 58, 63, 68, 75, 79, 85): _s("whoosh", A(i_) - 0.08, 0.30)
for j_ in range(4): _s("tick", A(6 + j_), 0.45)
_s("hit", A(15), 0.30)
_f("sprout", A(19), 0.40)
_s("shimmer", A(23), 0.35)
for i_ in (25, 32, 41, 52): _s("ding", A(i_) + 0.06, 0.40)
_f("egg", A(27) - 0.05, 0.60)
_s("shimmer", A(31), 0.30)
_f("lentils", A(34), 0.50)
_f("hairfall", A(38), 0.50)
_f("lemon", A(45), 0.55)
_s("shimmer", A(49), 0.45)
_s("shimmer", A(57), 0.40)
_s("ding", A(62), 0.40)
_f("pills", A(63), 0.55)
_f("pills", A(70), 0.50)
_f("hairfall", A(76), 0.60); _s("hit", A(78), 0.25)
_f("sprout", A(79) + 0.10, 0.45)
_s("hit", A(84), 0.35)
for j_ in range(10): _s("tick", A(85) + 0.07 * j_, 0.22)
_f("hairfall", A(91) + 0.62, 0.30)
