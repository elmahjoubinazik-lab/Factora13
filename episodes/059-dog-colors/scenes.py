exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, red_arrow, scrim (aucune image extérieure n'est chargée)
# Épisode 059 (Short seul, 9:16, ≈ 30 s) — « Dogs Can't See Red ». Demande de Nazik (2026-12-02) : « fais un Short qui nous
# fera gagner des vues ». Données Studio/API du 2026-12-02 : nos Shorts en DESSINS MAISON font 500–1 700 vues (chouette,
# oiseaux, wombat, survie), ceux en images d'IA 3–93 (TV, Ozempic, 10 000 pas, lézard, chat) → retour aux dessins maison.
# Demande vérifiée : 5 Shorts anglais « what colors can dogs see » entre 1,5 et 3,9 M de vues.
# Style (Nazik, 2026-12-01) : accroche dès la 1re seconde, chiot hyper mignon aux grands yeux, un plan nouveau ≤ ~2 s, gros
# titres colorés, un enseignement concret à la fin (« achetez des jouets bleus »).
# Faits (AKC, VCA, Neitz et al. 1989) : les chiens ont 2 types de cônes (nous 3) : ils voient le bleu et le jaune, mal le
# rouge et le vert (comme un daltonien rouge-vert) ; une balle rouge sur l'herbe verte se distingue mal ; le rouge et
# l'orange sont les couleurs de jouets les plus vendues (Stanley Coren, AKC) ; conseil AKC/Chewy : jouets bleus ou jaunes.
# « Vision du chien » = simulation (matrice de Machado et al. 2009, deutéranopie, + légère désaturation), signalée à l'écran.
# Voix : Jessica via Runway (eleven_v4) ; mots horodatés par whisper (build/words.json). Musique originale Runway.
import json as _json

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
SKY1, SKY2 = (0.22, 0.56, 1.0), (0.68, 0.90, 1.0)
GR1, GR2 = (0.40, 0.84, 0.28), (0.12, 0.52, 0.16)
RED, ORANGE, BLUE, YEL = (0.93, 0.07, 0.09), (1.0, 0.50, 0.04), (0.08, 0.40, 1.0), (1.0, 0.84, 0.08)
FUR, FUR_D, EAR, CREAM, LINE = (0.99, 0.73, 0.40), (0.86, 0.52, 0.22), (0.62, 0.34, 0.15), (1.0, 0.95, 0.86), (0.30, 0.16, 0.07)
BLUEL = (0.35, 0.70, 1.0)
IMG = os.path.join(RW, "img")

# ---------------------------------------------------------------- émojis + gros titres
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

def pill(ctx, s, x, y, col, size=46, a=1.0, fg=DARK):
    if a <= 0: return
    font(ctx, size * U); w_ = ctx.text_extents(s).width + 56 * U; h_ = size * 1.65 * U
    rrect(ctx, x - w_ / 2, y - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0, 0, 0), 0.35 * a); ctx.set_line_width(10 * U); ctx.stroke_preserve()
    rgba(ctx, col, 0.97 * a); ctx.fill()
    text(ctx, s, x, y, size * U, fg, a)

def tag(ctx, s, a=1.0):
    """Petite mention discrète (« Simulated dog vision », « Simplified diagram »), au-dessus des sous-titres."""
    if a <= 0: return
    font(ctx, 30 * U); w_ = ctx.text_extents(s).width + 40 * U
    x0, y0 = W * 0.055, H * 0.785
    rrect(ctx, x0, y0 - 24 * U, w_, 48 * U, 24 * U); rgba(ctx, (0.0, 0.0, 0.0), 0.55 * a); ctx.fill()
    text(ctx, s, x0 + 20 * U, y0, 30 * U, (0.94, 0.95, 1.0), 0.95 * a, align="l")

