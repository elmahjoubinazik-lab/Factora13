exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 071 (Short seul, 9:16, ≈ 35 s) — « Bet You Yawn Before This Ends 🥱 », en DESSINS MAISON (aucune image Runway :
# Nazik, 2026-12-15 : « Le bâillement doit être aussi réaliste que possible pour que ça marche » puis « Les images Runway font moins
# de vues »). Le réalisme vient donc du MOUVEMENT et du SON : chaque bâillement suit la vraie séquence (inspiration lente, mâchoire qui
# s'ouvre très grand, gorge / langue / luette visibles, yeux qui se plissent, sourcils qui montent, narines qui s'ouvrent, étirement,
# larme, expiration rapide, clignement), avec de vrais bruits de bâillement (Runway sound effects, build/rw/sfx).
# Voix Jessica (Runway eleven_v4) ; mots horodatés = build/words.json (faster-whisper + corrections ; add_words.py).
# Faits (sources dans meta_en.json) : Duke 2014 (Bartholomew, Cirulli et al., PLOS ONE) : 222 des 328 volontaires ont bâillé devant une
# vidéo de bâillements (≈ 2 sur 3) ; Joly-Mascheroni, Senju & Shepherd 2008 (Biology Letters) : 21 chiens sur 29 ont bâillé après avoir
# vu un humain bâiller (réplications discutées) ; Norscia & Palagi 2011 (PLoS ONE) : contagion la plus forte entre proches, puis amis,
# connaissances, inconnus ; refroidissement du cerveau = une hypothèse (Gallup & Eldakar 2011), encore débattue.
# ≈ 78 % des porteurs du génotype « sec » utilisaient quand même un déodorant, étude ALSPAC, Royaume-Uni).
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
        else: a0, dy_ = 0.10, -0.22
        bx_, by_ = ex, ey + (dy_ - 0.20) * s
        ctx.save(); ctx.translate(bx_, by_); ctx.rotate(sgn * a0)
        ctx.new_path(); ctx.move_to(-0.12 * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s, 0.04 * s, -0.04 * s, 0.12 * s, 0.02 * s)
        ctx.set_line_width(0.05 * s); rgba(ctx, hair, 1); ctx.stroke(); ctx.restore()
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + (0.46 - 0.08 * _ym) * s, 0.15 * s, 0.085 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.75 if expr == "joy" else 0.50); ctx.fill()
    # nez
    ctx.new_path(); ctx.arc(x, y + 0.36 * s, 0.06 * s, 0.1 * math.pi, 0.9 * math.pi); ctx.set_line_width(0.035 * s); rgba(ctx, skin_d, 1); ctx.stroke()
    if _ym > 0.05:   # narines qui s'ouvrent
        for sgn in (-1, 1):
            ctx.new_path(); ell(ctx, x + sgn * 0.055 * s, y + 0.40 * s, (0.015 + 0.018 * _ym) * s, (0.010 + 0.012 * _ym) * s, sgn * 0.5); rgba(ctx, mix(skin_d, LINE, 0.55), 0.9 * clamp(_ym * 3)); ctx.fill()
    # bouche
    my = y + 0.58 * s
    if expr == "yawn": yawn_mouth(ctx, x, my, s, _ym, T)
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
    if expr == "yawn" and YAWN["tear"] > 0.02:   # petite larme au coin de l'œil (réflexe du bâillement)
        tr = YAWN["tear"]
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
    ctx.set_line_width(0.065 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for i in (-1, 0, 1):   # cils
        bx = ex + i * 0.09 * s; by = ey + 0.0 * s - (0.025 if i == 0 else 0.0) * s
        ctx.new_path(); ctx.move_to(bx, by); ctx.line_to(bx + i * 0.03 * s, by + 0.06 * s); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 0.9); ctx.stroke()
    for an in (-0.55, 0.0, 0.55):   # plis au coin externe (on serre les yeux)
        x0, y0 = ex + sgn * 0.23 * s, ey + 0.02 * s + an * 0.08 * s
        L = (0.05 + 0.05 * k) * s
        ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + sgn * L * math.cos(an), y0 + L * math.sin(an))
        ctx.set_line_width(0.028 * s); rgba(ctx, LINE, 0.6 * k); ctx.stroke()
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

# ---------------------------------------------------------------- le chiot (golden retriever dessiné, grands yeux)
FUR, FUR_D = (1.0, 0.80, 0.46), (0.90, 0.56, 0.24)
CREAM, CREAM_D = (1.0, 0.96, 0.88), (0.90, 0.80, 0.66)
EAR, EAR_D = (0.90, 0.56, 0.24), (0.66, 0.34, 0.12)
BEAGLE = ((1.0, 0.98, 0.95), (0.84, 0.80, 0.74), (0.62, 0.36, 0.16), (0.42, 0.22, 0.08))   # beagle : tête blanche, oreilles marron
GOLDEN = (FUR, FUR_D, EAR, EAR_D)
NOSE = (0.14, 0.09, 0.09)

