exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 069 (Short seul, 9:16, ≈ 35 s) — « Toilet Scrolling: 46% More Hemorrhoids », en DESSINS MAISON (aucune image Runway, demande
# de Nazik du 2026-12-13 : « insolite, ludique, surprenant, sans Runway, musique entraînante »). Voix Jessica (Runway eleven_v4) ;
# mots horodatés = build/words.json (faster-whisper + corrections au profil de volume ; add_words.py). Aides de dessin et
# personnages repris des ép. 063–064 ; nouveaux : la pêche (= « ton derrière », comme l'émoji 🍑), la caisse enregistreuse, l'horloge,
# le manomètre, les coussinets aux grands yeux, le téléphone « vu par toi » (4e mur : tu regardes cette vidéo sur les toilettes).
# Faits : Ramprasad, …, Pasricha, PLOS ONE 2025 (125 adultes, coloscopie de dépistage, Boston) : téléphone aux toilettes associé à un
# risque d'hémorroïdes 46 % plus élevé ; 37,3 % des utilisateurs restent plus de 5 min contre 7,1 % (≈ 5×) ; étude transversale
# (association). NIDDK : rester longtemps assis sur les toilettes fait partie des causes. Cleveland Clinic : tout le monde a des
# hémorroïdes (coussinets vasculaires normaux) ; elles ne gênent que lorsqu'elles gonflent.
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
        elif arms == "phone":   # les deux mains tiennent le téléphone devant la poitrine (ép. 069)
            hd = (x + sgn * 0.34 * s, y + 1.82 * s); el = (x + sgn * 1.42 * s, y + 2.18 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS[sgn] = hd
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
    kid(ctx, x, y, s, T, expr, {"knees": "down", "thumbs": "up", "phone": "phone"}.get(arms, "down"), who=who, bottom=ty + 0.05 * s, shake=shake)
    # cuisses (vers nous) + jambes + chaussures
    for sgn in (-1, 1):
        kx = x + sgn * 0.55 * s
        ctx.new_path(); ell(ctx, kx, ty + 0.25 * s, 0.50 * s, 0.42 * s); rgba(ctx, PANTS, 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
        rrect(ctx, kx - 0.36 * s, ty + 0.40 * s, 0.72 * s, 1.55 * s, 0.18 * s); rgba(ctx, PANTS_D, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, kx + sgn * 0.08 * s, ty + 2.02 * s, 0.46 * s, 0.22 * s); rgba(ctx, (0.95, 0.30, 0.25), 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, kx + sgn * 0.08 * s, ty + 1.95 * s, 0.26 * s, 0.07 * s); rgba(ctx, WHITE, 0.6); ctx.fill()
    return ty


# ================================================================ ép. 069 : téléphone, pêche (= tes fesses), coussinets
PH, PH_D = (0.50, 0.30, 0.92), (0.24, 0.12, 0.52)       # coque du téléphone (violet vif)
PEACH, PEACH_D = (1.0, 0.74, 0.50), (1.0, 0.40, 0.36)
REDP, REDP_D = (1.0, 0.36, 0.30), (0.80, 0.08, 0.16)    # pêche « sous pression »
LEAF, LEAF_D = (0.42, 0.86, 0.30), (0.16, 0.52, 0.14)
CUSH, CUSH_D = (1.0, 0.66, 0.78), (0.92, 0.38, 0.58)
VEIN_R, VEIN_B = (0.88, 0.12, 0.24), (0.34, 0.42, 0.98)
WALL_TILE = (1.0, 1.0, 1.0)

def bath(ctx, T, name, yf, cx=0.46, cy=0.40, rays=True, tp=None):
    """Salle de bains vive : mur coloré carrelé (joints blancs), sol en damier à partir de yf ; tp = (x, y) du rouleau de papier."""
    pbg(ctx, T, name, cx, cy, rays)
    tw = W / 6.5
    ctx.set_line_width(5 * U); rgba(ctx, WALL_TILE, 0.20)
    for i in range(8):
        ctx.move_to(i * tw, 0); ctx.line_to(i * tw, yf)
    j = 0
    while j * tw < yf:
        ctx.move_to(0, j * tw); ctx.line_to(W, j * tw); j += 1
    ctx.stroke()
    floor(ctx, yf, T)
    if tp: tp_roll(ctx, tp[0], tp[1], W * 0.055, T)

def tp_roll(ctx, x, y, r, T):
    """Rouleau de papier toilette sur son support mural, la feuille qui pend et ondule."""
    rrect(ctx, x - 1.55 * r, y - 0.20 * r, 3.1 * r, 0.40 * r, 0.2 * r); rgba(ctx, (0.75, 0.78, 0.88), 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()
    sw = 0.06 * r * math.sin(T * 3)
    ctx.new_path(); ctx.move_to(x - 1.0 * r, y + 0.6 * r); ctx.line_to(x - 1.0 * r + sw, y + 2.3 * r)
    for i in range(5): ctx.line_to(x - 1.0 * r + sw + (i + 0.5) * 0.4 * r, y + (2.42 if i % 2 == 0 else 2.3) * r)
    ctx.line_to(x + 0.95 * r + sw, y + 2.3 * r); ctx.line_to(x + 0.95 * r, y + 0.6 * r); ctx.close_path()
    rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 1.05 * r, y - 0.95 * r, 2.1 * r, 1.9 * r, 0.9 * r); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x, y, 0.30 * r, 0.30 * r); rgba(ctx, (0.80, 0.70, 0.55), 1); ctx.fill_preserve(); ctx.set_line_width(4 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(3):   # dessin de petits cœurs sur la feuille
        heart_path(ctx, x - 0.45 * r + i * 0.45 * r + sw, y + 1.55 * r, 0.10 * r); rgba(ctx, PINK, 0.8); ctx.fill()

# ---------------------------------------------------------------- le téléphone
FEED = [(CORAL, "lol"), (CYAN, "fire"), (YEL, "cool"), (PINK, "heart"), (GREEN, "thumbs"), (PURPLE, "zany")]
def screen_feed(ctx, x0, y0, w, h, T, speed=1.0):
    """Fil de vidéos qui défile (cartes colorées + émojis + cœurs), dans (x0, y0, w, h) déjà découpé."""
    vg = cairo.LinearGradient(0, y0, 0, y0 + h); vg.add_color_stop_rgb(0, 0.13, 0.11, 0.26); vg.add_color_stop_rgb(1, 0.05, 0.05, 0.14)
    ctx.set_source(vg); ctx.rectangle(x0, y0, w, h); ctx.fill()
    ch = h * 0.46; gap = h * 0.04; step = ch + gap
    pos = T * speed * h * 0.62; b = int(pos // step); off = pos - b * step
    for i in range(4):
        col, em = FEED[(b + i) % len(FEED)]
        cy0 = y0 + gap + i * step - off
        if cy0 > y0 + h or cy0 + ch < y0: continue
        rrect(ctx, x0 + w * 0.06, cy0, w * 0.88, ch, w * 0.07)
        g = cairo.LinearGradient(0, cy0, 0, cy0 + ch); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.25)); g.add_color_stop_rgb(1, *col)
        ctx.set_source(g); ctx.fill()
        draw_emoji(ctx, em, x0 + w * 0.42, cy0 + ch * 0.42, ch * 0.50)
        for j, ww in enumerate((0.55, 0.35)):
            rrect(ctx, x0 + w * 0.14, cy0 + ch * (0.76 + j * 0.10), w * ww, ch * 0.05, ch * 0.025); rgba(ctx, WHITE, 0.85); ctx.fill()
        heart_path(ctx, x0 + w * 0.82, cy0 + ch * 0.80, w * 0.035); rgba(ctx, WHITE, 0.95); ctx.fill()

def phone_body(ctx, x, y, w, T, front=True, rot=0.0, content=None, speed=1.0, shine=True):
    """Téléphone (x, y = centre, w = largeur, h = 2 w). front : écran (fil qui défile, ou content(ctx, x0, y0, w, h)) ; sinon le dos."""
    h = w * 2.0
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.translate(-x, -y)
    rrect(ctx, x - w / 2 - 9 * U, y - h / 2 - 9 * U, w + 18 * U, h + 18 * U, w * 0.17); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.15)
    g = cairo.LinearGradient(x - w / 2, y - h / 2, x + w / 2, y + h / 2); g.add_color_stop_rgb(0, *mix(PH, WHITE, 0.25)); g.add_color_stop_rgb(0.5, *PH); g.add_color_stop_rgb(1, *PH_D)
    ctx.set_source(g); ctx.fill()
    if front:
        sx0, sy0, sw, sh = x - w * 0.44, y - h * 0.455, w * 0.88, h * 0.91
        ctx.save(); rrect(ctx, sx0, sy0, sw, sh, w * 0.10); ctx.clip()
        if content: content(ctx, sx0, sy0, sw, sh)
        else: screen_feed(ctx, sx0, sy0, sw, sh, T, speed)
        ctx.restore()
        rrect(ctx, x - w * 0.14, sy0 + h * 0.012, w * 0.28, h * 0.028, h * 0.014); rgba(ctx, (0.02, 0.02, 0.05), 1); ctx.fill()
    else:   # dos : bloc photo + petit cœur autocollant
        rrect(ctx, x - w * 0.40, y - h * 0.44, w * 0.42, w * 0.42, w * 0.10); rgba(ctx, PH_D, 1); ctx.fill_preserve(); ctx.set_line_width(4 * U); rgba(ctx, LINE, 0.8); ctx.stroke()
        for (dx, dy) in ((0.10, 0.10), (0.10, 0.31), (0.31, 0.10)):
            circle(ctx, x - w * 0.40 + w * dx, y - h * 0.44 + w * dy, w * 0.075, LINE, 1); circle(ctx, x - w * 0.40 + w * dx, y - h * 0.44 + w * dy, w * 0.05, (0.30, 0.55, 0.95), 1)
        heart_path(ctx, x + w * 0.05, y + h * 0.10, w * 0.16); rgba(ctx, PINK, 1); ctx.fill_preserve(); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.9); ctx.stroke()
    if shine:
        ctx.save(); rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.15); ctx.clip()
        ctx.new_path(); ctx.move_to(x - w * 0.6, y - h * 0.05); ctx.line_to(x + w * 0.2, y - h * 0.55); ctx.line_to(x + w * 0.45, y - h * 0.55); ctx.line_to(x - w * 0.35, y - h * 0.05)
        ctx.close_path(); rgba(ctx, WHITE, 0.10); ctx.fill(); ctx.restore()
    ctx.restore()