# ---------------------------------------------------------------- vision du chien (simulation)
import numpy as _np
_GLIN = ((_np.arange(256) / 255.0) ** 2.2).astype(_np.float32)
_MD = _np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]], _np.float32)
_LUM = _np.array([0.2126, 0.7152, 0.0722], _np.float32)
_DS = {}
def dogview(ctx, draw, clip=None):
    """draw(ctx2) dessiné puis filtré « vision du chien » (dichromatie simulée : 2 cônes, matrice de Machado 2009 pour un
    deutéranope + 18 % de désaturation), à demi-résolution (le chien voit aussi moins net que nous)."""
    w2, h2 = W // 2, H // 2
    if "s" not in _DS: _DS["s"] = cairo.ImageSurface(cairo.FORMAT_ARGB32, w2, h2)
    s2 = _DS["s"]; c2 = cairo.Context(s2); c2.set_source_rgb(0, 0, 0); c2.paint(); c2.scale(0.5, 0.5)
    draw(c2)
    s2.flush()
    a = _np.ndarray((h2, s2.get_stride() // 4, 4), _np.uint8, s2.get_data())[:, :w2]
    lin = _GLIN[a[..., 2::-1]]
    out = lin @ _MD.T
    out = out * 0.82 + (out @ _LUM)[..., None] * 0.18
    out = (_np.clip(out, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(_np.uint8)
    a[..., 0] = out[..., 2]; a[..., 1] = out[..., 1]; a[..., 2] = out[..., 0]
    s2.mark_dirty()
    ctx.save()
    if clip: ctx.rectangle(*clip); ctx.clip()
    ctx.scale(2, 2); ctx.set_source_surface(s2, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint()
    ctx.restore()

def slider(ctx, draw, xdiv, dog_right=True, labels=True, a_lab=1.0):
    """Avant/après : la même image, vue humaine d'un côté du trait, vue du chien de l'autre."""
    draw(ctx)
    dogview(ctx, draw, (xdiv, 0, W - xdiv, H) if dog_right else (0, 0, xdiv, H))
    ctx.new_path(); ctx.move_to(xdiv, 0); ctx.line_to(xdiv, H); ctx.set_line_width(14 * U); rgba(ctx, (0, 0, 0), 0.35); ctx.stroke()
    ctx.new_path(); ctx.move_to(xdiv, 0); ctx.line_to(xdiv, H); ctx.set_line_width(7 * U); rgba(ctx, WHITE, 1); ctx.stroke()
    ky = H * 0.56
    circle(ctx, xdiv, ky, 46 * U, (0, 0, 0), 0.30); circle(ctx, xdiv, ky, 40 * U, WHITE, 1)
    for sgn in (-1, 1):
        ctx.new_path(); ctx.move_to(xdiv + sgn * 26 * U, ky); ctx.line_to(xdiv + sgn * 8 * U, ky - 14 * U); ctx.line_to(xdiv + sgn * 8 * U, ky + 14 * U)
        ctx.close_path(); rgba(ctx, DARK, 1); ctx.fill()
    if labels and a_lab > 0:
        lx, rx = xdiv * 0.5, xdiv + (W - xdiv) * 0.5
        if xdiv > W * 0.22: pill(ctx, "YOU" if dog_right else "DOG", lx, H * 0.300, WHITE if dog_right else YEL, 50, a_lab)
        if W - xdiv > W * 0.22: pill(ctx, "DOG" if dog_right else "YOU", rx, H * 0.300, YEL if dog_right else WHITE, 50, a_lab)

# ---------------------------------------------------------------- décors
def ell(ctx, x, y, rx, ry, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

import random as _rnd
_r = _rnd.Random(59)
BLADES = [(_r.random(), _r.random() ** 0.8, _r.uniform(0.6, 1.4), _r.random() * 6.28, _r.random()) for _ in range(260)]
FLOWERS = [(_r.random(), 0.05 + 0.9 * _r.random() ** 0.9, _r.choice([(1, 1, 1), (1.0, 0.92, 0.3), (1, 1, 1)]), _r.uniform(0.7, 1.3)) for _ in range(34)]
CLOUDS = [(0.15, 0.10, 1.0), (0.62, 0.17, 0.8), (0.95, 0.07, 1.1)]

def sky(ctx, T, hz):
    vgrad(ctx, SKY1, SKY2, 0, H * hz + 2)
    glow(ctx, W * 0.86, H * 0.06, W * 0.40, (1.0, 0.96, 0.70), 0.55); circle(ctx, W * 0.86, H * 0.06, W * 0.07, (1.0, 0.97, 0.80), 1)
    for (cx, cy, s) in CLOUDS:
        x = ((cx + T * 0.012) % 1.25 - 0.12) * W; y = H * cy * hz / 0.46
        for dx, dy, r in ((0, 0, 0.07), (0.07, -0.025, 0.08), (0.15, 0, 0.065), (0.075, 0.02, 0.07)):
            circle(ctx, x + dx * W * s, y + dy * W * s, r * W * s, WHITE, 0.92)

def trees(ctx, hz):
    y = H * hz
    for i in range(9):
        x = W * (i / 8.0) - W * 0.03; r = W * (0.10 + 0.04 * ((i * 7) % 3))
        circle(ctx, x, y - r * 0.35, r, (0.10, 0.48, 0.22), 1)
        circle(ctx, x - r * 0.25, y - r * 0.62, r * 0.55, (0.20, 0.62, 0.28), 0.9)

def grass(ctx, T, y0, y1, scale=1.0):
    vgrad(ctx, GR1, GR2, y0, y1)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (fx, fy, s, ph, c) in BLADES:
        x = fx * W; y = y0 + (y1 - y0) * fy; L = (14 + 46 * fy) * U * s * scale
        sw = math.sin(T * 1.6 + ph) * 0.18
        ctx.new_path(); ctx.move_to(x, y); ctx.curve_to(x, y - L * 0.5, x + L * (0.15 + sw), y - L * 0.8, x + L * (0.22 + sw), y - L)
        ctx.set_line_width((3 + 5 * fy) * U * scale); rgba(ctx, (0.55, 0.95, 0.35) if c > 0.5 else (0.10, 0.45, 0.12), 0.55); ctx.stroke()
    for (fx, fy, col, s) in FLOWERS:
        x = fx * W; y = y0 + (y1 - y0) * fy; r = (5 + 12 * fy) * U * s * scale
        for k in range(5):
            an = k * 2 * math.pi / 5; circle(ctx, x + math.cos(an) * r, y + math.sin(an) * r * 0.7, r * 0.75, col, 0.95)
        circle(ctx, x, y, r * 0.6, (1.0, 0.75, 0.10), 1)

def park(ctx, T, hz=0.46):
    sky(ctx, T, hz); trees(ctx, hz); grass(ctx, T, H * hz, H)

def lawn_close(ctx, T):
    grass(ctx, T, 0, H, 1.8)

def ball(ctx, x, y, r, col, T=0.0, shadow=True, a=1.0):
    """Balle de jouet (caoutchouc) : ombre, dégradé, bande, reflet."""
    if shadow:
        ctx.new_path(); ell(ctx, x + r * 0.15, y + r * 0.92, r * 1.0, r * 0.25); rgba(ctx, (0, 0.10, 0), 0.35 * a); ctx.fill()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.40, r * 0.1, x, y, r * 1.05)
    g.add_color_stop_rgb(0, *mix(col, WHITE, 0.45)); g.add_color_stop_rgb(0.55, *col); g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.45))
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    for sgn in (-1, 1):
        ctx.new_path(); ctx.arc(x + sgn * r * 1.55, y, r * 1.05, 0, 2 * math.pi); ctx.set_line_width(r * 0.09); rgba(ctx, mix(col, WHITE, 0.55), 0.75 * a); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ell(ctx, x - r * 0.38, y - r * 0.45, r * 0.26, r * 0.15, -0.6); rgba(ctx, WHITE, 0.85 * a); ctx.fill()

# ---------------------------------------------------------------- le chiot (dessin maison, style « kawaii »)
def _blink(T, ph=0.0):
    u = (T + ph) % 3.3
    return math.sin(math.pi * u / 0.18) if u < 0.18 else 0.0

def puppy(ctx, x, y, s, T, tilt=0.0, look=(0.0, 0.0), mood="confused", body=True, wag=None):
    """Chiot assis, vu de face : (x, y) = centre de la tête, s = demi-largeur de la tête.
    tilt : inclinaison de la tête (radians) ; look : direction du regard (-1..1) ; mood : confused | happy."""
    happy = mood == "happy"
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    lw = 0.030 * s
    if body:
        # queue (derrière)
        wg = (0.55 * math.sin(T * 14) if happy else 0.18 * math.sin(T * 3)) if wag is None else wag
        tx, ty = x + 0.62 * s, y + 1.55 * s
        ctx.save(); ctx.translate(tx, ty); ctx.rotate(-0.5 + wg)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(0.25 * s, -0.10 * s, 0.45 * s, -0.40 * s, 0.42 * s, -0.70 * s)
        ctx.set_line_width(0.22 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.16 * s); rgba(ctx, FUR, 1); ctx.stroke()
        circle(ctx, 0.42 * s, -0.70 * s, 0.08 * s, CREAM, 1)
        ctx.restore()
        # pattes arrière
        for sgn in (-1, 1):
            ctx.new_path(); ell(ctx, x + sgn * 0.60 * s, y + 1.62 * s, 0.36 * s, 0.27 * s, sgn * 0.2)
            ctx.set_source_rgb(*FUR_D); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        # corps
        ctx.new_path(); ctx.move_to(x - 0.55 * s, y + 0.55 * s)
        ctx.curve_to(x - 0.95 * s, y + 1.10 * s, x - 0.85 * s, y + 1.80 * s, x - 0.35 * s, y + 1.85 * s)
        ctx.line_to(x + 0.35 * s, y + 1.85 * s)
        ctx.curve_to(x + 0.85 * s, y + 1.80 * s, x + 0.95 * s, y + 1.10 * s, x + 0.55 * s, y + 0.55 * s); ctx.close_path()
        g = cairo.LinearGradient(x - s, 0, x + s, 0); g.add_color_stop_rgb(0, *FUR_D); g.add_color_stop_rgb(0.5, *FUR); g.add_color_stop_rgb(1, *FUR_D)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x, y + 1.05 * s, 0.36 * s, 0.48 * s); rgba(ctx, CREAM, 1); ctx.fill()     # poitrail
        # pattes avant
        for sgn in (-1, 1):
            px = x + sgn * 0.27 * s
            rrect(ctx, px - 0.15 * s, y + 1.05 * s, 0.30 * s, 0.75 * s, 0.15 * s); ctx.set_source_rgb(*FUR); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
            ctx.new_path(); ell(ctx, px, y + 1.80 * s, 0.20 * s, 0.12 * s); rgba(ctx, CREAM, 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
            for d in (-0.06, 0.06):
                ctx.new_path(); ctx.move_to(px + d * s, y + 1.74 * s); ctx.line_to(px + d * s, y + 1.82 * s); ctx.set_line_width(lw * 0.8); ctx.stroke()
    # ---- tête (inclinée autour du cou)
    ctx.save(); ctx.translate(x, y + 0.55 * s); ctx.rotate(tilt); ctx.translate(-x, -(y + 0.55 * s))
    flop = 0.06 * math.sin(T * 4.2)
    for sgn in (-1, 1):   # oreilles tombantes
        ctx.save(); ctx.translate(x + sgn * 0.72 * s, y - 0.52 * s); ctx.rotate(sgn * (0.18 + flop + (0.12 if happy else 0)))
        ctx.new_path(); ctx.move_to(0, 0)
        ctx.curve_to(sgn * 0.42 * s, -0.10 * s, sgn * 0.52 * s, 0.55 * s, sgn * 0.30 * s, 0.88 * s)
        ctx.curve_to(sgn * 0.18 * s, 1.02 * s, -sgn * 0.12 * s, 0.85 * s, -sgn * 0.10 * s, 0.35 * s); ctx.close_path()
        g = cairo.LinearGradient(0, 0, 0, 0.9 * s); g.add_color_stop_rgb(0, *EAR); g.add_color_stop_rgb(1, *mix(EAR, (0, 0, 0), 0.2))
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.restore()
    ctx.new_path(); ell(ctx, x, y, 0.98 * s, 0.84 * s)
    g = cairo.RadialGradient(x - 0.25 * s, y - 0.35 * s, 0.1 * s, x, y, 1.05 * s)
    g.add_color_stop_rgb(0, *mix(FUR, WHITE, 0.25)); g.add_color_stop_rgb(0.7, *FUR); g.add_color_stop_rgb(1, *FUR_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    # liste blanche + museau
    ctx.new_path(); ctx.move_to(x - 0.10 * s, y - 0.80 * s); ctx.curve_to(x - 0.05 * s, y - 0.40 * s, x - 0.24 * s, y - 0.10 * s, x - 0.30 * s, y + 0.15 * s)
    ctx.line_to(x + 0.30 * s, y + 0.15 * s); ctx.curve_to(x + 0.24 * s, y - 0.10 * s, x + 0.05 * s, y - 0.40 * s, x + 0.10 * s, y - 0.80 * s); ctx.close_path()
    rgba(ctx, CREAM, 1); ctx.fill()
    ctx.new_path(); ell(ctx, x, y + 0.36 * s, 0.46 * s, 0.32 * s); rgba(ctx, CREAM, 1); ctx.fill()
    # joues roses
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.30 * s, 0.14 * s, 0.08 * s); rgba(ctx, (1.0, 0.45, 0.50), 0.45); ctx.fill()
    # yeux (très grands, brillants)
    lx, ly = look; bl = _blink(T)
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.40 * s, y - 0.04 * s
        rx, ry = 0.235 * s, 0.275 * s
        if happy and bl == 0:   # yeux qui sourient ? non : on garde les grands yeux, plus brillants
            pass
        ctx.new_path(); ell(ctx, ex, ey, rx * 1.10, ry * 1.08); rgba(ctx, LINE, 1); ctx.fill()
        ctx.new_path(); ell(ctx, ex, ey, rx, ry)
        gi = cairo.RadialGradient(ex + lx * 0.05 * s, ey + 0.08 * s + ly * 0.05 * s, 0.02 * s, ex, ey, ry)
        gi.add_color_stop_rgb(0, 0.55, 0.32, 0.14); gi.add_color_stop_rgb(0.55, 0.24, 0.12, 0.05); gi.add_color_stop_rgb(1, 0.06, 0.03, 0.02)
        ctx.set_source(gi); ctx.fill()
        px_, py_ = ex + lx * 0.06 * s, ey + ly * 0.06 * s
        ctx.new_path(); ell(ctx, px_, py_, rx * 0.55, ry * 0.55); rgba(ctx, (0.03, 0.015, 0.01), 1); ctx.fill()
        circle(ctx, px_ - 0.075 * s, py_ - 0.10 * s, 0.085 * s, WHITE, 1)
        circle(ctx, px_ + 0.08 * s, py_ + 0.09 * s, 0.040 * s, WHITE, 0.95)
        circle(ctx, px_ - 0.11 * s, py_ + 0.06 * s, 0.020 * s, WHITE, 0.8)
        if bl > 0:   # clignement
            ctx.save(); ctx.new_path(); ell(ctx, ex, ey, rx * 1.12, ry * 1.10); ctx.clip()
            ctx.rectangle(ex - rx * 1.2, ey - ry * 1.2, rx * 2.4, ry * 2.4 * bl); ctx.set_source_rgb(*FUR); ctx.fill()
            ctx.restore()
        # sourcils
        if happy: a0, dy_ = 0.0, -0.40
        else: a0, dy_ = (0.35 if sgn < 0 else -0.10), (-0.44 if sgn < 0 else -0.36)
        ctx.save(); ctx.translate(ex, y + dy_ * s); ctx.rotate(-sgn * a0)
        ctx.new_path(); ctx.move_to(-0.11 * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s, 0.04 * s, -0.04 * s, 0.11 * s, 0.02 * s)
        ctx.set_line_width(0.045 * s); rgba(ctx, EAR, 1); ctx.stroke(); ctx.restore()
    # truffe
    nx, ny = x, y + 0.22 * s
    ctx.new_path(); ctx.move_to(nx - 0.14 * s, ny - 0.06 * s); ctx.curve_to(nx - 0.14 * s, ny - 0.12 * s, nx + 0.14 * s, ny - 0.12 * s, nx + 0.14 * s, ny - 0.06 * s)
    ctx.curve_to(nx + 0.13 * s, ny + 0.03 * s, nx + 0.04 * s, ny + 0.09 * s, nx, ny + 0.09 * s)
    ctx.curve_to(nx - 0.04 * s, ny + 0.09 * s, nx - 0.13 * s, ny + 0.03 * s, nx - 0.14 * s, ny - 0.06 * s); ctx.close_path()
    rgba(ctx, (0.12, 0.07, 0.06), 1); ctx.fill()
    ctx.new_path(); ell(ctx, nx - 0.05 * s, ny - 0.06 * s, 0.045 * s, 0.022 * s); rgba(ctx, WHITE, 0.7); ctx.fill()
    # bouche
    my = ny + 0.09 * s
    ctx.new_path(); ctx.move_to(nx, my); ctx.line_to(nx, my + 0.06 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    if happy:
        ctx.new_path(); ctx.move_to(nx - 0.20 * s, my + 0.04 * s); ctx.curve_to(nx - 0.15 * s, my + 0.30 * s, nx + 0.15 * s, my + 0.30 * s, nx + 0.20 * s, my + 0.04 * s)
        ctx.close_path(); rgba(ctx, (0.35, 0.08, 0.10), 1); ctx.fill()
        ctx.new_path(); ell(ctx, nx + 0.01 * s, my + 0.24 * s, 0.10 * s, 0.11 * s); rgba(ctx, (1.0, 0.45, 0.55), 1); ctx.fill()
        ctx.new_path(); ctx.move_to(nx + 0.01 * s, my + 0.16 * s); ctx.line_to(nx + 0.01 * s, my + 0.28 * s); ctx.set_line_width(lw * 0.7); rgba(ctx, (0.85, 0.25, 0.35), 1); ctx.stroke()
    else:
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(nx, my + 0.06 * s); ctx.curve_to(nx + sgn * 0.04 * s, my + 0.12 * s, nx + sgn * 0.12 * s, my + 0.12 * s, nx + sgn * 0.15 * s, my + 0.05 * s)
            ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    # mèche sur le crâne
    for i, dx in enumerate((-0.08, 0.0, 0.08)):
        ctx.new_path(); ctx.move_to(x + dx * s, y - 0.80 * s); ctx.curve_to(x + (dx - 0.02) * s, y - 0.95 * s, x + (dx + 0.08) * s, y - 0.98 * s, x + (dx + 0.06) * s, y - 0.88 * s)
        ctx.set_line_width(lw * 1.1); rgba(ctx, FUR_D, 1); ctx.stroke()
    ctx.restore()

def question_marks(ctx, x, y, T, t0, s=1.0, offs=((0, 0, 1.0, 0.0), (0.11, 0.05, 0.75, 0.25))):
    for i, (dx, dy, sz, ph) in enumerate(offs):
        k = pk(T, t0 + ph, 0.25)
        if k <= 0: continue
        draw_emoji(ctx, "question", x + dx * W, y + dy * H + 12 * U * math.sin(T * 4 + i), 150 * U * sz * s * (0.6 + 0.4 * ease(k)), k)

def hearts(ctx, T, t0, n=8):
    if T < t0: return
    for i in range(n):
        ph = (T - t0) * 0.6 + i / n; ph -= math.floor(ph)
        side = (i * 0.618) % 1; x = W * (0.05 + 0.13 * side if i % 2 else 0.80 + 0.12 * side); y = H * (0.66 - 0.36 * ph)
        draw_emoji(ctx, "blueheart" if i % 3 else "heart", x + 18 * U * math.sin(T * 3 + i), y, (60 + 20 * (i % 3)) * U, min(1, ph * 4) * (1 - ph))

# ---------------------------------------------------------------- compositions
BX, BY, BR = 0.165, 0.640, 0.078     # balle de l'image 1 (devant le chiot, à gauche)
def hero(ctx, T, mood="confused", col=RED, extra=None):
    park(ctx, T)
    happy = mood == "happy"
    bounce = abs(math.sin(T * 5.0)) * 22 * U if happy else 0
    by, br = (H * 0.585, W * 0.092) if happy else (H * BY, W * BR)
    if happy: glow(ctx, W * BX, by - bounce, br * 2.2, BLUEL, 0.40)
    ball(ctx, W * BX, by - bounce, br, col, T)
    tilt = (-0.20 + 0.05 * math.sin(T * 1.7)) if not happy else 0.05 * math.sin(T * 6)
    look = (-0.75, 0.55)
    puppy(ctx, W * 0.575, H * 0.405 + (6 * U * math.sin(T * 9) if happy else 0), W * 0.285, T, tilt, look, mood)

def ball_close(ctx, T, col=RED, r=0.25, y=0.50):
    lawn_close(ctx, T)
    ball(ctx, W * 0.5, H * y + 8 * U * math.sin(T * 2), W * r, col, T)

def human_eye(ctx, T, k):
    """Œil humain stylisé, en très gros plan (pas de visage)."""
    vgrad(ctx, (0.98, 0.80, 0.68), (0.90, 0.62, 0.50))
    x, y, s = W * 0.47, H * 0.47, W * 0.40
    bl = _blink(T, 1.3)
    ctx.new_path(); ctx.move_to(x - s, y); ctx.curve_to(x - s * 0.5, y - s * 0.78, x + s * 0.5, y - s * 0.78, x + s, y)
    ctx.curve_to(x + s * 0.5, y + s * 0.62, x - s * 0.5, y + s * 0.62, x - s, y); ctx.close_path()
    ctx.save(); ctx.clip_preserve()
    g = cairo.RadialGradient(x, y, s * 0.2, x, y, s); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.86, 0.84, 0.86)
    ctx.set_source(g); ctx.fill()
    ix = x + 0.05 * s * math.sin(T * 0.9)
    g = cairo.RadialGradient(ix, y, s * 0.05, ix, y, s * 0.42)
    g.add_color_stop_rgb(0, 0.55, 0.40, 0.15); g.add_color_stop_rgb(0.35, 0.20, 0.62, 0.55); g.add_color_stop_rgb(0.85, 0.10, 0.40, 0.70); g.add_color_stop_rgb(1, 0.05, 0.15, 0.30)
    ctx.new_path(); ctx.arc(ix, y, s * 0.42, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for i in range(36):   # stries de l'iris
        an = i * 2 * math.pi / 36
        ctx.new_path(); ctx.move_to(ix + math.cos(an) * s * 0.20, y + math.sin(an) * s * 0.20); ctx.line_to(ix + math.cos(an) * s * 0.40, y + math.sin(an) * s * 0.40)
        ctx.set_line_width(3 * U); rgba(ctx, (0.75, 0.95, 0.90), 0.25); ctx.stroke()
    circle(ctx, ix, y, s * 0.18 * (1 - 0.15 * k), (0.02, 0.02, 0.03), 1)
    circle(ctx, ix - s * 0.10, y - s * 0.12, s * 0.07, WHITE, 0.95); circle(ctx, ix + s * 0.12, y + s * 0.10, s * 0.03, WHITE, 0.8)
    if bl > 0: ctx.rectangle(x - s, y - s, 2 * s, 1.7 * s * bl); ctx.set_source_rgb(0.92, 0.68, 0.56); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.move_to(x - s, y); ctx.curve_to(x - s * 0.5, y - s * 0.78, x + s * 0.5, y - s * 0.78, x + s, y)
    ctx.set_line_width(12 * U); rgba(ctx, (0.25, 0.12, 0.08), 1); ctx.stroke()
    for i in range(11):   # cils
        u = 0.08 + 0.84 * i / 10
        px = (1 - u) ** 3 * (x - s) + 3 * (1 - u) ** 2 * u * (x - s * 0.5) + 3 * (1 - u) * u ** 2 * (x + s * 0.5) + u ** 3 * (x + s)
        py = (1 - u) ** 3 * y + 3 * (1 - u) ** 2 * u * (y - s * 0.78) + 3 * (1 - u) * u ** 2 * (y - s * 0.78) + u ** 3 * y
        an = -math.pi / 2 + (u - 0.5) * 1.6
        ctx.new_path(); ctx.move_to(px, py); ctx.curve_to(px + math.cos(an) * 30 * U, py + math.sin(an) * 30 * U, px + math.cos(an + 0.3) * 50 * U, py + math.sin(an + 0.3) * 55 * U, px + math.cos(an + 0.5) * 62 * U, py + math.sin(an + 0.5) * 62 * U)
        ctx.set_line_width(6 * U); rgba(ctx, (0.20, 0.10, 0.06), 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - s * 0.85, y - s * 0.55); ctx.curve_to(x - s * 0.4, y - s * 1.0, x + s * 0.4, y - s * 1.0, x + s * 0.85, y - s * 0.55)
    ctx.set_line_width(8 * U); rgba(ctx, (0.70, 0.40, 0.32), 0.7); ctx.stroke()

def cone_cell(ctx, x, y, h, col, k):
    """Cône de la rétine, très simplifié : segment externe en cône + corps cellulaire, lumineux."""
    if k <= 0: return
    sc_ = 0.4 + 0.6 * ease(k) + 0.12 * math.sin(math.pi * clamp(k))
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    glow(ctx, 0, -h * 0.2, h * 0.75, col, 0.45)
    w = h * 0.24
    ctx.new_path(); ctx.move_to(-w, 0); ctx.line_to(0, -h * 0.75); ctx.line_to(w, 0); ctx.arc(0, 0, w, 0, math.pi); ctx.close_path()
    g = cairo.LinearGradient(0, -h * 0.75, 0, w); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.45)); g.add_color_stop_rgb(1, *col)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, WHITE, 0.9); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, w); ctx.line_to(0, h * 0.32); ctx.set_line_width(9 * U); rgba(ctx, mix(col, WHITE, 0.3), 0.9); ctx.stroke()
    circle(ctx, 0, h * 0.34, w * 0.35, mix(col, WHITE, 0.3), 1)
    ctx.restore()

