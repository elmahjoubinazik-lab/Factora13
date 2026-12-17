exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 074 (Short seul, 9:16, ≈ 31 s) — « Crows Never Forget Your Face 😳 », en DESSINS MAISON (aucune image d'IA).
# Accroche A validée par Nazik (2026-12-17) : « Annoy a crow once, and it remembers your face for years! And it tells its friends. »
# Faits (sources dans meta_en.json) : expérience de l'Université de Washington à Seattle (Marzluff et al. 2010, Animal Behaviour) :
# des chercheurs portant un masque d'homme des cavernes ont capturé (bagué puis relâché) quelques corbeaux ; ensuite, les corbeaux ont
# crié sur toute personne portant ce masque, même dans la foule, et ont ignoré un autre masque ; des corbeaux jamais capturés s'y sont mis,
# appris des autres (Cornell et al. 2012, Proc. R. Soc. B) ; la rancune a duré plus de dix ans (NPR 2020, Audubon).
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


def thought(ctx, x, y, rx, ry, T, a=1.0):
    """Bulle de pensée (nuage blanc) + petites bulles vers le bas à gauche."""
    pts = [(0, 0, 1.0), (-0.55, 0.15, 0.62), (0.55, 0.15, 0.62), (-0.30, -0.42, 0.60), (0.32, -0.42, 0.60), (0.0, 0.42, 0.62)]
    for (dx, dy, rr) in pts: ctx.new_path(); ell(ctx, x + dx * rx, y + dy * ry, rr * rx * 0.62 + 10 * U, rr * ry * 0.62 + 10 * U); rgba(ctx, LINE, a); ctx.fill()
    for (dx, dy, rr) in pts: ctx.new_path(); ell(ctx, x + dx * rx, y + dy * ry, rr * rx * 0.62, rr * ry * 0.62); rgba(ctx, WHITE, a); ctx.fill()
    for i, (dx, dy, rr) in enumerate(((-0.70, 0.95, 0.10), (-0.92, 1.25, 0.065))):
        dot(ctx, x + dx * rx, y + dy * ry, rr * rx + 8 * U, LINE, a); dot(ctx, x + dx * rx, y + dy * ry, rr * rx, WHITE, a)



MOUTH_R = (0.45, 0.08, 0.12)
RED = (1.0, 0.22, 0.28)
WOOD, WOOD_D = (0.80, 0.50, 0.26), (0.52, 0.28, 0.12)
LEAF, LEAF_D = (0.42, 0.86, 0.30), (0.16, 0.56, 0.18)

# ================================================================ ép. 074 : le corbeau mignon aux grands yeux (vue de face)
CROW, CROW_D, CROW_L = (0.17, 0.19, 0.34), (0.04, 0.04, 0.09), (0.46, 0.54, 0.92)
BEAK_C, BEAK_D, BEAK_L = (0.42, 0.43, 0.52), (0.17, 0.17, 0.23), (0.76, 0.78, 0.88)
FOOT = (0.34, 0.34, 0.42)
BAND = (1.0, 0.55, 0.08)

def _cgrad(x, y, r, young=False):
    c0, c1, c2 = mix(CROW_L, CROW, 0.30), CROW, CROW_D
    if young: c0, c1, c2 = mix(c0, WHITE, 0.15), mix(c1, (0.42, 0.46, 0.62), 0.30), mix(c2, (0.20, 0.20, 0.30), 0.35)
    g = cairo.RadialGradient(x - 0.35 * r, y - 0.45 * r, 0.05 * r, x, y, 1.05 * r)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(0.55, *c1); g.add_color_stop_rgb(1, *c2)
    return g

def _stroke(ctx, w, a=1.0):
    ctx.set_line_width(w); rgba(ctx, LINE, a); ctx.stroke()

def crow_eye(ctx, ex, ey, s, expr, T, look, sgn, young, ph):
    big = 1.10 if young else 1.0
    rx, ry = 0.33 * s * big, 0.40 * s * big
    if expr == "joy":   # yeux fermés de bonheur « ^ ^ » (blancs, lisibles sur les plumes noires)
        ctx.new_path(); ctx.arc(ex, ey + 0.10 * s, 0.20 * s, 1.15 * math.pi, 1.85 * math.pi)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(0.09 * s); rgba(ctx, WHITE, 0.95); ctx.stroke()
        return
    ctx.new_path(); ell(ctx, ex, ey, rx * 1.12, ry * 1.10); rgba(ctx, LINE, 1); ctx.fill()
    ctx.new_path(); ell(ctx, ex, ey, rx, ry)
    gw = cairo.RadialGradient(ex - 0.1 * s, ey - 0.15 * s, 0.02 * s, ex, ey, ry)
    gw.add_color_stop_rgb(0, 1, 1, 1); gw.add_color_stop_rgb(1, 0.86, 0.90, 1.0); ctx.set_source(gw); ctx.fill()
    pr = {"angry": 0.17, "shock": 0.10, "happy": 0.235, "proud": 0.21}.get(expr, 0.20) * s * big
    lx, ly = look
    px_, py_ = ex + lx * 0.12 * s, ey + ly * 0.13 * s
    if expr == "shock": px_ += 0.01 * s * math.sin(T * 50)
    ctx.new_path(); ell(ctx, px_, py_, pr, pr * 1.12)
    gp = cairo.RadialGradient(px_, py_ + 0.3 * pr, 0.1 * pr, px_, py_, pr * 1.1)
    gp.add_color_stop_rgb(0, 0.30, 0.18, 0.10); gp.add_color_stop_rgb(0.6, 0.10, 0.05, 0.04); gp.add_color_stop_rgb(1, 0.02, 0.01, 0.02)
    ctx.set_source(gp); ctx.fill()
    dot(ctx, px_ - 0.40 * pr, py_ - 0.45 * pr, 0.36 * pr, WHITE, 1)
    dot(ctx, px_ + 0.42 * pr, py_ + 0.40 * pr, 0.17 * pr, WHITE, 0.95)
    if expr == "happy": dot(ctx, px_ + 0.35 * pr, py_ - 0.55 * pr, 0.12 * pr, WHITE, 0.9)
    # paupières (plumes du visage) : colère = coupe en biais vers le bec ; ennui = à moitié fermées ; clignement
    lid = {"bored": 0.48, "proud": 0.22, "sly": 0.38}.get(expr, 0.0)
    b_ = _blink(T, 0.9 + ph)
    ctx.save(); ctx.new_path(); ell(ctx, ex, ey, rx * 1.12, ry * 1.10); ctx.clip()
    if expr == "angry":
        yi, yo = ey - 0.02 * s, ey - 0.40 * s        # côté bec (intérieur) plus bas
        xi, xo = ex - sgn * rx * 1.3, ex + sgn * rx * 1.3
        ctx.new_path(); ctx.move_to(xi, yi); ctx.line_to(xo, yo); ctx.line_to(xo, ey - ry * 1.5); ctx.line_to(xi, ey - ry * 1.5); ctx.close_path()
        ctx.set_source(_cgrad(ex, ey - 0.4 * s, 0.6 * s, young)); ctx.fill()
        ctx.new_path(); ctx.move_to(xi, yi); ctx.line_to(xo, yo); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    lid = max(lid, b_)
    if lid > 0:
        yl = ey - ry * 1.1 + 2.2 * ry * lid
        ctx.new_path(); ctx.rectangle(ex - rx * 1.3, ey - ry * 1.5, rx * 2.6, yl - (ey - ry * 1.5)); ctx.set_source(_cgrad(ex, ey - 0.4 * s, 0.6 * s, young)); ctx.fill()
        ctx.new_path(); ctx.move_to(ex - rx * 1.2, yl); ctx.line_to(ex + rx * 1.2, yl); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ell(ctx, ex, ey, rx, ry); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    # sourcils (petites plumes épaisses)
    if expr in ("angry", "shock", "bored", "sly", "proud"):
        if expr == "angry": p0, p1 = (ex - sgn * 0.30 * s, ey - 0.20 * s), (ex + sgn * 0.34 * s, ey - 0.58 * s)
        elif expr == "shock": p0, p1 = (ex - sgn * 0.26 * s, ey - 0.60 * s), (ex + sgn * 0.30 * s, ey - 0.56 * s)
        elif expr == "sly": p0, p1 = (ex - sgn * 0.28 * s, ey - 0.40 * s), (ex + sgn * 0.30 * s, ey - (0.52 if sgn < 0 else 0.30) * s)
        else: p0, p1 = (ex - sgn * 0.28 * s, ey - 0.44 * s), (ex + sgn * 0.30 * s, ey - 0.44 * s)
        ctx.new_path(); ctx.move_to(*p0); ctx.line_to(*p1); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(0.16 * s + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.16 * s); rgba(ctx, mix(CROW_L, CROW, 0.45), 1); ctx.stroke()

def crow_beak(ctx, bx, by, s, o, expr, T, turn):
    """Bec vu de face ; o = ouverture (0..1)."""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    tip = turn * 0.16 * s
    if o > 0.03:   # bouche ouverte (gorge rouge + langue), mâchoire inférieure en dessous
        my, mry = by + 0.30 * s + 0.06 * s * o, (0.06 + 0.22 * o) * s
        ctx.new_path(); ell(ctx, bx + tip * 0.5, my, 0.22 * s, mry); rgba(ctx, MOUTH_R, 1); ctx.fill()
        ctx.save(); ctx.new_path(); ell(ctx, bx + tip * 0.5, my, 0.22 * s, mry); ctx.clip()
        ctx.new_path(); ell(ctx, bx + tip * 0.5, my + 0.75 * mry, 0.15 * s, 0.45 * mry); rgba(ctx, (1.0, 0.48, 0.58), 1); ctx.fill(); ctx.restore()
        ly0 = my + mry * 0.55
        ctx.new_path(); ctx.move_to(bx - 0.24 * s, ly0 - 0.02 * s); ctx.curve_to(bx - 0.18 * s, ly0 + 0.10 * s, bx - 0.06 * s, ly0 + 0.22 * s, bx + tip, ly0 + 0.26 * s)
        ctx.curve_to(bx + 0.06 * s, ly0 + 0.22 * s, bx + 0.18 * s, ly0 + 0.10 * s, bx + 0.24 * s, ly0 - 0.02 * s)
        ctx.curve_to(bx + 0.10 * s, ly0 + 0.08 * s, bx - 0.10 * s, ly0 + 0.08 * s, bx - 0.24 * s, ly0 - 0.02 * s); ctx.close_path()
        ctx.set_source_rgb(*BEAK_D); ctx.fill_preserve(); _stroke(ctx, 0.045 * s)
    else:          # bec fermé : petite mâchoire inférieure sous la pointe
        ctx.new_path(); ctx.move_to(bx - 0.16 * s, by + 0.24 * s); ctx.line_to(bx + 0.16 * s, by + 0.24 * s); ctx.line_to(bx + tip * 0.8, by + 0.50 * s); ctx.close_path()
        ctx.set_source_rgb(*BEAK_D); ctx.fill_preserve(); _stroke(ctx, 0.045 * s)
    ty = by + (0.46 - 0.14 * o) * s
    ctx.new_path(); ctx.move_to(bx - 0.30 * s, by - 0.02 * s)
    ctx.curve_to(bx - 0.22 * s, by - 0.10 * s, bx + 0.22 * s, by - 0.10 * s, bx + 0.30 * s, by - 0.02 * s)
    ctx.curve_to(bx + 0.24 * s, by + 0.14 * s, bx + tip + 0.06 * s, ty - 0.06 * s, bx + tip, ty)
    ctx.curve_to(bx + tip - 0.06 * s, ty - 0.06 * s, bx - 0.24 * s, by + 0.14 * s, bx - 0.30 * s, by - 0.02 * s); ctx.close_path()
    g = cairo.LinearGradient(bx - 0.3 * s, by, bx + 0.3 * s, ty); g.add_color_stop_rgb(0, *BEAK_L); g.add_color_stop_rgb(0.45, *BEAK_C); g.add_color_stop_rgb(1, *BEAK_D)
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 0.05 * s)
    ctx.new_path(); ctx.move_to(bx - 0.17 * s, by + 0.02 * s); ctx.curve_to(bx - 0.12 * s, by + 0.12 * s, bx - 0.06 * s, by + 0.20 * s, bx - 0.02 * s, by + 0.25 * s)
    ctx.set_line_width(0.04 * s); rgba(ctx, WHITE, 0.55); ctx.stroke()
    for sgn in (-1, 1): dot(ctx, bx + sgn * 0.09 * s + tip * 0.3, by + 0.06 * s, 0.025 * s, BEAK_D, 0.9)   # narines