def grip(ctx, x, y, r, skin, side):
    """Main qui tient le bord du téléphone (paume + pouce par-dessus)."""
    circle(ctx, x, y, r * 1.12, LINE, 1); circle(ctx, x, y, r, skin, 1)
    ctx.new_path(); ell(ctx, x - side * r * 0.55, y - r * 0.55, r * 0.55, r * 0.30, side * 0.9); rgba(ctx, LINE, 1); ctx.fill()
    ctx.new_path(); ell(ctx, x - side * r * 0.55, y - r * 0.55, r * 0.45, r * 0.21, side * 0.9); rgba(ctx, skin, 1); ctx.fill()

def float_icons(ctx, x, y, T, spread, rise, size, n=6, rate=0.8, a=1.0, names=("heart", "thumbs", "speech", "fire", "lol", "heart")):
    """Cœurs, pouces, bulles qui s'envolent du téléphone (le fil qui captive)."""
    for i in range(n):
        ph = (T * rate + i / n) % 1.0
        sgn = -1 if i % 2 else 1
        xx = x + sgn * spread * (0.35 + 0.65 * ph) + 0.15 * spread * math.sin(T * 3 + i)
        yy = y - rise * ph
        draw_emoji(ctx, names[i % len(names)], xx, yy, size * (0.55 + 0.45 * clamp(ph * 5)), a * clamp(ph * 8) * (1 - ph ** 2))

def scroller(ctx, x, y, s, T, expr="focus", who=3, icons=True, look_cam=False):
    """L'homme assis aux toilettes, téléphone à deux mains (on voit le dos du téléphone), l'écran éclaire son visage."""
    sk = SKIN3 if who == 3 else SKIN2
    ty = guy_sit(ctx, x, y, s, T, "shock" if look_cam else expr, "phone", who, toilet_s=1.5 * s)
    glow(ctx, x, y + 0.45 * s, 1.25 * s, CYAN, 0.30 if not look_cam else 0.15)
    px, py = x, y + 2.05 * s
    if look_cam: py += 0.25 * s
    phone_body(ctx, px, py, 1.05 * s, T, front=False, rot=0.05 * math.sin(T * 2.0))
    for sgn in (-1, 1):
        hx, hy = HANDS[sgn]
        grip(ctx, px + sgn * 0.52 * s, hy + (0.25 * s if look_cam else 0.0), 0.20 * s, sk, sgn)
    if icons: float_icons(ctx, x, y + 0.9 * s, T, 1.9 * s, 2.4 * s, 0.62 * s)
    return ty

def spiral_eyes(ctx, x, y, s, T):
    """Yeux hypnotisés (spirales qui tournent) par-dessus les yeux de head()."""
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.40 * s, y + 0.12 * s
        circle(ctx, ex, ey, 0.27 * s, LINE, 1); circle(ctx, ex, ey, 0.235 * s, WHITE, 1)
        ctx.new_path()
        for i in range(80):
            th = i * 0.22 + sgn * T * 9; rr = 0.21 * s * i / 80
            ctx.line_to(ex + rr * math.cos(th), ey + rr * math.sin(th))
        ctx.set_line_width(0.035 * s); rgba(ctx, PURPLE, 1); ctx.stroke()

# ---------------------------------------------------------------- la pêche (= tes fesses), mignonne aux grands yeux
def peach_path(ctx, x, y, s, sq=0.0):
    sx, sy = 1 + 0.18 * sq, 1 - 0.18 * sq
    ctx.save(); ctx.translate(x, y + 0.92 * s); ctx.scale(sx, sy); ctx.translate(-x, -(y + 0.92 * s))
    ctx.new_path(); ctx.move_to(x, y - 1.02 * s)
    ctx.curve_to(x + 0.62 * s, y - 1.04 * s, x + 1.08 * s, y - 0.55 * s, x + 1.08 * s, y + 0.05 * s)
    ctx.curve_to(x + 1.08 * s, y + 0.72 * s, x + 0.58 * s, y + 0.98 * s, x + 0.28 * s, y + 0.94 * s)
    ctx.curve_to(x + 0.12 * s, y + 0.92 * s, x + 0.05 * s, y + 0.84 * s, x, y + 0.78 * s)
    ctx.curve_to(x - 0.05 * s, y + 0.84 * s, x - 0.12 * s, y + 0.92 * s, x - 0.28 * s, y + 0.94 * s)
    ctx.curve_to(x - 0.58 * s, y + 0.98 * s, x - 1.08 * s, y + 0.72 * s, x - 1.08 * s, y + 0.05 * s)
    ctx.curve_to(x - 1.08 * s, y - 0.55 * s, x - 0.62 * s, y - 1.04 * s, x, y - 1.02 * s)
    ctx.close_path(); ctx.restore()

