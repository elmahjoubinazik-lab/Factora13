exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 061 (Short seul, 9:16, ≈ 32 s) — « hypnic jerk » (la secousse en s'endormant). Demande de Nazik (2026-12-04) :
# « un short viral ce soir, peut-être sur le corps humain, une question commune qui crée des interactions ».
# Même recette que les ép. 059–060 : dessins maison, personnage hyper mignon aux grands yeux (inventé, pas une personne réelle),
# un plan nouveau ≤ ~2 s, gros titres colorés, un enseignement concret à la fin, écran de fin automatique.
# Demande vérifiée (API YouTube search, 2026-12-04) : Shorts anglais « hypnic jerk » à 37,1 M, 7,1 M, 6,5 M, 3,1 M de vues.
# Faits : ~70 % des gens en ont déjà eu (Cleveland Clinic ; Wikipedia : ~70 % au moins une fois) ; cause non établie, une
# hypothèse = le cerveau interprète le relâchement musculaire de l'endormissement comme une chute ; bénin ; plus fréquent avec
# la caféine, le stress, le manque de sommeil (Sleep Foundation, Cleveland Clinic). Formulation prudente (« one idea is… »).
# Voix : Jessica via Runway (eleven_v4) ; mots horodatés par whisper.cpp (build/words.json ; « seven in ten » → « seven and ten »).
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
RED, ORANGE, BLUE, YEL = (0.93, 0.07, 0.09), (1.0, 0.50, 0.04), (0.08, 0.40, 1.0), (1.0, 0.84, 0.08)
BLUEL, GRN, REDL = (0.35, 0.70, 1.0), (0.40, 0.92, 0.38), (1.0, 0.30, 0.30)
SKIN, SKIN_D, HAIR, LINE = (1.0, 0.84, 0.70), (0.93, 0.66, 0.52), (0.40, 0.22, 0.12), (0.28, 0.14, 0.12)
PJ, PJ_D = (0.62, 0.36, 1.0), (0.42, 0.20, 0.80)            # pyjama violet à étoiles
CAP, CAP_D = (0.16, 0.50, 1.0), (0.08, 0.28, 0.75)            # bonnet de nuit bleu
BLK, BLK_D = (0.10, 0.80, 0.78), (0.03, 0.50, 0.55)           # couverture turquoise
WOOD, WOOD_D = (1.0, 0.45, 0.45), (0.78, 0.22, 0.30)           # tête de lit corail
BRAIN, BRAIN_D = (1.0, 0.58, 0.72), (0.86, 0.32, 0.50)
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
    """Petite mention discrète (« Simplified diagram »), au-dessus des sous-titres."""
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

def _blink(T, ph=0.0):
    u = (T + ph) % 3.4
    return math.sin(math.pi * u / 0.18) if u < 0.18 else 0.0

# ---------------------------------------------------------------- décor : chambre la nuit
import random as _rnd
_r = _rnd.Random(61)
WSTARS = [(_r.random(), _r.random(), _r.uniform(0.5, 1.2), _r.random() * 6.28) for _ in range(34)]
SKY = [(_r.random(), _r.random(), _r.uniform(0.4, 1.3), _r.random() * 6.28) for _ in range(70)]

def bedroom(ctx, T, tint=None):
    """Mur violet nuit à petites étoiles, fenêtre (lune + étoiles), lampe de chevet allumée, parquet, tapis rose."""
    hz = 0.66
    vgrad(ctx, (0.20, 0.16, 0.58), (0.42, 0.18, 0.66), 0, H * hz + 2)
    for (fx, fy, s, ph) in WSTARS:
        a = 0.35 + 0.25 * math.sin(T * 2.2 + ph)
        star_path(ctx, W * fx, H * hz * fy, 9 * U * s); rgba(ctx, GOLD, a); ctx.fill()
    # fenêtre
    x0, y0, ww, wh = W * 0.03, H * 0.175, W * 0.30, H * 0.16
    ctx.save(); rrect(ctx, x0, y0, ww, wh, 16 * U); ctx.clip()
    vgrad(ctx, (0.03, 0.05, 0.22), (0.10, 0.14, 0.42), y0, y0 + wh)
    for (fx, fy, s, ph) in SKY[:18]:
        circle(ctx, x0 + fx * ww, y0 + fy * wh, 3.5 * U * s, WHITE, 0.5 + 0.5 * math.sin(T * 3 + ph))
    mx, my = x0 + ww * 0.68, y0 + wh * 0.38
    glow(ctx, mx, my, ww * 0.35, (1, 0.95, 0.7), 0.45)
    circle(ctx, mx, my, ww * 0.15, (1.0, 0.95, 0.72), 1); circle(ctx, mx + ww * 0.07, my - ww * 0.04, ww * 0.13, (0.05, 0.08, 0.30), 1)
    ctx.restore()
    rrect(ctx, x0, y0, ww, wh, 16 * U); ctx.set_line_width(18 * U); rgba(ctx, (0.96, 0.92, 1.0), 1); ctx.stroke()
    ctx.rectangle(x0 + ww / 2 - 6 * U, y0, 12 * U, wh); rgba(ctx, (0.96, 0.92, 1.0), 1); ctx.fill()
    # lampe de chevet (droite)
    lx, ly = W * 0.92, H * 0.47
    glow(ctx, lx, ly - H * 0.02, W * 0.40, (1.0, 0.80, 0.35), 0.40)
    rrect(ctx, lx - W * 0.12, ly + H * 0.035, W * 0.24, H * 0.17, 14 * U); rgba(ctx, (0.95, 0.55, 0.25), 1); ctx.fill()
    ctx.rectangle(lx - 8 * U, ly - H * 0.01, 16 * U, H * 0.05); rgba(ctx, (0.95, 0.85, 0.6), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(lx - W * 0.05, ly - H * 0.07); ctx.line_to(lx + W * 0.05, ly - H * 0.07)
    ctx.line_to(lx + W * 0.09, ly); ctx.line_to(lx - W * 0.09, ly); ctx.close_path(); rgba(ctx, (1.0, 0.86, 0.45), 1); ctx.fill()
    # parquet + tapis
    vgrad(ctx, (0.62, 0.34, 0.24), (0.36, 0.17, 0.14), H * hz, H)
    for i in range(8):
        y = H * hz + (H * (1 - hz)) * (i / 8) ** 1.35
        ctx.rectangle(0, y, W, 4 * U); rgba(ctx, (0.25, 0.10, 0.08), 0.35); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.46, H * 0.86, W * 0.52, H * 0.07); rgba(ctx, (1.0, 0.45, 0.70), 1); ctx.fill()
    if tint: ctx.rectangle(0, 0, W, H); rgba(ctx, tint[0], tint[1]); ctx.fill()

BX = 0.46
def headboard(ctx):
    x0, x1, y0, y1 = W * (BX - 0.37), W * (BX + 0.37), H * 0.255, H * 0.52
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, W * 0.12)
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *mix(WOOD, WHITE, 0.15)); g.add_color_stop_rgb(1, *WOOD_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 0.55); ctx.stroke()
    rrect(ctx, x0 + W * 0.05, y0 + H * 0.025, x1 - x0 - W * 0.10, (y1 - y0) * 0.75, W * 0.09); ctx.set_line_width(8 * U); rgba(ctx, WHITE, 0.30); ctx.stroke()
    heart_path(ctx, W * BX, y0 + H * 0.040, W * 0.035); rgba(ctx, WHITE, 0.55); ctx.fill()
    # matelas (dessus en perspective)
    ctx.new_path(); ctx.move_to(W * (BX - 0.34), H * 0.43); ctx.line_to(W * (BX + 0.34), H * 0.43)
    ctx.line_to(W * (BX + 0.44), H * 0.72); ctx.line_to(W * (BX - 0.44), H * 0.72); ctx.close_path()
    rgba(ctx, (0.93, 0.90, 1.0), 1); ctx.fill()

def footboard(ctx):
    x0, x1, y0, y1 = W * (BX - 0.47), W * (BX + 0.47), H * 0.70, H * 0.80
    ctx.new_path(); ell(ctx, W * BX, H * 0.815, W * 0.50, H * 0.018); rgba(ctx, (0, 0, 0), 0.30); ctx.fill()
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 30 * U)
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *mix(WOOD, WHITE, 0.15)); g.add_color_stop_rgb(1, *WOOD_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 0.55); ctx.stroke()
    for f in (0.2, 0.4, 0.6, 0.8):
        rrect(ctx, x0 + (x1 - x0) * f - 8 * U, y0 + 22 * U, 16 * U, y1 - y0 - 44 * U, 8 * U); rgba(ctx, WHITE, 0.25); ctx.fill()

def heart_path(ctx, x, y, s):
    ctx.new_path(); ctx.move_to(x, y + s * 0.9)
    ctx.curve_to(x - s * 1.6, y - s * 0.1, x - s * 0.8, y - s * 1.2, x, y - s * 0.45)
    ctx.curve_to(x + s * 0.8, y - s * 1.2, x + s * 1.6, y - s * 0.1, x, y + s * 0.9); ctx.close_path()

def pillow(ctx, x, y, rx, ry, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); ctx.move_to(-rx, -ry * 0.7)
    ctx.curve_to(-rx * 0.5, -ry * 1.15, rx * 0.5, -ry * 1.15, rx, -ry * 0.7)
    ctx.curve_to(rx * 1.12, 0, rx * 1.12, 0, rx, ry * 0.7)
    ctx.curve_to(rx * 0.5, ry * 1.15, -rx * 0.5, ry * 1.15, -rx, ry * 0.7)
    ctx.curve_to(-rx * 1.12, 0, -rx * 1.12, 0, -rx, -ry * 0.7); ctx.close_path()
    g = cairo.LinearGradient(0, -ry, 0, ry); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.80, 0.78, 0.95)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, (0.45, 0.40, 0.70), 0.7); ctx.stroke()
    ctx.restore()