def retina(ctx, T, cols, t0, count_txt):
    """Rétine (schéma simplifié) : les cônes de couleur apparaissent un par un, avec le compte en grand."""
    vgrad(ctx, (0.10, 0.04, 0.22), (0.01, 0.02, 0.08))
    cx, cy, R = W * 0.46, H * 0.47, W * 0.40
    glow(ctx, cx, cy, R * 1.3, PURPLE, 0.30)
    ctx.new_path(); ctx.arc(cx, cy, R, 0, 2 * math.pi); rgba(ctx, (0.06, 0.03, 0.14), 1); ctx.fill_preserve()
    ctx.set_line_width(10 * U); rgba(ctx, (0.85, 0.75, 1.0), 0.9); ctx.stroke()
    n = len(cols); gap = R * (0.58 if n == 3 else 0.80)
    for i, c in enumerate(cols):
        xx = cx + (i - (n - 1) / 2) * gap
        cone_cell(ctx, xx, cy + R * 0.12, R * 0.80, c, pk(T, t0 + i * 0.22, 0.30))
    kk = pk(T, t0 + n * 0.22, 0.3)
    if kk > 0:
        ctx.save(); sc_ = 0.6 + 0.4 * ease(kk) + 0.15 * math.sin(math.pi * kk)
        ctx.translate(cx + R * 0.78, cy - R * 0.80); ctx.scale(sc_, sc_)
        circle(ctx, 0, 0, 120 * U, GOLD, 1); text(ctx, count_txt, 0, 0, 170 * U, DARK)
        ctx.restore()