def pup(ctx, x, y, s, T, m=0.0, e=0.0, body=True, look=(0, 0), fur=GOLDEN, tilt=0.0, wag=1.0, tear=0.0):
    """Chiot mignon (x, y = centre de la tête, s = rayon). m = ouverture de la gueule, e = yeux plissés (bâillement)."""
    F, FD, E, ED = fur
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    lw = 0.035 * s
    if body:
        an = 0.35 * math.sin(T * 9) * wag   # la queue remue
        ctx.save(); ctx.translate(x + 0.80 * s, y + 1.85 * s); ctx.rotate(-0.6 + an)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(0.30 * s, -0.10 * s, 0.55 * s, -0.40 * s, 0.50 * s, -0.75 * s)
        ctx.set_line_width(0.22 * s + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.22 * s); rgba(ctx, F, 1); ctx.stroke(); ctx.restore()
        ctx.new_path(); ctx.move_to(x - 0.55 * s, y + 0.55 * s)
        ctx.curve_to(x - 1.08 * s, y + 1.0 * s, x - 1.05 * s, y + 2.0 * s, x - 0.72 * s, y + 2.18 * s); ctx.line_to(x + 0.72 * s, y + 2.18 * s)
        ctx.curve_to(x + 1.05 * s, y + 2.0 * s, x + 1.08 * s, y + 1.0 * s, x + 0.55 * s, y + 0.55 * s); ctx.close_path()
        g = cairo.LinearGradient(x - 1.1 * s, 0, x + 1.1 * s, 0); g.add_color_stop_rgb(0, *FD); g.add_color_stop_rgb(0.5, *mix(F, WHITE, 0.1)); g.add_color_stop_rgb(1, *FD)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x, y + 1.10 * s, 0.42 * s, 0.55 * s); rgba(ctx, CREAM, 0.95); ctx.fill()
        for sgn in (-1, 1):   # pattes avant
            ctx.new_path(); ell(ctx, x + sgn * 0.36 * s, y + 2.10 * s, 0.26 * s, 0.17 * s); rgba(ctx, mix(F, WHITE, 0.25), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
            for j in (-1, 1):
                ctx.new_path(); ctx.move_to(x + sgn * 0.36 * s + j * 0.08 * s, y + 2.15 * s); ctx.line_to(x + sgn * 0.36 * s + j * 0.08 * s, y + 2.24 * s); ctx.set_line_width(0.025 * s); rgba(ctx, LINE, 0.7); ctx.stroke()
    ctx.translate(0, -0.07 * s * m)   # la tête se relève un peu pendant le bâillement
    jaw = 0.36 * m * s
    ctx.new_path(); ell(ctx, x, y + 0.04 * m * s, 1.0 * s, (0.90 + 0.06 * m) * s)   # tête
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.35 * s, 0.1 * s, x, y, 1.05 * s)
    g.add_color_stop_rgb(0, *mix(F, WHITE, 0.35)); g.add_color_stop_rgb(0.72, *F); g.add_color_stop_rgb(1, *FD)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(3):   # petite touffe sur le front
        ctx.new_path(); ctx.move_to(x + (i - 1) * 0.10 * s, y - 0.86 * s); ctx.curve_to(x + (i - 1) * 0.14 * s, y - 1.0 * s, x + (i - 1) * 0.20 * s, y - 1.02 * s, x + (i - 0.6) * 0.20 * s, y - 0.98 * s)
        ctx.set_line_width(0.04 * s); rgba(ctx, FD, 1); ctx.stroke()
    mw, mh = (0.21 + 0.12 * m) * s, (0.05 + 0.43 * m) * s; mcy = y + 0.48 * s + 0.6 * jaw
    cy_ = mcy + 0.80 * mh if m > 0.04 else y + 0.60 * s
    ctx.new_path(); ell(ctx, x, cy_, 0.30 * s, 0.20 * s); rgba(ctx, CREAM, 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()   # menton (mâchoire du bas)
    if m > 0.04:   # la gueule grande ouverte : la mâchoire du bas descend, la langue se recourbe
        def gp():
            ctx.new_path(); ell(ctx, x, mcy, mw, mh)
        gp(); gm = cairo.RadialGradient(x, mcy - 0.1 * mh, 0.05 * mh, x, mcy, mh * 1.05)
        gm.add_color_stop_rgb(0, *THROAT_D); gm.add_color_stop_rgb(1, *THROAT); ctx.set_source(gm); ctx.fill()
        ctx.save(); gp(); ctx.clip()
        ctx.new_path(); ell(ctx, x, mcy + 0.62 * mh, 0.74 * mw, 0.55 * mh)   # langue…
        gt = cairo.LinearGradient(0, mcy + 0.1 * mh, 0, mcy + mh); gt.add_color_stop_rgb(0, *mix(TONGUE, WHITE, 0.20)); gt.add_color_stop_rgb(1, *TONGUE_D); ctx.set_source(gt); ctx.fill()
        ctx.new_path(); ctx.arc(x, mcy + 0.30 * mh, 0.62 * mw, 0.12 * math.pi, 0.88 * math.pi); ctx.set_line_width(0.07 * s); rgba(ctx, mix(TONGUE, WHITE, 0.45), 1); ctx.stroke()   # …dont le bout se recourbe
        ctx.new_path(); ctx.move_to(x, mcy + 0.40 * mh); ctx.line_to(x, mcy + 0.85 * mh); ctx.set_line_width(0.02 * s); rgba(ctx, TONGUE_D, 0.8); ctx.stroke()
        ctx.restore()
        for sgn in (-1, 1):   # crocs du bas
            cx_ = x + sgn * 0.66 * mw
            ctx.new_path(); ctx.move_to(cx_ - 0.035 * s, mcy + 0.80 * mh); ctx.line_to(cx_ + 0.035 * s, mcy + 0.80 * mh); ctx.line_to(cx_, mcy + 0.80 * mh - 0.09 * s * m); ctx.close_path(); rgba(ctx, WHITE, 1); ctx.fill()
        gp(); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in (-1, 1):   # babines (museau du haut)
        ctx.new_path(); ell(ctx, x + sgn * 0.17 * s, y + 0.36 * s, 0.24 * s, 0.17 * s); rgba(ctx, CREAM, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 0.40 * s, y + 0.38 * s); ctx.curve_to(x - 0.36 * s, y + 0.56 * s, x - 0.06 * s, y + 0.58 * s, x, y + 0.44 * s)
    ctx.curve_to(x + 0.06 * s, y + 0.58 * s, x + 0.36 * s, y + 0.56 * s, x + 0.40 * s, y + 0.38 * s); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(3):   # points des moustaches
        for sgn in (-1, 1):
            circle(ctx, x + sgn * (0.16 + 0.08 * i) * s, y + (0.38 + 0.04 * (i % 2)) * s, 0.016 * s, mix(FD, LINE, 0.4), 0.8)
    ctx.new_path(); ell(ctx, x, y + 0.22 * s - 0.03 * m * s, 0.17 * s, 0.115 * s); rgba(ctx, NOSE, 1); ctx.fill()   # truffe
    ctx.new_path(); ell(ctx, x - 0.05 * s, y + 0.18 * s - 0.03 * m * s, 0.06 * s, 0.03 * s); rgba(ctx, WHITE, 0.55); ctx.fill()
    for sgn in (-1, 1):   # grandes oreilles tombantes, par-dessus les côtés de la tête (elles s'écartent pendant le bâillement)
        ax, ay = x + sgn * 0.60 * s, y - 0.66 * s
        ctx.save(); ctx.translate(ax, ay); ctx.rotate(sgn * (0.04 * math.sin(T * 3 + sgn) + 0.22 * m))
        ctx.new_path(); ctx.move_to(-sgn * 0.08 * s, 0.02 * s)
        ctx.curve_to(sgn * 0.35 * s, -0.22 * s, sgn * 0.72 * s, 0.10 * s, sgn * 0.62 * s, 0.75 * s)
        ctx.curve_to(sgn * 0.56 * s, 1.08 * s, sgn * 0.22 * s, 1.12 * s, sgn * 0.12 * s, 0.86 * s)
        ctx.curve_to(sgn * 0.04 * s, 0.55 * s, sgn * 0.06 * s, 0.25 * s, -sgn * 0.08 * s, 0.02 * s); ctx.close_path()
        ge = cairo.LinearGradient(0, -0.2 * s, 0, 1.1 * s); ge.add_color_stop_rgb(0, *mix(E, WHITE, 0.10)); ge.add_color_stop_rgb(1, *ED)
        ctx.set_source(ge); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(sgn * 0.20 * s, 0.20 * s); ctx.curve_to(sgn * 0.34 * s, 0.45 * s, sgn * 0.36 * s, 0.70 * s, sgn * 0.30 * s, 0.90 * s)
        ctx.set_line_width(0.03 * s); rgba(ctx, mix(ED, LINE, 0.3), 0.6); ctx.stroke()
        ctx.restore()
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.40 * s, y - 0.12 * s
        if e < 0.55: eye(ctx, ex, ey, s * 1.05, "open", T + 0.4 * sgn, look, e * 1.55, F)
        else: squeeze_eye(ctx, ex, ey, s, sgn, e)
        ctx.new_path(); ell(ctx, ex - sgn * 0.03 * s, ey - (0.38 + 0.10 * m) * s, 0.09 * s, 0.05 * s); rgba(ctx, mix(F, WHITE, 0.55), 0.95); ctx.fill()   # « sourcils » clairs
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.18 * s, 0.12 * s, 0.07 * s); rgba(ctx, (1.0, 0.40, 0.55), 0.45); ctx.fill()
    if tear > 0.02:
        for sgn in (-1, 1):
            tx_, ty_ = x + sgn * 0.64 * s, y - 0.02 * s + 0.06 * tear * s
            ctx.new_path(); ell(ctx, tx_, ty_, 0.04 * s * tear, 0.06 * s * tear); rgba(ctx, (0.62, 0.88, 1.0), 0.95); ctx.fill()
    ctx.restore()