def quilt(ctx, path_fn, x0, y0, x1, y1, col=BLK, col_d=BLK_D, T=0.0):
    """Remplit la forme (path_fn) d'une couverture matelassée turquoise à étoiles."""
    path_fn(); g = cairo.LinearGradient(x0, y0, x1, y1); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.15)); g.add_color_stop_rgb(1, *col_d)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    st = (x1 - x0) / 6
    for i in range(-8, 9):
        ctx.new_path(); ctx.move_to(x0 + i * st, y0); ctx.line_to(x0 + i * st + (y1 - y0), y1); ctx.set_line_width(4 * U); rgba(ctx, WHITE, 0.18); ctx.stroke()
        ctx.new_path(); ctx.move_to(x1 - i * st, y0); ctx.line_to(x1 - i * st - (y1 - y0), y1); ctx.stroke()
    for i in range(-3, 9):
        for j in range(0, 8):
            sx = x0 + (i + 0.5 * (j % 2)) * st; sy = y0 + j * st * 0.95
            star_path(ctx, sx, sy + st * 0.5, st * 0.12); rgba(ctx, YEL, 0.85); ctx.fill()
    ctx.restore()
    path_fn(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 0.45); ctx.stroke()

# ---------------------------------------------------------------- le personnage (inventé) : tête, corps
def eye(ctx, ex, ey, s, mode, T, look=(0, 0), lid=0.0, sgn=1):
    if mode == "closed":
        ctx.new_path(); ctx.arc(ex, ey - 0.06 * s, 0.17 * s, 0.12 * math.pi, 0.88 * math.pi)
        ctx.set_line_width(0.055 * s); rgba(ctx, LINE, 1); ctx.stroke()
        for d in (-0.6, 0.0, 0.6):   # cils
            an = math.pi / 2 + d * 0.9 + (0.25 * sgn)
            px, py = ex + 0.17 * s * math.cos(an), ey - 0.06 * s + 0.17 * s * math.sin(an)
            ctx.new_path(); ctx.move_to(px, py); ctx.line_to(px + 0.07 * s * math.cos(an), py + 0.07 * s * math.sin(an)); ctx.set_line_width(0.035 * s); ctx.stroke()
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
        yl = ey - ry * 1.1 + 2.2 * ry * lid; bg_ = ry * 0.45 * math.sin(math.pi * clamp(lid))   # paupière arrondie (endormie)
        ctx.new_path(); ctx.move_to(ex - rx * 1.3, ey - ry * 1.4); ctx.line_to(ex + rx * 1.3, ey - ry * 1.4); ctx.line_to(ex + rx * 1.3, yl)
        ctx.curve_to(ex + rx * 0.5, yl + bg_, ex - rx * 0.5, yl + bg_, ex - rx * 1.3, yl); ctx.close_path(); ctx.set_source_rgb(*SKIN); ctx.fill()
        ctx.new_path(); ctx.move_to(ex + rx * 1.1, yl + bg_ * 0.15); ctx.curve_to(ex + rx * 0.5, yl + bg_, ex - rx * 0.5, yl + bg_, ex - rx * 1.1, yl + bg_ * 0.15)
        ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.restore()