def crow_wing(ctx, x, y, s, sgn, r, T, young):
    """Aile repliée sur le flanc (r = 0) ou levée vers l'extérieur (r = 1)."""
    ctx.save(); ctx.translate(x + sgn * 0.78 * s, y + 0.95 * s); ctx.rotate(-sgn * (0.18 + 2.25 * r))
    def wp():
        ctx.new_path(); ctx.move_to(-0.26 * s, 0)
        ctx.curve_to(-0.40 * s, 0.45 * s, -0.30 * s, 0.95 * s, -0.06 * s, 1.22 * s)
        ctx.curve_to(0.00 * s, 1.10 * s, 0.06 * s, 1.18 * s, 0.10 * s, 1.08 * s)
        ctx.curve_to(0.16 * s, 1.02 * s, 0.22 * s, 1.06 * s, 0.25 * s, 0.92 * s)
        ctx.curve_to(0.36 * s, 0.60 * s, 0.34 * s, 0.25 * s, 0.24 * s, 0.0)
        ctx.curve_to(0.10 * s, -0.12 * s, -0.12 * s, -0.12 * s, -0.26 * s, 0); ctx.close_path()
    wp(); g = cairo.LinearGradient(0, 0, 0, 1.2 * s)
    c0 = mix(CROW_L, CROW, 0.45) if not young else mix(CROW_L, WHITE, 0.2)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *CROW_D); ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 0.045 * s)
    for k in (0.45, 0.72):   # lignes de plumes
        ctx.new_path(); ctx.move_to(-0.24 * s, k * s); ctx.curve_to(-0.05 * s, k * s + 0.10 * s, 0.12 * s, k * s + 0.05 * s, 0.28 * s, k * s - 0.06 * s)
        ctx.set_line_width(0.03 * s); rgba(ctx, CROW_L, 0.45); ctx.stroke()
    ctx.restore()

def crow(ctx, x, y, s, T, expr="angry", look=(0, 0), beak=None, wings=(0.0, 0.0), turn=0.0, band=False, young=False, ph=0.0, a=1.0, legs=True, caw_t=None):
    """Corbeau mignon vu de face ; (x, y) = centre de la tête, s = rayon de la tête ; pattes à y + 2,55 s.
    expr : angry | happy | joy | shock | bored | proud | sly | calm ; beak = ouverture (None : il crie s'il est en colère)."""
    if a <= 0: return
    if a < 1: ctx.push_group()
    if beak is None:
        beak = (0.55 + 0.45 * abs(math.sin(T * 7.5 + ph))) if expr == "angry" else 0.0
    if caw_t is not None:   # un seul cri bref à caw_t
        u = T - caw_t; beak = math.sin(math.pi * clamp(u / 0.45)) if 0 < u < 0.45 else 0.0
    hop = 0.05 * s * abs(math.sin(T * 7.5 + ph)) if (expr == "angry" and beak > 0.2) else 0.0
    y = y - hop
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # queue (éventail derrière le corps)
    for dx in (-0.34, 0.0, 0.34):
        ctx.new_path(); ell(ctx, x + dx * 1.1 * s, y + 2.30 * s, 0.21 * s, 0.52 * s, -dx * 1.1)
        ctx.set_source(_cgrad(x + dx * s, y + 2.2 * s, 0.6 * s, young)); ctx.fill_preserve(); _stroke(ctx, 0.045 * s)
    # pattes
    if legs:
        for sgn in (-1, 1):
            hx, hy = x + sgn * 0.38 * s, y + 2.55 * s
            ctx.new_path(); ctx.move_to(x + sgn * 0.34 * s, y + 2.0 * s); ctx.line_to(hx, hy)
            ctx.set_line_width(0.12 * s + 6 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.12 * s); rgba(ctx, FOOT, 1); ctx.stroke()
            for an in (-2.4, -1.57, -0.74):
                ctx.new_path(); ctx.move_to(hx, hy); ctx.line_to(hx + 0.22 * s * math.cos(-an), hy + 0.10 * s * math.sin(-an) + 0.06 * s)
                ctx.set_line_width(0.08 * s + 5 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.08 * s); rgba(ctx, FOOT, 1); ctx.stroke()
            if band and sgn < 0:   # bague de baguage (oiseau capturé puis relâché)
                ctx.new_path(); rrect(ctx, x - 0.36 * s - 0.11 * s, y + 2.20 * s, 0.22 * s, 0.14 * s, 0.04 * s); ctx.set_source_rgb(*BAND); ctx.fill_preserve(); _stroke(ctx, 0.03 * s)
    # corps
    ctx.new_path(); ell(ctx, x, y + 1.32 * s, 1.02 * s, 1.08 * s); ctx.set_source(_cgrad(x, y + 1.2 * s, 1.1 * s, young)); ctx.fill_preserve(); _stroke(ctx, 0.05 * s)
    for row, (dy, n) in enumerate(((1.05, 3), (1.42, 4), (1.78, 3))):   # plumes du poitrail
        for i in range(n):
            fx = x + (i - (n - 1) / 2) * 0.32 * s
            ctx.new_path(); ctx.arc(fx, y + dy * s, 0.13 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.035 * s); rgba(ctx, CROW_L, 0.32); ctx.stroke()
    # ailes
    flap = wings
    for i, sgn in enumerate((-1, 1)): crow_wing(ctx, x, y, s, sgn, clamp(flap[i]), T, young)
    # tête
    ctx.new_path(); ctx.arc(x, y, s, 0, 2 * math.pi); ctx.set_source(_cgrad(x, y, s, young)); ctx.fill_preserve(); _stroke(ctx, 0.05 * s)
    tx_ = x + turn * 0.15 * s
    for dx, h_, r_ in ((-0.16, 0.30, -0.35), (0.02, 0.40, 0.0), (0.20, 0.28, 0.40)):   # houppette
        ctx.save(); ctx.translate(tx_ + dx * s, y - 0.92 * s); ctx.rotate(r_)
        ctx.new_path(); ell(ctx, 0, -h_ * 0.55 * s, 0.09 * s, h_ * 0.6 * s); ctx.set_source(_cgrad(0, -0.2 * s, 0.4 * s, young)); ctx.fill_preserve(); _stroke(ctx, 0.04 * s)
        ctx.restore()
    ctx.new_path(); ctx.arc(x, y, s, 0, 2 * math.pi); ctx.set_source(_cgrad(x, y, s, young)); ctx.fill()   # recouvre la base des plumes
    ctx.new_path(); ctx.arc(x, y, s, 0, 2 * math.pi); _stroke(ctx, 0.05 * s)
    ctx.new_path(); ell(ctx, x - 0.42 * s, y - 0.58 * s, 0.26 * s, 0.10 * s, -0.5); rgba(ctx, WHITE, 0.22); ctx.fill()   # reflet bleuté
    for sgn in (-1, 1):   # joues roses
        ctx.new_path(); ell(ctx, x + sgn * 0.64 * s + turn * 0.12 * s, y + 0.36 * s, 0.15 * s, 0.08 * s); rgba(ctx, (1.0, 0.45, 0.60), 0.55 if expr != "angry" else 0.35); ctx.fill()
    for sgn in (-1, 1):
        crow_eye(ctx, x + sgn * 0.42 * s + turn * 0.24 * s, y - 0.04 * s, s, expr, T, look, sgn, young, ph)
    crow_beak(ctx, x + turn * 0.34 * s, y + 0.30 * s, s, beak, expr, T, turn)
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def shout(ctx, x, y, r, T, a=1.0, ang0=0.0, spread=math.pi, n=7, col=WHITE):
    """Traits de cri qui jaillissent du bec (éventail centré sur ang0)."""
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        an = ang0 - spread / 2 + spread * i / max(n - 1, 1)
        ph = (T * 3.2 + i * 0.29) % 1
        r0, r1 = r * (1.0 + 0.35 * ph), r * (1.35 + 0.35 * ph)
        ctx.new_path(); ctx.move_to(x + r0 * math.cos(an), y + r0 * math.sin(an)); ctx.line_to(x + r1 * math.cos(an), y + r1 * math.sin(an))
        ctx.set_line_width(14 * U + 6 * U); rgba(ctx, LINE, a * (1 - ph) * 0.8); ctx.stroke_preserve()
        ctx.set_line_width(14 * U); rgba(ctx, col, a * (1 - ph)); ctx.stroke()