def puppy_eye_close(ctx, T, t0):
    """Gros plan du chiot + bulle « rétine » avec ses 2 cônes (bleu, jaune)."""
    park(ctx, T, 0.30)
    puppy(ctx, W * 0.50, H * 0.50, W * 0.48, T, 0.0, (0.0, -0.2), "confused", body=True)
    k = pk(T, t0 + 0.05, 0.3)
    if k > 0:
        cx, cy, R = W * 0.70, H * 0.285, W * 0.21 * (0.6 + 0.4 * ease(k))
        ex, ey = W * 0.50 + 0.40 * W * 0.48, H * 0.50 - 0.04 * W * 0.48
        ctx.new_path(); ctx.move_to(ex, ey); ctx.line_to(cx - R * 0.5, cy + R * 0.85); ctx.line_to(cx + R * 0.3, cy + R * 0.95); ctx.close_path(); rgba(ctx, WHITE, 0.85 * k); ctx.fill()
        ctx.new_path(); ctx.arc(cx, cy, R, 0, 2 * math.pi); rgba(ctx, (0.06, 0.03, 0.14), 0.97 * k); ctx.fill_preserve()
        ctx.set_line_width(9 * U); rgba(ctx, WHITE, k); ctx.stroke()
        for i, c in enumerate((BLUE, YEL)):
            cone_cell(ctx, cx + (i - 0.5) * R * 0.85, cy + R * 0.12, R * 0.72, c, pk(T, t0 + 0.25 + i * 0.22, 0.3))
        kk = pk(T, t0 + 0.75, 0.3)
        if kk > 0:
            ctx.save(); sc_ = 0.6 + 0.4 * ease(kk) + 0.15 * math.sin(math.pi * kk)
            ctx.translate(cx - R * 0.95, cy - R * 0.70); ctx.scale(sc_, sc_)
            circle(ctx, 0, 0, 95 * U, GOLD, 1); text(ctx, "×2", 0, 0, 115 * U, DARK)
            ctx.restore()