def head(ctx, x, y, s, T, expr="open", tilt=0.0, look=(0, 0), lid=0.0, tip=(1.25, -0.15), capcol=CAP):
    """Tête du personnage (x, y = centre, s = rayon). expr : open | happy | sleep | shock | drowsy | tired | worried."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    lw = 0.035 * s
    for sgn in (-1, 1):   # oreilles
        circle(ctx, x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, SKIN_D, 1)
        ctx.new_path(); ctx.arc(x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, 0, 2 * math.pi); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        circle(ctx, x + sgn * 0.95 * s, y + 0.12 * s, 0.09 * s, (1.0, 0.62, 0.62), 1)
    ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.94 * s)
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.3 * s, 0.1 * s, x, y, 1.05 * s)
    g.add_color_stop_rgb(0, *mix(SKIN, WHITE, 0.30)); g.add_color_stop_rgb(0.75, *SKIN); g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    # cheveux : frange
    ctx.new_path(); ctx.move_to(x - 0.99 * s, y - 0.02 * s)
    ctx.curve_to(x - 1.02 * s, y - 0.95 * s, x + 1.02 * s, y - 0.95 * s, x + 0.99 * s, y - 0.02 * s)
    xs = [0.92, 0.62, 0.30, -0.02, -0.34, -0.66, -0.92]
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        ctx.curve_to(x + xa * s, y - 0.30 * s, x + (xa * 0.6 + xb * 0.4) * s, y - 0.50 * s, x + xb * s, y - (0.30 if i < len(xs) - 2 else 0.05) * s)
    ctx.close_path()
    g = cairo.LinearGradient(0, y - s, 0, y); g.add_color_stop_rgb(0, *mix(HAIR, WHITE, 0.15)); g.add_color_stop_rgb(1, *mix(HAIR, (0, 0, 0), 0.2))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.35 * s, y - 0.62 * s, 0.22 * s, 0.07 * s, -0.3); rgba(ctx, WHITE, 0.25); ctx.fill()
    # bonnet de nuit (pointe = tip, en unités de s par rapport au centre)
    tx, ty = x + tip[0] * s, y + tip[1] * s
    ctx.new_path(); ctx.move_to(x - 0.88 * s, y - 0.58 * s)
    ctx.curve_to(x - 0.80 * s, y - 1.55 * s, x + (tip[0] * 0.3) * s, y - 1.75 * s + min(0, tip[1]) * 0.3 * s, tx, ty)
    ctx.curve_to(x + (tip[0] * 0.55 + 0.25) * s, y - 1.05 * s, x + 0.75 * s, y - 0.95 * s, x + 0.88 * s, y - 0.58 * s); ctx.close_path()
    g = cairo.LinearGradient(x - s, 0, x + s, 0); g.add_color_stop_rgb(0, *mix(capcol, WHITE, 0.2)); g.add_color_stop_rgb(1, *mix(capcol, (0, 0, 0), 0.3))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.save(); ctx.clip()
    for (fx, fy, r) in ((-0.40, -1.05, 0.10), (0.15, -1.30, 0.09), (0.45, -0.85, 0.08), (-0.05, -0.80, 0.07), (tip[0] * 0.6, tip[1] * 0.6 - 0.6, 0.08)):
        star_path(ctx, x + fx * s, y + fy * s, r * s); rgba(ctx, YEL, 1); ctx.fill()
    ctx.restore()
    ctx.new_path(); ell(ctx, x, y - 0.60 * s, 0.98 * s, 0.17 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, tx, ty, 0.19 * s, WHITE, 1); ctx.new_path(); ctx.arc(tx, ty, 0.19 * s, 0, 2 * math.pi); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    # yeux
    mode = {"sleep": "closed", "shock": "shock"}.get(expr, "open")
    if expr == "drowsy": lid = max(lid, 0.55)
    if expr == "tired": lid = max(lid, 0.45)
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.40 * s, y + 0.12 * s
        eye(ctx, ex, ey, s, mode, T, look, lid, sgn)
        if expr == "tired":   # cernes
            ctx.new_path(); ctx.arc(ex, ey + 0.10 * s, 0.22 * s, 0.20 * math.pi, 0.80 * math.pi); ctx.set_line_width(0.05 * s); rgba(ctx, (0.55, 0.35, 0.75), 0.8); ctx.stroke()
        # sourcils
        if expr in ("shock",): a0, dy_ = 0.25, -0.30
        elif expr in ("worried", "tired"): a0, dy_ = -0.35, -0.20
        elif expr in ("sleep", "drowsy"): a0, dy_ = -0.12, -0.24
        else: a0, dy_ = 0.10, -0.22
        if expr != "sleep":
            bx_, by_ = ex, ey + (dy_ - 0.20) * s
            ctx.save(); ctx.translate(bx_, by_); ctx.rotate(sgn * a0)
            ctx.new_path(); ctx.move_to(-0.12 * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s, 0.04 * s, -0.04 * s, 0.12 * s, 0.02 * s)
            ctx.set_line_width(0.05 * s); rgba(ctx, HAIR, 1); ctx.stroke(); ctx.restore()
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.46 * s, 0.15 * s, 0.085 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.50); ctx.fill()
    # nez
    ctx.new_path(); ctx.arc(x, y + 0.36 * s, 0.06 * s, 0.1 * math.pi, 0.9 * math.pi); ctx.set_line_width(0.035 * s); rgba(ctx, SKIN_D, 1); ctx.stroke()
    # bouche
    my = y + 0.58 * s
    if expr == "shock":
        ctx.new_path(); ell(ctx, x, my + 0.04 * s, 0.15 * s, 0.19 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.save(); ctx.new_path(); ell(ctx, x, my + 0.04 * s, 0.15 * s, 0.19 * s); ctx.clip()
        ctx.new_path(); ell(ctx, x, my + 0.20 * s, 0.12 * s, 0.09 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill(); ctx.restore()
    elif expr == "happy":
        ctx.new_path(); ctx.move_to(x - 0.20 * s, my - 0.04 * s); ctx.curve_to(x - 0.14 * s, my + 0.24 * s, x + 0.14 * s, my + 0.24 * s, x + 0.20 * s, my - 0.04 * s); ctx.close_path()
        rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x, my + 0.13 * s, 0.09 * s, 0.05 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    elif expr in ("sleep", "drowsy"):
        ctx.new_path(); ctx.arc(x, my - 0.06 * s, 0.10 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
    elif expr in ("worried", "tired"):
        ctx.new_path(); ctx.move_to(x - 0.14 * s, my + 0.02 * s)
        for i in range(1, 5): ctx.line_to(x - 0.14 * s + 0.07 * s * i, my + (0.02 if i % 2 == 0 else -0.03) * s)
        ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.08 * s, 0.12 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1); ctx.stroke()
    if expr in ("worried", "shock", "tired"):   # goutte de sueur
        dx_, dy_ = x + 0.82 * s, y - 0.35 * s
        ctx.new_path(); ctx.move_to(dx_, dy_ - 0.14 * s); ctx.curve_to(dx_ + 0.10 * s, dy_, dx_ + 0.08 * s, dy_ + 0.10 * s, dx_, dy_ + 0.10 * s)
        ctx.curve_to(dx_ - 0.08 * s, dy_ + 0.10 * s, dx_ - 0.10 * s, dy_, dx_, dy_ - 0.14 * s); rgba(ctx, (0.55, 0.85, 1.0), 0.95); ctx.fill()
    ctx.restore()

def limb(ctx, pts, w, col):
    ctx.new_path(); ctx.move_to(*pts[0])
    if len(pts) == 3: ctx.curve_to(pts[1][0], pts[1][1], pts[1][0], pts[1][1], pts[2][0], pts[2][1])
    else: ctx.line_to(*pts[1])
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(w + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    ctx.set_line_width(w); rgba(ctx, col, 1); ctx.stroke()

def hand(ctx, x, y, r):
    circle(ctx, x, y, r * 1.12, LINE, 1); circle(ctx, x, y, r, SKIN, 1)

def torso(ctx, x, y, s):
    """Haut de pyjama (y = centre de la tête)."""
    t0, t1 = y + 0.80 * s, y + 2.15 * s
    ctx.new_path(); ctx.move_to(x - 0.55 * s, t0)
    ctx.curve_to(x - 0.95 * s, t0 + 0.10 * s, x - 0.85 * s, t1, x - 0.80 * s, t1)
    ctx.line_to(x + 0.80 * s, t1); ctx.curve_to(x + 0.85 * s, t1, x + 0.95 * s, t0 + 0.10 * s, x + 0.55 * s, t0); ctx.close_path()
    g = cairo.LinearGradient(x - s, 0, x + s, 0); g.add_color_stop_rgb(0, *PJ_D); g.add_color_stop_rgb(0.5, *PJ); g.add_color_stop_rgb(1, *PJ_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for (fx, fy) in ((-0.45, 1.25), (0.35, 1.10), (0.05, 1.70), (-0.55, 1.90), (0.55, 1.75)):
        star_path(ctx, x + fx * s, y + fy * s, 0.10 * s); rgba(ctx, YEL, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 0.42 * s, t0 - 0.02 * s); ctx.line_to(x, t0 + 0.35 * s); ctx.line_to(x + 0.42 * s, t0 - 0.02 * s)
    ctx.set_line_width(0.10 * s); rgba(ctx, WHITE, 1); ctx.stroke()

def sitter(ctx, x, y, s, T, expr="shock", arms="up", shake=1.0, tip=(1.25, -0.15)):
    """Personnage assis d'un coup (secousse) : bras en l'air, yeux écarquillés."""
    jx = shake * 0.035 * s * math.sin(T * 47); jy = shake * 0.025 * s * math.sin(T * 61)
    x += jx; y += jy
    torso(ctx, x, y, s)
    wig = 0.10 * s * math.sin(T * 18)
    for sgn in (-1, 1):
        sh_ = (x + sgn * 0.72 * s, y + 1.05 * s)
        if arms == "up":
            el = (x + sgn * 1.45 * s, y + 0.85 * s + sgn * wig); hd = (x + sgn * 1.55 * s, y - 0.25 * s - sgn * wig)
        else:
            el = (x + sgn * 1.15 * s, y + 1.65 * s); hd = (x + sgn * 1.05 * s, y + 2.05 * s)
        limb(ctx, [sh_, el, hd], 0.30 * s, PJ)
        hand(ctx, hd[0], hd[1], 0.17 * s)
    head(ctx, x, y, s, T, expr, 0.0, tip=tip)

def faller(ctx, x, y, s, T, rot=0.0):
    """Personnage qui tombe (rêve) : bras et jambes en l'air, bonnet qui s'envole."""
    ctx.save(); ctx.translate(x, y + 1.2 * s); ctx.rotate(rot); ctx.translate(-x, -(y + 1.2 * s))
    wig = math.sin(T * 14)
    for sgn in (-1, 1):   # jambes
        hp = (x + sgn * 0.40 * s, y + 2.05 * s)
        kn = (x + sgn * (0.95 + 0.10 * wig * sgn) * s, y + 2.55 * s)
        ft = (x + sgn * (0.80 - 0.15 * wig * sgn) * s, y + 3.25 * s)
        limb(ctx, [hp, kn, ft], 0.34 * s, PJ_D)
        ctx.new_path(); ell(ctx, ft[0] + sgn * 0.08 * s, ft[1] + 0.05 * s, 0.22 * s, 0.14 * s, sgn * 0.3); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()
    torso(ctx, x, y, s)
    for sgn in (-1, 1):
        sh_ = (x + sgn * 0.72 * s, y + 1.05 * s)
        el = (x + sgn * 1.40 * s, y + 0.70 * s); hd = (x + sgn * (1.40 + 0.12 * wig) * s, y - 0.35 * s)
        limb(ctx, [sh_, el, hd], 0.30 * s, PJ); hand(ctx, hd[0], hd[1], 0.17 * s)
    head(ctx, x, y, s, T, "shock", 0.0, tip=(0.55 + 0.15 * math.sin(T * 9), -2.05))
    ctx.restore()

def sleeper(ctx, T, x, y, s, expr="sleep", tilt=0.10, lid=0.0, jerk=0.0, hands=True, look=(0, 0), kick=0.0):
    """Personnage couché : tête sur l'oreiller, couverture jusqu'au cou, mains sur le bord."""
    pillow(ctx, x, y + 0.20 * s, 1.95 * s, 0.62 * s)
    hy = y - jerk * 0.25 * s
    head(ctx, x, hy, s, T, expr, tilt, look, lid)
    ty = y + 0.98 * s - jerk * 0.20 * s
    x0, x1, y1 = x - 1.85 * s, x + 1.85 * s, y + 5.0 * s
    def blank():
        ctx.new_path(); ctx.move_to(x0, ty + 0.10 * s)
        ctx.curve_to(x - 0.8 * s, ty - 0.12 * s, x + 0.8 * s, ty - 0.12 * s, x1, ty + 0.10 * s)
        ctx.line_to(x1 + 0.55 * s, y1); ctx.line_to(x0 - 0.55 * s, y1); ctx.close_path()
    quilt(ctx, blank, x0, ty, x1, y1, T=T)
    ctx.new_path(); ctx.move_to(x0 + 0.02 * s, ty + 0.12 * s); ctx.curve_to(x - 0.8 * s, ty - 0.10 * s, x + 0.8 * s, ty - 0.10 * s, x1 - 0.02 * s, ty + 0.12 * s)
    ctx.set_line_width(0.34 * s); rgba(ctx, (0.98, 0.96, 1.0), 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x, ty + 2.2 * s, 0.75 * s, 1.20 * s); rgba(ctx, WHITE, 0.10); ctx.fill()   # relief du corps
    if hands:
        for sgn in (-1, 1): hand(ctx, x + sgn * 0.62 * s, ty + 0.12 * s, 0.19 * s)
    if kick > 0:   # pied qui sort de la couverture
        fx_, fy_ = x1 + 0.10 * s, y + 3.2 * s - kick * 0.6 * s
        limb(ctx, [(x1 - 0.4 * s, y + 3.4 * s), (fx_ + 0.3 * s, fy_)], 0.34 * s, PJ_D)
        ctx.new_path(); ell(ctx, fx_ + 0.45 * s, fy_ - 0.05 * s, 0.24 * s, 0.15 * s, -0.5); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()

def zzz(ctx, x, y, T, a=1.0, n=3):
    for i in range(n):
        ph = (T * 0.55 + i / n) % 1
        draw_emoji(ctx, "zzz", x + 40 * U * math.sin(T * 1.5 + i) + ph * 90 * U, y - ph * H * 0.12, (70 + 50 * ph) * U, a * min(1, ph * 5) * (1 - ph))

def motion_lines(ctx, x, y, r, T, a=1.0, col=WHITE):
    for i in range(10):
        an = i * 2 * math.pi / 10 + 0.15
        ph = (T * 3 + i * 0.37) % 1
        r0, r1 = r * (1.0 + 0.25 * ph), r * (1.25 + 0.25 * ph)
        ctx.new_path(); ctx.move_to(x + r0 * math.cos(an), y + r0 * math.sin(an)); ctx.line_to(x + r1 * math.cos(an), y + r1 * math.sin(an))
        ctx.set_line_width(12 * U); rgba(ctx, col, a * (1 - ph)); ctx.stroke()

def flying_blanket(ctx, x, y, w, h, rot, T, lines=True):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    wv = 0.08 * h * math.sin(T * 9)
    def path():
        ctx.new_path(); ctx.move_to(-w / 2, -h / 2)
        ctx.curve_to(-w / 6, -h / 2 - h * 0.25 + wv, w / 6, -h / 2 + h * 0.25 - wv, w / 2, -h / 2)
        ctx.line_to(w / 2 + h * 0.1, h / 2)
        ctx.curve_to(w / 6, h / 2 + h * 0.25 + wv, -w / 6, h / 2 - h * 0.25 - wv, -w / 2 - h * 0.1, h / 2); ctx.close_path()
    quilt(ctx, path, -w / 2, -h / 2, w / 2, h / 2, T=T)
    ctx.restore()
    for i in range(3 if lines else 0):   # traits de vitesse
        yy = y + (i - 1) * h * 0.35
        ctx.new_path(); ctx.move_to(x - w * 0.62, yy + h * 0.5); ctx.line_to(x - w * 0.85, yy + h * 0.9); ctx.set_line_width(10 * U); rgba(ctx, WHITE, 0.7); ctx.stroke()

# ---------------------------------------------------------------- objets
def brain_char(ctx, x, y, s, T, mood="sleepy"):
    """Cerveau mignon (schéma simplifié) : contour en bosses, plis, grands yeux. mood : sleepy | alarm | calm."""
    alarm = mood == "alarm"
    jx = (0.02 * s * math.sin(T * 50)) if alarm else 0.0
    x += jx
    bumps = []
    for i in range(12):
        an = i * 2 * math.pi / 12
        bumps.append((x + 1.02 * s * math.cos(an), y - 0.05 * s + 0.74 * s * math.sin(an), 0.34 * s))
    def shapes():
        ctx.new_path(); ell(ctx, x, y - 0.05 * s, 1.05 * s, 0.78 * s)
        for (bx, by, br) in bumps: ctx.new_sub_path(); ctx.arc(bx, by, br, 0, 2 * math.pi)
    glow(ctx, x, y, 1.6 * s, (1.0, 0.2, 0.2) if alarm else BRAIN, 0.45)
    shapes(); ctx.set_line_width(0.09 * s); rgba(ctx, LINE, 1); ctx.stroke()
    shapes(); g = cairo.RadialGradient(x - 0.4 * s, y - 0.5 * s, 0.1 * s, x, y, 1.4 * s)
    g.add_color_stop_rgb(0, *mix(BRAIN, WHITE, 0.35)); g.add_color_stop_rgb(1, *BRAIN_D); ctx.set_source(g); ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.move_to(x, y - 0.95 * s); ctx.curve_to(x - 0.08 * s, y - 0.6 * s, x + 0.08 * s, y - 0.4 * s, x, y - 0.30 * s)
    ctx.set_line_width(0.05 * s); rgba(ctx, BRAIN_D, 1); ctx.stroke()
    for (fx, fy, an, ln) in ((-0.65, -0.55, 0.3, 0.35), (0.62, -0.55, -0.3, 0.35), (-0.95, 0.05, 1.2, 0.30), (0.95, 0.05, -1.2, 0.30), (-0.35, -0.75, 0.0, 0.25), (0.35, -0.75, 0.0, 0.25)):
        ctx.save(); ctx.translate(x + fx * s, y + fy * s); ctx.rotate(an)
        ctx.new_path(); ctx.move_to(-ln * s, 0); ctx.curve_to(-ln * 0.4 * s, -0.12 * s, ln * 0.2 * s, 0.12 * s, ln * s, -0.02 * s)
        ctx.set_line_width(0.05 * s); rgba(ctx, BRAIN_D, 1); ctx.stroke(); ctx.restore()
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.36 * s, y + 0.05 * s
        if alarm: eye(ctx, ex, ey, s * 0.95, "shock", T)
        else: eye(ctx, ex, ey, s * 0.95, "open", T, lid=0.62 if mood == "sleepy" else 0.0)
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.38 * s, 0.13 * s, 0.07 * s); rgba(ctx, (1.0, 0.30, 0.45), 0.55); ctx.fill()
    my = y + 0.48 * s
    if alarm:
        ctx.new_path(); ell(ctx, x, my, 0.12 * s, 0.15 * s); rgba(ctx, (0.45, 0.08, 0.12), 1); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.08 * s, 0.10 * s, 0.15 * math.pi, 0.85 * math.pi); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()

def bulb(ctx, x, y, r, T, on=1.0):
    if on > 0:
        glow(ctx, x, y, r * 3.2, YEL, 0.55 * on)
        for i in range(12):
            an = i * math.pi / 6 + T * 0.6
            ctx.new_path(); ctx.move_to(x + r * 1.35 * math.cos(an), y + r * 1.35 * math.sin(an)); ctx.line_to(x + r * 1.85 * math.cos(an), y + r * 1.85 * math.sin(an))
            ctx.set_line_width(16 * U); rgba(ctx, YEL, on); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, r, math.pi * 0.80, math.pi * 2.20)
    ctx.curve_to(x + r * 0.55, y + r * 0.95, x + r * 0.45, y + r * 1.15, x + r * 0.42, y + r * 1.30)
    ctx.line_to(x - r * 0.42, y + r * 1.30); ctx.curve_to(x - r * 0.45, y + r * 1.15, x - r * 0.55, y + r * 0.95, x + r * math.cos(math.pi * 0.80), y + r * math.sin(math.pi * 0.80)); ctx.close_path()
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r * 1.3)
    g.add_color_stop_rgb(0, 1, 1, 0.92); g.add_color_stop_rgb(1, *mix((0.85, 0.88, 0.95), YEL, on))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(10 * U); rgba(ctx, LINE, 0.8); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - r * 0.22, y + r * 1.25); ctx.line_to(x - r * 0.15, y + r * 0.2); ctx.line_to(x, y + r * 0.45); ctx.line_to(x + r * 0.15, y + r * 0.2); ctx.line_to(x + r * 0.22, y + r * 1.25)
    ctx.set_line_width(8 * U); rgba(ctx, ORANGE, 1); ctx.stroke()
    for i in range(3):
        rrect(ctx, x - r * 0.46, y + r * (1.30 + 0.17 * i), r * 0.92, r * 0.15, r * 0.06); rgba(ctx, (0.62, 0.64, 0.72) if i % 2 == 0 else (0.45, 0.47, 0.55), 1); ctx.fill()
    ctx.new_path(); ell(ctx, x - r * 0.40, y - r * 0.35, r * 0.16, r * 0.30, 0.5); rgba(ctx, WHITE, 0.7); ctx.fill()

def mug(ctx, x, y, w, T, steam=True, shake=0.0):
    x += shake * 10 * U * math.sin(T * 45); h = w * 1.05
    ctx.new_path(); ell(ctx, x, y + h * 0.52, w * 0.62, h * 0.07); rgba(ctx, (0, 0, 0), 0.30); ctx.fill()
    ctx.new_path(); ctx.arc(x + w * 0.50, y + h * 0.02, w * 0.25, -math.pi / 2, math.pi / 2); ctx.set_line_width(w * 0.10); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(w * 0.07); rgba(ctx, (0.95, 0.20, 0.30), 1); ctx.stroke()
    rrect(ctx, x - w / 2, y - h / 2, w, h, w * 0.12)
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0); g.add_color_stop_rgb(0, 1.0, 0.42, 0.45); g.add_color_stop_rgb(0.4, 1.0, 0.30, 0.38); g.add_color_stop_rgb(1, 0.72, 0.08, 0.20)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.rectangle(x - w / 2 + 5 * U, y + h * 0.05, w - 10 * U, h * 0.14); rgba(ctx, WHITE, 0.9); ctx.fill()
    heart_path(ctx, x, y + h * 0.12, h * 0.05); rgba(ctx, (1.0, 0.30, 0.38), 1); ctx.fill()
    ctx.new_path(); ell(ctx, x, y - h / 2 + h * 0.03, w * 0.46, h * 0.07); rgba(ctx, (0.40, 0.20, 0.08), 1); ctx.fill()
    ctx.new_path(); ell(ctx, x - w * 0.12, y - h / 2 + h * 0.02, w * 0.14, h * 0.025); rgba(ctx, (0.75, 0.50, 0.30), 0.8); ctx.fill()
    ctx.new_path(); ell(ctx, x - w * 0.30, y - h * 0.05, w * 0.06, h * 0.25); rgba(ctx, WHITE, 0.35); ctx.fill()
    if steam:
        for i in range(3):
            ph = (T * 0.8 + i / 3) % 1; sx = x + (i - 1) * w * 0.22
            ctx.new_path(); ctx.move_to(sx, y - h / 2 - 10 * U - ph * h * 0.25)
            for k in range(1, 6):
                ctx.line_to(sx + w * 0.06 * math.sin(k * 1.4 + T * 4 + i), y - h / 2 - 10 * U - ph * h * 0.25 - k * h * 0.09)
            ctx.set_line_width(14 * U); rgba(ctx, WHITE, 0.75 * (1 - ph)); ctx.stroke()

def aclock(ctx, x, y, r, hh, mm, T, ring=False, bells=True):
    jx = (8 * U * math.sin(T * 60)) if ring else 0; x += jx
    if bells:
        for sgn in (-1, 1):
            ctx.new_path(); ctx.arc(x + sgn * r * 0.62, y - r * 0.82, r * 0.30, math.pi, 2 * math.pi); ctx.close_path(); rgba(ctx, GOLD, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
            limb(ctx, [(x + sgn * r * 0.55, y + r * 0.80), (x + sgn * r * 0.78, y + r * 1.15)], 16 * U, (0.95, 0.30, 0.35))
        if ring:
            for sgn in (-1, 1):
                for k in range(3):
                    an = -math.pi / 2 + sgn * (0.75 + 0.22 * k)
                    ctx.new_path(); ctx.move_to(x + r * 1.20 * math.cos(an), y + r * 1.20 * math.sin(an)); ctx.line_to(x + r * 1.45 * math.cos(an), y + r * 1.45 * math.sin(an))
                    ctx.set_line_width(12 * U); rgba(ctx, WHITE, 0.9); ctx.stroke()
    circle(ctx, x, y, r * 1.06, LINE, 1)
    circle(ctx, x, y, r, (0.95, 0.30, 0.35), 1); circle(ctx, x, y, r * 0.84, WHITE, 1)
    for i in range(12):
        an = i * math.pi / 6
        ctx.new_path(); ctx.move_to(x + r * 0.72 * math.cos(an), y + r * 0.72 * math.sin(an)); ctx.line_to(x + r * 0.80 * math.cos(an), y + r * 0.80 * math.sin(an))
        ctx.set_line_width((10 if i % 3 == 0 else 5) * U); rgba(ctx, LINE, 1); ctx.stroke()
    ha = (hh % 12 + mm / 60) * math.pi / 6 - math.pi / 2; ma = mm * math.pi / 30 - math.pi / 2
    for (an, ln, lw) in ((ha, 0.45, 16), (ma, 0.66, 10)):
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + r * ln * math.cos(an), y + r * ln * math.sin(an)); ctx.set_line_width(lw * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, 14 * U, (0.95, 0.30, 0.35), 1)

def cloud(ctx, x, y, w, col=(0.45, 0.45, 0.58), a=1.0):
    pts = ((-0.30, 0.05, 0.24), (0.0, -0.10, 0.30), (0.30, 0.02, 0.25), (-0.12, 0.12, 0.22), (0.15, 0.12, 0.22))
    ctx.new_path()
    for (fx, fy, fr) in pts: ctx.new_sub_path(); ctx.arc(x + fx * w, y + fy * w, fr * w, 0, 2 * math.pi)
    ctx.set_line_width(10 * U); rgba(ctx, LINE, 0.6 * a); ctx.stroke()
    for (fx, fy, fr) in pts: ctx.new_sub_path(); ctx.arc(x + fx * w, y + fy * w, fr * w, 0, 2 * math.pi)
    rgba(ctx, col, a); ctx.fill()

def bolt(ctx, x, y, h, a=1.0, col=YEL):
    glow(ctx, x, y + h * 0.5, h * 0.8, col, 0.4 * a)
    ctx.new_path(); ctx.move_to(x + h * 0.10, y); ctx.line_to(x - h * 0.18, y + h * 0.55); ctx.line_to(x + h * 0.02, y + h * 0.55)
    ctx.line_to(x - h * 0.10, y + h); ctx.line_to(x + h * 0.25, y + h * 0.38); ctx.line_to(x + h * 0.04, y + h * 0.38); ctx.line_to(x + h * 0.20, y); ctx.close_path()
    rgba(ctx, col, a); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 0.6 * a); ctx.stroke()

def nosign(ctx, x, y, r, k):
    if k <= 0: return
    sc_ = 0.6 + 0.4 * ease(k) + 0.12 * math.sin(math.pi * clamp(k))
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    ctx.new_path(); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.set_line_width(r * 0.20); rgba(ctx, (0.95, 0.05, 0.12), k); ctx.stroke()
    ctx.new_path(); ctx.move_to(-r * 0.70, -r * 0.70); ctx.line_to(r * 0.70, r * 0.70); ctx.stroke()
    ctx.restore()

def gauge(ctx, x, yt, yb, w, lv, T):
    rrect(ctx, x - w / 2 - 8 * U, yt - 8 * U, w + 16 * U, yb - yt + 16 * U, w * 0.5); rgba(ctx, LINE, 0.9); ctx.fill()
    rrect(ctx, x - w / 2, yt, w, yb - yt, w * 0.45); rgba(ctx, (0.92, 0.94, 1.0), 0.95); ctx.fill()
    c = mix((0.25, 0.60, 1.0), (1.0, 0.20, 0.25), clamp(lv))
    hh = (yb - yt - 20 * U) * lv
    if hh > 0:
        glow(ctx, x, yb - hh, w * 1.2, c, 0.4)
        rrect(ctx, x - w / 2 + 10 * U, yb - 10 * U - hh, w - 20 * U, hh, (w - 20 * U) * 0.45); rgba(ctx, c, 1); ctx.fill()

def mini(ctx, x, y, s, T, jolt, col):
    """Petit dormeur de la grille « 7 sur 10 »."""
    pillow(ctx, x, y + 0.35 * s, 1.6 * s, 0.55 * s)
    jy = -0.35 * s * jolt * (1 + 0.15 * math.sin(T * 30))
    rrect(ctx, x - 1.45 * s, y + 0.95 * s, 2.9 * s, 1.2 * s, 0.35 * s); rgba(ctx, col, 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 0.6); ctx.stroke()
    head(ctx, x, y + jy, s, T, "shock" if jolt > 0.5 else "sleep", 0.0 if jolt > 0.5 else 0.12, capcol=col)
    rrect(ctx, x - 1.45 * s, y + 0.95 * s, 2.9 * s, 0.30 * s, 0.15 * s); rgba(ctx, WHITE, 0.95); ctx.fill()
    if jolt > 0: draw_emoji(ctx, "zap", x + 0.95 * s, y - 0.95 * s + jy, 1.0 * s * (0.6 + 0.4 * jolt), jolt)

# ---------------------------------------------------------------- plans
_TAG = [False]
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

SX, SY, SS = 0.46, 0.392, 0.140            # dormeur dans le lit
JX, JY, JS = 0.46, 0.345, 0.185            # personnage assis d'un coup (image 1)

def bed_sleeper(ctx, T, expr="sleep", lid=0.0, jerk=0.0, kick=0.0, tint=None, look=(0, 0)):
    bedroom(ctx, T); headboard(ctx)
    sleeper(ctx, T, W * SX, H * SY, W * SS, expr, 0.10 if expr in ("sleep", "drowsy") else 0.0, lid, jerk, look=look, kick=kick)
    footboard(ctx)
    if tint: ctx.rectangle(0, 0, W, H); rgba(ctx, tint[0], tint[1]); ctx.fill()

def sh_jolt(ctx, T, lt, k):
    """Image 1 : le personnage se redresse d'un coup, couverture et oreiller qui volent."""
    bedroom(ctx, T); headboard(ctx)
    flying_blanket(ctx, W * 0.79, H * 0.255, W * 0.46, H * 0.13, -0.32 + 0.05 * math.sin(T * 5), T)
    pillow(ctx, W * 0.13, H * 0.235 - 10 * U * math.sin(T * 6), W * 0.12, H * 0.042, 0.45 + 0.1 * math.sin(T * 4))
    glow(ctx, W * JX, H * JY, W * 0.48, (1.0, 0.95, 0.6), 0.40)
    motion_lines(ctx, W * JX, H * JY, W * 0.30, T, 0.9)
    sitter(ctx, W * JX, H * JY, W * JS, T, "shock", "up")
    def sheet():
        ctx.new_path(); ctx.move_to(W * (BX - 0.41), H * 0.535)
        ctx.curve_to(W * (BX - 0.15), H * 0.52, W * (BX + 0.15), H * 0.52, W * (BX + 0.41), H * 0.535)
        ctx.line_to(W * (BX + 0.45), H * 0.74); ctx.line_to(W * (BX - 0.45), H * 0.74); ctx.close_path()
    sheet(); g = cairo.LinearGradient(0, H * 0.5, 0, H * 0.74); g.add_color_stop_rgb(0, 0.98, 0.96, 1.0); g.add_color_stop_rgb(1, 0.78, 0.74, 0.95); ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(8 * U); rgba(ctx, LINE, 0.35); ctx.stroke()
    for f in (-0.18, 0.0, 0.18):   # plis
        ctx.new_path(); ctx.move_to(W * (BX + f), H * 0.56); ctx.curve_to(W * (BX + f + 0.03), H * 0.60, W * (BX + f - 0.02), H * 0.66, W * (BX + f * 1.4), H * 0.72)
        ctx.set_line_width(6 * U); rgba(ctx, (0.60, 0.55, 0.85), 0.6); ctx.stroke()
    footboard(ctx)
    for (x, y, an) in ((0.09, 0.45, -0.4), (0.84, 0.47, 0.4)):   # « ! »
        ctx.save(); ctx.translate(W * x, H * y); ctx.rotate(an); poster_text(ctx, "!", 0, 0, 150 * U, YEL); ctx.restore()