def pupy(ctx, x, y, s, T, t0, D=2.2, **kw):
    """Chiot qui bâille (début t0, durée D)."""
    m, e, tr, _ = yv(T - t0, D)
    pup(ctx, x, y, s, T, m, e, tear=tr, **kw)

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
    if yawn is not None:
        m, e, tr, arm = yv(T - yawn[0], yawn[1] if len(yawn) > 1 else 2.6)
        YAWN.update(m=m, e=e, tear=tr, arm=arm)
        if m > 0.005 or e > 0.005 or tr > 0.005: expr = "yawn"
    torso(ctx, x, y, s, sh, shd, bottom, coat)
    for sgn in (-1, 1):
        sh_ = (x + sgn * 1.00 * s, y + 1.25 * s)
        if arms == "phone":
            hd = (x + sgn * 0.34 * s, y + 1.82 * s); el = (x + sgn * 1.42 * s, y + 2.18 * s)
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
    head(ctx, x, y - 0.06 * s * m_, s, T, expr, look, 0.0, hr, sk, skd, st, goggles, tilt)

def phone_prop(ctx, x, y, s, T, show="pup", t0=0.0, sk=SKIN):
    """Téléphone tenu à deux mains (HANDS[-1], HANDS[1] déjà placés) ; l'écran montre le chiot qui bâille."""
    w_, h_ = 0.95 * s, 1.55 * s
    px, py = x - w_ / 2, y - h_ * 0.62
    rrect(ctx, px - 6 * U, py - 6 * U, w_ + 12 * U, h_ + 12 * U, 0.14 * s); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, px, py, w_, h_, 0.12 * s); rgba(ctx, (0.10, 0.10, 0.16), 1); ctx.fill()
    ctx.save(); rrect(ctx, px + 0.06 * s, py + 0.10 * s, w_ - 0.12 * s, h_ - 0.20 * s, 0.07 * s); ctx.clip()
    vgrad(ctx, PAL["sky"][0], PAL["sky"][1], py, py + h_)
    if show == "pup": pupy(ctx, x, py + h_ * 0.42, 0.30 * s, T, t0, 2.0, body=False)
    ctx.restore()
    for sgn in (-1, 1): hand(ctx, HANDS[sgn][0], HANDS[sgn][1], 0.19 * s, sk)

# ---------------------------------------------------------------- décors et accessoires
def couch(ctx, y0, col=(0.30, 0.62, 1.0), col_d=(0.14, 0.38, 0.82)):
    """Canapé du salon (dossier derrière la famille)."""
    rrect(ctx, W * 0.02, y0, W * 0.96, H * 0.30, 60 * U); g = cairo.LinearGradient(0, y0, 0, y0 + H * 0.30)
    g.add_color_stop_rgb(0, *mix(col, WHITE, 0.2)); g.add_color_stop_rgb(1, *col_d); ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for fx in (0.33, 0.66):
        ctx.new_path(); ctx.move_to(W * fx, y0 + 30 * U); ctx.line_to(W * fx, y0 + H * 0.18); ctx.set_line_width(6 * U); rgba(ctx, col_d, 0.8); ctx.stroke()

def tv(ctx, x, y, w, T, t0, who=3):
    """Écran : la vidéo de bâillements que regardent les volontaires (une personne qui bâille en boucle)."""
    h = w * 0.62
    rrect(ctx, x - w / 2 - 16 * U, y - h / 2 - 16 * U, w + 32 * U, h + 32 * U, 30 * U); rgba(ctx, LINE, 1); ctx.fill()
    ctx.save(); rrect(ctx, x - w / 2, y - h / 2, w, h, 18 * U); ctx.clip()
    vgrad(ctx, (1.0, 0.93, 0.55), (1.0, 0.62, 0.20), y - h / 2, y + h / 2)
    u = (T - t0) % 2.9
    person(ctx, x, y - 0.02 * h, 0.20 * w, T, who, yawn=(T - u, 2.6))
    ctx.restore()
    circle(ctx, x + w / 2 - 34 * U, y - h / 2 + 34 * U, 13 * U, CORAL, 0.6 + 0.4 * math.sin(T * 6))   # point rouge « vidéo »