def peach(ctx, x, y, s, T, mood="happy", red=0.0, sq=0.0, arms=None, look=(0, 0), sweat=0.0):
    """Pêche mignonne (x, y = centre ; s = demi-largeur). mood : happy | joy | worry | shock | cry | strain. arms : None | up | phone | cash | pray."""
    c0, c1 = mix(PEACH, REDP, red), mix(PEACH_D, REDP_D, red)
    # petits bras (derrière le corps)
    if arms:
        for sgn in (-1, 1):
            sh_ = (x + sgn * 0.95 * s, y + 0.20 * s)
            if arms == "up": hd = (x + sgn * 1.55 * s, y - 0.55 * s + 0.08 * s * math.sin(T * 14 + sgn))
            elif arms == "pray": hd = (x + sgn * 0.12 * s, y + 0.05 * s)
            elif arms in ("phone", "cash"): hd = (x + sgn * 0.40 * s, y + 0.55 * s)
            else: hd = (x + sgn * 1.45 * s, y + 0.65 * s)
            if arms != "pray": limb(ctx, [sh_, (sh_[0] + sgn * 0.25 * s, (sh_[1] + hd[1]) / 2), hd], 0.20 * s, c1)
    # corps
    peach_path(ctx, x, y, s, sq)
    g = cairo.RadialGradient(x - 0.35 * s, y - 0.40 * s, 0.1 * s, x, y, 1.15 * s)
    g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.45)); g.add_color_stop_rgb(0.55, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1); ctx.stroke()
    # pli central (en bas) + reflet + duvet
    ctx.new_path(); ctx.move_to(x, y + 0.78 * s); ctx.curve_to(x - 0.04 * s, y + 0.65 * s, x - 0.02 * s, y + 0.55 * s, x + 0.02 * s, y + 0.46 * s)
    ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 0.85); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.55 * s, y - 0.45 * s, 0.22 * s, 0.12 * s, -0.7); rgba(ctx, WHITE, 0.45); ctx.fill()
    # feuille + queue
    ctx.new_path(); ctx.move_to(x + 0.02 * s, y - 1.0 * s); ctx.line_to(x + 0.06 * s, y - 1.22 * s); ctx.set_line_width(0.06 * s); rgba(ctx, (0.45, 0.28, 0.12), 1); ctx.stroke()
    lx, ly = x + 0.06 * s, y - 1.20 * s; wob = 0.12 * math.sin(T * 4)
    ctx.save(); ctx.translate(lx, ly); ctx.rotate(-0.5 + wob)
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(0.20 * s, -0.22 * s, 0.55 * s, -0.20 * s, 0.70 * s, 0); ctx.curve_to(0.55 * s, 0.16 * s, 0.20 * s, 0.16 * s, 0, 0); ctx.close_path()
    lg = cairo.LinearGradient(0, -0.2 * s, 0, 0.2 * s); lg.add_color_stop_rgb(0, *LEAF); lg.add_color_stop_rgb(1, *LEAF_D); ctx.set_source(lg)
    ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(0.06 * s, 0); ctx.line_to(0.55 * s, 0); ctx.set_line_width(0.02 * s); rgba(ctx, LEAF_D, 1); ctx.stroke()
    ctx.restore()
    # visage
    ey = y - 0.18 * s
    mode = {"joy": "joy", "shock": "shock", "strain": "joy"}.get(mood, "open")
    lid = 0.0
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.38 * s, ey, 0.95 * s, mode, T, look, lid, c0)
        ctx.new_path(); ell(ctx, x + sgn * 0.66 * s, ey + 0.36 * s, 0.14 * s, 0.08 * s); rgba(ctx, (1.0, 0.35, 0.45), 0.65); ctx.fill()
        if mood in ("worry", "cry", "shock", "strain"):   # sourcils inquiets
            ctx.save(); ctx.translate(x + sgn * 0.38 * s, ey - 0.40 * s); ctx.rotate(sgn * (0.35 if mood != "strain" else -0.35))
            ctx.new_path(); ctx.move_to(-0.12 * s, 0); ctx.line_to(0.12 * s, 0); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke(); ctx.restore()
    my = y + 0.24 * s
    if mood in ("happy", "joy"):
        wq, dq = (0.24, 0.30) if mood == "joy" else (0.16, 0.18)
        ctx.new_path(); ctx.move_to(x - wq * s, my - 0.04 * s); ctx.curve_to(x - wq * 0.7 * s, my + dq * s, x + wq * 0.7 * s, my + dq * s, x + wq * s, my - 0.04 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x, my + dq * 0.55 * s, 0.07 * s, 0.045 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    elif mood == "shock":
        ctx.new_path(); ell(ctx, x, my + 0.04 * s, 0.11 * s, 0.15 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood == "strain":   # dents serrées
        rrect(ctx, x - 0.20 * s, my - 0.06 * s, 0.40 * s, 0.14 * s, 0.05 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(0.03 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(x - 0.20 * s, my + 0.01 * s); ctx.line_to(x + 0.20 * s, my + 0.01 * s); ctx.set_line_width(0.02 * s); rgba(ctx, LINE, 1); ctx.stroke()
    else:   # worry / cry : petite bouche ondulée
        ctx.new_path(); ctx.move_to(x - 0.14 * s, my + 0.04 * s)
        for i in range(1, 5): ctx.line_to(x - 0.14 * s + i * 0.07 * s, my + (0.0 if i % 2 else 0.04) * s)
        ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    if mood == "cry":   # larmes en cascade
        for sgn in (-1, 1):
            ph = (T * 2.5 + (0.5 if sgn > 0 else 0)) % 1
            circle(ctx, x + sgn * 0.55 * s, ey + 0.20 * s + 0.65 * s * ph, 0.07 * s, (0.45, 0.80, 1.0), 1 - ph)
    if sweat > 0:   # gouttes de sueur qui volent
        for i in range(3):
            ph = (T * 1.6 + i / 3) % 1; sgn = 1 if i % 2 == 0 else -1
            dx_, dy_ = x + sgn * (0.95 + 0.35 * ph) * s, y - (0.75 - 0.5 * ph) * s
            ctx.new_path(); ctx.move_to(dx_, dy_ - 0.13 * s); ctx.curve_to(dx_ + 0.09 * s, dy_, dx_ + 0.07 * s, dy_ + 0.09 * s, dx_, dy_ + 0.09 * s)
            ctx.curve_to(dx_ - 0.07 * s, dy_ + 0.09 * s, dx_ - 0.09 * s, dy_, dx_, dy_ - 0.13 * s); rgba(ctx, (0.50, 0.85, 1.0), sweat * (1 - ph)); ctx.fill()
    # mains (devant le corps)
    if arms:
        for sgn in (-1, 1):
            if arms == "up": hd = (x + sgn * 1.55 * s, y - 0.55 * s + 0.08 * s * math.sin(T * 14 + sgn))
            elif arms == "pray": hd = (x + sgn * 0.10 * s, y + 0.48 * s)
            elif arms in ("phone", "cash"): hd = (x + sgn * 0.40 * s, y + 0.60 * s)
            else: hd = (x + sgn * 1.45 * s, y + 0.65 * s)
            circle(ctx, hd[0], hd[1], 0.16 * s, LINE, 1); circle(ctx, hd[0], hd[1], 0.13 * s, c1, 1)
        if arms == "phone": phone_body(ctx, x, y + 0.48 * s, 0.42 * s, T, front=False, rot=0.1)

# ---------------------------------------------------------------- objets
def register(ctx, x, y, s, T, k):
    """Caisse enregistreuse (x, y = centre du corps) ; k = ouverture du tiroir (0 → 1), billets qui s'envolent."""
    lw = 0.03 * s
    # écran « $$$ »
    rrect(ctx, x - 0.55 * s, y - 1.05 * s, 1.1 * s, 0.42 * s, 0.08 * s); rgba(ctx, (0.15, 0.17, 0.25), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    neon = "$$$" if int(T * 6) % 2 == 0 or k < 0.05 else "$ $ $"
    text(ctx, neon, x, y - 0.84 * s, 0.26 * s, GREEN, 1)
    ctx.rectangle(x - 0.10 * s, y - 0.64 * s, 0.20 * s, 0.20 * s); rgba(ctx, (0.55, 0.58, 0.70), 1); ctx.fill()
    # corps
    rrect(ctx, x - 1.0 * s, y - 0.45 * s, 2.0 * s, 1.0 * s, 0.14 * s)
    g = cairo.LinearGradient(0, y - 0.45 * s, 0, y + 0.55 * s); g.add_color_stop_rgb(0, 1.0, 0.45, 0.62); g.add_color_stop_rgb(1, 0.78, 0.16, 0.42)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(4):
        for j in range(2):
            rrect(ctx, x - 0.80 * s + i * 0.42 * s, y - 0.30 * s + j * 0.34 * s, 0.30 * s, 0.24 * s, 0.06 * s)
            rgba(ctx, WHITE if (i + j) % 2 else YEL, 1); ctx.fill_preserve(); ctx.set_line_width(0.02 * s); rgba(ctx, LINE, 1); ctx.stroke()
    # tiroir qui jaillit (vers le bas)
    dy = 0.36 * s * ease(k)
    rrect(ctx, x - 1.05 * s, y + 0.55 * s + dy - 0.05 * s, 2.1 * s, 0.42 * s, 0.08 * s); rgba(ctx, (0.96, 0.80, 0.30), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.22 * s, y + 0.70 * s + dy, 0.44 * s, 0.08 * s, 0.04 * s); rgba(ctx, LINE, 1); ctx.fill()
    if k > 0:
        rr = _rnd.Random(11)
        for i in range(9):
            ph = clamp((T * 0.9 + rr.random()) % 1.0) if k >= 1 else clamp(k * 1.4 - i * 0.05)
            ang = rr.uniform(-2.6, -0.5); v = rr.uniform(1.4, 2.6) * s
            bx = x + math.cos(ang) * v * ph; by = y + 0.5 * s + math.sin(ang) * v * ph + 0.9 * s * ph * ph
            draw_emoji(ctx, "money" if i % 2 else "cash", bx, by, 0.45 * s, clamp(k * 3) * (1 - ph ** 3))

def big_counter(ctx, x, y, val, size, col, suffix="%", prefix="+"):
    poster_text(ctx, f"{prefix}{int(round(val))}{suffix}", x, y, size, col, W * 0.86)

def wall_clock(ctx, x, y, r, T, speed=1.0):
    circle(ctx, x, y, r * 1.10, LINE, 1); circle(ctx, x, y, r * 1.02, CORAL, 1); circle(ctx, x, y, r * 0.86, WHITE, 1)
    for i in range(12):
        an = i * math.pi / 6
        circle(ctx, x + 0.72 * r * math.cos(an), y + 0.72 * r * math.sin(an), (0.06 if i % 3 == 0 else 0.035) * r, LINE, 1)
    for L, wd, sp in ((0.62, 0.07, 1.0), (0.45, 0.10, 1 / 12)):
        an = -math.pi / 2 + T * speed * sp * 2 * math.pi
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + L * r * math.cos(an), y + L * r * math.sin(an))
        ctx.set_line_width(wd * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, 0.08 * r, CORAL, 1)
    for sgn in (-1, 1):   # sonnette « dring » sur le dessus
        circle(ctx, x + sgn * 0.62 * r, y - 0.95 * r, 0.22 * r, LINE, 1); circle(ctx, x + sgn * 0.62 * r, y - 0.95 * r, 0.17 * r, GOLD, 1)
    motion_lines(ctx, x, y, r * 1.25, T, 0.8, WHITE, 8)

def lcd(ctx, x, y, w, secs, col, a=1.0):
    """Chrono numérique « M:SS » (grand)."""
    h = w * 0.42
    rrect(ctx, x - w / 2 - 10 * U, y - h / 2 - 10 * U, w + 20 * U, h + 20 * U, h * 0.25); rgba(ctx, LINE, a); ctx.fill()
    rrect(ctx, x - w / 2, y - h / 2, w, h, h * 0.22); rgba(ctx, (0.08, 0.10, 0.18), a); ctx.fill()
    m, s_ = int(secs // 60), int(secs % 60)
    glow(ctx, x, y, w * 0.55, col, 0.25 * a)
    text(ctx, f"{m}:{s_:02d}", x, y + h * 0.04, h * 0.78, col, a)

def gauge(ctx, x, y, r, k, T):
    """Manomètre (demi-cercle vert → jaune → rouge) ; k = niveau (0 → 1), l'aiguille tremble dans le rouge."""
    ctx.new_path(); ctx.arc(x, y, r * 1.12, math.pi, 2 * math.pi); ctx.close_path(); rgba(ctx, LINE, 1); ctx.fill()
    ctx.new_path(); ctx.arc(x, y, r * 1.02, math.pi, 2 * math.pi); ctx.close_path(); rgba(ctx, WHITE, 1); ctx.fill()
    for i, col in enumerate((GREEN, YEL, ORANGE, CORAL)):
        a0 = math.pi + i * math.pi / 4; a1 = a0 + math.pi / 4
        ctx.new_path(); ctx.arc(x, y, r * 0.88, a0, a1); ctx.set_line_width(r * 0.22); ctx.set_line_cap(cairo.LINE_CAP_BUTT); rgba(ctx, col, 1); ctx.stroke()
    an = math.pi + math.pi * clamp(k) * 0.96 + (0.06 * math.sin(T * 47) if k > 0.75 else 0.0)
    ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + 0.80 * r * math.cos(an), y + 0.80 * r * math.sin(an))
    ctx.set_line_width(0.09 * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, 0.13 * r, LINE, 1); circle(ctx, x, y, 0.08 * r, CORAL, 1)

def burst(ctx, x, y, r, T, col=YEL, col2=CORAL):
    star_path(ctx, x, y, r * (1.0 + 0.03 * math.sin(T * 20)), n=14, inner=0.72, rot=T * 0.4); rgba(ctx, col2, 1); ctx.fill()
    star_path(ctx, x, y, r * 0.86, n=14, inner=0.72, rot=T * 0.4 + 0.1); rgba(ctx, col, 1); ctx.fill()

def cushion(ctx, x, y, s, T, swell=0.0, mood="happy", ph=0.0):
    """Coussinet vasculaire (« hemorrhoid » normal) : petit coussin rose aux grands yeux, veines rouges et bleues. swell : 0 → 1 (gonfle, rougit)."""
    sc_ = 1 + 0.55 * swell + 0.04 * math.sin(T * 5 + ph) * (1 + 2 * swell)
    s2 = s * sc_; c0, c1 = mix(CUSH, REDP, swell * 0.8), mix(CUSH_D, REDP_D, swell * 0.8)
    ctx.new_path(); ell(ctx, x, y, 1.0 * s2, 0.80 * s2)
    g = cairo.RadialGradient(x - 0.3 * s2, y - 0.3 * s2, 0.1 * s2, x, y, 1.05 * s2)
    g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.45)); g.add_color_stop_rgb(0.6, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for col, pts in ((VEIN_R, ((-0.85, 0.15), (-0.55, 0.30), (-0.45, 0.55))), (VEIN_B, ((0.85, 0.05), (0.60, 0.32), (0.62, 0.58))),
                     (VEIN_R, ((0.25, -0.75), (0.40, -0.55), (0.62, -0.50)))):
        ctx.new_path(); ctx.move_to(x + pts[0][0] * s2, y + pts[0][1] * s2)
        ctx.curve_to(x + pts[1][0] * s2, y + pts[1][1] * s2, x + pts[1][0] * s2, y + pts[1][1] * s2, x + pts[2][0] * s2, y + pts[2][1] * s2)
        ctx.set_line_width(0.06 * s2); rgba(ctx, col, 0.85); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.45 * s2, y - 0.42 * s2, 0.22 * s2, 0.10 * s2, -0.5); rgba(ctx, WHITE, 0.5); ctx.fill()
    m = "shock" if mood == "shock" else ("joy" if mood == "joy" else "open")
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.33 * s2, y - 0.05 * s2, 0.85 * s2, m, T + ph, (0, 0), 0.0, c0)
        ctx.new_path(); ell(ctx, x + sgn * 0.60 * s2, y + 0.28 * s2, 0.12 * s2, 0.07 * s2); rgba(ctx, (1.0, 0.30, 0.45), 0.7); ctx.fill()
    my = y + 0.33 * s2
    if mood == "shock":
        ctx.new_path(); ell(ctx, x, my, 0.10 * s2, 0.13 * s2); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.07 * s2, 0.11 * s2, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(0.04 * s2); rgba(ctx, LINE, 1); ctx.stroke()

def magnifier(ctx, x, y, r, T, draw_inside, z=1.8):
    """Loupe : le décor est redessiné agrandi (z) dans la lentille ; draw_inside(ctx) dessine le décor."""
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    ctx.translate(x, y); ctx.scale(z, z); ctx.translate(-x, -y); draw_inside(ctx); ctx.restore()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); rgba(ctx, (0.70, 0.90, 1.0), 0.12); ctx.fill()
    ctx.new_path(); ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.45, 3.4, 4.4); ctx.set_line_width(r * 0.07); rgba(ctx, WHITE, 0.6); ctx.stroke()
    an = 0.8
    ctx.new_path(); ctx.move_to(x + r * 1.05 * math.cos(an), y + r * 1.05 * math.sin(an)); ctx.line_to(x + r * 1.85 * math.cos(an), y + r * 1.85 * math.sin(an))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(r * 0.30); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(r * 0.20); rgba(ctx, PH, 1); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, r * 1.04, 0, 2 * math.pi); ctx.set_line_width(r * 0.16); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(r * 0.10); rgba(ctx, GOLD, 1); ctx.stroke()