ROWC = (RED, ORANGE, YEL, GR1, BLUE, PURPLE)
def rows(ctx, T, t0):
    """Les mêmes 6 balles : rangée du haut = notre vue, rangée du bas = vue du chien (simulée)."""
    vgrad(ctx, (0.10, 0.04, 0.22), (0.01, 0.02, 0.08))
    def draw_row(c, y):
        for i, col in enumerate(ROWC):
            x = W * (0.115 + 0.142 * i)
            ball(c, x, y + 10 * U * math.sin(T * 3 + i), W * 0.062, col, T, shadow=False)
    y1, y2 = H * 0.36, H * 0.575
    def panel(c, yy):
        rrect(c, W * 0.03, yy - H * 0.085, W * 0.86, H * 0.17, 40 * U); rgba(c, (1, 1, 1), 0.07); c.fill()
    panel(ctx, y1); draw_row(ctx, y1)
    def dog_row(c):
        vgrad(c, (0.10, 0.04, 0.22), (0.01, 0.02, 0.08)); panel(c, y2); draw_row(c, y2)
    dogview(ctx, dog_row, (0, y2 - H * 0.09, W, H * 0.18))
    pill(ctx, "YOU", W * 0.13, y1 - H * 0.086, WHITE, 42)
    pill(ctx, "YOUR DOG", W * 0.19, y2 - H * 0.086, YEL, 42)
    for i, c0 in ((4, BLUE), (2, YEL)):   # coches sous le bleu et le jaune (rangée du chien)
        k = pk(T, WT("blue") if i == 4 else WT("yellow"), 0.25)
        draw_emoji(ctx, "check", W * (0.115 + 0.142 * i) + W * 0.045, y2 + H * 0.030, 72 * U * (0.6 + 0.4 * ease(k)), k)
    for i in (0, 1):
        k = pk(T, WT("red", 1), 0.25)
        draw_emoji(ctx, "cross", W * (0.115 + 0.142 * i) + W * 0.045, y2 + H * 0.030, 66 * U * (0.6 + 0.4 * ease(k)), k)