def brain_char(ctx, x, y, r, T, heat=0.0, m=0.0, e=0.0):
    """Cerveau mignon : rose (heat = 1 → rouge, il a chaud) ; m, e = il bâille."""
    col = mix((1.0, 0.62, 0.76), (1.0, 0.30, 0.28), heat); cold = mix(col, (0.70, 0.82, 1.0), 0.0)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path()
    lobes = [(-0.55, -0.25, 0.52), (-0.20, -0.52, 0.50), (0.22, -0.52, 0.50), (0.56, -0.22, 0.50), (0.50, 0.22, 0.48), (-0.50, 0.22, 0.48), (0.0, 0.18, 0.62)]
    for (dx, dy, rr) in lobes:
        ctx.new_sub_path(); ctx.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi)
    ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.4 * r, 0.1 * r, x, y, 1.2 * r)
    g.add_color_stop_rgb(0, *mix(col, WHITE, 0.45)); g.add_color_stop_rgb(1, *mix(col, (0.5, 0.1, 0.2), 0.25)); ctx.set_source(g); ctx.fill()
    for (ax, ay, rr, a0, a1) in ((-0.45, -0.30, 0.30, 3.6, 5.6), (0.30, -0.45, 0.28, 3.4, 5.4), (0.50, 0.05, 0.25, 4.4, 6.0), (-0.20, -0.05, 0.22, 3.0, 4.9)):
        ctx.new_path(); ctx.arc(x + ax * r, y + ay * r, rr * r, a0, a1); ctx.set_line_width(9 * U); rgba(ctx, mix(col, LINE, 0.45), 0.8); ctx.stroke()
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.30 * r, y + 0.05 * r
        if e < 0.55: eye(ctx, ex, ey, 0.75 * r, "open", T, (0, 0), e * 1.55, col)
        else: squeeze_eye(ctx, ex, ey, 0.75 * r, sgn, e)
        ctx.new_path(); ell(ctx, x + sgn * 0.52 * r, y + 0.30 * r, 0.10 * r, 0.06 * r); rgba(ctx, (1.0, 0.35, 0.45), 0.6); ctx.fill()
    yawn_mouth(ctx, x, y + 0.42 * r, 0.75 * r, m, T)

def breeze(ctx, x0, y0, x1, y1, T, a=1.0):
    """Air frais : rubans bleus ondulés qui filent de (x0, y0) vers (x1, y1), avec des flocons."""
    if a <= 0: return
    for i in range(3):
        ph = (T * 1.4 + i / 3) % 1
        ctx.new_path()
        for j in range(25):
            u = j / 24
            px = lerp(x0, x1, u); py = lerp(y0, y1, u) + (i - 1) * 60 * U + 28 * U * math.sin(u * 9 - T * 7 + i)
            ctx.line_to(px, py)
        ctx.set_line_width(16 * U); rgba(ctx, (0.75, 0.93, 1.0), 0.85 * a * (0.5 + 0.5 * math.sin(math.pi * ph))); ctx.stroke()
    for i in range(5):
        u = (T * 0.6 + i / 5) % 1
        draw_emoji(ctx, "snow", lerp(x0, x1, u), lerp(y0, y1, u) + 70 * U * math.sin(i * 2.1), 70 * U, a * math.sin(math.pi * u))

def bus_stop(ctx, T):
    pbg(ctx, T, "lime", 0.46, 0.40)
    ctx.rectangle(0, H * 0.70, W, H * 0.30); rgba(ctx, (0.55, 0.58, 0.66), 1); ctx.fill()
    ctx.rectangle(0, H * 0.70 - 8 * U, W, 16 * U); rgba(ctx, LINE, 0.9); ctx.fill()
    rrect(ctx, W * 0.80, H * 0.24, W * 0.12, W * 0.12, 20 * U); rgba(ctx, (0.15, 0.45, 0.95), 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    text(ctx, "BUS", W * 0.86, H * 0.24 + W * 0.06, 52 * U, WHITE)
    ctx.rectangle(W * 0.855, H * 0.24 + W * 0.12, 14 * U, H * 0.40); rgba(ctx, (0.30, 0.32, 0.38), 1); ctx.fill()

def emo_pop(ctx, name, x, y, h, T, t0, a=1.0):
    """Émoji qui apparaît en « pop » à t0 et flotte doucement."""
    k = pk(T, t0, 0.25)
    if k <= 0: return
    sc_ = 0.5 + 0.5 * k + 0.15 * math.sin(math.pi * k)
    draw_emoji(ctx, name, x, y + 8 * U * math.sin(T * 3), h * sc_, a * clamp(k * 2))

# ================================================================ les plans (un nouveau plan toutes les ~1,5 s)
_TAG = [False]
SIMPL = "Simplified illustration"
BLACKF = ((0.36, 0.33, 0.36), (0.18, 0.16, 0.19), (0.24, 0.22, 0.25), (0.10, 0.09, 0.11))   # labrador noir
CHOC = ((0.78, 0.50, 0.30), (0.56, 0.32, 0.16), (0.56, 0.32, 0.16), (0.36, 0.18, 0.08))     # chiot chocolat
PX, PY, PS = W * 0.46, H * 0.43, W * 0.30                     # le chiot de l'image 1

def zoom(ctx, x, y, z):
    ctx.translate(x, y); ctx.scale(z, z); ctx.translate(-x, -y)

def sh_pup(ctx, T, lt, k):           # image 1 : le chiot bâille déjà, en gros plan (le fait en action)
    pbg(ctx, T, "sky", 0.46, 0.42, rays=True)
    ctx.save(); zoom(ctx, PX, PY, lerp(1.0, 1.07, ease(k)))
    pupy(ctx, PX, PY, PS, T, -0.65, 2.3)
    ctx.restore()

VIEW = [(0.20, 3), (0.46, 2), (0.72, 4)]
def viewers(ctx, T, yawns):
    pbg(ctx, T, "lav", 0.46, 0.30)
    glow(ctx, W * 0.46, H * 0.36, W * 0.45, (1.0, 0.92, 0.55), 0.30)
    tv(ctx, W * 0.46, H * 0.355, W * 0.54, T, A(4))
    for i, (fx, who) in enumerate(VIEW):
        if i == 2 and T > A(9): person(ctx, W * fx, H * 0.60, W * 0.088, T, who, "focus", look=(0, -0.8), bottom=H)   # il résiste
        else: person(ctx, W * fx, H * 0.60, W * 0.088, T, who, yawn=yawns.get(i), look=(0, -0.8), bottom=H)

def sh_study(ctx, T, lt, k):         # « in one study » : des volontaires regardent une vidéo de bâillements
    viewers(ctx, T, {})

def sh_23(ctx, T, lt, k):            # « two out of three people couldn't »
    ctx.save(); zoom(ctx, W * 0.46, H * 0.58, lerp(1.04, 1.10, ease(k)))
    viewers(ctx, T, {0: (A(7) + 0.05, 2.4), 1: (A(7) + 0.40, 2.6)})
    ctx.restore()
    emo_pop(ctx, "yawn", W * 0.18, H * 0.47, 120 * U, T, A(7) + 0.55)
    emo_pop(ctx, "yawn", W * 0.46, H * 0.47, 120 * U, T, A(7) + 0.90)
    emo_pop(ctx, "smirk", W * 0.76, H * 0.47, 120 * U, T, A(9))

def sh_couldnt(ctx, T, lt, k):       # « couldn't » : gros plan, elle n'a pas pu résister
    pbg(ctx, T, "lav", 0.46, 0.40, rays=True)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.42, lerp(1.0, 1.06, ease(k)))
    person(ctx, W * 0.46, H * 0.42, W * 0.24, T, 2, yawn=(A(7) + 0.40, 2.6), bottom=H)
    ctx.restore()