def door(ctx, x, y0, w, h, T):
    """Porte de salle de bains fermée, panneau « NO PHONES » 📵 (y0 = haut de la porte)."""
    rrect(ctx, x - w / 2 - 22 * U, y0 - 22 * U, w + 44 * U, h + 22 * U, 14 * U); rgba(ctx, (0.96, 0.96, 1.0), 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.rectangle(x - w / 2, y0, w, h)
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0); g.add_color_stop_rgb(0, 0.30, 0.78, 0.92); g.add_color_stop_rgb(1, 0.10, 0.50, 0.78)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for (py, ph_) in ((0.08, 0.30), (0.55, 0.38)):
        rrect(ctx, x - w * 0.36, y0 + h * py, w * 0.72, h * ph_, 10 * U); ctx.set_line_width(6 * U); rgba(ctx, (0.05, 0.30, 0.55), 0.6); ctx.stroke()
    circle(ctx, x + w * 0.36, y0 + h * 0.50, w * 0.055, LINE, 1); circle(ctx, x + w * 0.36, y0 + h * 0.50, w * 0.04, GOLD, 1)
    # panneau « NO PHONES » qui se balance
    sw = 0.06 * math.sin(T * 3.2)
    ctx.save(); ctx.translate(x, y0 + h * 0.14); ctx.rotate(sw)
    ctx.new_path(); ctx.move_to(-w * 0.22, h * 0.06); ctx.line_to(0, -h * 0.03); ctx.line_to(w * 0.22, h * 0.06); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, -w * 0.40, h * 0.05, w * 0.80, h * 0.24, 18 * U); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, CORAL, 1); ctx.stroke()
    draw_emoji(ctx, "nophone", 0, h * 0.135, h * 0.105)
    text(ctx, "NO PHONES", 0, h * 0.235, w * 0.115, CORAL, 1)
    ctx.restore()