def sh_sleep(ctx, T, lt, k):
    bed_sleeper(ctx, T, "sleep")
    zzz(ctx, W * 0.66, H * 0.33, T)
def sh_fall(ctx, T, lt, k):
    vgrad(ctx, (0.32, 0.10, 0.62), (0.05, 0.12, 0.45))
    for (fx, fy, s, ph) in SKY:
        y = (fy - T * 0.9 * s) % 1.0
        if s < 0.8: circle(ctx, W * fx, H * y, 5 * U * s, WHITE, 0.8); continue
        g = cairo.LinearGradient(0, H * y, 0, H * y + 140 * U * s); g.add_color_stop_rgba(0, 0.85, 0.95, 1.0, 0.9); g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
        ctx.new_path(); ctx.move_to(W * fx, H * y); ctx.line_to(W * fx, H * y + 140 * U * s); ctx.set_line_width(6 * U * s); ctx.set_source(g); ctx.stroke()
        circle(ctx, W * fx, H * y, 6 * U * s, WHITE, 0.9)
    for i, (fx, w_) in enumerate(((0.12, 0.30), (0.85, 0.36), (0.30, 0.26), (0.72, 0.28))):
        y = H * (((0.15 + i * 0.27) - lt * 0.55) % 1.1 - 0.05)
        cloud(ctx, W * fx, y, W * w_, (0.88, 0.82, 1.0), 0.75)
    glow(ctx, W * 0.46, H * 0.42, W * 0.55, (0.75, 0.6, 1.0), 0.35)
    faller(ctx, W * 0.46, H * 0.365, W * 0.150, T, 0.20 * math.sin(T * 2.5))