def sh_see(ctx, T, lt, k):           # « let's see if you can » : elle vous défie du doigt
    pbg(ctx, T, "sun", 0.46, 0.42, rays=True)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.44, lerp(1.0, 1.05, ease(k)))
    person(ctx, W * 0.42, H * 0.44, W * 0.21, T, 1, "happy", arms="point", bottom=H)
    ctx.restore()
    emo_pop(ctx, "stopwatch", W * 0.82, H * 0.33, 150 * U, T, A(13) + 0.15)

BIG_T0 = A(17) + 0.30                 # le grand bâillement, en clair (avec le vrai son)
def sh_big(ctx, T, lt, k):           # le défi : un énorme bâillement en très gros plan
    pbg(ctx, T, "peach", 0.46, 0.40, rays=True)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.40, lerp(1.0, 1.05, ease(k)))
    person(ctx, W * 0.46, H * 0.40, W * 0.33, T, 1, yawn=(BIG_T0 - 0.40, 2.1), bottom=H)
    ctx.restore()

def chain_scene(ctx, T, ry=None):
    pbg(ctx, T, "sun", 0.46, 0.45)
    person(ctx, W * 0.26, H * 0.48, W * 0.14, T, 3, yawn=(A(18) - 0.2, 2.4), bottom=H)
    if ry: person(ctx, W * 0.70, H * 0.48, W * 0.14, T, 4, yawn=ry, bottom=H)
    else: person(ctx, W * 0.70, H * 0.48, W * 0.14, T, 4, look=(-0.9, 0.1), bottom=H)

def sh_chain(ctx, T, lt, k):         # « just seeing someone yawn… »
    chain_scene(ctx, T)
    a = pk(T, A(19), 0.3)
    if a > 0:   # le regard : petits points qui vont des yeux de l'un à la bouche de l'autre
        for i in range(7):
            u = i / 6; px = lerp(W * 0.62, W * 0.34, u); py = lerp(H * 0.48, H * 0.53, u) - 50 * U * math.sin(math.pi * u)
            circle(ctx, px, py, 11 * U, WHITE, a * (0.5 + 0.5 * math.sin(T * 8 - i)))
    emo_pop(ctx, "eyes", W * 0.70, H * 0.37, 120 * U, T, A(19))

def sh_catch(ctx, T, lt, k):         # « …can set off your own » : il l'attrape
    ctx.save(); zoom(ctx, W * 0.66, H * 0.52, lerp(1.35, 1.42, ease(k)))
    chain_scene(ctx, T, (A(22) - 0.15, 2.4))
    ctx.restore()

def sh_wave(ctx, T, lt, k):          # ça se propage, comme une vague
    pbg(ctx, T, "coral", 0.46, 0.45)
    for i, who in enumerate((1, 2, 3, 4, 7)):
        person(ctx, W * (0.10 + 0.19 * i), H * (0.50 + 0.015 * (i % 2)), W * 0.075, T, who, yawn=(A(26) - 0.55 + 0.20 * i, 1.9), bottom=H)

def sh_dogs(ctx, T, lt, k):          # « even dogs catch it »
    pbg(ctx, T, "peach", 0.46, 0.45)
    ctx.save(); zoom(ctx, W * 0.50, H * 0.50, lerp(1.0, 1.05, ease(k)))
    person(ctx, W * 0.30, H * 0.40, W * 0.15, T, 1, yawn=(A(27) - 0.40, 2.5), bottom=H)
    pupy(ctx, W * 0.72, H * 0.56, W * 0.13, T, A(27) + 0.45, 2.2, look=(-0.6, -0.6))
    ctx.restore()

def sh_dlab(ctx, T, lt, k):          # « in one study » : un humain bâille devant le chien
    pbg(ctx, T, "cyan", 0.46, 0.45)
    rrect(ctx, W * 0.62, H * 0.62, W * 0.22, H * 0.025, 12 * U); rgba(ctx, (0.55, 0.32, 0.25), 1); ctx.fill()   # tabouret
    for fx in (0.65, 0.81): ctx.rectangle(W * fx, H * 0.645, 14 * U, H * 0.12); rgba(ctx, (0.45, 0.26, 0.20), 1); ctx.fill()
    person(ctx, W * 0.28, H * 0.42, W * 0.14, T, 3, yawn=(A(31) - 0.10, 2.2), coat=True, goggles=True, bottom=H)
    pup(ctx, W * 0.73, H * 0.50, W * 0.12, T, look=(-0.7, -0.3), fur=BEAGLE)
    emo_pop(ctx, "clipboard", W * 0.86, H * 0.31, 120 * U, T, A(31) + 0.2)