def phone_buddy(ctx, x, y, s, T, wave=True):
    """Le téléphone en petit personnage (grands yeux), assis dehors sur un tabouret, qui fait coucou."""
    # tabouret
    rrect(ctx, x - 0.85 * s, y + 1.05 * s, 1.7 * s, 0.22 * s, 0.1 * s); rgba(ctx, (0.98, 0.62, 0.20), 1); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in (-1, 1):
        ctx.new_path(); ctx.move_to(x + sgn * 0.60 * s, y + 1.25 * s); ctx.line_to(x + sgn * 0.75 * s, y + 2.20 * s); ctx.set_line_width(0.14 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        ctx.set_line_width(0.09 * s); rgba(ctx, (0.86, 0.46, 0.12), 1); ctx.stroke()
    # bras qui fait coucou
    if wave:
        wv = 0.35 * math.sin(T * 9)
        hd = (x + 1.05 * s + 0.25 * s * math.cos(wv), y - 0.55 * s - 0.25 * s * math.sin(wv))
        limb(ctx, [(x + 0.45 * s, y + 0.05 * s), (x + 0.95 * s, y - 0.05 * s), hd], 0.13 * s, PH_D)
        circle(ctx, hd[0], hd[1], 0.15 * s, LINE, 1); circle(ctx, hd[0], hd[1], 0.12 * s, WHITE, 1)
    limb(ctx, [(x - 0.45 * s, y + 0.05 * s), (x - 0.90 * s, y + 0.45 * s), (x - 0.62 * s, y + 0.95 * s)], 0.13 * s, PH_D)
    phone_body(ctx, x, y, 0.95 * s, T, front=True, content=lambda c, a, b, w_, h_: buddy_face(c, a, b, w_, h_, T))

def buddy_face(ctx, x0, y0, w, h, T):
    g = cairo.LinearGradient(0, y0, 0, y0 + h); g.add_color_stop_rgb(0, 0.55, 0.95, 1.0); g.add_color_stop_rgb(1, 0.20, 0.60, 0.98)
    ctx.set_source(g); ctx.rectangle(x0, y0, w, h); ctx.fill()
    x, y = x0 + w / 2, y0 + h * 0.42
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.24 * w, y, 0.62 * w, "open", T + 0.7, (0, 0), 0.0, (0.40, 0.80, 1.0))
        ctx.new_path(); ell(ctx, x + sgn * 0.36 * w, y + 0.22 * w, 0.08 * w, 0.05 * w); rgba(ctx, (1.0, 0.40, 0.55), 0.8); ctx.fill()
    ctx.new_path(); ctx.arc(x, y + 0.20 * w, 0.10 * w, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.03 * w); rgba(ctx, LINE, 1); ctx.stroke()

# ---------------------------------------------------------------- plans (une image nouvelle toutes les ~1 s)
_TAG = [False]
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

def open_scene(ctx, T, look_cam=False):
    bath(ctx, T, "sky", H * 0.745, 0.46, 0.36, rays=True, tp=(W * 0.86, H * 0.47))
    scroller(ctx, W * 0.46, H * 0.355, W * 0.175, T, "focus", look_cam=look_cam)

def sh_open(ctx, T, lt, k):        # image 1 : il fait défiler son téléphone, assis aux toilettes (cœurs qui s'envolent)
    open_scene(ctx, T)