def sh_kick(ctx, T, lt, k):
    jerk = math.exp(-((lt * 1.4) % 1) * 5)
    bed_sleeper(ctx, T, "shock", jerk=jerk)
    motion_lines(ctx, W * SX, H * SY, W * 0.26, T, jerk)
    for i, (x, y) in enumerate(((0.15, 0.50), (0.78, 0.53), (0.22, 0.64), (0.72, 0.65))):
        draw_emoji(ctx, "zap", W * x, H * y, 120 * U * (0.8 + 0.4 * jerk), clamp(0.35 + jerk * 2))
def sh_name(ctx, T, lt, k):
    g = cairo.RadialGradient(W * 0.46, H * 0.40, 10, W * 0.46, H * 0.40, H * 0.55)
    g.add_color_stop_rgb(0, 0.98, 0.78, 0.20); g.add_color_stop_rgb(0.45, 0.85, 0.25, 0.60); g.add_color_stop_rgb(1, 0.25, 0.08, 0.50)
    ctx.set_source(g); ctx.paint()
    for i in range(16):
        an = i * math.pi / 8 + T * 0.4
        ctx.new_path(); ctx.move_to(W * 0.46, H * 0.40); ctx.arc(W * 0.46, H * 0.40, H, an, an + math.pi / 16); ctx.close_path(); rgba(ctx, WHITE, 0.08); ctx.fill()
    sitter(ctx, W * 0.46, H * 0.355, W * 0.165, T, "shock", "up")
    for i in range(4):
        an = T * 2.2 + i * 1.57
        bolt(ctx, W * 0.46 + math.cos(an) * W * 0.40 - 40 * U, H * 0.42 + math.sin(an) * H * 0.14 - 70 * U, 140 * U, col=CYAN)
    pill(ctx, "say: HIP-nik", W * 0.46, H * 0.615, WHITE, 56, pk(T, T - lt + 0.15))