GRID = [(c, r) for r in range(6) for c in range(5)][:29]
_rg = _rnd.Random(7); _yw = _rg.sample(range(29), 21)
START = {idx: A(34) + 0.12 + j * 0.088 for j, idx in enumerate(_yw)}   # 21 chiens bâillent l'un après l'autre
FURS = (GOLDEN, BEAGLE, BLACKF, CHOC)
def n_yawned(T): return sum(1 for t in START.values() if T >= t)

def sh_grid(ctx, T, lt, k):          # « twenty-one out of twenty-nine dogs »
    pbg(ctx, T, "mint", 0.46, 0.45)
    for idx, (c, r) in enumerate(GRID):
        x, y = W * (0.12 + 0.17 * c), H * (0.30 + 0.068 * r); f = FURS[(idx * 7) % 4]
        if idx in START:
            pupy(ctx, x, y, W * 0.050, T, START[idx], 1.5, body=False, fur=f)
            emo_pop(ctx, "yawn", x + W * 0.062, y - W * 0.050, 54 * U, T, START[idx] + 0.25)
        else: pup(ctx, x, y, W * 0.050, T, body=False, look=(0.4, 0.2), fur=f)

def sh_pup2(ctx, T, lt, k):          # « …yawned » : gros plan sur un beagle qui bâille
    pbg(ctx, T, "pink", 0.46, 0.42, rays=True)
    ctx.save(); zoom(ctx, PX, PY, lerp(1.0, 1.06, ease(k)))
    pupy(ctx, PX, PY, PS, T, A(39) - 0.30, 2.2, fur=BEAGLE)
    ctx.restore()

def sh_watch(ctx, T, lt, k):         # « …after watching a human yawn »
    pbg(ctx, T, "sun", 0.46, 0.45)
    person(ctx, W * 0.20, H * 0.40, W * 0.20, T, 2, yawn=(A(41) - 0.10, 2.4), bottom=H)
    pupy(ctx, W * 0.72, H * 0.50, W * 0.16, T, A(43) + 0.15, 2.2, look=(-0.8, -0.4), fur=CHOC)
    emo_pop(ctx, "eyes", W * 0.72, H * 0.33, 110 * U, T, A(41) + 0.3)

def sh_family(ctx, T, lt, k):        # « …from family »
    pbg(ctx, T, "pink", 0.46, 0.40)
    couch(ctx, H * 0.42)
    person(ctx, W * 0.20, H * 0.44, W * 0.12, T, 6, yawn=(A(45) - 0.10, 2.4), bottom=H)
    person(ctx, W * 0.47, H * 0.52, W * 0.10, T, 1, yawn=(A(45) + 0.55, 2.3), bottom=H)
    person(ctx, W * 0.75, H * 0.43, W * 0.125, T, 7, yawn=(A(45) + 1.15, 2.4), bottom=H)
    for i, (fx, fy) in enumerate(((0.33, 0.33), (0.60, 0.30), (0.88, 0.36))):
        emo_pop(ctx, "heart", W * fx, H * fy, 90 * U, T, A(51) - 0.1 + 0.15 * i)

def sh_friends(ctx, T, lt, k):       # « …and friends »
    pbg(ctx, T, "cyan", 0.46, 0.42)
    ctx.save(); zoom(ctx, W * 0.47, H * 0.48, lerp(1.0, 1.05, ease(k)))
    person(ctx, W * 0.30, H * 0.45, W * 0.15, T, 2, yawn=(A(53) - 0.70, 2.3), bottom=H)
    person(ctx, W * 0.64, H * 0.46, W * 0.15, T, 4, yawn=(A(53) + 0.05, 2.3), bottom=H)
    ctx.restore()
    emo_pop(ctx, "handshake", W * 0.47, H * 0.30, 120 * U, T, A(53) + 0.1)

def sh_bars(ctx, T, lt, k):          # « much less from strangers » : graphique simplifié
    pbg(ctx, T, "sun", 0.46, 0.45)
    _TAG[0] = "Simplified chart"
    base, maxh = H * 0.615, H * 0.29
    ctx.rectangle(W * 0.06, base, W * 0.80, 10 * U); rgba(ctx, LINE, 1); ctx.fill()
    for i, (lab, col, v, em) in enumerate((("FAMILY", PINK, 1.0, "heart"), ("FRIENDS", CYAN, 0.80, "handshake"), ("STRANGERS", (0.66, 0.70, 0.80), 0.22, "shrug"))):
        x = W * (0.19 + 0.27 * i); bw = W * 0.20
        kk = pk(T, A(54) + 0.05 + 0.15 * i, 0.5); hh = maxh * v * kk
        if hh > 2:
            rrect(ctx, x - bw / 2, base - hh, bw, hh, 26 * U)
            g = cairo.LinearGradient(0, base - hh, 0, base); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.30)); g.add_color_stop_rgb(1, *col)
            ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
        draw_emoji(ctx, em, x, base - hh - 75 * U, 120 * U, kk)
        text(ctx, lab, x, base + 50 * U, 52 * U, DARK, kk)

def sh_stranger(ctx, T, lt, k):      # un inconnu bâille à l'arrêt de bus… l'autre ne réagit pas
    bus_stop(ctx, T)
    person(ctx, W * 0.27, H * 0.44, W * 0.14, T, 8, yawn=(A(57) - 0.40, 2.4), bottom=H)
    person(ctx, W * 0.66, H * 0.47, W * 0.13, T, 3, "flat", arms="phone", look=(0, 0.9), bottom=H)
    phone_prop(ctx, (HANDS[-1][0] + HANDS[1][0]) / 2, HANDS[1][1], W * 0.065, T, show=None, sk=SKIN3)
    emo_pop(ctx, "shrug", W * 0.82, H * 0.34, 120 * U, T, A(57) + 0.3)

def sh_why(ctx, T, lt, k):           # « but why do we yawn at all? »
    pbg(ctx, T, "lav", 0.46, 0.42, rays=True)
    person(ctx, W * 0.46, H * 0.44, W * 0.20, T, 4, yawn=(A(58) - 0.25, 2.6), bottom=H)
    for i, (fx, fy) in enumerate(((0.16, 0.33), (0.80, 0.30), (0.84, 0.52))):
        emo_pop(ctx, "question", W * fx, H * fy, 130 * U, T, A(59) + 0.12 * i)