def sh_pov(ctx, T, lt, k):         # « watching THIS on the toilet? » : TOI, pantalon aux chevilles ; ton écran montre… cette vidéo
    pbg(ctx, T, "lav", 0.46, 0.40, rays=True)
    floor(ctx, H * 0.30, T, (0.98, 0.98, 1.0), (0.78, 0.84, 0.98))
    # pantalon tombé sur les chevilles + baskets (au loin)
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, W * 0.46 + sgn * W * 0.30, H * 0.555, W * 0.11, H * 0.028); rgba(ctx, (0.95, 0.30, 0.25), 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, W * 0.46, H * 0.535, W * 0.40, H * 0.045); rgba(ctx, PANTS, 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(5):
        ctx.new_path(); ctx.arc(W * (0.16 + i * 0.15), H * 0.535, W * 0.06, 3.5, 5.9); ctx.set_line_width(5 * U); rgba(ctx, PANTS_D, 1); ctx.stroke()
    # tes cuisses (nues !) et tes genoux, vus d'en haut
    for sgn in (-1, 1):
        kx = W * 0.46 + sgn * W * 0.25
        ctx.new_path(); ctx.move_to(kx - W * 0.17, H * 1.02); ctx.line_to(kx - W * 0.15, H * 0.70)
        ctx.curve_to(kx - W * 0.15, H * 0.60, kx + W * 0.15, H * 0.60, kx + W * 0.15, H * 0.70); ctx.line_to(kx + W * 0.17, H * 1.02); ctx.close_path()
        g = cairo.LinearGradient(kx - W * 0.17, 0, kx + W * 0.17, 0); g.add_color_stop_rgb(0, *SKIN3_D); g.add_color_stop_rgb(0.45, *mix(SKIN3, WHITE, 0.2)); g.add_color_stop_rgb(1, *SKIN3_D)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.arc(kx, H * 0.665, W * 0.05, 3.6, 5.8); ctx.set_line_width(5 * U); rgba(ctx, SKIN3_D, 1); ctx.stroke()
    # tes bras (manches bleues) qui tiennent le téléphone
    px, py, pw = W * 0.46, H * 0.445, W * 0.36
    for sgn in (-1, 1):
        limb(ctx, [(W * 0.46 + sgn * W * 0.55, H * 0.95), (W * 0.46 + sgn * W * 0.38, H * 0.70), (px + sgn * pw * 0.50, py + pw * 0.55)], W * 0.10, SHIRT3)
    def mini(c, x0, y0, w_, h_):
        z = h_ / H; c.save(); c.translate(x0 + w_ / 2 - W * z / 2, y0); c.scale(z, z); open_scene(c, T); c.restore()
        for i, em in enumerate(("heart", "speech", "thumbs")):   # icônes de l'appli à droite
            draw_emoji(c, em, x0 + w_ * 0.87, y0 + h_ * (0.52 + i * 0.11), w_ * 0.13)
        c.rectangle(x0, y0 + h_ - 10 * U, w_ * clamp(0.1 + T / 3.0), 10 * U); rgba(c, CORAL, 1); c.fill()
    phone_body(ctx, px, py, pw, T, front=True, content=mini, rot=0.03 * math.sin(T * 2))
    for sgn in (-1, 1):
        grip(ctx, px + sgn * pw * 0.50, py + pw * 0.55, W * 0.045, SKIN3, sgn)

def toilet_peach(ctx, T, x, ty, ts, ps, mood, sink=0.0, red=0.0, arms=None, sweat=0.0, sq=0.0):
    """La pêche assise sur la lunette (ty = rebord) ; sink = enfoncement dans le trou (0 → 1), le bord avant la cache."""
    toilet(ctx, x, ty, ts, T, None, (0, 0), True)
    py = ty - 0.80 * ps + sink * 1.05 * ps
    ctx.save()
    ctx.new_path(); ctx.rectangle(0, 0, W, ty + 0.02 * ts); ell(ctx, x, ty + 0.02 * ts, 0.76 * ts, 0.25 * ts); ctx.clip()
    peach(ctx, x, py, ps, T, mood, red, sq, arms, sweat=sweat)
    ctx.restore()
    if sink > 0.05: motion_lines(ctx, x, py - 0.2 * ps, 1.4 * ps, T, 0.7 * clamp(sink * 3), WHITE, 8)

def sh_peach(ctx, T, lt, k):       # « your butt » : la pêche (= tes fesses) sur la lunette, son téléphone à la main, elle transpire
    bath(ctx, T, "peach", H * 0.70, 0.46, 0.44, rays=True)
    toilet_peach(ctx, T, W * 0.46, H * 0.535, W * 0.34, W * 0.23, "worry", arms="phone", sweat=1.0)

def sh_pay(ctx, T, lt, k):         # « is paying for it » : ka-ching ! la caisse s'ouvre, les billets s'envolent ; la pêche pleure
    pbg(ctx, T, "lime", 0.46, 0.45, rays=True)
    register(ctx, W * 0.66, H * 0.44, W * 0.24, T, clamp(lt / 0.25))
    peach(ctx, W * 0.25, H * 0.53, W * 0.17, T, "cry", 0.0, 0.0, "cash")
    draw_emoji(ctx, "cash", W * 0.25, H * 0.59, W * 0.10)

def sh_stat(ctx, T, lt, k):        # « toilet scrollers were 46 % more likely… » : le compteur grimpe jusqu'à +46 %
    pbg(ctx, T, "pink", 0.46, 0.44, rays=True)
    kk = prog(T, B0 + 0.2, WT("percent", 0, end=True))
    glow(ctx, W * 0.46, H * 0.43, W * 0.45, YEL, 0.45)
    big_counter(ctx, W * 0.46, H * 0.43, 46 * kk, 330 * U * (1 + 0.06 * math.sin(T * 9) * (1 - kk)), YEL)
    if T >= B1: pill(ctx, "MORE LIKELY", W * 0.46, H * 0.555, WHITE, 64, pk(T, B1), emoji="chart")
    draw_emoji(ctx, "phone", W * 0.20, H * 0.61, W * 0.14); draw_emoji(ctx, "toilet", W * 0.72, H * 0.61, W * 0.15)
    _TAG[0] = "Study: PLOS ONE (2025), 125 adults"

def sh_alarm(ctx, T, lt, k):       # « …to have hemorrhoids » : alarme ! la pêche paniquée, gyrophares
    flash = int(T * 6) % 2
    pbg(ctx, T, "coral" if flash else "peach", 0.46, 0.45, rays=True)
    for sgn in (-1, 1): draw_emoji(ctx, "siren", W * 0.46 + sgn * W * 0.33, H * 0.33, W * 0.17 * (1 + 0.08 * flash))
    peach(ctx, W * 0.46, H * 0.47, W * 0.27, T, "shock", 0.35, 0.0, "up", sweat=1.0)
    _TAG[0] = "Association, not proof"

def sh_why(ctx, T, lt, k):         # « here's why » : la loupe passe sur l'homme qui scrolle
    def scene(c):
        bath(c, T, "mint", H * 0.745, 0.46, 0.36, rays=False)
        scroller(c, W * 0.46, H * 0.37, W * 0.15, T, "focus", icons=False)
    scene(ctx)
    mx = W * (0.40 + 0.12 * math.sin(lt * 2.2)); my = H * 0.42
    magnifier(ctx, mx, my, W * 0.24, T, scene, 1.7)

def guy_close(ctx, x, y, s, T, hypno=False, expr="flat"):
    sk = SKIN3
    kid(ctx, x, y, s, T, expr, "phone", who=3)
    if hypno: spiral_eyes(ctx, x, y, s, T)
    glow(ctx, x, y + 0.40 * s, 1.3 * s, CYAN, 0.28)
    px, py = x, y + 2.15 * s
    phone_body(ctx, px, py, 1.05 * s, T, front=False, rot=0.04 * math.sin(T * 2))
    for sgn in (-1, 1): grip(ctx, px + sgn * 0.52 * s, HANDS[sgn][1] + 0.2 * s, 0.20 * s, sk, sgn)

def sh_hypno(ctx, T, lt, k):       # « your phone keeps you sitting » : yeux hypnotisés (spirales)
    pbg(ctx, T, "lav", 0.46, 0.40, rays=True)
    for i in range(3):
        r = (W * 0.25 * (i + (T * 1.2) % 1.0))
        ctx.new_path(); ctx.arc(W * 0.46, H * 0.36, r, 0, 2 * math.pi); ctx.set_line_width(26 * U); rgba(ctx, WHITE, 0.10); ctx.stroke()
    guy_close(ctx, W * 0.46, H * 0.36, W * 0.20, T, hypno=True)
    for sgn in (-1, 1): draw_emoji(ctx, "cyclone", W * 0.46 + sgn * W * 0.36, H * 0.30 + 0.02 * H * math.sin(T * 4 + sgn), W * 0.12)

def sh_clock(ctx, T, lt, k):       # « …sitting » : il ne bouge pas, l'horloge s'emballe
    bath(ctx, T, "sun", H * 0.745, 0.30, 0.32, rays=True)
    wall_clock(ctx, W * 0.75, H * 0.335, W * 0.13, T, 3.0)
    scroller(ctx, W * 0.36, H * 0.39, W * 0.145, T, "focus")

def sh_compare(ctx, T, lt, k):     # « phone users were 5× more likely to stay past 5 minutes »
    bath(ctx, T, "cyan", H * 0.76, 0.46, 0.40, rays=True)
    x1, x2, y_, s_ = W * 0.235, W * 0.685, H * 0.415, W * 0.115
    guy_sit(ctx, x1, y_, s_, T, "happy", "knees", who=4)
    scroller(ctx, x2, y_, s_, T, "focus", icons=False)
    pill(ctx, "NO PHONE", x1, H * 0.285, GREEN, 46, pk(T, C2), emoji="check")
    pill(ctx, "PHONE", x2, H * 0.285, YEL, 46, pk(T, C2 + 0.15), emoji="phone")
    if T >= C2b:
        kk = pk(T, C2b, 0.25)
        glow(ctx, x2, y_ + 3.0 * s_, W * 0.22 * kk, CORAL, 0.55)
        poster_text(ctx, "5×", x2, y_ + 3.0 * s_, 250 * U * (0.6 + 0.4 * kk + 0.06 * math.sin(math.pi * kk)), CORAL)
        for i, em in enumerate(("hourglass", "clock", "stopwatch")):
            draw_emoji(ctx, em, x2 + W * (0.12 * (i - 1)), y_ + 4.3 * s_ + 0.01 * H * math.sin(T * 5 + i), W * 0.07, kk)

def sh_timer(ctx, T, lt, k):       # « …past five minutes » : le chrono passe 5:00, vire au rouge, puis s'emballe
    pbg(ctx, T, "sky", 0.46, 0.45, rays=True)
    t5 = WT("five", 1)
    secs = 296 + (T - C3) * 9 if T < t5 else 300 + (T - t5) * 260
    red = T >= t5
    if red: sparkles(ctx, W * 0.46, H * 0.335, W * 0.40, H * 0.075, T, 6, 0.9, 80)
    lcd(ctx, W * 0.46, H * 0.335, W * 0.62, secs, CORAL if red else GREEN)
    if red:
        draw_emoji(ctx, "warning", W * 0.82, H * 0.27, W * 0.11)
    scroller(ctx, W * 0.46, H * 0.50, W * 0.10, T, "focus" if not red else "flat", icons=False)
    if red:   # jambes engourdies : zzz
        for i in range(3):
            ph = (T * 0.9 + i / 3) % 1
            text(ctx, "z", W * (0.62 + 0.06 * ph + 0.02 * i), H * (0.69 - 0.08 * ph), (40 + 30 * i) * U, WHITE, 1 - ph)

def sh_sink(ctx, T, lt, k):        # « your bottom sinks into that hole » : la pêche s'enfonce dans la lunette
    bath(ctx, T, "lav", H * 0.735, 0.46, 0.42, rays=True)
    snk = prog(T, WT("sinks") - 0.1, WT("hole", end=True))
    toilet_peach(ctx, T, W * 0.46, H * 0.565, W * 0.37, W * 0.245, "shock" if snk > 0.15 else "worry", sink=0.55 * snk, sq=0.15 * snk, sweat=1.0, arms="up")
    if snk > 0.3:
        for sgn in (-1, 1): draw_emoji(ctx, "down", W * 0.46 + sgn * W * 0.38, H * (0.47 + 0.03 * math.sin(T * 8)), W * 0.10, clamp((snk - 0.3) * 4))

def sh_pressure(ctx, T, lt, k):    # « pressure builds down there » : le manomètre grimpe dans le rouge, la pêche rougit, fume
    bath(ctx, T, "coral", H * 0.735, 0.46, 0.40, rays=True)
    kk = prog(T, D2, WT("there", 0, end=True))
    toilet_peach(ctx, T, W * 0.40, H * 0.62, W * 0.30, W * 0.19, "strain", sink=0.40, red=kk, sweat=1.0)
    for sgn in (-1, 1):   # vapeur
        for i in range(3):
            ph = (T * 1.4 + i / 3) % 1
            circle(ctx, W * 0.40 + sgn * W * (0.20 + 0.12 * ph), H * (0.53 - 0.07 * ph), W * (0.025 + 0.04 * ph), WHITE, 0.8 * (1 - ph) * kk)
    gauge(ctx, W * 0.77, H * 0.318, W * 0.15, 0.15 + 0.85 * kk, T)

def sh_twist(ctx, T, lt, k):       # « plot twist » : explosion BD, il est sous le choc
    pbg(ctx, T, "sun", 0.46, 0.45, rays=True)
    burst(ctx, W * 0.46, H * 0.43, W * 0.50, T)
    kid(ctx, W * 0.46, H * 0.43, W * 0.17, T, "shock", "up", who=3, shake=1.0)

CROWD = [(0.20, 0.34, 1, "happy"), (0.46, 0.33, 3, "smile"), (0.72, 0.34, 2, "joy"),
         (0.33, 0.53, 4, "smile"), (0.59, 0.53, 1, "happy"), (0.07, 0.55, 2, "smile"), (0.85, 0.55, 3, "happy")]
def sh_crowd(ctx, T, lt, k):       # « everyone has hemorrhoids » : tout le monde, ✅ ✅ ✅
    pbg(ctx, T, "mint", 0.46, 0.45, rays=True)
    for i, (fx, fy, who, ex) in enumerate(CROWD):
        sk, skd, hr, sh, shd, st = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
                                    3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "short"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short")}[who]
        s_ = W * 0.085
        torso(ctx, W * fx, H * fy, s_, sh, shd)
        head(ctx, W * fx, H * fy, s_, T + i * 0.7, ex, (0, 0), 0.0, hr, sk, skd, st)
        kk = pk(T, E1 + 0.12 * i, 0.22)
        if kk > 0: draw_emoji(ctx, "check", W * fx + s_ * 0.9, H * fy - s_ * 0.9, s_ * 0.9 * (0.5 + 0.5 * kk + 0.2 * math.sin(math.pi * kk)), kk)

def cushions_inside(c, T, swell=0.0, mood="happy"):
    pbg(c, T, "pink", 0.46, 0.42, rays=False)
    for i, (dx, dy) in enumerate(((-0.10, 0.035), (0.10, 0.035), (0.0, -0.045))):
        cushion(c, W * (0.46 + dx), H * (0.43 + dy), W * 0.085, T, swell, mood, ph=i * 1.3)

def sh_cushions(ctx, T, lt, k):    # « tiny cushions of blood vessels » : sous la loupe, trois petits coussins mignons
    pbg(ctx, T, "lav", 0.46, 0.44, rays=True)
    magnifier(ctx, W * 0.46, H * 0.43, W * 0.33, T, lambda c: cushions_inside(c, T), 1.55)
    _TAG[0] = "Simplified illustration"

def sh_swell(ctx, T, lt, k):       # « sit too long, and they swell » : ils gonflent comme des ballons
    pbg(ctx, T, "coral", 0.46, 0.44, rays=True)
    sw = prog(T, E4 + 0.3, WT("swell", end=True) + 0.2)
    magnifier(ctx, W * 0.46, H * 0.43, W * 0.33, T, lambda c: cushions_inside(c, T, sw, "shock" if sw > 0.3 else "happy"), 1.55)
    if sw > 0.5:
        for sgn in (-1, 1): draw_emoji(ctx, "balloon", W * 0.46 + sgn * W * 0.40, H * (0.30 + 0.02 * math.sin(T * 5 + sgn)), W * 0.11, clamp((sw - 0.5) * 4))
    _TAG[0] = "Simplified illustration"

def sh_door(ctx, T, lt, k):        # « leave your phone outside » : porte fermée « NO PHONES », le téléphone attend dehors et fait coucou
    pbg(ctx, T, "mint", 0.40, 0.40, rays=True)
    floor(ctx, H * 0.665, T)
    door(ctx, W * 0.36, H * 0.255, W * 0.44, H * 0.41, T)
    phone_buddy(ctx, W * 0.78, H * 0.49, W * 0.11, T)
    draw_emoji(ctx, "wave", W * 0.80, H * 0.335, W * 0.09)

def sh_thanks(ctx, T, lt, k):      # « your butt will thank you » : la pêche ravie, cœurs
    bath(ctx, T, "pink", H * 0.70, 0.46, 0.44, rays=True)
    toilet_peach(ctx, T, W * 0.46, H * 0.56, W * 0.34, W * 0.23, "joy", arms="up")
    for i in range(5):
        ph = (T * 0.7 + i / 5) % 1
        heart_path(ctx, W * (0.18 + 0.15 * i), H * (0.52 - 0.22 * ph), W * 0.035 * (0.6 + ph)); rgba(ctx, CORAL if i % 2 else PINK, 1 - ph); ctx.fill()
    kk = pk(T, F1 + 0.15, 0.25)
    if kk > 0:   # bulle « THANK YOU! »
        bx, by = W * 0.68, H * 0.315
        rrect(ctx, bx - W * 0.20, by - H * 0.035, W * 0.40, H * 0.07, H * 0.03); rgba(ctx, WHITE, kk); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, kk); ctx.stroke()
        text(ctx, "THANK YOU!", bx - W * 0.03, by, 52 * U, CORAL, kk); draw_emoji(ctx, "pray", bx + W * 0.145, by, W * 0.06, kk)