def caw(ctx, x, y, size, T, t0, txt="CAW!", col=YEL, fg=RED, a=1.0, rot=-0.12):
    """Bulle hérissée « CAW! » qui claque à t0 et tremble."""
    k = pk(T, t0, 0.22)
    if k <= 0 or a <= 0: return
    sc_ = (0.5 + 0.5 * ease(k) + 0.15 * math.sin(math.pi * k)) * (1 + 0.04 * math.sin(T * 30))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot + 0.04 * math.sin(T * 17)); ctx.scale(sc_, sc_)
    r = size * U
    star_path(ctx, 0, 0, r * 1.25, n=12, inner=0.78, rot=T * 0.3); rgba(ctx, LINE, a); ctx.set_line_width(14 * U); ctx.stroke_preserve(); rgba(ctx, col, a); ctx.fill()
    poster_text(ctx, txt, 0, 0, r * 0.62, fg, r * 2.0)
    ctx.restore()

# ---------------------------------------------------------------- décors : parc, branche, ville
def park(ctx, T, name="sky", gy=0.64, city=False):
    pbg(ctx, T, name, 0.46, 0.30)
    if city: skyline(ctx, T, H * gy)
    for i, (fx, r) in enumerate(((0.06, 0.10), (0.26, 0.13), (0.55, 0.11), (0.80, 0.14), (0.99, 0.10))):
        dot(ctx, W * fx, H * gy - 0.015 * H, W * r, mix(LEAF, WHITE, 0.45), 0.55)
    g = cairo.LinearGradient(0, H * gy, 0, H); g.add_color_stop_rgb(0, *mix(LEAF, WHITE, 0.15)); g.add_color_stop_rgb(1, *LEAF_D)
    ctx.rectangle(0, H * gy, W, H - H * gy); ctx.set_source(g); ctx.fill()
    ctx.rectangle(0, H * gy - 6 * U, W, 12 * U); rgba(ctx, LINE, 0.55); ctx.fill()

def skyline(ctx, T, gy):
    """Silhouette de ville (Seattle : la tour Space Needle à droite), estompée."""
    col = mix(WHITE, (0.55, 0.70, 0.95), 0.35)
    for i, (fx, w_, h_) in enumerate(((0.02, 0.08, 0.10), (0.11, 0.07, 0.15), (0.19, 0.09, 0.12), (0.30, 0.06, 0.19), (0.37, 0.08, 0.13),
                                      (0.47, 0.07, 0.17), (0.55, 0.09, 0.11), (0.88, 0.07, 0.14), (0.95, 0.08, 0.10))):
        ctx.rectangle(W * fx, gy - H * h_, W * w_, H * h_); rgba(ctx, col, 0.55); ctx.fill()
        for j in range(int(h_ * 40)):
            for c in range(2):
                ctx.rectangle(W * fx + W * w_ * (0.22 + 0.40 * c), gy - H * h_ + H * 0.012 + j * H * 0.024, W * w_ * 0.18, H * 0.010); rgba(ctx, WHITE, 0.35); ctx.fill()
    nx, top = W * 0.76, gy - H * 0.30
    ctx.new_path(); ctx.move_to(nx - W * 0.045, gy); ctx.line_to(nx - W * 0.008, top + H * 0.05); ctx.line_to(nx + W * 0.008, top + H * 0.05); ctx.line_to(nx + W * 0.045, gy); ctx.close_path(); rgba(ctx, col, 0.7); ctx.fill()
    ctx.new_path(); ell(ctx, nx, top + H * 0.035, W * 0.075, H * 0.014); rgba(ctx, col, 0.85); ctx.fill()
    ctx.new_path(); ell(ctx, nx, top + H * 0.022, W * 0.045, H * 0.012); rgba(ctx, col, 0.85); ctx.fill()
    ctx.rectangle(nx - W * 0.003, top - H * 0.03, W * 0.006, H * 0.05); rgba(ctx, col, 0.85); ctx.fill()