def sh_why2(ctx, T, lt, k):
    pbg(ctx, T, "sun", 0.46, 0.42, rays=True)
    ctx.save(); zoom(ctx, PX, PY, lerp(1.0, 1.06, ease(k)))
    pupy(ctx, PX, H * 0.45, W * 0.27, T, A(62) - 0.30, 2.3, fur=CHOC)
    ctx.restore()
    emo_pop(ctx, "think", W * 0.82, H * 0.31, 140 * U, T, A(62) + 0.1)

def sh_theory(ctx, T, lt, k):        # « one theory »
    pbg(ctx, T, "cyan", 0.46, 0.42, rays=True)
    person(ctx, W * 0.40, H * 0.44, W * 0.18, T, 3, "happy", arms="bulb", coat=True, goggles=True, bottom=H)
    emo_pop(ctx, "bulb", W * 0.66, H * 0.28, 150 * U, T, A(65) + 0.1)

def sh_brain(ctx, T, lt, k):         # « it helps cool your brain » (hypothèse, schéma simplifié)
    pbg(ctx, T, "sky", 0.46, 0.45)
    _TAG[0] = "One theory · simplified illustration"
    cool = pk(T, A(69), 0.8)
    m, e, _, _ = yv(T - (A(67) - 0.20), 2.1)
    bx, by, br = W * 0.50, H * 0.45, W * 0.24
    if cool < 1:   # il a chaud
        for i in range(3):
            ph = (T * 1.5 + i / 3) % 1
            ctx.new_path()
            for j in range(12): ctx.line_to(bx + (i - 1) * 0.5 * br + 14 * U * math.sin(j * 1.2 + T * 8), by - br * (1.05 + 0.5 * ph) - j * 6 * U)
            ctx.set_line_width(10 * U); rgba(ctx, CORAL, (1 - cool) * (1 - ph)); ctx.stroke()
    brain_char(ctx, bx, by, br, T, heat=1.0 - cool, m=m, e=e)
    breeze(ctx, -W * 0.05, H * 0.66, bx, by + 0.45 * br, T, pk(T, A(69) - 0.25, 0.3) * (1 - pk(T, A(72) - 0.3, 0.3)))
    draw_emoji(ctx, "hot", W * 0.84, H * 0.33, 130 * U, 1 - cool)
    draw_emoji(ctx, "cold", W * 0.84, H * 0.33, 130 * U * (0.6 + 0.4 * cool), cool)

def sh_send(ctx, T, lt, k):          # « so send this to your best friend »
    pbg(ctx, T, "mint", 0.46, 0.42, rays=True)
    person(ctx, W * 0.46, H * 0.40, W * 0.18, T, 1, "happy", arms="phone", look=(0, 0.7), bottom=H)
    px_, py_ = (HANDS[-1][0] + HANDS[1][0]) / 2, HANDS[1][1]
    phone_prop(ctx, px_, py_, W * 0.11, T, "pup", A(72) - 0.2)
    u = ease(pk(T, A(73), 0.75))
    if u > 0: draw_emoji(ctx, "letter", lerp(px_ + W * 0.10, W * 1.08, u), lerp(py_, H * 0.36, u) - 60 * U * math.sin(math.pi * u), 140 * U, 1 - pk(T, A(73) + 0.6, 0.15))

def sh_bestie(ctx, T, lt, k):        # « …and see if they yawn »
    pbg(ctx, T, "coral", 0.46, 0.42, rays=True)
    person(ctx, W * 0.46, H * 0.40, W * 0.18, T, 2, yawn=(A(83) - 0.45, 2.3), arms="phone", look=(0, 0.7), bottom=H)
    px_, py_ = (HANDS[-1][0] + HANDS[1][0]) / 2, HANDS[1][1]
    phone_prop(ctx, px_, py_, W * 0.11, T, "pup", A(79) - 0.6, sk=SKIN2)
    emo_pop(ctx, "letter", W * 0.78, H * 0.30, 120 * U, T, A(79) + 0.05)

def sh_final(ctx, T, lt, k):         # « and you? did you yawn? » : retour à l'image 1 (boucle)
    pbg(ctx, T, "sky", 0.46, 0.42, rays=True)
    ctx.save(); zoom(ctx, PX, PY, lerp(1.0, 1.06, ease(k)))
    pupy(ctx, PX, PY, PS, T, A(84) - 0.30, 2.3)
    ctx.restore()

def sh_honest(ctx, T, lt, k):        # « be honest! »
    pbg(ctx, T, "sun", 0.46, 0.42, rays=True)
    ctx.save(); zoom(ctx, W * 0.46, H * 0.48, lerp(1.0, 1.05, ease(k)))
    person(ctx, W * 0.38, H * 0.53, W * 0.17, T, 1, "happy", arms="point", bottom=H)
    pupy(ctx, W * 0.77, H * 0.60, W * 0.11, T, A(89) + 0.25, 2.2)
    ctx.restore()