def bin_scene(ctx, T):
    """Bac de jouets d'animalerie : presque tout est rouge ou orange (« BESTSELLERS »)."""
    vgrad(ctx, (0.62, 0.48, 1.0), (0.30, 0.20, 0.65))
    for i in range(6):   # étagères au fond
        y = H * (0.12 + 0.16 * i); ctx.rectangle(0, y, W, 18 * U); rgba(ctx, (1, 1, 1), 0.10); ctx.fill()
    bx, by, bw, bh = W * 0.08, H * 0.50, W * 0.80, H * 0.24
    toys = [("ball", 0.20, 0.47, 0.10, RED), ("bone", 0.47, 0.44, 0.13, ORANGE), ("ring", 0.74, 0.47, 0.10, RED),
            ("ball", 0.33, 0.40, 0.09, ORANGE), ("ball", 0.62, 0.38, 0.085, RED), ("bone", 0.30, 0.50, 0.11, RED),
            ("ball", 0.80, 0.42, 0.075, ORANGE), ("ring", 0.50, 0.36, 0.08, ORANGE), ("ball", 0.13, 0.43, 0.07, ORANGE)]
    for (kind, fx, fy, r, col) in sorted(toys, key=lambda t: t[2]):
        x, y, rr = W * fx, H * fy + 6 * U * math.sin(T * 2 + fx * 9), W * r
        if kind == "ball": ball(ctx, x, y, rr, col, T, shadow=False)
        elif kind == "ring":
            ctx.new_path(); ctx.arc(x, y, rr * 0.75, 0, 2 * math.pi); ctx.set_line_width(rr * 0.5); rgba(ctx, mix(col, (0, 0, 0), 0.3), 1); ctx.stroke()
            ctx.new_path(); ctx.arc(x - rr * 0.04, y - rr * 0.05, rr * 0.75, 0, 2 * math.pi); ctx.set_line_width(rr * 0.40); rgba(ctx, col, 1); ctx.stroke()
            ctx.new_path(); ctx.arc(x - rr * 0.1, y - rr * 0.1, rr * 0.75, 3.6, 4.6); ctx.set_line_width(rr * 0.10); rgba(ctx, WHITE, 0.6); ctx.stroke()
        else:
            ctx.save(); ctx.translate(x, y); ctx.rotate(-0.25)
            for sx in (-1, 1):
                for sy in (-1, 1): circle(ctx, sx * rr * 0.85, sy * rr * 0.22, rr * 0.28, mix(col, (0, 0, 0), 0.15), 1)
            rrect(ctx, -rr * 0.85, -rr * 0.20, rr * 1.7, rr * 0.40, rr * 0.18); rgba(ctx, col, 1); ctx.fill()
            for sx in (-1, 1): circle(ctx, sx * rr * 0.85, -rr * 0.26, rr * 0.20, mix(col, WHITE, 0.25), 1)
            ctx.restore()
    # le bac (devant)
    rrect(ctx, bx, by, bw, bh, 30 * U)
    g = cairo.LinearGradient(0, by, 0, by + bh); g.add_color_stop_rgb(0, 0.85, 0.62, 0.36); g.add_color_stop_rgb(1, 0.60, 0.40, 0.20)
    ctx.set_source(g); ctx.fill()
    for i in range(1, 4):
        ctx.rectangle(bx, by + bh * i / 4, bw, 6 * U); rgba(ctx, (0.45, 0.28, 0.12), 0.6); ctx.fill()
    # étiquette « BESTSELLERS »
    ctx.save(); ctx.translate(W * 0.46, by + bh * 0.48); ctx.rotate(-0.04)
    font(ctx, 78 * U); tw = ctx.text_extents("BESTSELLERS").width + 90 * U
    rrect(ctx, -tw / 2, -62 * U, tw, 124 * U, 22 * U); rgba(ctx, GOLD, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, DARK, 1); ctx.stroke()
    text(ctx, "BESTSELLERS", 0, 0, 78 * U, DARK)
    ctx.restore()

def blue_throw(ctx, T, t0):
    """La balle bleue arrive en rebondissant sur la pelouse (vue humaine)."""
    lawn_close(ctx, T)
    lt = T - t0
    x = W * (1.15 - 0.65 * ease(clamp(lt / 0.8)))
    hop = abs(math.cos(min(lt, 1.2) * 7.5)) * H * 0.12 * math.exp(-lt * 2.2)
    y = H * 0.50 - hop
    glow(ctx, x, y, W * 0.45, BLUEL, 0.35 * clamp(lt / 0.6))
    ball(ctx, x, y, W * 0.22, BLUE, T)
    for i in range(6):
        an = T * 1.5 + i * 1.05; rr = W * (0.30 + 0.03 * math.sin(T * 5 + i))
        draw_emoji(ctx, "sparkles", x + math.cos(an) * rr, y + math.sin(an) * rr * 0.8, 70 * U, clamp((lt - 0.4) * 3))

def two_balls(ctx, T):
    """Pelouse avec une balle rouge et une balle bleue (dessinée normalement, montrée en vue du chien)."""
    park(ctx, T, 0.30)
    ball(ctx, W * 0.26, H * 0.56, W * 0.12, RED, T)
    ball(ctx, W * 0.66, H * 0.53, W * 0.12, BLUE, T)

def search_lawn(ctx, T):
    """Pelouse + balle rouge + chiot qui cherche (montré en vue du chien)."""
    park(ctx, T, 0.30)
    ball(ctx, W * 0.30, H * 0.58, W * 0.11, RED, T)
    puppy(ctx, W * 0.66, H * 0.43, W * 0.20, T, 0.25 * math.sin(T * 2.2), (math.sin(T * 2.2), 0.3), "confused")