def branch(ctx, x0, x1, y, T, w=None):
    w = w or H * 0.030
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x0, y + 0.3 * w); ctx.curve_to(x0 + (x1 - x0) * 0.35, y - 0.4 * w, x0 + (x1 - x0) * 0.65, y + 0.5 * w, x1, y)
    ctx.set_line_width(w + 10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, y - w / 2, 0, y + w / 2); g.add_color_stop_rgb(0, *mix(WOOD, WHITE, 0.25)); g.add_color_stop_rgb(1, *WOOD_D)
    ctx.set_line_width(w); ctx.set_source(g); ctx.stroke()
    for i, (fx, dy, rot) in enumerate(((0.08, -1.2, -0.6), (0.22, 1.0, 0.5), (0.52, -1.1, -0.3), (0.78, 1.1, 0.7), (0.93, -1.0, -0.8))):
        lx, ly = x0 + (x1 - x0) * fx, y + dy * w
        ctx.save(); ctx.translate(lx, ly); ctx.rotate(rot + 0.08 * math.sin(T * 2 + i))
        ctx.new_path(); ell(ctx, 0, 0, 0.9 * w, 0.42 * w); rgba(ctx, LEAF, 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(-0.7 * w, 0); ctx.line_to(0.7 * w, 0); ctx.set_line_width(4 * U); rgba(ctx, LEAF_D, 1); ctx.stroke()
        ctx.restore()

def perched(ctx, x, by, s, T, **kw):
    """Corbeau posé sur une branche dont le dessus est à by."""
    crow(ctx, x, by - 2.55 * s + 0.03 * s, s, T, **kw)

# ---------------------------------------------------------------- les masques
MASKC, MASKC_D = (0.92, 0.70, 0.46), (0.72, 0.46, 0.26)
MHAIR, MHAIR_D = (0.42, 0.24, 0.10), (0.22, 0.11, 0.04)
def caveman_mask(ctx, x, y, s, T, a=1.0):
    """Masque d'homme des cavernes (cheveux hirsutes, mono-sourcil, gros nez, barbe) posé sur une tête (x, y, s)."""
    if a <= 0: return
    ctx.push_group(); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for sgn in (-1, 1):   # élastique
        ctx.new_path(); ctx.move_to(x + sgn * 0.70 * s, y - 0.05 * s); ctx.line_to(x + sgn * 1.00 * s, y + 0.02 * s); ctx.set_line_width(0.06 * s); rgba(ctx, LINE, 1); ctx.stroke()
    n = 15; ctx.new_path()
    for i in range(n + 1):   # cheveux en pétard (derrière)
        an = math.pi * (0.96 + 1.08 * i / n); rr = (1.18 if i % 2 else 0.92) * s
        ctx.line_to(x + rr * math.cos(an), y - 0.02 * s + rr * 0.98 * math.sin(an))
    ctx.close_path(); hg = cairo.LinearGradient(0, y - 1.2 * s, 0, y); hg.add_color_stop_rgb(0, *mix(MHAIR, WHITE, 0.18)); hg.add_color_stop_rgb(1, *MHAIR_D)
    ctx.set_source(hg); ctx.fill_preserve(); _stroke(ctx, 0.045 * s)
    ctx.new_path(); ell(ctx, x, y + 0.10 * s, 0.82 * s, 0.86 * s)
    g = cairo.RadialGradient(x - 0.25 * s, y - 0.2 * s, 0.1 * s, x, y + 0.1 * s, 0.9 * s); g.add_color_stop_rgb(0, *mix(MASKC, WHITE, 0.30)); g.add_color_stop_rgb(1, *MASKC_D)
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 0.045 * s)
    ctx.new_path()   # frange
    for i in range(9):
        fx = -0.70 + 1.40 * i / 8
        ctx.line_to(x + fx * s, y + (-0.38 if i % 2 else -0.62) * s)
    ctx.line_to(x + 0.66 * s, y - 0.80 * s); ctx.line_to(x - 0.66 * s, y - 0.80 * s); ctx.close_path(); ctx.set_source(hg); ctx.fill_preserve(); _stroke(ctx, 0.04 * s)
    ctx.new_path(); ctx.move_to(x - 0.62 * s, y - 0.16 * s)   # mono-sourcil broussailleux
    for i in range(1, 11): ctx.line_to(x - 0.62 * s + 1.24 * s * i / 10, y - 0.16 * s + (0.05 if i % 2 else -0.05) * s - 0.06 * s * math.sin(math.pi * i / 10))
    ctx.set_line_width(0.17 * s + 6 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.17 * s); ctx.set_source_rgb(*MHAIR); ctx.stroke()
    for sgn in (-1, 1):   # trous des yeux (on devine les yeux de la personne)
        ctx.new_path(); ell(ctx, x + sgn * 0.30 * s, y + 0.06 * s, 0.14 * s, 0.10 * s); rgba(ctx, (0.08, 0.04, 0.02), 1); ctx.fill()
        dot(ctx, x + sgn * 0.30 * s + 0.02 * s, y + 0.06 * s, 0.05 * s, WHITE, 0.9); dot(ctx, x + sgn * 0.30 * s + 0.03 * s, y + 0.065 * s, 0.028 * s, (0.05, 0.05, 0.08), 1)
    ctx.new_path()   # barbe hirsute
    ctx.move_to(x - 0.80 * s, y + 0.25 * s)
    for i in range(1, 12):
        an = math.pi * (1.0 - i / 12); rr = (0.98 if i % 2 else 0.82) * s
        ctx.line_to(x + rr * math.cos(an) * 0.92, y + 0.25 * s + rr * math.sin(an) * 0.95)
    ctx.line_to(x + 0.80 * s, y + 0.25 * s); ctx.curve_to(x + 0.45 * s, y + 0.50 * s, x - 0.45 * s, y + 0.50 * s, x - 0.80 * s, y + 0.25 * s); ctx.close_path()
    ctx.set_source(hg); ctx.fill_preserve(); _stroke(ctx, 0.04 * s)
    ctx.new_path(); ell(ctx, x, y + 0.60 * s, 0.24 * s, 0.13 * s); rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); _stroke(ctx, 0.035 * s)   # grand sourire
    for sgn in (-1, 1): ctx.new_path(); ctx.rectangle(x + sgn * 0.08 * s - 0.06 * s, y + 0.48 * s, 0.12 * s, 0.10 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); _stroke(ctx, 0.02 * s)
    ctx.new_path(); ell(ctx, x, y + 0.33 * s, 0.21 * s, 0.16 * s)   # gros nez
    gn = cairo.RadialGradient(x - 0.06 * s, y + 0.28 * s, 0.02 * s, x, y + 0.33 * s, 0.22 * s); gn.add_color_stop_rgb(0, *mix(MASKC, WHITE, 0.4)); gn.add_color_stop_rgb(1, *MASKC_D)
    ctx.set_source(gn); ctx.fill_preserve(); _stroke(ctx, 0.035 * s)
    for sgn in (-1, 1): dot(ctx, x + sgn * 0.08 * s, y + 0.40 * s, 0.035 * s, LINE, 0.8)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

PLAIN, PLAIN_D = (0.86, 0.84, 1.0), (0.58, 0.54, 0.92)
def plain_mask(ctx, x, y, s, T, a=1.0):
    """L'autre masque (neutre) : un masque lisse et souriant, lavande."""
    if a <= 0: return
    ctx.push_group()
    for sgn in (-1, 1):
        ctx.new_path(); ctx.move_to(x + sgn * 0.78 * s, y - 0.05 * s); ctx.line_to(x + sgn * 1.00 * s, y + 0.02 * s); ctx.set_line_width(0.06 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x, y + 0.08 * s, 0.86 * s, 0.94 * s)
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.3 * s, 0.1 * s, x, y, 1.0 * s); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.6, *PLAIN); g.add_color_stop_rgb(1, *PLAIN_D)
    ctx.set_source(g); ctx.fill_preserve(); _stroke(ctx, 0.045 * s)
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, x + sgn * 0.30 * s, y + 0.02 * s, 0.13 * s, 0.09 * s); rgba(ctx, (0.10, 0.08, 0.18), 1); ctx.fill()
        dot(ctx, x + sgn * 0.30 * s + 0.02 * s, y + 0.02 * s, 0.045 * s, WHITE, 0.9)
        ctx.new_path(); ell(ctx, x + sgn * 0.52 * s, y + 0.36 * s, 0.13 * s, 0.07 * s); rgba(ctx, (1.0, 0.55, 0.70), 0.6); ctx.fill()
    ctx.new_path(); ctx.arc(x, y + 0.34 * s, 0.22 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def masked(ctx, x, y, s, T, who=3, mask="cave", arms="down", coat=False, walk=0.0, ma=1.0, bottom=None):
    """Personnage qui porte un masque (cave = homme des cavernes, plain = l'autre masque)."""
    bx = x + walk * 0.04 * s * math.sin(T * 9)
    by = y - walk * 0.03 * s * abs(math.sin(T * 9))
    person(ctx, bx, by, s, T, who, "smile", arms=arms, coat=coat, bottom=bottom)
    if mask == "cave": caveman_mask(ctx, bx, by, s, T, ma)
    elif mask == "plain": plain_mask(ctx, bx, by, s, T, ma)

def face_of(ctx, x, y, s, T, who=3, expr="smile", mask=None):
    sk, skd, hr, sh, shd, st = WHO[who]
    head(ctx, x, y, s, T, expr, (0, 0), 0.0, hr, sk, skd, st)
    if mask == "cave": caveman_mask(ctx, x, y, s, T)

def polaroid(ctx, x, y, w, T, who=3, expr="shock", mask=None, rot=0.0, a=1.0, bgc=(0.55, 0.85, 1.0), stamp=None):
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    h = 1.18 * w
    ctx.new_path(); rrect(ctx, -w / 2 + 10 * U, -h / 2 + 14 * U, w, h, 0.03 * w); rgba(ctx, (0, 0, 0), 0.25); ctx.fill()
    ctx.new_path(); rrect(ctx, -w / 2, -h / 2, w, h, 0.03 * w); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()
    pw = 0.86 * w; py0 = -h / 2 + 0.07 * w
    ctx.save(); ctx.new_path(); ctx.rectangle(-pw / 2, py0, pw, pw); ctx.clip()
    g = cairo.LinearGradient(0, py0, 0, py0 + pw); g.add_color_stop_rgb(0, *mix(bgc, WHITE, 0.4)); g.add_color_stop_rgb(1, *bgc); ctx.set_source(g); ctx.paint()
    sk, skd, hr, sh, shd, st = WHO[who]
    torso(ctx, 0, py0 + pw * 0.52, pw * 0.30, sh, shd)
    face_of(ctx, 0, py0 + pw * 0.52, pw * 0.30, T, who, expr, mask)
    ctx.restore()
    ctx.new_path(); ctx.rectangle(-pw / 2, py0, pw, pw); ctx.set_line_width(6 * U); rgba(ctx, LINE, 0.8); ctx.stroke()
    ctx.restore()
    if stamp: draw_emoji(ctx, stamp, x + w * 0.38, y + h * 0.36, w * 0.36)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def wanted(ctx, x, y, w, T, a=1.0, rot=-0.04):
    """Affiche « WANTED » avec le masque d'homme des cavernes."""
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    h = 1.30 * w
    ctx.new_path(); rrect(ctx, -w / 2, -h / 2, w, h, 0.02 * w)
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2); g.add_color_stop_rgb(0, 1.0, 0.95, 0.80); g.add_color_stop_rgb(1, 0.95, 0.82, 0.58); ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke()
    poster_text(ctx, "WANTED", 0, -h / 2 + 0.16 * w, 0.20 * w, RED, 0.86 * w)
    ctx.save(); ctx.new_path(); ctx.rectangle(-0.38 * w, -h / 2 + 0.30 * w, 0.76 * w, 0.76 * w); ctx.clip()
    ctx.rectangle(-0.38 * w, -h / 2 + 0.30 * w, 0.76 * w, 0.76 * w); rgba(ctx, (0.98, 0.88, 0.66), 1); ctx.fill()
    caveman_mask(ctx, 0, -h / 2 + 0.66 * w, 0.30 * w, T)
    ctx.restore()
    ctx.new_path(); ctx.rectangle(-0.38 * w, -h / 2 + 0.30 * w, 0.76 * w, 0.76 * w); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in (-1, 1): dot(ctx, sgn * 0.40 * w, -h / 2 + 0.06 * w, 0.035 * w, RED, 1)   # punaises
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def target_ring(ctx, x, y, r, T, a=1.0):
    if a <= 0: return
    rr = r * (1 + 0.06 * math.sin(T * 8))
    ctx.new_path(); ctx.arc(x, y, rr, 0, 2 * math.pi); ctx.set_dash([28 * U, 18 * U], T * 60 * U); ctx.set_line_width(12 * U + 8 * U); rgba(ctx, LINE, a); ctx.stroke_preserve()
    ctx.set_line_width(12 * U); rgba(ctx, RED, a); ctx.stroke(); ctx.set_dash([])