PEOPLE_COLS = [CAP, (1.0, 0.45, 0.30), (0.25, 0.80, 0.45), PINK, (0.95, 0.75, 0.15), (0.55, 0.40, 1.0), CYAN, (1.0, 0.35, 0.55), (0.35, 0.70, 0.95), (0.95, 0.55, 0.15)]
JOLT_ORDER = [0, 6, 2, 8, 4, 1, 7]
def sh_people(ctx, T, lt, k):
    vgrad(ctx, (0.08, 0.55, 0.60), (0.06, 0.18, 0.42))
    for i in range(10):
        r_, c_ = divmod(i, 5)
        x, y = W * (0.12 + 0.17 * c_), H * (0.335 + 0.165 * r_)
        a = pk(T, T - lt + 0.04 * i, 0.25)
        if a <= 0: continue
        jo = pk(T, T - lt + 0.45 + 0.16 * JOLT_ORDER.index(i), 0.12) if i in JOLT_ORDER else 0.0
        ctx.save(); ctx.translate(x, y); sc_ = 0.6 + 0.4 * ease(a); ctx.scale(sc_, sc_); ctx.translate(-x, -y)
        if jo > 0: glow(ctx, x, y, W * 0.10, YEL, 0.45 * jo)
        mini(ctx, x, y, W * 0.056, T, jo, PEOPLE_COLS[i]); ctx.restore()
    n = sum(1 for j in range(7) if lt >= 0.45 + 0.16 * j)
    if n:
        bx, by = W * 0.46, H * 0.645
        rrect(ctx, bx - W * 0.17, by - 70 * U, W * 0.34, 140 * U, 70 * U); rgba(ctx, GOLD, 1); ctx.fill()
        text(ctx, f"{n} / 10", bx, by, 100 * U, DARK)
def sh_drowsy(ctx, T, lt, k):
    bed_sleeper(ctx, T, "open", lid=clamp(0.15 + lt / 1.1))
    zzz(ctx, W * 0.68, H * 0.33, T, clamp(lt * 2))
def sh_muscle(ctx, T, lt, k):
    vgrad(ctx, (0.12, 0.35, 0.85), (0.05, 0.08, 0.35))
    for i in range(4):   # ondes de relâchement
        ph = (T * 0.7 + i / 4) % 1
        ctx.new_path(); ell(ctx, W * 0.62, H * 0.52, W * (0.20 + 0.25 * ph), H * (0.10 + 0.12 * ph)); ctx.set_line_width(10 * U); rgba(ctx, (0.6, 0.85, 1.0), 0.5 * (1 - ph)); ctx.stroke()
    sleeper(ctx, T, W * 0.62, H * 0.36, W * 0.115, "sleep", 0.10)
    lv = lerp(0.92, 0.10, ease(clamp((lt - 0.15) / 0.9)))
    gauge(ctx, W * 0.17, H * 0.30, H * 0.64, W * 0.15, lv, T)
    pill(ctx, "MUSCLE TENSION", W * 0.20, H * 0.262, WHITE, 36)
    for i in range(3):   # chevrons qui descendent
        ph = (T * 1.3 + i / 3) % 1; yy = H * (0.36 + 0.20 * ph)
        ctx.new_path(); ctx.move_to(W * 0.28, yy - 40 * U); ctx.line_to(W * 0.32, yy); ctx.line_to(W * 0.36, yy - 40 * U)
        ctx.set_line_width(18 * U); rgba(ctx, GOLD, 0.95 * (1 - ph)); ctx.stroke()
    _TAG[0] = "Simplified illustration"
def sh_lab(ctx, T, lt, k):
    vgrad(ctx, (0.10, 0.62, 0.62), (0.04, 0.20, 0.35))
    for i in range(12):
        ctx.rectangle(W * i / 11, 0, 3 * U, H); ctx.rectangle(0, H * i / 11, W, 3 * U); rgba(ctx, WHITE, 0.07); ctx.fill()
    glow(ctx, W * 0.46, H * 0.44, W * 0.45, (0.7, 1.0, 0.95), 0.25)
    sleeper(ctx, T, W * 0.46, H * 0.43, W * 0.115, "sleep", 0.10)
    for i, (x, y, col, sz, ph) in enumerate(((0.18, 0.33, GOLD, 260, 0.0), (0.78, 0.31, PINK, 300, 0.25), (0.83, 0.56, CYAN, 220, 0.5), (0.12, 0.58, GOLD, 200, 0.75))):
        a = pk(T, T - lt + 0.2 + ph * 0.8, 0.25)
        if a <= 0: continue
        ctx.save(); ctx.translate(W * x, H * y + 15 * U * math.sin(T * 3 + i)); ctx.rotate(0.15 * math.sin(T * 2 + i)); sc_ = 0.6 + 0.4 * ease(a); ctx.scale(sc_, sc_)
        glow(ctx, 0, 0, sz * U * 0.6, col, 0.35); poster_text(ctx, "?", 0, 0, sz * U, col); ctx.restore()
def sh_idea(ctx, T, lt, k):
    g = cairo.RadialGradient(W * 0.46, H * 0.42, 10, W * 0.46, H * 0.42, H * 0.6)
    g.add_color_stop_rgb(0, 1.0, 0.70, 0.20); g.add_color_stop_rgb(1, 0.55, 0.10, 0.45); ctx.set_source(g); ctx.paint()
    on = pk(T, T - lt + 0.12, 0.15)
    bulb(ctx, W * 0.46, H * 0.39, W * 0.19, T, on)
    for i in range(6):
        an = T * 1.2 + i * 1.047
        draw_emoji(ctx, "sparkles", W * 0.46 + math.cos(an) * W * 0.38, H * 0.42 + math.sin(an) * H * 0.18, 80 * U, on)
def sh_brain(ctx, T, lt, k):
    vgrad(ctx, (0.62, 0.22, 0.75), (0.18, 0.06, 0.38))
    brain_char(ctx, W * 0.46, H * 0.43, W * 0.25, T, "sleepy")
    zzz(ctx, W * 0.74, H * 0.44, T)
    _TAG[0] = "Simplified illustration"
def sh_alarm(ctx, T, lt, k):
    fl = 0.5 + 0.5 * math.sin(T * 16)
    vgrad(ctx, mix((0.75, 0.08, 0.25), (1.0, 0.25, 0.25), fl), (0.35, 0.03, 0.22))
    for i in range(3):
        ph = (T * 1.8 + i / 3) % 1
        ctx.new_path(); ctx.arc(W * 0.40, H * 0.50, W * (0.30 + 0.25 * ph), 0, 2 * math.pi); ctx.set_line_width(14 * U); rgba(ctx, (1, 0.6, 0.6), 0.5 * (1 - ph)); ctx.stroke()
    brain_char(ctx, W * 0.38, H * 0.50, W * 0.21, T, "alarm")
    a = pk(T, T - lt + 0.15, 0.25)
    if a > 0:   # bulle de pensée : « je tombe ! »
        bx, by, br = W * 0.73, H * 0.30, W * 0.19
        for (dx, dy, rr) in ((-0.30, 0.95, 0.10), (-0.18, 0.75, 0.15)):
            circle(ctx, bx + dx * br * 2, by + dy * br * 1.2, rr * br, WHITE, a)
        ctx.save(); ctx.translate(bx, by); sc_ = 0.6 + 0.4 * ease(a); ctx.scale(sc_, sc_)
        circle(ctx, 0, 0, br * 1.04, LINE, a); circle(ctx, 0, 0, br, (0.86, 0.90, 1.0), a)
        ctx.new_path(); ctx.arc(0, 0, br * 0.96, 0, 2 * math.pi); ctx.clip()
        ctx.rectangle(-br, -br, 2 * br, 2 * br); g = cairo.LinearGradient(0, -br, 0, br); g.add_color_stop_rgb(0, 0.60, 0.50, 1.0); g.add_color_stop_rgb(1, 0.25, 0.15, 0.65); ctx.set_source(g); ctx.fill()
        for i in range(8):
            y = ((i * 0.27 - T * 1.2) % 1.0) * 2 * br - br
            ctx.new_path(); ctx.move_to(-br * 0.8 + i * br * 0.22, y); ctx.line_to(-br * 0.8 + i * br * 0.22, y + 40 * U); ctx.set_line_width(5 * U); rgba(ctx, WHITE, 0.6); ctx.stroke()
        faller(ctx, 0, -br * 0.38, br * 0.27, T, 0.2 * math.sin(T * 3))
        ctx.restore()
    _TAG[0] = "Simplified illustration"