def sh_final(ctx, T, lt, k):       # « be honest: are you on the toilet right now? » : retour à l'image 1, il nous regarde, pris sur le fait
    bath(ctx, T, "sky", H * 0.745, 0.46, 0.40, rays=True, tp=(W * 0.86, H * 0.50))
    scroller(ctx, W * 0.46, H * 0.47, W * 0.15, T, "focus", icons=True, look_cam=True)
    draw_emoji(ctx, "eyes", W * 0.17, H * 0.50, W * 0.11)

A1 = WT("toilet", 0) - 0.05
A2 = WT("your", 0) - 0.05
A3 = WT("paying") - 0.05
B0 = WT("toilet", 1) - 0.05
B05 = WT("fortysix") - 0.05
B1 = WT("more", 0) - 0.05
B2 = WT("hemorrhoids", 0) - 0.05
B3 = WT("here's") - 0.05
C0 = WT("your", 1) - 0.05
C1 = WT("sitting") - 0.05
C2 = WT("phone", 1) - 0.05
C2b = WT("five", 0) - 0.05
C3 = WT("stay") - 0.05
D0 = WT("and", 0) - 0.05
D1 = WT("into") - 0.05
D2 = WT("pressure") - 0.05
E0 = WT("plot") - 0.05
E1 = WT("everyone") - 0.05
E2 = WT("tiny") - 0.05
E3 = WT("blood") - 0.05
E4 = WT("sit") - 0.05
E5 = WT("and", 1) - 0.05
F0 = WT("leave") - 0.05
F1 = WT("your", 4) - 0.05
F2 = WT("be") - 0.05
F3 = WT("are") - 0.05