# ---------------------------------------------------------------- découpage en plans (≤ ~2 s chacun)
_TAG = [False]
def _zoomed(fn, z, fx, fy):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt, k); ctx.restore()
    return d

def sh_hero(ctx, T, lt, k):
    hero(ctx, T)
    question_marks(ctx, W * 0.875, H * 0.30, T, 0.25, 0.85, ((0, 0, 1.0, 0.0),))
def sh_slider_red(ctx, T, lt, k):
    xd = W * (0.96 - 0.46 * ease(clamp(lt / 0.45))) + W * 0.05 * math.sin(max(0, lt - 0.45) * 3.0)
    slider(ctx, lambda c: ball_close(c, T, RED, 0.27, 0.53), xd)
    _TAG[0] = "Simulated dog vision"
def sh_eye(ctx, T, lt, k): human_eye(ctx, T, k)
def sh_ret3(ctx, T, lt, k): retina(ctx, T, (RED, GR1, BLUE), WT("types") + 0.05, "3"); _TAG[0] = "Simplified diagram"
def sh_pupeye(ctx, T, lt, k): puppy_eye_close(ctx, T, WT("dogs")); _TAG[0] = "Simplified diagram"
def sh_rows(ctx, T, lt, k): rows(ctx, T, WT("so", 0))
def sh_redwipe(ctx, T, lt, k):
    xd = W * (0.0 + 1.0 * ease(clamp((lt - 0.25) / 1.4)))
    slider(ctx, lambda c: ball_close(c, T, RED, 0.30, 0.52), max(1.0, xd), dog_right=False, labels=True, a_lab=1.0)
    _TAG[0] = "Simulated dog vision"
def sh_grasswipe(ctx, T, lt, k):
    xd = W * (0.0 + 1.0 * ease(clamp((lt - 0.2) / 1.3)))
    slider(ctx, lambda c: park(c, T, 0.24), max(1.0, xd), dog_right=False)
    _TAG[0] = "Simulated dog vision"
def sh_search(ctx, T, lt, k):
    dogview(ctx, lambda c: search_lawn(c, T))
    kk = pk(T, WT("blends") - 0.1, 0.3)
    if kk > 0:   # cercle en pointillés autour de la balle qui se confond avec l'herbe
        ctx.new_path(); ctx.arc(W * 0.30, H * 0.58, W * 0.17 * (1.3 - 0.3 * ease(kk)), 0, 2 * math.pi); ctx.set_dash([28 * U, 18 * U]); ctx.set_line_width(10 * U)
        rgba(ctx, WHITE, kk); ctx.stroke(); ctx.set_dash([])
    question_marks(ctx, W * 0.80, H * 0.25, T, WT("so", 1) + 0.3, 0.8)
    _TAG[0] = "Simulated dog vision"
def sh_bin(ctx, T, lt, k): bin_scene(ctx, T)
def sh_bindog(ctx, T, lt, k):
    dogview(ctx, lambda c: bin_scene(c, T)); _TAG[0] = "Simulated dog vision"
def sh_throw(ctx, T, lt, k): blue_throw(ctx, T, WT("so", 2))
def sh_twoballs(ctx, T, lt, k):
    dogview(ctx, lambda c: two_balls(c, T))
    kk = pk(T, WT("to") + 0.2, 0.3)
    if kk > 0:
        glow(ctx, W * 0.66, H * 0.53, W * 0.30, BLUEL, 0.45 * kk)
        ctx.new_path(); ctx.arc(W * 0.66, H * 0.53, W * 0.16 * (1.3 - 0.3 * ease(kk)), 0, 2 * math.pi); ctx.set_line_width(12 * U); rgba(ctx, WHITE, kk); ctx.stroke()
    _TAG[0] = "Simulated dog vision"
def sh_happy(ctx, T, lt, k):
    hero(ctx, T, "happy", BLUE)
    hearts(ctx, T, T - lt + 0.1)

T_LESSON = WT("to") + 0.45
SHOTS = [
    (0.0,                    _zoomed(sh_hero, (1.0, 1.04), 0.5, 0.45)),          # image 1 : chiot perplexe + balle rouge
    (WT("the") - 0.05,       _zoomed(sh_hero, (1.55, 1.65), 0.36, 0.50)),        # gros plan : son regard sur la balle
    (WT("on") - 0.05,        sh_slider_red),                                     # avant/après : nous | le chien
    (WT("your", 1) - 0.05,   _zoomed(sh_eye, (1.0, 1.08), 0.47, 0.47)),          # œil humain
    (WT("types") - 0.10,     _zoomed(sh_ret3, (1.0, 1.05), 0.46, 0.47)),         # 3 cônes
    (WT("dogs") - 0.08,      _zoomed(sh_pupeye, (1.0, 1.06), 0.5, 0.45)),        # chiot : 2 cônes
    (WT("so", 0) - 0.05,     _zoomed(sh_rows, (1.0, 1.04), 0.46, 0.5)),          # 6 balles : nous / le chien
    (WT("but") - 0.05,       sh_redwipe),                                        # la balle rouge devient brun terne
    (WT("green") - 0.05,     sh_grasswipe),                                      # la pelouse aussi
    (WT("so", 1) - 0.05,     _zoomed(sh_search, (1.0, 1.05), 0.40, 0.50)),       # le chiot cherche la balle
    (WT("blends") - 0.12,    _zoomed(sh_search, (1.40, 1.50), 0.30, 0.58)),      # gros plan : elle se confond avec l'herbe
    (WT("yet") - 0.05,       _zoomed(sh_bin, (1.0, 1.05), 0.46, 0.5)),           # bac des jouets les plus vendus
    (WT("popular") - 0.05,   _zoomed(sh_bin, (1.45, 1.55), 0.46, 0.62)),         # gros plan BESTSELLERS
    (WT("colors") - 0.05, _zoomed(sh_bindog, (1.0, 1.04), 0.46, 0.5)),        # vus par le chien : bof
    (WT("so", 2) - 0.08,     sh_throw),                                          # la balle bleue arrive
    (WT("instead") + 0.25,   _zoomed(sh_twoballs, (1.0, 1.06), 0.6, 0.53)),     # vue du chien : le bleu ressort
    (T_LESSON,               _zoomed(sh_happy, (1.06, 1.0), 0.5, 0.45)),         # retour à l'image 1, chiot heureux
]
def draw_shot(ctx, T):
    i = max(j for j, (t0, _) in enumerate(SHOTS) if T >= t0 or j == 0)
    t0, fn = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else S1("lesson") + 3.0
    lt = max(0.0, T - t0); k = clamp(lt / max(t1 - t0, 0.1))
    punch = 1 + (0.07 if i else 0.0) * math.exp(-lt * 9)                 # « coup de zoom » à chaque coupe
    ctx.save(); ctx.translate(CX, CY); ctx.scale(punch, punch); ctx.translate(-CX, -CY)
    fn(ctx, T, lt, k)
    ctx.restore()