SHOTS = [
    (0.0, sh_pup),
    (A(4), sh_study),
    (A(7), sh_23),
    (A(12), sh_couldnt),
    (A(13), sh_see),
    (BIG_T0 - 0.08, sh_big),
    (A(18), sh_chain),
    (A(22), sh_catch),
    (A(26), sh_wave),
    (A(27), sh_dogs),
    (A(31), sh_dlab),
    (A(34), sh_grid),
    (A(37), _zoomed(sh_grid, (1.12, 1.16), 0.46, 0.47)),
    (A(39), sh_pup2),
    (A(41), sh_watch),
    (A(44), _focus(sh_watch, (1.30, 1.36), (W * 0.72, H * 0.50), (0.50, 0.50))),
    (A(45), sh_family),
    (A(51), _zoomed(sh_family, (1.14, 1.18), 0.62, 0.48)),
    (A(53), sh_friends),
    (A(54), sh_bars),
    (A(57), sh_stranger),
    (A(58), sh_why),
    (A(62), sh_why2),
    (A(65), sh_theory),
    (A(67), sh_brain),
    (A(72), sh_send),
    (A(79), sh_bestie),
    (A(84), sh_final),
    (A(89), sh_honest),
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
    def ttl(s, y, size, col, a, b, emoji=None): title(ctx, s, y, size, col, show(a, b), emoji)
    ttl("DON'T YAWN", Y1, 235, YEL, -1, A(4), "yawn")            # image 1 : ≤ 3 mots
    ttl("IN A STUDY", Y1, 225, WHITE, A(4), A(7), "lab")
    ttl("2 OUT OF 3", Y1, 245, YEL, A(7), A(13))
    ttl("COULDN'T RESIST", Y2, 160, WHITE, A(12), A(13), "yawn")
    ttl("LET'S SEE", Y1, 245, CYAN, A(13), A(18), "eyes")
    ttl("SEE A YAWN", Y1, 225, WHITE, A(18), A(22), "eyes")
    ttl("YOU CATCH IT", Y1, 210, YEL, A(22), A(27), "yawn")
    ttl("IT SPREADS!", Y2, 175, WHITE, A(26), A(27))
    ttl("EVEN DOGS", Y1, 240, YEL, A(27), A(31), "dog")
    ttl("IN A STUDY", Y1, 225, WHITE, A(31), A(34), "lab")
    if A(34) <= T < A(41) + 0.2:   # compteur : 0 → 21 chiens sur 29
        title(ctx, f"{n_yawned(T)} / 29", Y1, 250, YEL, show(A(34), A(41)), "dog")
    ttl("DOGS YAWNED", Y2, 170, WHITE, A(38), A(41), "yawn")
    ttl("AFTER WATCHING", Y1, 195, CYAN, A(41), A(45))
    ttl("A HUMAN YAWN", Y2, 175, WHITE, A(43), A(45), "yawn")
    ttl("MOST FROM", Y1, 235, WHITE, A(45), A(54))
    ttl("FAMILY", Y2, 215, PINK, A(51), A(53), "heart")
    ttl("FRIENDS", Y2, 215, CYAN, A(53), A(54), "handshake")
    ttl("MUCH LESS", Y1, 240, CORAL, A(54), A(58))
    ttl("FROM STRANGERS", Y2, 165, WHITE, A(56), A(58), "shrug")
    ttl("WHY DO WE YAWN?", Y1, 180, YEL, A(58), A(65), "think")
    ttl("ONE THEORY", Y1, 230, WHITE, A(65), A(72), "bulb")
    ttl("COOLS YOUR BRAIN", Y2, 160, CYAN, A(67), A(72), "brain")
    ttl("SEND THIS", Y1, 240, GREEN, A(72), A(79), "letter")
    ttl("TO YOUR BESTIE", Y2, 165, WHITE, A(76), A(79))
    ttl("SEE IF THEY", Y1, 220, WHITE, A(79), A(84))
    ttl("YAWN", Y2, 230, YEL, A(81), A(84), "yawn")
    # l'enseignement, en grand jusqu'à l'écran de fin
    ttl("YAWNS SPREAD MOST", Y1, 165, WHITE, A(84), 1e9)
    ttl("TO LOVED ONES", Y2, 185, PINK, A(84) + 0.25, 1e9, "heart")
    if T >= A(86): pill(ctx, "DID YOU YAWN?", W * 0.46, H * 0.275, YEL, 56, pk(T, A(86)) * e, emoji="yawn")
    if T >= A(89): pill(ctx, "BE HONEST", W * 0.46, H * 0.338, WHITE, 52, pk(T, A(89)) * e, emoji="smirk")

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
SCENES = {sc: _mk(sc) for sc in ("hook", "spread", "dogs", "close", "why", "lesson")}
SHORT_SCENES = ["hook", "spread", "dogs", "close", "why", "lesson"]

def cover(ctx):
    """Affiche = titre = accroche : « TRY NOT TO YAWN 🥱 » ; le chiot au sommet de son bâillement. Essentiel entre 14 % et 86 % de H."""
    T = 0.4
    pbg(ctx, T, "sky", 0.46, 0.50, rays=True)
    pup(ctx, W * 0.50, H * 0.50, W * 0.31, T, 1.0, 1.0, tear=0.8)
    scrim(ctx, 0.33, 0.55)
    poster_text(ctx, "TRY NOT", W * 0.5, H * 0.185, 190 * U, WHITE, W * 0.90)
    size = 215 * U; font(ctx, size); tw = min(ctx.text_extents("TO YAWN").width, W * 0.70)
    poster_text(ctx, "TO YAWN", W * 0.5 - 85 * U, H * 0.268, size, YEL, W * 0.70)
    draw_emoji(ctx, "yawn", W * 0.5 - 85 * U + tw / 2 + 110 * U, H * 0.268, 175 * U)
    pill(ctx, "2 IN 3 PEOPLE CAN'T", W * 0.5, H * 0.805, WHITE, 60, 1.0, emoji="smirk")

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("puppy", 0.0, 0.85)                       # image 1 : le chiot bâille
_s("whoosh", A(4) - 0.08, 0.4)
_s("ping", A(7) + 0.55, 0.5); _s("ping", A(7) + 0.90, 0.5)
_f("human", A(7) + 0.55, 0.30)               # la volontaire bâille (sous la voix)
for i in range(4): _s("tick", A(13) + 0.10 + 0.22 * i, 0.8)
_f("human", BIG_T0, 1.0)                     # LE bâillement, en clair (pause de la voix)
_s("whoosh", A(18) - 0.08, 0.4)
_f("human", A(22) - 0.05, 0.35)
_s("whoosh", A(27) - 0.08, 0.5); _f("puppy", A(27) + 0.50, 0.55)
_s("whoosh", A(31) - 0.08, 0.4)
for t_ in sorted(START.values()): _s("tick", t_, 0.30)
_s("ding", max(START.values()) + 0.12, 0.6)
_f("puppy", A(39) - 0.25, 0.60)
_f("puppy", A(43) + 0.20, 0.45)
_f("human", A(45) - 0.05, 0.30)
_s("shimmer", A(51), 0.6)
_s("whoosh", A(54) - 0.08, 0.4); _s("riser", A(54), 0.35, dur=0.6)
_f("human", A(57) - 0.35, 0.30)
_s("whoosh", A(58) - 0.08, 0.5)
_f("puppy", A(62) - 0.25, 0.45)
_s("ping", A(65) + 0.10, 0.6)
_f("breeze", A(69) - 0.25, 0.80)
_f("send", A(73), 0.80)
_s("ding", A(79) + 0.05, 0.6)
_f("human", A(83) - 0.40, 0.45)
_f("puppy", A(84) - 0.25, 0.60); _s("shimmer", A(84) + 0.1, 0.6)
_f("puppy", A(89) + 0.30, 0.40)