SHOTS = [
    (0.0, sh_open),                                                  # image 1 : il scrolle aux toilettes
    (A1,  sh_pov),                                                   # « …this on the toilet? » : TOI, ton écran montre cette vidéo
    (A2,  sh_peach),                                                 # « your butt »
    (A3,  sh_pay),                                                   # « is paying for it » : ka-ching
    (B0,  sh_stat),                                                  # « toilet scrollers were… »
    (B05, _zoomed(sh_stat, (1.10, 1.16), 0.46, 0.43, off=1.0)),      # « forty-six percent »
    (B1,  _zoomed(sh_stat, (1.00, 0.96), 0.46, 0.46, off=2.1)),      # « more likely »
    (B2,  sh_alarm),                                                 # « …to have hemorrhoids »
    (B3,  sh_why),                                                   # « here's why »
    (C0,  sh_hypno),                                                 # « your phone keeps you… »
    (C1,  sh_clock),                                                 # « …sitting »
    (C2,  sh_compare),                                               # « phone users were… »
    (WT("more", 1) - 0.05, _zoomed(sh_compare, (1.14, 1.20), 0.68, 0.46, off=1.5)),
    (C3,  sh_timer),                                                 # « …stay past five minutes »
    (WT("minutes") - 0.05, _zoomed(sh_timer, (1.12, 1.18), 0.46, 0.38, off=0.9)),
    (D0,  sh_sink),                                                  # « and your bottom sinks… »
    (D1,  _zoomed(sh_sink, (1.18, 1.26), 0.46, 0.52, off=1.0)),      # « …into that hole »
    (D2,  sh_pressure),                                              # « pressure builds… »
    (WT("down") - 0.05, _zoomed(sh_pressure, (1.12, 1.18), 0.66, 0.48, off=0.7)),
    (E0,  sh_twist),                                                 # « plot twist »
    (E1,  sh_crowd),                                                 # « everyone has hemorrhoids »
    (WT("has") - 0.05, _zoomed(sh_crowd, (1.12, 1.18), 0.46, 0.44, off=0.35)),
    (E2,  sh_cushions),                                              # « tiny cushions… »
    (E3,  _zoomed(sh_cushions, (1.22, 1.30), 0.46, 0.43, off=0.9)),  # « …of blood vessels »
    (E4,  sh_swell),                                                 # « sit too long… »
    (E5,  _zoomed(sh_swell, (1.18, 1.28), 0.46, 0.43, off=1.0)),     # « …and they swell »
    (F0,  sh_door),                                                  # « leave your phone outside »
    (F1,  sh_thanks),                                                # « your butt will thank you »
    (F2,  sh_final),                                                 # « be honest… » : retour à l'image 1
    (F3,  _zoomed(sh_final, (1.10, 1.16), 0.46, 0.44, off=1.1)),     # « …are you on the toilet right now? »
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
    title(ctx, "TOILET SCROLLING", Y1, 190, CYAN, show(-1, A2), "phone")     # image 1 : ≤ 3 mots, lisible sans le son
    title(ctx, "RIGHT NOW?", Y2, 165, WHITE, show(A1, A2), "eyes")
    title(ctx, "YOUR BUTT", Y1, 230, PINK, show(A2, B0), "peach")
    title(ctx, "IS PAYING", Y2, 190, YEL, show(A3, B0), "money")
    title(ctx, "TOILET SCROLLERS", Y1, 180, CYAN, show(B0, B2), "phone")
    title(ctx, "+46%", Y1, 250, YEL, show(B2, B3))
    title(ctx, "HEMORRHOIDS", Y2, 185, CORAL, show(B2, B3), "scream")
    title(ctx, "HERE'S WHY", Y1, 240, WHITE, show(B3, C0), "mag")
    title(ctx, "YOUR PHONE", Y1, 230, CYAN, show(C0, C2), "phone")
    title(ctx, "KEEPS YOU SITTING", Y2, 150, YEL, show(WT("keeps") - 0.05, C2))
    title(ctx, "PHONE USERS", Y1, 220, YEL, show(C2, C2b), "phone")
    title(ctx, "5× MORE LIKELY", Y1, 200, CORAL, show(C2b, C3))
    title(ctx, "PAST 5 MINUTES", Y1, 190, YEL, show(C3, D0), "stopwatch")
    title(ctx, "YOUR BOTTOM", Y1, 215, PINK, show(D0, D2), "peach")
    title(ctx, "SINKS IN", Y2, 185, CORAL, show(WT("sinks") - 0.05, D2), "down")
    title(ctx, "PRESSURE", Y1, 245, CORAL, show(D2, E0), "warning")
    title(ctx, "DOWN THERE", Y2, 165, WHITE, show(WT("down") - 0.05, E0), "down")
    title(ctx, "PLOT TWIST!", Y1, 245, YEL, show(E0, E1), "bang")
    title(ctx, "EVERYONE", Y1, 245, GREEN, show(E1, E2), "check")
    title(ctx, "HAS THEM", Y2, 190, WHITE, show(WT("has") - 0.05, E2), "flushed")
    title(ctx, "TINY CUSHIONS", Y1, 205, PINK, show(E2, E4))
    title(ctx, "OF BLOOD VESSELS", Y2, 140, CORAL, show(E3, E4))
    title(ctx, "SIT TOO LONG", Y1, 205, YEL, show(E4, F0), "clock")
    title(ctx, "THEY SWELL", Y2, 180, CORAL, show(E5, F0), "balloon")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "LEAVE THE PHONE", Y1, 190, WHITE, show(F0, 1e9), "nophone")
    title(ctx, "OUTSIDE", Y2, 200, GREEN, show(WT("outside") - 0.05, 1e9), "door")
    if T >= F2:
        pill(ctx, "BE HONEST", W * 0.46, H * 0.275, YEL, 54, pk(T, F2) * e, emoji="eyes")
    if T >= F3:
        pill(ctx, "ON THE TOILET RIGHT NOW?", W * 0.46, H * 0.335, WHITE, 46, pk(T, F3) * e, emoji="toilet")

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
SCENES = {sc: _mk(sc) for sc in ("hook", "stat", "time", "sag", "twist", "lesson")}
SHORT_SCENES = ["hook", "stat", "time", "sag", "twist", "lesson"]

def cover(ctx):
    """Affiche = titre = accroche : « TOILET SCROLLING » / « +46% HEMORRHOIDS 😳 » ; il scrolle aux toilettes, cœurs qui s'envolent.
    Essentiel entre 14 % et 86 % de H."""
    T = 0.45
    bath(ctx, T, "sky", H * 0.80, 0.46, 0.40, rays=True, tp=(W * 0.87, H * 0.50))
    scroller(ctx, W * 0.46, H * 0.385, W * 0.15, T, "focus")
    scrim(ctx, 0.33, 0.55)
    poster_text(ctx, "TOILET", W * 0.5, H * 0.165, 215 * U, YEL, W * 0.90)
    poster_text(ctx, "SCROLLING", W * 0.5, H * 0.243, 205 * U, WHITE, W * 0.90)
    ctx.rectangle(0, H * 0.635, W, H * 0.235); rgba(ctx, (0.10, 0.02, 0.06), 0.45); ctx.fill()
    poster_text(ctx, "+46%", W * 0.5, H * 0.680, 200 * U, CORAL, W * 0.88)
    size = 170 * U; font(ctx, size); tw = min(ctx.text_extents("HEMORRHOIDS").width, W * 0.74)
    poster_text(ctx, "HEMORRHOIDS", W * 0.5 - 80 * U, H * 0.755, size, WHITE, W * 0.74)
    draw_emoji(ctx, "flushed", W * 0.5 - 80 * U + tw / 2 + 95 * U, H * 0.755, 150 * U)
    pill(ctx, "ARE YOU ON IT NOW?", W * 0.5, H * 0.835, YEL, 54, 1.0, emoji="toilet")

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("pings", 0.02, 0.55)                 # image 1 : notifications
_f("scroll", 0.25, 0.45)                # le pouce qui fait défiler
_s("whoosh", A1 - 0.08, 0.6)            # POV
_s("whoosh", A2 - 0.08, 0.5)
_f("kaching", A3, 0.85)                 # « paying » : ka-ching !
_s("whoosh", B0 - 0.08, 0.5)
_s("hit", WT("fortysix") + 0.30, 0.9)   # +46 %
_f("pings", B2, 0.35)
_s("ding", B2 + 0.05, 0.7)              # alarme
_s("whoosh", B3 - 0.08, 0.6)            # loupe
_f("scroll", C0, 0.40)                  # hypnose
_f("clock", C1, 0.55)                   # l'horloge s'emballe
_s("whoosh", C2 - 0.08, 0.5)
_s("hit", C2b + 0.05, 0.9)              # 5×
_s("ding", WT("five", 1), 0.9)          # 5:00 dépassé
_f("sink", WT("sinks") - 0.05, 0.65)    # la pêche s'enfonce
_f("pressure", D2, 0.65)                # pression
_f("scratch", E0 - 0.02, 0.60)          # « plot twist »
for i in range(len(CROWD)): _s("tick", E1 + 0.12 * i + 0.05, 0.9)
_s("shimmer", E2, 0.9)                  # sous la loupe
_f("balloon", WT("swell") - 0.30, 0.80) # ils gonflent
_s("whoosh", F0 - 0.08, 0.5)
_s("shimmer", F1 + 0.10, 1.0)           # merci !
_s("whoosh", F2 - 0.08, 0.5)
_f("flush", WT("now", end=True) + 0.10, 0.75)   # chasse d'eau finale (comme si TU tirais la chasse)