# ---------------------------------------------------------------- titres (temps absolu T)
def titles(ctx, T):
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)    # tout s'efface avant l'écran de fin du moteur
    if e <= 0: return
    Y1, Y2 = H * 0.115, H * 0.195
    def show(a, b): return (1.0 if a <= 0 and T < b - 0.12 else pk(T, a)) * (1 - pk(T, b - 0.12, 0.12)) * e
    title(ctx, "RED BALL?", Y1, 175, WHITE, show(-1, WT("on") - 0.05), "red")
    title(ctx, "NOT IGNORING", Y2, 130, GOLD, show(WT("ignoring") + 0.05, WT("on") - 0.05), "cross")
    title(ctx, "BARELY SEES IT", Y1, 150, GOLD, show(WT("on") - 0.05, WT("your", 1) - 0.05), "dizzy")
    title(ctx, "YOUR EYES", Y1, 170, WHITE, show(WT("your", 1) - 0.05, WT("types") - 0.10), "eye")
    title(ctx, "3 COLOR CONES", Y1, 150, GOLD, show(WT("types") - 0.10, WT("dogs") - 0.08))
    title(ctx, "DOGS: ONLY 2", Y1, 160, YEL, show(WT("dogs") - 0.08, WT("so", 0) - 0.05), "dog")
    title(ctx, "BLUE", Y1, 175, BLUEL, show(WT("blue") - 0.1, WT("but") - 0.05), "check")
    title(ctx, "YELLOW", Y2, 160, YEL, show(WT("yellow") - 0.1, WT("but") - 0.05), "check")
    title(ctx, "RED =", Y1, 175, (1.0, 0.30, 0.30), show(WT("red", 1) - 0.1, WT("green") - 0.05))
    title(ctx, "DULL BROWN", Y2, 150, (0.80, 0.62, 0.40), show(WT("dull") - 0.1, WT("green") - 0.05), "neutral")
    title(ctx, "GRASS TOO", Y1, 170, GR1, show(WT("green") - 0.05, WT("so", 1) - 0.05), "grass")
    title(ctx, "IT BLENDS IN", Y1, 160, WHITE, show(WT("blends") - 0.15, WT("yet") - 0.05), "ghost")
    title(ctx, "RED & ORANGE", Y1, 150, (1.0, 0.45, 0.25), show(WT("red", 3) - 0.1, WT("colors") - 0.05), "teddy")
    title(ctx, "= TOP SELLERS", Y2, 135, GOLD, show(WT("popular") - 0.1, WT("colors") - 0.05), "facepalm")
    title(ctx, "TO DOGS: MEH", Y1, 160, WHITE, show(WT("colors") - 0.05, WT("so", 2) - 0.08), "neutral")
    title(ctx, "GRAB BLUE", Y1, 175, BLUEL, show(WT("blue", 1) - 0.15, WT("instead") + 0.25), "blueheart")
    title(ctx, "IT POPS!", Y1, 180, WHITE, show(WT("instead") + 0.25, T_LESSON), "sparkles")
    # la leçon, en grand, jusqu'à l'écran de fin
    title(ctx, "BLUE TOYS", H * 0.100, 180, BLUEL, pk(T, T_LESSON) * e, "blueheart")
    title(ctx, "NOT RED", H * 0.178, 165, (1.0, 0.30, 0.30), pk(T, T_LESSON + 0.25) * e, "cross")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW        # 1res images = l'image 1 (le moteur montre sinon l'accroche « avancée »)
    _TAG[0] = False
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    if _TAG[0]: tag(ctx, _TAG[0])
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "cones", "colors", "grass", "toys", "lesson")}
SHORT_SCENES = ["hook", "cones", "colors", "grass", "toys", "lesson"]

def cover(ctx):
    """Affiche : « DOGS CAN'T / SEE RED 🔴 », le chiot perplexe aux grands yeux et une GROSSE balle coupée en deux
    (moitié vue humaine | moitié vue du chien simulée), bandeau « WHAT YOUR DOG SEES ». Tout l'essentiel entre 14 % et 86 % de H."""
    T = 0.6
    bx, by, br = W * 0.255, H * 0.655, W * 0.150
    def base(c):
        park(c, T); ball(c, bx, by, br, RED, T)
    base(ctx)
    puppy(ctx, W * 0.665, H * 0.475, W * 0.25, T, -0.20, (-0.85, 0.55), "confused")
    ctx.save(); ctx.new_path(); ctx.arc(bx, by, br * 1.01, 0, 2 * math.pi); ctx.clip()
    dogview(ctx, base, (bx, by - br * 1.1, br * 1.2, br * 2.2))
    ctx.restore()
    ctx.new_path(); ctx.move_to(bx, by - br * 1.08); ctx.line_to(bx, by + br * 1.08); ctx.set_line_width(9 * U); rgba(ctx, WHITE, 1); ctx.stroke()
    pill(ctx, "YOU", bx - br * 0.52, by - br - H * 0.030, WHITE, 46)
    pill(ctx, "DOG", bx + br * 0.52, by - br - H * 0.030, YEL, 46)
    scrim(ctx, 0.40, 0.65)
    def fit(txt, size, emoji=None, maxw=W * 0.90):
        font(ctx, size * U); tw = ctx.text_extents(txt).width; ew = 0
        if emoji: ew = emo(emoji).get_width() * size * U * 0.92 / emo(emoji).get_height() + 75 * U
        f = min(1.0, maxw / (tw + ew)); return size * f, tw * f, ew * f
    sz, tw, _ = fit("DOGS CAN'T", 185)
    poster_text(ctx, "DOGS CAN'T", W * 0.5, H * 0.190, sz * U, WHITE)
    sz, tw, ew = fit("SEE RED", 215, "red")
    x0 = W * 0.5 - (tw + ew) / 2
    poster_text(ctx, "SEE RED", x0 + tw / 2, H * 0.283, sz * U, (1.0, 0.25, 0.25))
    draw_emoji(ctx, "red", x0 + tw + ew - (ew - 75 * U * sz / 215) / 2, H * 0.280, sz * U * 0.92)
    question_marks(ctx, W * 0.875, H * 0.375, 2.0, 0.0, 0.85, ((0, 0, 1.0, 0.0), (0.03, 0.065, 0.7, 0.0)))
    txt = "WHAT YOUR DOG SEES"; fs = 74 * U; font(ctx, fs)
    if ctx.text_extents(txt).width > W * 0.78: fs *= W * 0.78 / ctx.text_extents(txt).width; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 80 * U; h_ = fs * 1.9; y_ = H * 0.805
    glow(ctx, W * 0.5, y_, w_ * 0.6, GOLD, 0.35)
    rrect(ctx, W * 0.5 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, GOLD, 0.97); ctx.fill()
    text(ctx, txt, W * 0.5, y_, fs, DARK)