def sh_harmless(ctx, T, lt, k):
    bed_sleeper(ctx, T, "sleep")
    zzz(ctx, W * 0.66, H * 0.33, T)
    a = pk(T, T - lt + 0.10, 0.25)
    if a > 0:
        ctx.save(); ctx.translate(W * 0.80, H * 0.30); sc_ = 0.5 + 0.5 * ease(a) + 0.15 * math.sin(math.pi * a); ctx.scale(sc_, sc_)
        glow(ctx, 0, 0, 200 * U, GRN, 0.5); draw_emoji(ctx, "check", 0, 0, 200 * U); ctx.restore()
    for i in range(5):
        an = T * 1.0 + i * 1.256
        draw_emoji(ctx, "sparkles", W * 0.46 + math.cos(an) * W * 0.36, H * 0.42 + math.sin(an) * H * 0.10, 70 * U, 0.9)
def sh_caffeine(ctx, T, lt, k):
    g = cairo.RadialGradient(W * 0.46, H * 0.45, 10, W * 0.46, H * 0.45, H * 0.55)
    g.add_color_stop_rgb(0, 1.0, 0.72, 0.35); g.add_color_stop_rgb(1, 0.45, 0.16, 0.10); ctx.set_source(g); ctx.paint()
    mug(ctx, W * 0.44, H * 0.46, W * 0.40, T, shake=1.0)
    for i in range(4):
        an = T * 2.5 + i * 1.57
        bolt(ctx, W * 0.46 + math.cos(an) * W * 0.38 - 30 * U, H * 0.44 + math.sin(an) * H * 0.15 - 55 * U, 110 * U)
def sh_stress(ctx, T, lt, k):
    bed_sleeper(ctx, T, "worried", look=(0, -0.6), tint=((0.05, 0.0, 0.15), 0.25))
    cloud(ctx, W * 0.46, H * 0.235, W * 0.40, (0.42, 0.42, 0.55))
    fl = 1.0 if math.sin(T * 13) > 0.2 else 0.25
    bolt(ctx, W * 0.40, H * 0.265, 150 * U, fl); bolt(ctx, W * 0.56, H * 0.27, 120 * U, 1.25 - fl)
    draw_emoji(ctx, "stressed", W * 0.83, H * 0.47, 130 * U)
def sh_tired(ctx, T, lt, k):
    vgrad(ctx, (0.08, 0.10, 0.40), (0.02, 0.03, 0.15))
    for (fx, fy, s, ph) in SKY[:40]:
        circle(ctx, W * fx, H * 0.7 * fy, 4 * U * s, WHITE, 0.4 + 0.4 * math.sin(T * 3 + ph))
    glow(ctx, W * 0.46, H * 0.33, W * 0.4, (1.0, 0.4, 0.4), 0.3)
    aclock(ctx, W * 0.46, H * 0.33, W * 0.16, 3, 0, T, ring=True)
    pill(ctx, "3:00 AM", W * 0.46, H * 0.465, GOLD, 52)
    sleeper(ctx, T, W * 0.46, H * 0.575, W * 0.10, "tired", 0.0, hands=True)
def sh_more(ctx, T, lt, k):
    g = cairo.RadialGradient(W * 0.46, H * 0.45, 10, W * 0.46, H * 0.45, H * 0.6)
    g.add_color_stop_rgb(0, 0.70, 0.35, 1.0); g.add_color_stop_rgb(1, 0.15, 0.04, 0.38); ctx.set_source(g); ctx.paint()
    motion_lines(ctx, W * 0.46, H * 0.43, W * 0.24, T, 0.9)
    sitter(ctx, W * 0.46, H * 0.40, W * 0.13, T, "shock", "up")
    items = ((0.17, 0.30), (0.78, 0.30), (0.80, 0.60))
    for i, (x, y) in enumerate(items):
        a = pk(T, T - lt + 0.10 + 0.18 * i, 0.25)
        if a <= 0: continue
        ctx.save(); ctx.translate(W * x, H * y + 12 * U * math.sin(T * 4 + i)); sc_ = 0.5 + 0.5 * ease(a); ctx.scale(sc_, sc_)
        circle(ctx, 0, 0, W * 0.12, WHITE, 0.92)
        if i == 0: mug(ctx, -W * 0.01, W * 0.01, W * 0.12, T, steam=False)
        elif i == 1:
            cloud(ctx, 0, -W * 0.01, W * 0.15); bolt(ctx, -W * 0.01, W * 0.015, W * 0.07)
        else: aclock(ctx, 0, W * 0.012, W * 0.065, 3, 0, T, bells=True)
        ctx.restore()
    for i in range(5):
        if math.sin(T * 11 + i * 1.7) > 0.3: bolt(ctx, W * (0.12 + 0.17 * i), H * (0.56 + 0.04 * (i % 2)), 120 * U)
def sh_nocoffee(ctx, T, lt, k):
    vgrad(ctx, (1.0, 0.55, 0.30), (0.40, 0.12, 0.55))
    circle(ctx, W * 0.80, H * 0.30, W * 0.08, (1.0, 0.95, 0.72), 1); circle(ctx, W * 0.83, H * 0.29, W * 0.07, (0.85, 0.42, 0.40), 1)
    mug(ctx, W * 0.44, H * 0.47, W * 0.36, T)
    nosign(ctx, W * 0.45, H * 0.45, W * 0.29, pk(T, T - lt + 0.25, 0.30))
    pill(ctx, "AFTERNOON & EVENING", W * 0.46, H * 0.655, WHITE, 40, pk(T, T - lt + 0.5))
CLOCK_DAYS = "MTWTFSS"
def sh_bedtime(ctx, T, lt, k):
    vgrad(ctx, (0.12, 0.25, 0.75), (0.04, 0.06, 0.30))
    for (fx, fy, s, ph) in SKY[:40]:
        circle(ctx, W * fx, H * 0.7 * fy, 4 * U * s, WHITE, 0.4 + 0.4 * math.sin(T * 3 + ph))
    glow(ctx, W * 0.46, H * 0.38, W * 0.45, (0.5, 0.8, 1.0), 0.30)
    aclock(ctx, W * 0.46, H * 0.385, W * 0.19, 10, 30, T, ring=False, bells=False)
    draw_emoji(ctx, "moon", W * 0.62, H * 0.27, 120 * U)
    for i, ch in enumerate(CLOCK_DAYS):
        x = W * (0.10 + 0.12 * i); y = H * 0.595
        a = pk(T, T - lt + 0.15 + 0.13 * i, 0.20)
        circle(ctx, x, y, 66 * U, LINE, 1); circle(ctx, x, y, 60 * U, mix((0.30, 0.35, 0.60), GRN, a), 1)
        text(ctx, ch, x, y, 64 * U, WHITE if a < 0.5 else DARK)
        if a > 0.5: draw_emoji(ctx, "check", x + 42 * U, y - 46 * U, 54 * U, a)
def sh_final(ctx, T, lt, k):
    bed_sleeper(ctx, T, "sleep")
    zzz(ctx, W * 0.70, H * 0.47, T)
    for i in range(6):
        ph = (T * 0.5 + i / 6) % 1; side = (i * 0.618) % 1
        x = W * (0.06 + 0.12 * side if i % 2 else 0.80 + 0.12 * side); y = H * (0.62 - 0.30 * ph)
        draw_emoji(ctx, "heart" if i % 3 else "sparkles", x, y, (60 + 20 * (i % 3)) * U, min(1, ph * 4) * (1 - ph))

A_, B_, C_, D_ = WT("off") - 0.05, WT("suddenly") - 0.05, WT("falling", 0) - 0.05, WT("that", 0) - 0.05
E_, F_, G_, H_ = WT("hypnic") - 0.10, WT("about") - 0.05, WT("as") - 0.05, WT("your", 0) - 0.05
I_, J_, K_, L_ = WT("scientists") - 0.05, WT("why") - 0.05, WT("but", 0) - 0.05, WT("your", 1) - 0.05
M_, N_, O_, P_ = WT("mistakes") - 0.05, WT("and", 2) - 0.05, WT("it's") - 0.05, WT("but", 1) - 0.05
Q_, R_, S_, T_ = WT("stress") - 0.05, WT("too") - 0.05, WT("can") - 0.05, WT("so") - 0.05
U_, V_ = WT("keep") - 0.05, WT("does") - 0.05