def flyer(ctx, x, y, s, T, ph=0.0, **kw):
    """Corbeau en vol (ailes qui battent, sans pattes)."""
    f = 0.55 + 0.40 * math.sin(T * 13 + ph)
    crow(ctx, x, y + 0.04 * s * math.sin(T * 13 + ph), s, T, wings=(f, f), legs=False, ph=ph, **kw)

def hedge(ctx, T, y0):
    """Haie au premier plan (cache le bas des personnages)."""
    pts = [(W * (i / 8.0) + (0.02 * W if i % 2 else -0.01 * W), y0 + (0.012 * H if i % 2 else 0.0), W * (0.085 if i % 2 else 0.10)) for i in range(9)]
    ctx.push_group()
    for (bx, by_, r) in pts: dot(ctx, bx, by_ + r * 0.55, r + 9 * U, LINE, 1)
    ctx.rectangle(0, y0 + 0.04 * H, W, H); rgba(ctx, LINE, 1); ctx.fill()
    g = cairo.LinearGradient(0, y0 - 0.05 * H, 0, y0 + 0.20 * H); g.add_color_stop_rgb(0, 0.40, 0.84, 0.34); g.add_color_stop_rgb(1, 0.10, 0.46, 0.20)
    for (bx, by_, r) in pts: ctx.new_path(); ctx.arc(bx, by_ + r * 0.55, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.rectangle(0, y0 + 0.04 * H + 9 * U, W, H); ctx.set_source(g); ctx.fill()
    for i, (bx, by_, r) in enumerate(pts):
        for j in range(3):
            lx, ly = bx + r * (-0.45 + 0.45 * j), by_ + r * (0.25 + 0.18 * (j % 2))
            ctx.new_path(); ctx.arc(lx, ly, r * 0.22, 1.15 * math.pi, 1.85 * math.pi); ctx.set_line_width(6 * U); rgba(ctx, (0.62, 0.95, 0.50), 0.55); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint()

def hearts(ctx, x, y, s, T, n=4, a=1.0):
    for i in range(n):
        u = (T * 0.6 + i / n) % 1
        hx, hy = x + (i - (n - 1) / 2) * s * 1.4 + 0.3 * s * math.sin(T * 2 + i), y - u * s * 3
        heart_path(ctx, hx, hy, s * (0.5 + 0.3 * u)); ctx.set_line_width(7 * U); rgba(ctx, LINE, a * (1 - u)); ctx.stroke_preserve(); rgba(ctx, PINK if i % 2 else RED, a * (1 - u)); ctx.fill()


def feathers(ctx, x, y, r, T, n=6, a=1.0):
    """Petites plumes noires qui volent (agitation)."""
    for i in range(n):
        u = (T * 0.55 + i / n) % 1
        fx = x + r * math.cos(i * 2.4 + T * 0.7) * (0.6 + 0.6 * u); fy = y - r * 0.4 + u * r * 1.2
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(math.sin(T * 3 + i) * 0.9)
        ctx.new_path(); ell(ctx, 0, 0, 14 * U, 40 * U); rgba(ctx, LINE, a * (1 - u)); ctx.fill_preserve(); ctx.set_source(_cgrad(0, 0, 40 * U)); ctx.fill()
        ctx.new_path(); ctx.move_to(0, -38 * U); ctx.line_to(0, 46 * U); ctx.set_line_width(3 * U); rgba(ctx, CROW_L, 0.6 * a * (1 - u)); ctx.stroke()
        ctx.restore()

def net(ctx, hx, hy, cx, cy, rx, ry, T, a=1.0):
    """Filet à papillons posé au sol (dôme en mailles) et son manche tenu en (hx, hy)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(hx, hy); ctx.line_to(cx - rx * 0.92, cy - ry * 0.30)
    ctx.set_line_width(22 * U + 8 * U); rgba(ctx, LINE, a); ctx.stroke_preserve(); ctx.set_line_width(22 * U); rgba(ctx, WOOD, a); ctx.stroke()
    ctx.save(); ctx.new_path(); ctx.move_to(cx - rx, cy); ctx.curve_to(cx - rx, cy - ry * 1.35, cx + rx, cy - ry * 1.35, cx + rx, cy); ctx.close_path(); ctx.clip()
    rgba(ctx, WHITE, 0.18 * a); ctx.paint()
    for i in range(-12, 13):
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(cx + i * rx * 0.16, cy + 0.05 * ry); ctx.line_to(cx + i * rx * 0.16 + sgn * ry * 1.4, cy - ry * 1.4)
            ctx.set_line_width(5 * U); rgba(ctx, WHITE, 0.85 * a); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ctx.move_to(cx - rx, cy); ctx.curve_to(cx - rx, cy - ry * 1.35, cx + rx, cy - ry * 1.35, cx + rx, cy); ctx.set_line_width(7 * U); rgba(ctx, LINE, 0.8 * a); ctx.stroke()
    ctx.new_path(); ell(ctx, cx, cy, rx, ry * 0.16); ctx.set_line_width(16 * U + 8 * U); rgba(ctx, LINE, a); ctx.stroke_preserve(); ctx.set_line_width(16 * U); rgba(ctx, (0.75, 0.78, 0.86), a); ctx.stroke()

# ================================================================ les plans (un nouveau plan toutes les ~1 à 2 s)
_TAG = [False]
SIMPL = "Simplified illustration"
OX, OBY, OS = W * 0.46, H * 0.665, W * 0.19          # image 1 : le gros corbeau en colère (pattes sur la branche à OBY)
OHY = OBY - 2.55 * OS
def sh_open(ctx, T, lt, k):
    pbg(ctx, T, "sun", 0.46, 0.38, rays=True)
    e_ = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.45, 0.3)
    ctx.save()
    if T >= A(73) - 0.2: ctx.translate(0, H * 0.045)
    glow(ctx, OX, OHY + 0.8 * OS, W * 0.50, CORAL, 0.40)
    feathers(ctx, OX, OHY + 0.6 * OS, W * 0.40, T, 7, 0.9)
    branch(ctx, -0.05 * W, 1.05 * W, OBY + 0.012 * H, T, H * 0.034)
    f = 0.28 + 0.20 * math.sin(T * 12)
    perched(ctx, OX, OBY, OS, T, expr="angry", look=(0, 0.15), wings=(f, 0.28 + 0.20 * math.sin(T * 12 + 1.1)))
    shout(ctx, OX, OHY, OS * 1.30, T, 0.95 * e_, math.pi, 1.1, 5)
    shout(ctx, OX, OHY, OS * 1.30, T, 0.95 * e_, 0.0, 1.1, 5)
    s_ = 1 + 0.12 * abs(math.sin(T * 7.5))
    draw_emoji(ctx, "anger", OX + 0.98 * OS, OHY - 0.74 * OS, 125 * U * s_, e_)
    caw(ctx, W * 0.19, H * 0.425, 78, T, 1.00, rot=-0.16, a=e_)
    caw(ctx, W * 0.79, H * 0.405, 72, T, 1.30, rot=0.14, a=e_)
    ctx.restore()

PX, PY, PW = W * 0.665, H * 0.385, W * 0.36            # la photo « ton visage »
def sh_snap(ctx, T, lt, k):                            # « …and it remembers your face for years! »
    pbg(ctx, T, "lav", 0.62, 0.38, rays=True)
    crow(ctx, W * 0.26, H * 0.505, W * 0.155, T, expr="angry", beak=0.0, look=(0.8, -0.6), turn=0.35, wings=(0.0, 0.20))
    kp = pk(T, A(7) - 0.12, 0.28)
    if kp > 0:
        sc_ = 0.55 + 0.45 * ease(kp) + 0.10 * math.sin(math.pi * kp)
        ctx.save(); ctx.translate(PX, PY); ctx.scale(sc_, sc_); ctx.translate(-PX, -PY)
        polaroid(ctx, PX, PY, PW, T, 3, "shock", rot=0.07, a=clamp(kp * 2))
        ctx.restore()
    fl = 0.85 * math.exp(-(T - A(8)) * 7) if T >= A(8) else 0.0     # flash de l'appareil photo
    if fl > 0.01: glow(ctx, PX, PY, W * 0.7, WHITE, fl); ctx.rectangle(0, 0, W, H); rgba(ctx, WHITE, 0.35 * fl); ctx.fill()
    emo_pop(ctx, "hourglass", PX + 0.15 * W, PY + 0.205 * H, 150 * U, T, A(10) - 0.10)

TBY = H * 0.625
def sh_tell(ctx, T, lt, k):                            # « And it tells its friends. »
    pbg(ctx, T, "mint", 0.46, 0.40, rays=True)
    branch(ctx, -0.05 * W, 1.05 * W, TBY + 0.010 * H, T)
    mad = T >= A(15) - 0.02
    s0 = W * 0.105
    perched(ctx, W * 0.20, TBY, s0, T, expr="angry" if mad else "sly", turn=0.0 if mad else 0.6, look=(0, 0.2) if mad else (0.9, 0.1),
            beak=None if mad else 0.30 * abs(math.sin(T * 16)), wings=(0.25, 0.30) if mad else (0.0, 0.62), band=True)
    if not mad:   # « psst psst » : petites bulles qui partent du bec
        for j in range(3):
            u = (T * 1.6 + j / 3) % 1
            dot(ctx, W * 0.30 + u * W * 0.10, TBY - 2.35 * s0 - u * H * 0.03, (10 + 8 * j) * U, WHITE, 0.9 * (1 - u))
    for i, (fx, ph) in enumerate(((0.44, 0.5), (0.65, 1.3), (0.86, 2.1))):
        if mad:
            perched(ctx, W * fx, TBY, W * 0.085, T, expr="angry", look=(0, 0.2), ph=ph, wings=(0.25, 0.25))
        else:
            perched(ctx, W * fx, TBY, W * 0.085, T, expr="shock", turn=-0.5, look=(-0.9, 0), ph=ph, beak=0.0)
    if mad:
        for i, (fx, fy) in enumerate(((0.33, 0.330), (0.56, 0.355), (0.77, 0.330))):
            caw(ctx, W * fx, H * fy, 58, T, A(15) + 0.06 * i, rot=(-0.15 if i % 2 else 0.12))

def sh_lab(ctx, T, lt, k):                             # « Scientists in Seattle… »
    park(ctx, T, "sky", 0.62, city=True)
    _TAG[0] = SIMPL
    person(ctx, W * 0.27, H * 0.485, W * 0.10, T, 7, "happy", coat=True, goggles=True, bottom=H)
    person(ctx, W * 0.60, H * 0.495, W * 0.095, T, 6, "smile", coat=True, arms="bulb", bottom=H)
    hedge(ctx, T, H * 0.665)
    perched(ctx, W * 0.875, H * 0.672, W * 0.050, T, expr="calm", turn=-0.6, look=(-0.9, 0.1), beak=0.0)
    emo_pop(ctx, "think", W * 0.875, H * 0.500, 95 * U, T, A(18))

def sh_maskon(ctx, T, lt, k):                          # « …wore a caveman mask… »
    pbg(ctx, T, "peach", 0.46, 0.42, rays=True)
    hx_, hy_, hs = W * 0.46, H * 0.46, W * 0.20
    person(ctx, hx_, hy_, hs, T, 7, "happy", coat=True, bottom=H)
    d = pk(T, A(21) - 0.18, 0.30)
    if d > 0:
        bounce = 0.06 * H * math.sin(math.pi * clamp((T - A(21) - 0.12) / 0.25)) if T > A(21) + 0.12 else 0.0
        caveman_mask(ctx, hx_, lerp(hy_ - H * 0.45, hy_, ease(d)) - bounce, hs, T)
    if T > A(21) + 0.12: sparkles(ctx, hx_, hy_, W * 0.34, H * 0.13, T, 6, 0.9)

NCX, NCY = W * 0.66, H * 0.628
def sh_net(ctx, T, lt, k):                             # « …to catch a few crows. »
    park(ctx, T, "lime", 0.64)
    _TAG[0] = SIMPL
    masked(ctx, W * 0.24, H * 0.49, W * 0.095, T, 7, "cave", arms="show", coat=True, bottom=H)
    hx, hy = HANDS[1]
    caught = T >= A(24) + 0.20
    crow(ctx, NCX, NCY - 2.55 * W * 0.072, W * 0.072, T, expr="angry" if caught else "calm", beak=0.0, turn=-0.7, look=(-0.9, -0.4), band=True)
    dr = ease(pk(T, A(24) - 0.05, 0.28))
    net(ctx, hx, hy, NCX, lerp(NCY - H * 0.30, NCY, dr), W * 0.17, H * 0.155, T)
    hand(ctx, hx, hy, 0.19 * W * 0.095, SKIN)
    hedge(ctx, T, H * 0.672)
    a_ = pk(T, A(26) - 0.10, 0.25)
    if a_ > 0:
        thought(ctx, W * 0.77, H * 0.325, W * 0.15, H * 0.062, T, a_)
        face_of(ctx, W * 0.74, H * 0.330, W * 0.050, T, 7, "smile", mask="cave")
        draw_emoji(ctx, "warning", W * 0.835, H * 0.325, 92 * U, a_)

ABY = H * 0.415
def sh_after(ctx, T, lt, k, mode="after"):            # « Afterward, crows yelled at… » / « …joined in »
    park(ctx, T, "sky" if mode == "after" else "coral", 0.66)
    branch(ctx, W * 0.40, W * 1.05, ABY + 0.010 * H, T)
    masked(ctx, W * 0.25, H * 0.530, W * 0.11, T, 3, "cave", walk=1.0, bottom=H)
    hedge(ctx, T, H * 0.665)
    yell = T >= (A(30) - 0.12 if mode == "after" else A(50) - 0.10)
    if mode == "after": spots = [(0.56, False), (0.72, False), (0.88, False)]
    else: spots = [(0.50, True), (0.63, False), (0.76, True), (0.89, True)]
    s = W * 0.068
    for i, (fx, young) in enumerate(spots):
        perched(ctx, W * fx, ABY, s * (0.88 if young else 1.0), T, expr="angry", beak=None if yell else 0.0, turn=-0.55, look=(-0.9, 0.6),
                ph=i * 0.8, young=young, band=(not young and i == 0), wings=(0.3, 0.2) if yell else (0, 0))
    if yell:
        shout(ctx, W * 0.25, H * 0.50, W * 0.17, T, 0.85, -math.pi * 0.25, 1.2, 5, col=RED)
        t0 = A(30) if mode == "after" else A(50)
        caw(ctx, W * 0.21, H * 0.345, 70, T, t0 - 0.05, rot=-0.15)
        caw(ctx, W * 0.46, H * 0.455, 62, T, t0 + 0.15, rot=0.10)

def sh_anyone(ctx, T, lt, k):                          # « …anyone wearing that mask… »
    park(ctx, T, "pink", 0.67)
    for i, (fx, who) in enumerate(((0.19, 1), (0.46, 4), (0.73, 6))):
        masked(ctx, W * fx, H * 0.515, W * 0.092, T + i * 0.4, who, "cave", walk=1.0, bottom=H)
    hedge(ctx, T, H * 0.665)
    for i, fx in enumerate((0.19, 0.46, 0.73)):
        t0 = A(32) - 0.05 + 0.28 * i
        kf = pk(T, t0, 0.30)
        if kf <= 0: continue
        fy = lerp(H * 0.20, H * 0.345, ease(kf))
        flyer(ctx, W * fx + W * 0.03, fy, W * 0.042, T, ph=i * 1.3, expr="angry", look=(-0.3, 0.8))
        caw(ctx, W * fx - W * 0.075, fy - H * 0.035, 50, T, t0 + 0.12, rot=-0.12)

def sh_crowd(ctx, T, lt, k):                           # « …even in a crowd! »
    park(ctx, T, "cyan", 0.70)
    for fx, who in ((0.08, 4), (0.27, 2), (0.65, 8), (0.84, 1)):
        person(ctx, W * fx, H * 0.505, W * 0.068, T, who, "smile", bottom=H)
    masked(ctx, W * 0.46, H * 0.500, W * 0.068, T, 3, "cave", bottom=H)
    for fx, who in ((0.17, 6), (0.37, 7), (0.57, 9), (0.77, 2)):
        person(ctx, W * fx, H * 0.595, W * 0.080, T, who, "smile", bottom=H)
    hedge(ctx, T, H * 0.690)
    target_ring(ctx, W * 0.46, H * 0.500, W * 0.105, T, pk(T, A(38) - 0.10, 0.25))
    for i in range(3):
        an = T * 2.4 + i * 2.09
        flyer(ctx, W * 0.46 + W * 0.20 * math.cos(an), H * 0.335 + H * 0.030 * math.sin(an), W * 0.040, T, ph=i, expr="angry", look=(-0.4 * math.cos(an), 0.8))
    caw(ctx, W * 0.21, H * 0.305, 56, T, A(36) + 0.05, rot=-0.14)
    caw(ctx, W * 0.72, H * 0.300, 56, T, A(37) + 0.05, rot=0.12)

def sh_diff(ctx, T, lt, k, bored=False):              # « A different mask? Ignored. »
    park(ctx, T, "lav" if not bored else "mint", 0.66)
    branch(ctx, W * 0.40, W * 1.05, ABY + 0.010 * H, T)
    masked(ctx, W * 0.25, H * 0.530, W * 0.11, T, 3, "plain", walk=1.0, bottom=H)
    hedge(ctx, T, H * 0.665)
    for i, fx in enumerate((0.60, 0.82)):
        if bored:
            perched(ctx, W * fx, ABY, W * 0.075, T, expr="bored", beak=0.0, turn=0.55, look=(0.9, -0.5), ph=i)
        else:
            perched(ctx, W * fx, ABY, W * 0.075, T, expr="calm", beak=0.0, turn=-0.5, look=(-0.9, 0.5), ph=i)
    if not bored:
        emo_pop(ctx, "question", W * 0.71, H * 0.235 + 0.06 * H, 110 * U, T, A(42) - 0.05)
    else:
        emo_pop(ctx, "eyeroll", W * 0.60, H * 0.265, 105 * U, T, A(43) - 0.02)
        emo_pop(ctx, "zzz", W * 0.86, H * 0.255, 100 * U, T, A(43) + 0.12)

def sh_young(ctx, T, lt, k):                           # « Then crows that were never caught… »
    pbg(ctx, T, "sun", 0.46, 0.40, rays=True)
    branch(ctx, -0.05 * W, 1.05 * W, TBY + 0.010 * H, T)
    perched(ctx, W * 0.18, TBY, W * 0.095, T, expr="proud", beak=0.0, turn=0.5, look=(0.9, 0.0), band=True)
    for i, fx in enumerate((0.42, 0.63, 0.84)):
        t0 = A(44) - 0.05 + 0.22 * i
        kf = ease(pk(T, t0, 0.45))
        if kf <= 0: continue
        x_ = lerp(W * 1.25, W * fx, kf)
        if kf < 1:
            flyer(ctx, x_, lerp(H * 0.30, TBY - 2.55 * W * 0.075, kf), W * 0.075, T, ph=i, expr="happy", young=True, look=(-0.6, 0))
        else:
            perched(ctx, W * fx, TBY, W * 0.075, T, expr="happy" if T < A(48) else "shock", beak=0.0, turn=-0.4, look=(-0.8, 0.1), young=True, ph=i)
    sparkles(ctx, W * 0.63, H * 0.45, W * 0.30, H * 0.08, T, 5, 0.85, 60)

def sh_teach(ctx, T, lt, k):                           # « …taught by the others! »
    pbg(ctx, T, "peach", 0.55, 0.38, rays=True)
    ctx.rectangle(0, H * 0.655, W, H * 0.345); rgba(ctx, mix(LEAF, WHITE, 0.10), 1); ctx.fill()
    ctx.rectangle(0, H * 0.655 - 6 * U, W, 12 * U); rgba(ctx, LINE, 0.55); ctx.fill()
    kw = pk(T, A(52) - 0.12, 0.28)
    ctx.save(); sc_ = 0.6 + 0.4 * ease(kw); ctx.translate(W * 0.64, H * 0.395); ctx.scale(sc_, sc_); ctx.translate(-W * 0.64, -H * 0.395)
    wanted(ctx, W * 0.64, H * 0.395, W * 0.30, T, clamp(kw * 2))
    ctx.restore()
    branch(ctx, -0.05 * W, W * 0.36, H * 0.560, T)
    talk = 0.6 * abs(math.sin(T * 11))
    perched(ctx, W * 0.19, H * 0.552, W * 0.088, T, expr="angry", beak=talk, turn=0.55, look=(0.9, -0.3), wings=(0.0, 0.80), band=True)
    for i, fx in enumerate((0.44, 0.64, 0.84)):
        mad = T >= A(55) - 0.05 + 0.08 * i
        crow(ctx, W * fx, H * 0.655 - 2.55 * W * 0.052, W * 0.052, T, expr="angry" if mad else "shock", beak=None if mad else 0.0,
             turn=-0.2 if mad else -0.1, look=(0.0, -0.9) if not mad else (0, 0.3), young=True, ph=i)

def sh_years(ctx, T, lt, k):                           # « The grudge lasted more than ten years! »
    pbg(ctx, T, "lav", 0.46, 0.40, rays=True)
    kc = pk(T, A(57), A(61) - A(57))
    n_ = 1 + int(9 * ease(kc) + 0.0001)
    done = T >= A(61) - 0.05
    if done: burst(ctx, W * 0.46, H * 0.375, W * 0.30, T, YEL, CORAL)
    txt = "10+" if done else f"{n_}"
    sc_ = 1.0 + 0.10 * math.sin(math.pi * clamp((T - A(61) + 0.05) / 0.30))
    ctx.save(); zoom(ctx, W * 0.46, H * 0.39, sc_)
    glow(ctx, W * 0.46, H * 0.38, W * 0.45, WHITE, 0.30)
    poster_text(ctx, txt, W * 0.46, H * 0.375, 300 * U, WHITE if done else YEL, W * 0.70)
    poster_text(ctx, "YEARS", W * 0.46, H * 0.480, 125 * U, YEL if done else WHITE, W * 0.60)
    ctx.restore()
    face_of(ctx, W * 0.22, H * 0.600, W * 0.075, T, 7, "smile", mask="cave")
    crow(ctx, W * 0.72, H * 0.565, W * 0.055, T, expr="angry", turn=-0.6, look=(-0.9, 0.3), legs=False, wings=(0.35, 0.35))
    shout(ctx, W * 0.72, H * 0.565, W * 0.085, T, 0.85, math.pi, 1.0, 4, col=RED)

def sh_nice(ctx, T, lt, k):                            # « So be nice to crows. »
    park(ctx, T, "pink", 0.66)
    person(ctx, W * 0.28, H * 0.515, W * 0.10, T, 1, "happy", arms="show", bottom=H)
    hx, hy = HANDS[1]
    hand(ctx, hx, hy + 8 * U * math.sin(T * 12), 0.19 * W * 0.10, SKIN)
    wiggles(ctx, hx, hy, W * 0.045, T, -0.6)
    ctx.new_path(); rrect(ctx, W * 0.70, H * 0.595, W * 0.10, H * 0.42, 14 * U)
    g = cairo.LinearGradient(W * 0.70, 0, W * 0.80, 0); g.add_color_stop_rgb(0, *mix(WOOD, WHITE, 0.25)); g.add_color_stop_rgb(1, *WOOD_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()
    hedge(ctx, T, H * 0.672)
    perched(ctx, W * 0.75, H * 0.598, W * 0.082, T, expr="happy" if T < A(65) else "joy", beak=0.0, turn=-0.45, look=(-0.8, 0.0))
    hearts(ctx, W * 0.75, H * 0.36, W * 0.042, T, 3, pk(T, A(65) - 0.10, 0.3))

def sh_memory(ctx, T, lt, k):                          # « They never forget a face! »
    pbg(ctx, T, "sky", 0.46, 0.40, rays=True)
    crow(ctx, W * 0.26, H * 0.505, W * 0.135, T, expr="proud", beak=0.0, turn=0.40, look=(0.8, -0.7), wings=(0.0, 0.0))
    thought(ctx, W * 0.67, H * 0.405, W * 0.30, H * 0.105, T)
    polaroid(ctx, W * 0.575, H * 0.400, W * 0.165, T, 1, "happy", rot=-0.10, a=pk(T, A(69) - 0.05, 0.22), stamp="heart")
    polaroid(ctx, W * 0.785, H * 0.405, W * 0.165, T, 7, "smile", mask="cave", rot=0.10, a=pk(T, A(70) - 0.05, 0.22), stamp="cross")
    emo_pop(ctx, "brain", W * 0.43, H * 0.470, 100 * U, T, A(71))

SHOTS = [
    (0.0, sh_open),
    (A(4), sh_snap),
    (A(9), _focus(sh_snap, (1.22, 1.30), (PX + 0.03 * W, PY + 0.02 * H), (0.50, 0.44))),
    (A(11), sh_tell),
    (A(15) + 0.10, _zoomed(sh_tell, (1.08, 1.14), 0.50, 0.46)),
    (A(16), sh_lab),
    (A(21) - 0.20, sh_maskon),
    (A(24) - 0.10, sh_net),
    (A(28), sh_after),
    (A(32) - 0.10, sh_anyone),
    (A(36) - 0.05, sh_crowd),
    (A(40), sh_diff),
    (A(43) - 0.05, lambda ctx, T, lt, k: _zoomed(lambda c, t, l, kk: sh_diff(c, t, l, kk, True), (1.08, 1.12), 0.70, 0.33)(ctx, T, lt, k)),
    (A(44), sh_young),
    (A(50) - 0.10, lambda ctx, T, lt, k: sh_after(ctx, T, lt, k, "join")),
    (A(52) - 0.12, sh_teach),
    (A(56), sh_years),
    (A(61) - 0.05, _zoomed(sh_years, (1.06, 1.10), 0.46, 0.42)),
    (A(63), sh_nice),
    (A(68), sh_memory),
    (A(70) + 0.05, _focus(sh_memory, (1.10, 1.15), (W * 0.55, H * 0.43), (0.50, 0.45))),
    (A(73), sh_open),
    (A(76), _focus(sh_open, (1.25, 1.32), (OX, OHY + 0.4 * OS), (0.46, 0.46))),
    (A(80), sh_open),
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
    ttl("IT REMEMBERS", Y1, 190, WHITE, -1, A(7))                 # image 1 : 3 mots
    ttl("YOU", Y2 + 0.008 * H, 235, YEL, -1, A(7), "flushed")
    ttl("YOUR FACE", Y1, 215, YEL, A(7), A(11), "camera")
    ttl("FOR YEARS", Y2, 210, WHITE, A(9) - 0.10, A(11), "hourglass")
    ttl("IT TELLS", Y1, 215, WHITE, A(11), A(16))
    ttl("ITS FRIENDS", Y2, 205, CYAN, A(14) - 0.10, A(16), "crow")
    ttl("SCIENTISTS", Y1, 205, CYAN, A(16), A(21) - 0.20)
    ttl("IN SEATTLE", Y2, 205, WHITE, A(17) - 0.05, A(21) - 0.20)
    ttl("CAVEMAN", Y1, 225, YEL, A(21) - 0.20, A(24) - 0.10)
    ttl("MASK", Y2, 230, WHITE, A(22) - 0.10, A(24) - 0.10)
    ttl("CATCH A FEW", Y1, 205, WHITE, A(24) - 0.10, A(28))
    ttl("CROWS", Y2, 225, CORAL, A(27) - 0.10, A(28), "crow")
    ttl("AFTERWARD", Y1, 210, WHITE, A(28), A(32) - 0.10)
    ttl("THEY YELLED", Y2, 200, CORAL, A(30) - 0.10, A(32) - 0.10, "rage")
    ttl("AT ANYONE", Y1, 210, WHITE, A(32) - 0.10, A(36) - 0.05)
    ttl("IN THAT MASK", Y2, 200, YEL, A(33) - 0.05, A(36) - 0.05)
    ttl("EVEN IN", Y1, 215, WHITE, A(36) - 0.05, A(40))
    ttl("A CROWD", Y2, 225, CYAN, A(38) - 0.08, A(40), "eyes")
    ttl("A DIFFERENT", Y1, 205, WHITE, A(40), A(43) - 0.05)
    ttl("MASK?", Y2, 230, YEL, A(42) - 0.08, A(43) - 0.05)
    ttl("IGNORED", Y1, 235, WHITE, A(43) - 0.05, A(44), "eyeroll")
    ttl("OTHER CROWS", Y1, 200, WHITE, A(44), A(50) - 0.10)
    ttl("NEVER CAUGHT", Y2, 195, YEL, A(48) - 0.10, A(50) - 0.10)
    ttl("JOINED IN", Y1, 225, CORAL, A(50) - 0.10, A(52) - 0.12, "rage")
    ttl("TAUGHT BY", Y1, 210, WHITE, A(52) - 0.12, A(56))
    ttl("THE OTHERS", Y2, 205, YEL, A(54) - 0.08, A(56), "books")
    ttl("THE GRUDGE", Y1, 215, CORAL, A(56), A(63), "angry")
    ttl("LASTED", Y2, 185, WHITE, A(58) - 0.10, A(63))
    # l'enseignement, en grand, jusqu'à la fin
    ttl("BE NICE", Y1, 235, GREEN, A(63), 1e9)
    ttl("TO CROWS", Y2, 220, WHITE, A(65) - 0.10, 1e9, "heart")
    kf = pk(T, A(68) - 0.05, 0.25) * (1 - pk(T, A(73) - 0.05, 0.12)) * e
    if kf > 0:
        sc_ = 0.6 + 0.4 * ease(clamp((T - A(68) + 0.05) / 0.25)) + 0.10 * math.sin(math.pi * clamp((T - A(68) + 0.05) / 0.35))
        x, y = W * 0.46, H * 0.282
        ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_); ctx.translate(-x, -y)
        pill(ctx, "THEY NEVER FORGET", x, y, YEL, 66, kf, emoji="brain")
        ctx.restore()
    kp = pk(T, A(73) + 0.10, 0.25) * e
    if kp > 0:
        sc_ = 0.6 + 0.4 * ease(clamp((T - A(73) - 0.1) / 0.25)) + 0.10 * math.sin(math.pi * clamp((T - A(73) - 0.1) / 0.35))
        x, y = W * 0.46, H * 0.282
        ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_); ctx.translate(-x, -y)
        pill(ctx, "SEND THIS TO A FRIEND", x, y, WHITE, 54, kp, emoji="send")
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
SCENES = {sc: _mk(sc) for sc in ("hook", "mask", "scold", "control", "spread", "years", "lesson")}
SHORT_SCENES = ["hook", "mask", "scold", "control", "spread", "years", "lesson"]

def cover(ctx):
    """Affiche = titre = accroche : « CROWS NEVER FORGET YOUR FACE 😳 » ; le corbeau en colère qui crie + la photo du visage repéré."""
    T = 2.0
    pbg(ctx, T, "sun", 0.46, 0.55, rays=True)
    glow(ctx, W * 0.46, H * 0.60, W * 0.55, CORAL, 0.40)
    polaroid(ctx, W * 0.80, H * 0.470, W * 0.25, T, 3, "shock", rot=0.13)
    by = H * 0.805
    branch(ctx, -0.05 * W, 1.05 * W, by + 0.012 * H, T, H * 0.034)
    cs = W * 0.190
    perched(ctx, W * 0.43, by, cs, T, expr="angry", beak=0.85, look=(0.05, 0.1), wings=(0.35, 0.30))
    hy = by - 2.55 * cs
    shout(ctx, W * 0.43, hy, cs * 1.30, 0.3, 0.95, math.pi, 1.1, 5)
    draw_emoji(ctx, "anger", W * 0.43 + 0.98 * cs, hy - 0.80 * cs, 130 * U)
    caw(ctx, W * 0.15, H * 0.455, 80, T, -5, rot=-0.16)
    scrim(ctx, 0.40, 0.60)
    poster_text(ctx, "CROWS NEVER", W * 0.5, H * 0.190, 165 * U, WHITE, W * 0.90)
    poster_text(ctx, "FORGET", W * 0.5, H * 0.268, 225 * U, YEL, W * 0.90)
    size = 165 * U; font(ctx, size); tw = min(ctx.text_extents("YOUR FACE").width, W * 0.70)
    poster_text(ctx, "YOUR FACE", W * 0.5 - 75 * U, H * 0.343, size, PINK, W * 0.70)
    draw_emoji(ctx, "flushed", W * 0.5 - 75 * U + tw / 2 + 92 * U, H * 0.346, 136 * U)
    sz_ = 64 * U; font(ctx, sz_); tw_ = ctx.text_extents("HERE'S PROOF").width; ew_ = 1.55 * sz_   # pastille « HERE'S PROOF 👀 »
    w_ = tw_ + ew_ + 70 * U; h_ = 1.75 * sz_; x_, y_ = W * 0.5, H * 0.848
    rrect(ctx, x_ - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0, 0, 0), 0.35); ctx.set_line_width(10 * U); ctx.stroke_preserve(); rgba(ctx, WHITE, 0.97); ctx.fill()
    text(ctx, "HERE'S PROOF", x_ - ew_ / 2, y_, sz_, DARK, 1.0)
    draw_emoji(ctx, "eyes", x_ + tw_ / 2 - ew_ / 2 + 1.05 * sz_, y_, 1.05 * sz_)

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("caw", 0.02, 0.70)
_f("flap", 0.30, 0.40)
_f("caw", 1.00, 0.55)
for i_ in (4, 11, 16, 28, 40, 44, 56, 63, 68, 73): _s("whoosh", A(i_) - 0.08, 0.30)
_s("hit", A(8), 0.35); _s("shimmer", A(8), 0.40)
_s("tick", A(10), 0.45)
_f("caw", A(15) + 0.05, 0.60); _f("mob", A(15) + 0.15, 0.30)
_s("hit", A(21) + 0.10, 0.45); _s("shimmer", A(21) + 0.15, 0.40)
_f("net", A(24) - 0.02, 0.75); _f("caw", A(24) + 0.30, 0.45)
_s("ding", A(26), 0.30)
_f("mob", A(30) - 0.15, 0.55)
for j_ in range(3): _f("flap", A(32) - 0.05 + 0.28 * j_, 0.45); _f("caw", A(32) + 0.07 + 0.28 * j_, 0.35)
_f("mob", A(36), 0.50)
_s("tick", A(42), 0.40)
_s("whoosh", A(43) - 0.10, 0.25)
for j_ in range(3): _f("flap", A(44) + 0.22 * j_, 0.45)
_s("shimmer", A(45), 0.35)
_f("mob", A(50) - 0.15, 0.60)
_s("ding", A(52), 0.40); _f("caw", A(55), 0.40)
_f("calendar", A(57) - 0.05, 0.55)
for j_ in range(9): _s("tick", A(57) + (A(61) - A(57)) * j_ / 9, 0.30)
_s("hit", A(61) - 0.05, 0.30); _s("ding", A(61), 0.45)
_f("caw", A(59), 0.30)
_s("shimmer", A(63), 0.45); _s("ding", A(65), 0.35)
_s("shimmer", A(68), 0.40); _s("tick", A(69), 0.40); _s("tick", A(70), 0.40)
_f("caw", A(73) + 0.05, 0.60)
_f("caw", A(77), 0.45)