SHOTS = [
    (0.0, _zoomed(sh_jolt, (1.08, 1.12), 0.46, 0.36)),         # image 1 : secousse, couverture qui vole
    (A_,  _zoomed(sh_sleep, (1.10, 1.0), 0.46, 0.40)),         # on s'endort…
    (B_,  sh_fall),                                            # … on tombe !
    (C_,  _zoomed(sh_jolt, (1.20, 1.28), 0.46, 0.33)),         # secousse (gros plan)
    (D_,  _zoomed(sh_kick, (1.0, 1.05), 0.46, 0.45)),          # cette secousse…
    (E_,  sh_name),                                            # … s'appelle « hypnic jerk »
    (F_,  sh_people),                                          # 7 personnes sur 10
    (G_,  _zoomed(sh_drowsy, (1.12, 1.22), 0.46, 0.40)),       # en s'endormant
    (H_,  sh_muscle),                                          # les muscles se relâchent vite
    (I_,  sh_lab),                                             # les scientifiques ne savent pas
    (J_,  _zoomed(sh_lab, (1.22, 1.30), 0.50, 0.42, off=1.6)),
    (K_,  sh_idea),                                            # une hypothèse
    (L_,  _zoomed(sh_brain, (1.0, 1.08), 0.46, 0.45)),         # ton cerveau
    (M_,  sh_alarm),                                           # croit que tu tombes
    (N_,  _zoomed(sh_jolt, (1.10, 1.16), 0.46, 0.36)),         # et te réveille d'un coup
    (O_,  _zoomed(sh_harmless, (1.0, 1.05), 0.46, 0.42)),      # sans danger
    (P_,  sh_caffeine),                                        # caféine
    (Q_,  sh_stress),                                          # stress
    (R_,  sh_tired),                                           # trop peu de sommeil
    (S_,  sh_more),                                            # = plus de secousses
    (T_,  _zoomed(sh_nocoffee, (1.0, 1.05), 0.46, 0.45)),      # pas de café tard
    (U_,  sh_bedtime),                                         # même heure de coucher
    (V_,  _zoomed(sh_final, (1.06, 1.0), 0.46, 0.42)),         # retour au lit de l'image 1, sommeil paisible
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
    title(ctx, "WHOA!", Y1, 220, YEL, show(-1, A_), "whoa")
    title(ctx, "DRIFTING OFF…", Y1, 145, CYAN, show(A_, B_), "sleep")
    title(ctx, "FALLING!", Y1, 200, CORAL, show(B_, C_), "scream")
    title(ctx, "JOLT!", Y1, 220, YEL, show(C_, D_), "zap")
    title(ctx, "IT HAS A NAME", Y1, 150, WHITE, show(D_, E_))
    title(ctx, "HYPNIC JERK", Y1, 165, GOLD, show(E_, F_), "zap")
    title(ctx, "7 IN 10 PEOPLE", Y1, 160, GRN, show(F_, G_))
    title(ctx, "FALLING ASLEEP", Y1, 145, WHITE, show(G_, H_), "sleep")
    title(ctx, "MUSCLES RELAX", Y1, 150, CYAN, show(H_, I_), "relieved")
    title(ctx, "SCIENTISTS", Y1, 165, WHITE, show(I_, K_), "microscope")
    title(ctx, "AREN'T SURE WHY", Y2, 125, GOLD, show(WT("aren't") - 0.05, K_))
    title(ctx, "ONE IDEA", Y1, 180, YEL, show(K_, M_), "bulb")
    title(ctx, "YOUR BRAIN", Y2, 135, PINK, show(L_, M_), "brain")
    title(ctx, "“I'M FALLING!”", Y1, 145, CORAL, show(M_, N_), "scream")
    title(ctx, "JERKS YOU AWAKE", Y1, 140, YEL, show(N_, O_), "zap")
    title(ctx, "HARMLESS", Y1, 190, GRN, show(O_, P_), "check")
    title(ctx, "CAFFEINE", Y1, 190, GOLD, show(P_, Q_), "coffee")
    title(ctx, "STRESS", Y1, 210, CORAL, show(Q_, R_), "stressed")
    title(ctx, "TOO LITTLE SLEEP", Y1, 135, WHITE, show(R_, S_), "clock")
    title(ctx, "= MORE JOLTS", Y1, 165, YEL, show(S_, T_), "zap")
    # la leçon, en grand, jusqu'à l'écran de fin
    title(ctx, "NO LATE COFFEE", H * 0.100, 150, WHITE, pk(T, T_) * e, "nocoffee")
    title(ctx, "SAME BEDTIME", H * 0.178, 155, GRN, pk(T, U_) * e, "bed")
    a = pk(T, V_ + 0.1) * e
    if a > 0:
        pill(ctx, "HAPPENS TO YOU?", W * 0.43, H * 0.262, GOLD, 50, a)
        draw_emoji(ctx, "point", W * 0.80, H * 0.262, 90 * U, a)

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = False
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    if _TAG[0]: tag(ctx, _TAG[0])
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "name", "why", "harmless", "lesson")}
SHORT_SCENES = ["hook", "name", "why", "harmless", "lesson"]

def cover(ctx):
    """Affiche B (demande de Nazik, 2026-12-04 : « change la miniature… parle de sensation de tomber ») : le personnage qui tombe
    dans le ciel du rêve, oreiller et couverture qui s'envolent, « THAT FALLING / FEELING 😱 », bandeau « IT HAS A NAME ».
    COVER_VARIANT=A redonne la 1re affiche (« THAT JOLT / HAS A NAME »). Tout l'essentiel entre 14 % et 86 % de H."""
    if os.environ.get("COVER_VARIANT") == "A": return cover_a(ctx)
    T = 0.42
    g = cairo.RadialGradient(W * 0.48, H * 0.48, 10, W * 0.48, H * 0.48, H * 0.62)
    g.add_color_stop_rgb(0, 0.62, 0.36, 1.0); g.add_color_stop_rgb(0.55, 0.30, 0.12, 0.70); g.add_color_stop_rgb(1, 0.06, 0.08, 0.38)
    ctx.set_source(g); ctx.paint()
    for (fx, fy, s_, ph) in SKY:   # étoiles qui filent vers le haut (on tombe)
        y = fy
        if s_ < 0.8: circle(ctx, W * fx, H * y, 5 * U * s_, WHITE, 0.85); continue
        gg = cairo.LinearGradient(0, H * y, 0, H * y + 190 * U * s_); gg.add_color_stop_rgba(0, 0.9, 0.97, 1.0, 0.95); gg.add_color_stop_rgba(1, 1, 1, 1, 0.0)
        ctx.new_path(); ctx.move_to(W * fx, H * y); ctx.line_to(W * fx, H * y + 190 * U * s_); ctx.set_line_width(7 * U * s_); ctx.set_source(gg); ctx.stroke()
        circle(ctx, W * fx, H * y, 7 * U * s_, WHITE, 0.95)
    for (fx, fy, w_) in ((0.10, 0.62, 0.34), (0.90, 0.40, 0.36), (0.86, 0.80, 0.30), (0.14, 0.36, 0.24)):
        cloud(ctx, W * fx, H * fy, W * w_, (0.88, 0.82, 1.0), 1.0)
    pillow(ctx, W * 0.16, H * 0.505, W * 0.11, H * 0.038, -0.55)
    flying_blanket(ctx, W * 0.82, H * 0.625, W * 0.36, H * 0.10, 0.45, T, lines=False)
    glow(ctx, W * 0.48, H * 0.54, W * 0.55, (1.0, 0.92, 0.65), 0.45)
    faller(ctx, W * 0.48, H * 0.468, W * 0.158, T, 0.10)
    scrim(ctx, 0.42, 0.62)
    def fit(txt, size, emoji=None, maxw=W * 0.90):
        font(ctx, size * U); tw = ctx.text_extents(txt).width; ew = 0
        if emoji: ew = emo(emoji).get_width() * size * U * 0.92 / emo(emoji).get_height() + 75 * U
        f = min(1.0, maxw / (tw + ew)); return size * f, tw * f, ew * f
    # 3 lignes (demande de Nazik, 2026-12-04 : « rajoute in bed dans la miniature »)
    sz, tw, _ = fit("THAT FALLING", 190)
    poster_text(ctx, "THAT FALLING", W * 0.5, H * 0.166, sz * U, YEL)
    sz, tw, _ = fit("FEELING", 180)
    poster_text(ctx, "FEELING", W * 0.5, H * 0.253, sz * U, WHITE)
    sz, tw, ew = fit("IN BED", 180, "scream")
    x0 = W * 0.5 - (tw + ew) / 2
    poster_text(ctx, "IN BED", x0 + tw / 2, H * 0.340, sz * U, CYAN)
    draw_emoji(ctx, "scream", x0 + tw + ew - (ew - 75 * U * sz / 180) / 2, H * 0.337, sz * U * 0.92)
    txt = "IT HAS A NAME"; fs = 86 * U; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 90 * U; h_ = fs * 1.9; y_ = H * 0.815
    glow(ctx, W * 0.5, y_, w_ * 0.6, GOLD, 0.40)
    rrect(ctx, W * 0.5 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, GOLD, 0.97); ctx.fill()
    text(ctx, txt, W * 0.5, y_, fs, DARK)

def cover_a(ctx):
    """1re affiche : « THAT JOLT / HAS A NAME 😳 », le personnage qui se redresse d'un coup, bandeau « 7 IN 10 PEOPLE GET IT »."""
    T = 0.37
    ctx.save(); ctx.translate(W * 0.46, H * 0.50); ctx.scale(1.15, 1.15); ctx.translate(-W * 0.46, -H * 0.435)
    sh_jolt(ctx, T, 0.0, 0.0)
    ctx.restore()
    scrim(ctx, 0.40, 0.65)
    def fit(txt, size, emoji=None, maxw=W * 0.90):
        font(ctx, size * U); tw = ctx.text_extents(txt).width; ew = 0
        if emoji: ew = emo(emoji).get_width() * size * U * 0.92 / emo(emoji).get_height() + 75 * U
        f = min(1.0, maxw / (tw + ew)); return size * f, tw * f, ew * f
    sz, tw, _ = fit("THAT JOLT", 225)
    poster_text(ctx, "THAT JOLT", W * 0.5, H * 0.185, sz * U, YEL)
    sz, tw, ew = fit("HAS A NAME", 185, "whoa")
    x0 = W * 0.5 - (tw + ew) / 2
    poster_text(ctx, "HAS A NAME", x0 + tw / 2, H * 0.280, sz * U, WHITE)
    draw_emoji(ctx, "whoa", x0 + tw + ew - (ew - 75 * U * sz / 185) / 2, H * 0.277, sz * U * 0.92)
    txt = "7 IN 10 PEOPLE GET IT"; fs = 74 * U; font(ctx, fs)
    if ctx.text_extents(txt).width > W * 0.80: fs *= W * 0.80 / ctx.text_extents(txt).width; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 80 * U; h_ = fs * 1.9; y_ = H * 0.805
    glow(ctx, W * 0.5, y_, w_ * 0.6, GOLD, 0.35)
    rrect(ctx, W * 0.5 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, GOLD, 0.97); ctx.fill()
    text(ctx, txt, W * 0.5, y_, fs, DARK)
