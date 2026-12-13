exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 070 (Short seul, 9:16, ≈ 2 min 23) — « Your Shower Can't Stop Armpit Smell 😳 », en DESSINS MAISON (aucune image Runway).
# Demande de Nazik (2026-12-13) : « une longue de 2 minutes 30 ». Format : accroche + promesse « 4 things in 2 minutes » + 4 chapitres
# numérotés (pastilles de progression 1-2-3-4) + l'enseignement en grand + question aux commentaires. Voix Jessica (Runway eleven_v4) ;
# mots horodatés = build/words.json (faster-whisper + corrections ; add_words.py). Personnages et aides repris des ép. 063–069 ; nouveaux :
# la fille à la serviette, le nuage d'odeur, S. hominis (grappe violette aux grands yeux), la coupe de peau simplifiée (glandes,
# follicule), les sticks déodorant / anti-transpirant, l'oreille (cérumen sec / collant), l'ADN.
# Faits (sources dans meta_en.json) : sueur apocrine inodore, S. hominis la transforme en thioalcools (Rudden et al., Sci Rep 2020 ;
# York : ≈ 60 millions d'années) ; bactéries dans les follicules, microbiote cutané stable (Oh et al., Cell 2016) ; aisselles gauche et
# droite différentes chez environ la moitié des gens (Callewaert et al., PLOS ONE 2013) ; anti-transpirant le soir sur peau sèche
# (AAD, Cleveland Clinic) ; gène ABCC11 : cérumen sec et peu d'odeur (Yoshiura et al., Nat Genet 2006 ; Rodriguez et al., JID 2013 :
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

def _eye2(ctx, ex, ey, s, mode, T, look, lid, skin, expr, sgn):
    """Yeux spéciaux : « gross » = > < plissés ; « sleep » = fermés (arcs)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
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
        _eye2(ctx, ex, ey, s, mode, T, look, lid, skin, expr, sgn)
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
HEAD = {"x": 0.0, "y": 0.0, "tilt": 0.0}
def bath_towel(ctx, x, y, s, T):
    """Buste aux épaules nues + drap de bain rose noué sous les bras (la fille sort de la douche)."""
    t0 = y + 0.78 * s; t1 = y + 2.25 * s
    ctx.new_path(); ctx.move_to(x - 0.40 * s, t0)
    ctx.curve_to(x - 0.80 * s, t0 + 0.02 * s, x - 1.12 * s, t0 + 0.20 * s, x - 1.18 * s, t0 + 0.62 * s)
    ctx.line_to(x - 1.24 * s, t1); ctx.line_to(x + 1.24 * s, t1)
    ctx.line_to(x + 1.18 * s, t0 + 0.62 * s); ctx.curve_to(x + 1.12 * s, t0 + 0.20 * s, x + 0.80 * s, t0 + 0.02 * s, x + 0.40 * s, t0); ctx.close_path()
    g = cairo.LinearGradient(x - 1.2 * s, 0, x + 1.2 * s, 0); g.add_color_stop_rgb(0, *SKIN_D); g.add_color_stop_rgb(0.5, *mix(SKIN, WHITE, 0.2)); g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.arc(x - 0.40 * s, t0 + 0.30 * s, 0.30 * s, 4.4, 5.6); ctx.set_line_width(0.03 * s); rgba(ctx, SKIN_D, 1); ctx.stroke()   # clavicules
    ctx.new_path(); ctx.arc(x + 0.40 * s, t0 + 0.30 * s, 0.30 * s, 3.8, 5.0); ctx.stroke()
    yt = y + 1.42 * s
    ctx.new_path(); ctx.move_to(x - 1.24 * s, yt + 0.04 * s); ctx.curve_to(x - 0.5 * s, yt - 0.06 * s, x + 0.5 * s, yt - 0.06 * s, x + 1.24 * s, yt + 0.04 * s)
    ctx.line_to(x + 1.30 * s, t1); ctx.line_to(x - 1.30 * s, t1); ctx.close_path()
    g = cairo.LinearGradient(x - 1.3 * s, 0, x + 1.3 * s, 0); g.add_color_stop_rgb(0, *TOWEL_D); g.add_color_stop_rgb(0.5, *mix(TOWEL, WHITE, 0.15)); g.add_color_stop_rgb(1, *TOWEL_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for dy in (0.30, 0.42):   # bandes blanches du drap
        ctx.rectangle(x - 1.27 * s, yt + dy * s, 2.54 * s, 0.05 * s); rgba(ctx, WHITE, 0.85); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 0.55 * s, yt); ctx.curve_to(x - 0.45 * s, yt + 0.30 * s, x - 0.70 * s, yt + 0.55 * s, x - 0.62 * s, yt + 0.72 * s)   # le pli du nœud
    ctx.set_line_width(0.035 * s); rgba(ctx, TOWEL_D, 1); ctx.stroke()

def kid(ctx, x, y, s, T, expr="smile", arms="tickle", k=0.0, who=1, bottom=None, shake=0.0, look=(0, 0), wig=1.0, coat=False, goggles=False, tgt=None, tilt=0.0, prop=None):
    """Personnage mignon (who=1 : chignon, sweat orange ; who=2 : l'ami, macarons, sweat turquoise)."""
    sk, skd, hr, sh, shd, st = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
                                3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "short"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short"),
                                5: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "none")}[who]
    if coat: sh, shd = COAT, COAT_D
    x += shake * 0.035 * s * math.sin(T * 41); y += shake * 0.025 * s * math.sin(T * 57)
    if who == 5:   # la fille sortie de la douche : drap de bain, épaules et bras nus (ép. 070)
        bath_towel(ctx, x, y, s, T); sh = sk
    else:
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
        elif arms in ("sniff", "spray") and sgn > 0:   # bras droit levé, main derrière la tête : l'aisselle est visible (ép. 070)
            el = (x + 2.05 * s, y + 0.40 * s + 0.04 * s * math.sin(T * 3)); hd = (x + 1.80 * s, y - 0.66 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
            ctx.new_path(); ctx.arc(x + 1.30 * s, y + 1.20 * s, 0.17 * s, 0.1, 1.9); ctx.set_line_width(0.035 * s); rgba(ctx, LINE, 0.55); ctx.stroke()   # creux de l'aisselle
            HANDS["pit"] = (x + 1.34 * s, y + 1.26 * s)
        elif arms == "spray":   # bras gauche qui passe devant le corps, le stick vers l'aisselle droite
            el = (x - 0.45 * s, y + 2.20 * s); hd = (x + 0.90 * s, y + 1.55 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS["stick"] = hd
            if prop: prop(ctx, hd[0], hd[1])
            hand(ctx, hd[0], hd[1], 0.19 * s, sk)
        elif arms == "sniff":   # bras gauche le long du corps
            el = (x - 1.38 * s, y + 1.95 * s); hd = (x - 1.32 * s, y + 2.45 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
        elif arms == "phone":   # les deux mains tiennent le téléphone devant la poitrine (ép. 069)
            hd = (x + sgn * 0.34 * s, y + 1.82 * s); el = (x + sgn * 1.42 * s, y + 2.18 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); HANDS[sgn] = hd
        else:   # bras le long du corps
            el = (x + sgn * 1.38 * s, y + 1.95 * s); hd = (x + sgn * 1.32 * s, y + 2.45 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
    hx, hy, tl = x, y, tilt
    if arms in ("sniff", "spray"): hx, hy, tl = x + 0.12 * s, y + 0.06 * s, 0.24
    HEAD.update(x=hx, y=hy, tilt=tl)
    head(ctx, hx, hy, s, T, expr, look, 0.0, hr, sk, skd, st, goggles, tl)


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


# ---------------------------------------------------------------- repris de l'ép. 069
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

# ================================================================ ép. 070 : aisselles, glandes, bactéries, déodorant, cérumen
PH, PH_D = (0.50, 0.30, 0.92), (0.24, 0.12, 0.52)          # manche de la loupe
STINK, STINK_D = (0.56, 0.88, 0.22), (0.30, 0.60, 0.10)     # odeur (vert)
BUG, BUG_D = (0.76, 0.48, 1.0), (0.46, 0.20, 0.82)          # Staphylococcus hominis (grappe violette)
ROD, ROD_D = (0.38, 0.92, 0.62), (0.10, 0.60, 0.38)         # bactérie en bâtonnet (l'autre aisselle)
APO, APO_D = (0.84, 0.52, 1.0), (0.55, 0.22, 0.85)          # glande « spéciale » (apocrine)
ECC, ECC_D = (0.48, 0.82, 1.0), (0.16, 0.50, 0.92)          # glande ordinaire (eccrine)
EPI, EPI_D = (1.0, 0.84, 0.74), (0.94, 0.64, 0.56)          # épiderme
DERM, DERM_D = (1.0, 0.66, 0.70), (0.90, 0.44, 0.54)        # derme
FAT, FAT_D = (1.0, 0.92, 0.50), (0.96, 0.76, 0.28)          # graisse
DEO, DEO_D = (1.0, 0.48, 0.74), (0.86, 0.22, 0.52)          # déodorant (rose)
ANTI, ANTI_D = (0.28, 0.82, 1.0), (0.08, 0.50, 0.86)        # anti-transpirant (cyan)
TOWEL, TOWEL_D = (1.0, 0.60, 0.80), (0.90, 0.34, 0.60)
WAXD, WAXD_D = (0.98, 0.90, 0.66), (0.80, 0.68, 0.40)       # cérumen sec (flocons)
WAXS, WAXS_D = (1.0, 0.70, 0.18), (0.82, 0.42, 0.04)        # cérumen collant (ambre, façon miel)
SWEATC = (0.70, 0.92, 1.0)

def A(i): return _W[i][1] - 0.05            # début du i-ème mot (liste build/words.json), un peu avant

def sphere(ctx, x, y, r, c0, c1, lw=None):
    circle(ctx, x, y, r + (lw or 0.07 * r), LINE, 1)
    g = cairo.RadialGradient(x - 0.35 * r, y - 0.40 * r, 0.05 * r, x, y, r)
    g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.50)); g.add_color_stop_rgb(0.55, *c0); g.add_color_stop_rgb(1, *c1)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

def face(ctx, x, y, R, T, mood="happy", skin=WHITE, look=(0, 0)):
    """Visage mignon générique (grands yeux) ; R = rayon du visage."""
    m = {"joy": "joy", "burp": "joy", "shock": "shock"}.get(mood, "open")
    lid = {"sly": 0.42, "grump": 0.38, "sleep": 1.0, "tired": 0.55}.get(mood, 0.0)
    if mood == "hide": look = (0.0, -0.9)
    for sgn in (-1, 1):
        eye(ctx, x + sgn * 0.40 * R, y, R, m, T, look, lid, skin)
        ctx.new_path(); ell(ctx, x + sgn * 0.66 * R, y + 0.34 * R, 0.14 * R, 0.08 * R); rgba(ctx, (1.0, 0.35, 0.55), 0.65); ctx.fill()
        if mood in ("grump", "sly"):   # sourcils froncés / malicieux
            ctx.new_path(); ctx.move_to(x + sgn * 0.62 * R, y - 0.42 * R + (0.0 if mood == "grump" else 0.06 * R * sgn))
            ctx.line_to(x + sgn * 0.20 * R, y - 0.30 * R + (0.0 if mood == "grump" else -0.06 * R * sgn))
            ctx.set_line_width(0.07 * R); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    my = y + 0.42 * R
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood in ("shock", "eat"):
        sz = 0.20 if mood == "shock" else 0.30
        ctx.new_path(); ell(ctx, x, my + 0.04 * R, sz * R, (sz + 0.06) * R); rgba(ctx, (0.42, 0.06, 0.14), 1); ctx.fill_preserve(); ctx.set_line_width(0.05 * R); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood in ("joy", "burp", "happy2"):
        ctx.new_path(); ctx.move_to(x - 0.26 * R, my - 0.05 * R); ctx.curve_to(x - 0.18 * R, my + 0.34 * R, x + 0.18 * R, my + 0.34 * R, x + 0.26 * R, my - 0.05 * R); ctx.close_path()
        rgba(ctx, (0.42, 0.06, 0.14), 1); ctx.fill_preserve(); ctx.set_line_width(0.05 * R); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x, my + 0.17 * R, 0.10 * R, 0.06 * R); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    elif mood == "grump":
        ctx.new_path(); ctx.arc(x, my + 0.14 * R, 0.16 * R, 1.2 * math.pi, 1.8 * math.pi); ctx.set_line_width(0.06 * R); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood == "sly":
        ctx.new_path(); ctx.move_to(x - 0.18 * R, my); ctx.curve_to(x - 0.02 * R, my + 0.10 * R, x + 0.14 * R, my + 0.06 * R, x + 0.24 * R, my - 0.10 * R)
        ctx.set_line_width(0.06 * R); rgba(ctx, LINE, 1); ctx.stroke()
    elif mood in ("worry", "hide"):
        ctx.new_path(); ctx.move_to(x - 0.16 * R, my + 0.04 * R)
        for i in range(1, 9): ctx.line_to(x - 0.16 * R + i * 0.04 * R, my + 0.04 * R + (0.04 * R if i % 2 else -0.02 * R))
        ctx.set_line_width(0.05 * R); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        ctx.new_path(); ctx.arc(x, my - 0.08 * R, 0.14 * R, 0.2 * math.pi, 0.8 * math.pi); ctx.set_line_width(0.06 * R); rgba(ctx, LINE, 1); ctx.stroke()

# ---------------------------------------------------------------- odeur
def stink_lines(ctx, x, y, s, T, a=1.0, n=3, ang=-1.25):
    """Lignes d'odeur vertes ondulées qui partent de (x, y) dans la direction ang."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang + math.pi / 2); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ph = (T * 0.8 + i / n) % 1.0
        ox = (i - (n - 1) / 2) * 0.42 * s
        ctx.new_path()
        for j in range(30):
            u = j / 29
            yy = -(0.2 + 1.7 * u + 0.6 * ph) * s
            xx = ox * (1 + 0.6 * u) + 0.16 * s * math.sin(u * 9 - T * 7 + i)
            (ctx.move_to if j == 0 else ctx.line_to)(xx, yy)
        al = a * math.sin(math.pi * ph)
        ctx.set_line_width(0.22 * s); rgba(ctx, STINK_D, 0.9 * al); ctx.stroke_preserve()
        ctx.set_line_width(0.13 * s); rgba(ctx, STINK, al); ctx.stroke()
    ctx.restore()

CLOUDP = [(-0.78, 0.18, 0.52), (0.78, 0.18, 0.52), (-0.36, -0.30, 0.62), (0.36, -0.34, 0.66), (0.0, 0.18, 0.72), (-0.30, 0.40, 0.50), (0.34, 0.40, 0.50)]
def stink_cloud(ctx, x, y, s, T, mood="grump", a=1.0, sc=1.0):
    """Le nuage d'odeur, personnage vert grognon."""
    if a <= 0: return
    s *= sc; y += 0.06 * s * math.sin(T * 4)
    ctx.push_group()
    for dx, dy, r in CLOUDP: circle(ctx, x + dx * s, y + dy * s, r * s + 0.06 * s, LINE, 1)
    g = cairo.RadialGradient(x - 0.4 * s, y - 0.5 * s, 0.1 * s, x, y, 1.3 * s)
    g.add_color_stop_rgb(0, *mix(STINK, WHITE, 0.45)); g.add_color_stop_rgb(0.6, *STINK); g.add_color_stop_rgb(1, *STINK_D)
    for dx, dy, r in CLOUDP:
        ctx.new_path(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    face(ctx, x, y + 0.05 * s, 0.62 * s, T, mood, STINK)
    for i in range(4):   # petites bouffées autour
        ph = (T * 0.6 + i / 4) % 1
        circle(ctx, x + (1.2 + 0.3 * ph) * s * math.cos(i * 1.7), y - (0.2 + 0.8 * ph) * s + 0.3 * s * math.sin(i * 2.3), 0.12 * s * (1 - ph), STINK, 0.8 * (1 - ph))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---------------------------------------------------------------- personnages microscopiques
BUGP = [(-0.80, -0.42, 0.52), (0.82, -0.40, 0.52), (-0.90, 0.42, 0.50), (0.88, 0.46, 0.50), (0.0, -0.92, 0.50), (-0.42, 0.90, 0.46), (0.44, 0.90, 0.46)]
def bug(ctx, x, y, s, T, mood="happy", ph=0.0, hat=False, a=1.0, cols=None, look=(0, 0), wave=False):
    """Staphylococcus hominis en personnage : grappe de petites sphères violettes, grands yeux (dessin simplifié)."""
    if a <= 0: return
    c0, c1 = cols or (BUG, BUG_D)
    y += 0.07 * s * math.sin(T * 5 + ph)
    ctx.push_group()
    if wave:   # petit bras qui fait coucou
        wv = 0.5 * math.sin(T * 9 + ph)
        hx, hy = x + 1.35 * s + 0.25 * s * math.cos(wv), y - 0.55 * s - 0.25 * s * math.sin(wv)
        limb(ctx, [(x + 0.8 * s, y), (x + 1.2 * s, y - 0.1 * s), (hx, hy)], 0.18 * s, c1); circle(ctx, hx, hy, 0.20 * s, LINE, 1); circle(ctx, hx, hy, 0.15 * s, c0, 1)
    for dx, dy, r in BUGP: sphere(ctx, x + dx * s, y + dy * s, r * s, c0, c1)
    sphere(ctx, x, y, 0.82 * s, c0, c1)
    face(ctx, x, y + 0.04 * s, 0.70 * s, T + ph, mood, c0, look)
    if hat:   # casque de chantier (« au travail »)
        ctx.new_path(); ctx.arc(x, y - 0.62 * s, 0.62 * s, math.pi, 2 * math.pi); ctx.close_path(); rgba(ctx, YEL, 1); ctx.fill_preserve(); ctx.set_line_width(0.06 * s); rgba(ctx, LINE, 1); ctx.stroke()
        rrect(ctx, x - 0.82 * s, y - 0.68 * s, 1.64 * s, 0.16 * s, 0.08 * s); rgba(ctx, ORANGE, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def rod(ctx, x, y, s, T, mood="happy", ph=0.0, rot=0.0, a=1.0):
    """Autre bactérie de l'aisselle, en bâtonnet vert (dessin simplifié)."""
    if a <= 0: return
    y += 0.06 * s * math.sin(T * 4.5 + ph)
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.rotate(rot + 0.08 * math.sin(T * 3 + ph))
    rrect(ctx, -1.15 * s, -0.55 * s, 2.3 * s, 1.1 * s, 0.55 * s); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, -1.08 * s, -0.48 * s, 2.16 * s, 0.96 * s, 0.48 * s)
    g = cairo.LinearGradient(0, -0.5 * s, 0, 0.5 * s); g.add_color_stop_rgb(0, *mix(ROD, WHITE, 0.45)); g.add_color_stop_rgb(1, *ROD_D)
    ctx.set_source(g); ctx.fill()
    face(ctx, 0, 0.0, 0.55 * s, T + ph, mood, ROD)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def drop_path(ctx, x, y, s):
    ctx.new_path(); ctx.move_to(x, y - 1.25 * s)
    ctx.curve_to(x + 0.25 * s, y - 0.80 * s, x + 0.78 * s, y - 0.35 * s, x + 0.78 * s, y + 0.30 * s)
    ctx.arc(x, y + 0.30 * s, 0.78 * s, 0, math.pi)
    ctx.curve_to(x - 0.78 * s, y - 0.35 * s, x - 0.25 * s, y - 0.80 * s, x, y - 1.25 * s); ctx.close_path()

def drop(ctx, x, y, s, T, mood="happy", col=SWEATC, a=1.0, faced=True, rot=0.0):
    """Goutte de sueur (personnage si faced)."""
    if a <= 0: return
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.translate(-x, -y)
    drop_path(ctx, x, y, s); ctx.set_line_width(0.10 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.1 * s, 0.05 * s, x, y + 0.3 * s, 1.0 * s)
    g.add_color_stop_rgb(0, *mix(col, WHITE, 0.6)); g.add_color_stop_rgb(1, *mix(col, (0.1, 0.3, 0.8), 0.35)); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.32 * s, y - 0.05 * s, 0.12 * s, 0.24 * s, 0.3); rgba(ctx, WHITE, 0.7); ctx.fill()
    if faced: face(ctx, x, y + 0.42 * s, 0.55 * s, T, mood, col)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def molecule(ctx, x, y, s, T, cols=(CYAN, PINK, YEL, GREEN), rot=None, center=None, a=1.0):
    """Petite molécule « boules et bâtonnets » (center = lettre du gros atome, ex. « S »)."""
    if a <= 0: return
    r0 = T * 1.6 if rot is None else rot
    pts = [(0.0, 0.0)] + [(math.cos(r0 + i * 2.094), math.sin(r0 + i * 2.094)) for i in range(3)]
    ctx.push_group()
    for (px, py) in pts[1:]:
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + px * s, y + py * s); ctx.set_line_width(0.24 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + px * s, y + py * s); ctx.set_line_width(0.13 * s); rgba(ctx, WHITE, 1); ctx.stroke()
    for i, (px, py) in enumerate(pts):
        c = cols[i % len(cols)]
        sphere(ctx, x + px * s, y + py * s, (0.48 if i == 0 else 0.30) * s, c, mix(c, (0, 0, 0), 0.35))
    if center: text(ctx, center, x, y + 0.02 * s, 0.55 * s, DARK, 1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def coil(ctx, x, y, r, T, c0, c1, a=1.0, glow_a=0.0):
    """Glande sudoripare : un tube enroulé en pelote (dessin simplifié)."""
    if a <= 0: return
    if glow_a > 0: glow(ctx, x, y, r * 2.0, c0, glow_a)
    ctx.new_path()
    for i in range(161):
        t = i / 160 * 2 * math.pi
        ctx.line_to(x + r * (0.82 * math.cos(t) + 0.28 * math.cos(4 * t + T * 0.7)), y + r * (0.62 * math.sin(t) + 0.28 * math.sin(4 * t + T * 0.7)))
    ctx.close_path(); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(0.36 * r); rgba(ctx, LINE, a); ctx.stroke_preserve()
    ctx.set_line_width(0.26 * r); rgba(ctx, c1, a); ctx.stroke_preserve()
    ctx.set_line_width(0.14 * r); rgba(ctx, c0, a); ctx.stroke_preserve()
    ctx.set_line_width(0.05 * r); rgba(ctx, WHITE, 0.55 * a); ctx.stroke()

def tube(ctx, pts, w, c0, a=1.0):
    ctx.new_path(); ctx.move_to(*pts[0])
    if len(pts) == 4: ctx.curve_to(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1])
    else:
        for p in pts[1:]: ctx.line_to(*p)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(w + 8 * U); rgba(ctx, LINE, a); ctx.stroke_preserve()
    ctx.set_line_width(w); rgba(ctx, c0, a); ctx.stroke()

def plug(ctx, x, y, s, a=1.0):
    """Bouchon d'anti-transpirant (cyan) ; (x, y) = bas du bouchon."""
    if a <= 0: return
    ctx.new_path(); ctx.move_to(x - 0.55 * s, y - 1.0 * s); ctx.line_to(x + 0.55 * s, y - 1.0 * s); ctx.line_to(x + 0.38 * s, y); ctx.line_to(x - 0.38 * s, y); ctx.close_path()
    rgba(ctx, ANTI, a); ctx.fill_preserve(); ctx.set_line_width(0.12 * s); rgba(ctx, LINE, a); ctx.stroke()
    ctx.new_path(); ell(ctx, x, y - 1.0 * s, 0.55 * s, 0.16 * s); rgba(ctx, mix(ANTI, WHITE, 0.5), a); ctx.fill_preserve(); rgba(ctx, LINE, a); ctx.stroke()
    ctx.rectangle(x - 0.32 * s, y - 0.80 * s, 0.10 * s, 0.55 * s); rgba(ctx, WHITE, 0.6 * a); ctx.fill()

# ---------------------------------------------------------------- coupe de peau (simplifiée)
SURF_BUGS = [0.06, 0.21, 0.40, 0.70, 0.86, 0.96]
ECCS = [(0.12, 0.60), (0.32, 0.64)]   # glandes ordinaires (fraction de w, de h)
FOL = 0.56                            # follicule pileux
APOC = (0.76, 0.63)                   # glande « spéciale »
def section(ctx, T, x0, y0, w, h, o=None):
    """Coupe de peau simplifiée (y0 = surface). o : dictionnaire d'options (gouttes, bactéries, eau, bouchons…)."""
    o = o or {}
    def sy(fx): return y0 + 0.010 * h * math.sin(fx * 31 + 0.5)
    # couches
    ctx.new_path(); ctx.move_to(x0, y0 + h)
    for i in range(61): fx = i / 60; ctx.line_to(x0 + fx * w, sy(fx))
    ctx.line_to(x0 + w, y0 + h); ctx.close_path()
    g = cairo.LinearGradient(0, y0, 0, y0 + h)
    g.add_color_stop_rgb(0, *mix(EPI, WHITE, 0.2)); g.add_color_stop_rgb(0.13, *EPI_D); g.add_color_stop_rgb(0.135, *DERM)
    g.add_color_stop_rgb(0.70, *DERM_D); g.add_color_stop_rgb(0.705, *FAT); g.add_color_stop_rgb(1, *FAT_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for j in range(9):   # fibres du derme
        yy = y0 + h * (0.20 + 0.055 * j)
        ctx.new_path()
        for i in range(41): fx = i / 40; ctx.line_to(x0 + fx * w, yy + 0.008 * h * math.sin(fx * 23 + j * 1.3))
        ctx.set_line_width(3 * U); rgba(ctx, WHITE, 0.16); ctx.stroke()
    rr = _rnd.Random(7)
    for j in range(14):   # lobules de graisse
        circle(ctx, x0 + rr.random() * w, y0 + h * (0.76 + 0.22 * rr.random()), w * rr.uniform(0.03, 0.06), mix(FAT, WHITE, 0.35), 0.75)
    # follicule pileux + poil
    fx_ = x0 + FOL * w; fb = y0 + 0.60 * h
    ctx.new_path(); ctx.move_to(fx_ - 0.035 * w, sy(FOL - 0.035)); ctx.curve_to(fx_ - 0.04 * w, y0 + 0.30 * h, fx_ - 0.07 * w, fb - 0.02 * h, fx_, fb + 0.03 * h)
    ctx.curve_to(fx_ + 0.07 * w, fb - 0.02 * h, fx_ + 0.04 * w, y0 + 0.30 * h, fx_ + 0.035 * w, sy(FOL + 0.035)); ctx.close_path()
    rgba(ctx, mix(DERM_D, (0.5, 0.1, 0.2), 0.25), 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    hair = [(fx_, fb), (fx_ - 0.005 * w, y0 + 0.2 * h), (fx_ + 0.02 * w, y0 - 0.08 * h), (fx_ + 0.10 * w, y0 - 0.16 * h)]
    tube(ctx, hair, 0.018 * w, (0.36, 0.20, 0.12))
    # glandes ordinaires (eccrines) : 2 pelotes, canal droit jusqu'au pore
    eccs = ECCS
    for (ex, ey) in eccs:
        X = x0 + ex * w; Y = y0 + ey * h
        tube(ctx, [(X, Y), (X + 0.03 * w, Y - 0.25 * h), (X - 0.03 * w, y0 + 0.15 * h), (X, sy(ex))], 0.014 * w, ECC)
        coil(ctx, X, Y, 0.045 * w, T, ECC, ECC_D, 1.0, o.get("glow_ecc", 0.0))
    # glande « spéciale » (apocrine) : plus grosse, s'ouvre dans le follicule
    ax, ay = x0 + APOC[0] * w, y0 + APOC[1] * h
    tube(ctx, [(ax, ay), (ax - 0.02 * w, y0 + 0.40 * h), (fx_ + 0.10 * w, y0 + 0.36 * h), (fx_ + 0.03 * w, y0 + 0.30 * h)], 0.020 * w, APO)
    coil(ctx, ax, ay, 0.068 * w, T, APO, APO_D, 1.0, o.get("glow_apo", 0.0))
    if o.get("gland_face"):   # la glande spéciale a des yeux
        face(ctx, ax, ay + 0.01 * h, 0.042 * w, T, o["gland_face"], APO)
    # gouttes d'eau salée qui montent dans les canaux et sortent des pores
    k = o.get("eccdrops", 0.0)
    if k > 0:
        for i, (ex, ey) in enumerate(eccs):
            X = x0 + ex * w
            for j in range(3):
                ph = (T * 0.8 + j / 3 + i * 0.4) % 1.0
                if o.get("plug", 0) > 0.6: ph = min(ph, 0.86) * 0.9
                yy = y0 + ey * h - (ey * h + 0.06 * h) * ph
                drop(ctx, X + 0.01 * w * math.sin(ph * 9), yy, 0.016 * w * (1 + 0.6 * clamp((0.15 - (yy - y0) / h) * 6)), T, faced=False, a=k)
    # sueur « spéciale » (molécules violettes) : monte dans le follicule
    k = o.get("apodrops", 0.0)
    if k > 0:
        for j in range(3):
            ph = (T * 0.6 + j / 3) % 1.0
            if ph < 0.5: px, py = lerp(ax, fx_ + 0.03 * w, ph * 2), lerp(ay - 0.05 * h, y0 + 0.30 * h, ph * 2)
            else: px, py = fx_ + 0.01 * w, lerp(y0 + 0.30 * h, y0 - 0.03 * h, (ph - 0.5) * 2)
            molecule(ctx, px, py, 0.016 * w, T + j, (APO, PINK, YEL), a=k)
    # bactéries
    nb = o.get("bugs", 0); off = o.get("bugs_off", 0.0)
    for i, fxb in enumerate(SURF_BUGS[:nb]):
        dx = off * (0.5 + 0.3 * (i % 2)) * w; aa = clamp(1 - off * 1.6)
        bug(ctx, x0 + fxb * w + dx, sy(fxb) - 0.040 * w, 0.032 * w, T, "shock" if off > 0.05 else o.get("bug_mood", "happy"), i * 1.3, a=aa, wave=(i % 2 == 0 and off == 0 and o.get("wave", False)), hat=o.get("hat", False))
    nd = o.get("deep", 0)
    for i in range(nd):
        bx = fx_ + (-0.012 + 0.024 * (i % 2)) * w; by = y0 + h * (0.12 + 0.075 * i)
        bug(ctx, bx, by, 0.021 * w, T, o.get("deep_mood", "hide"), i * 0.9, hat=o.get("hat", False))
    # eau de la douche + mousse
    k = o.get("water", 0.0)
    if k > 0:
        for i in range(16):
            xx = x0 + (i + 0.5) / 16 * w
            ph = (T * 2.2 + i * 0.37) % 1.0
            ctx.new_path(); ctx.move_to(xx, y0 - 0.45 * h + 0.45 * h * ph - 0.12 * h); ctx.line_to(xx, y0 - 0.45 * h + 0.45 * h * ph)
            ctx.set_line_width(0.010 * w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.55, 0.85, 1.0), 0.85 * k); ctx.stroke()
        for i in range(10):
            bx = x0 + (0.05 + 0.095 * i) * w + 0.01 * w * math.sin(T * 3 + i); br = (0.018 + 0.010 * (i % 3)) * w
            circle(ctx, bx, sy(0.05 + 0.095 * i) - br * 0.8, br, WHITE, 0.55 * k)
            ctx.new_path(); ctx.arc(bx, sy(0.05 + 0.095 * i) - br * 0.8, br, 0, 2 * math.pi); ctx.set_line_width(3 * U); rgba(ctx, (0.4, 0.7, 1.0), 0.7 * k); ctx.stroke()
    # bouchons d'anti-transpirant (dans les pores et l'ouverture du follicule)
    k = o.get("plug", 0.0)
    if k > 0:
        for fxp in [e[0] for e in eccs] + [FOL]:
            yy = sy(fxp) + 0.035 * h - 0.25 * h * (1 - ease(k))
            plug(ctx, x0 + fxp * w, yy, 0.032 * w, clamp(k * 3))
    if o.get("night"):
        ctx.rectangle(x0, y0 - h, w, 2 * h); rgba(ctx, (0.05, 0.05, 0.30), 0.25); ctx.fill()

def sec_full(ctx, T, o, top=0.46):
    """Coupe de peau plein cadre (surface à top × H)."""
    section(ctx, T, -0.04 * W, H * top, 1.08 * W, H * 0.62, o)

# ---------------------------------------------------------------- la fille (personnage 1) : serviette sur la tête, bras levé
def towel_turban(ctx, x, y, s, tilt=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.new_path(); ell(ctx, x + 0.42 * s, y - 1.08 * s, 0.46 * s, 0.34 * s, -0.5)
    g = cairo.LinearGradient(0, y - 1.5 * s, 0, y - 0.3 * s); g.add_color_stop_rgb(0, *mix(TOWEL, WHITE, 0.25)); g.add_color_stop_rgb(1, *TOWEL_D)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - 1.05 * s, y - 0.20 * s)
    ctx.curve_to(x - 1.20 * s, y - 1.30 * s, x + 1.20 * s, y - 1.30 * s, x + 1.05 * s, y - 0.20 * s)
    ctx.curve_to(x + 0.55 * s, y - 0.50 * s, x - 0.55 * s, y - 0.50 * s, x - 1.05 * s, y - 0.20 * s); ctx.close_path()
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(3):   # plis
        ctx.new_path(); ctx.arc(x + (i - 1) * 0.45 * s, y - 0.55 * s, 0.45 * s, 3.6, 4.6); ctx.set_line_width(0.03 * s); rgba(ctx, TOWEL_D, 0.9); ctx.stroke()
    ctx.restore()

def nightcap(ctx, x, y, s, tilt=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.translate(-x, -y)
    ctx.new_path(); ctx.move_to(x - 1.0 * s, y - 0.45 * s); ctx.curve_to(x - 0.6 * s, y - 1.6 * s, x + 0.9 * s, y - 1.7 * s, x + 1.65 * s, y - 0.75 * s)
    ctx.curve_to(x + 0.9 * s, y - 1.0 * s, x + 0.6 * s, y - 0.75 * s, x + 1.0 * s, y - 0.45 * s); ctx.close_path()
    rgba(ctx, (0.35, 0.45, 1.0), 1); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 1.08 * s, y - 0.62 * s, 2.16 * s, 0.30 * s, 0.15 * s); rgba(ctx, WHITE, 1); ctx.fill_preserve(); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x + 1.68 * s, y - 0.72 * s, 0.24 * s, LINE, 1); circle(ctx, x + 1.68 * s, y - 0.72 * s, 0.19 * s, WHITE, 1)
    for i in range(4):
        star_path(ctx, x - 0.3 * s + i * 0.35 * s, y - 0.95 * s - 0.1 * s * (i % 2), 0.08 * s); rgba(ctx, YEL, 1); ctx.fill()
    ctx.restore()

def girl(ctx, x, y, s, T, expr="happy", arms="down", towel=False, green=0.0, shake=0.0, look=(0, 0), drops=0.0, coat=False, who=1, prop=None):
    """La fille (sweat orange, chignon) ; arms « sniff » : bras droit levé, elle se penche vers son aisselle."""
    kid(ctx, x, y, s, T, expr, arms, who=5 if towel else who, shake=shake, look=look, coat=coat, prop=prop)
    hx, hy, tl = HEAD["x"], HEAD["y"], HEAD["tilt"]
    if green > 0:   # elle verdit (dégoût)
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(tl); ctx.translate(-hx, -hy)
        ctx.new_path(); ell(ctx, hx, hy, 1.0 * s, 0.94 * s); ctx.clip()
        ctx.new_path(); ell(ctx, hx, hy + 0.62 * s, 1.1 * s, 0.50 * s); rgba(ctx, STINK, 0.55 * green); ctx.fill()
        ctx.restore()
    if towel: towel_turban(ctx, hx, hy, s, tl)
    if drops > 0:   # gouttes d'eau (elle sort de la douche)
        for i, (dx, dy) in enumerate(((-0.75, -0.25), (0.82, 0.05), (-0.55, 0.55))):
            ph = (T * 0.7 + i * 0.33) % 1
            drop(ctx, hx + dx * s, hy + dy * s + 0.25 * s * ph, 0.09 * s, T, faced=False, col=(0.60, 0.90, 1.0), a=drops * (1 - ph))
    return HANDS.get("pit", (x + 1.12 * s, y + 1.15 * s))

def stick(ctx, x, y, s, T, kind="deo", mood="happy", rot=0.0, a=1.0, cap_on=True, cap_hat=False, sleep=False):
    """Stick déodorant (rose, « DEO ») ou anti-transpirant (cyan, « ANTI ») en personnage. (x, y) = centre ; s = demi-largeur."""
    if a <= 0: return
    c0, c1 = (DEO, DEO_D) if kind == "deo" else (ANTI, ANTI_D)
    ctx.push_group(); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.translate(-x, -y)
    for sgn in (-1, 1):   # petits bras
        hx, hy = x + sgn * 1.55 * s, y + 0.35 * s + 0.12 * s * math.sin(T * 6 + sgn)
        limb(ctx, [(x + sgn * 0.9 * s, y + 0.25 * s), (x + sgn * 1.3 * s, y + 0.55 * s), (hx, hy)], 0.16 * s, c1)
        circle(ctx, hx, hy, 0.19 * s, LINE, 1); circle(ctx, hx, hy, 0.14 * s, WHITE, 1)
    rrect(ctx, x - 1.0 * s, y - 1.0 * s, 2.0 * s, 2.7 * s, 0.38 * s)
    g = cairo.LinearGradient(x - s, 0, x + s, 0); g.add_color_stop_rgb(0, *mix(WHITE, c0, 0.25)); g.add_color_stop_rgb(0.45, *WHITE); g.add_color_stop_rgb(1, *mix(WHITE, c1, 0.35))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.07 * s); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 1.0 * s, y + 0.95 * s, 2.0 * s, 0.75 * s, 0.30 * s); rgba(ctx, c0, 1); ctx.fill_preserve(); ctx.set_line_width(0.07 * s); rgba(ctx, LINE, 1); ctx.stroke()
    text(ctx, "DEO" if kind == "deo" else "ANTI", x, y + 1.32 * s, 0.46 * s, WHITE, 1)
    if cap_on:   # capuchon
        rrect(ctx, x - 1.06 * s, y - 1.75 * s, 2.12 * s, 0.95 * s, 0.40 * s)
        gc = cairo.LinearGradient(0, y - 1.75 * s, 0, y - 0.8 * s); gc.add_color_stop_rgb(0, *mix(c0, WHITE, 0.35)); gc.add_color_stop_rgb(1, *c1)
        ctx.set_source(gc); ctx.fill_preserve(); ctx.set_line_width(0.07 * s); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x - 0.5 * s, y - 1.48 * s, 0.30 * s, 0.10 * s, -0.2); rgba(ctx, WHITE, 0.6); ctx.fill()
    else:      # la pâte du stick
        ctx.new_path(); ctx.move_to(x - 0.85 * s, y - 1.0 * s); ctx.curve_to(x - 0.8 * s, y - 1.55 * s, x + 0.8 * s, y - 1.55 * s, x + 0.85 * s, y - 1.0 * s); ctx.close_path()
        rgba(ctx, mix(c0, WHITE, 0.6), 1); ctx.fill_preserve(); ctx.set_line_width(0.06 * s); rgba(ctx, LINE, 1); ctx.stroke()
    face(ctx, x, y + 0.02 * s, 0.70 * s, T, "sleep" if sleep else mood, WHITE)
    if cap_hat: nightcap(ctx, x, y - 1.15 * s, 0.85 * s, 0.15)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def spray_mist(ctx, x, y, s, T, ang=0.0, col=DEO, a=1.0, flowers=False):
    """Nuage de spray (petits points) qui part de (x, y) vers ang."""
    if a <= 0: return
    for i in range(26):
        ph = (T * 1.6 + i / 26) % 1.0
        sp = (i % 7 - 3) * 0.10
        d = ph * 2.4 * s
        px = x + d * math.cos(ang + sp); py = y + d * math.sin(ang + sp)
        circle(ctx, px, py, (0.05 + 0.10 * ph) * s, mix(col, WHITE, 0.4), a * 0.85 * (1 - ph))
    if flowers:
        for i in range(3):
            ph = (T * 0.9 + i / 3) % 1.0
            draw_emoji(ctx, "flower", x + ph * 2.2 * s * math.cos(ang + (i - 1) * 0.25), y + ph * 2.2 * s * math.sin(ang + (i - 1) * 0.25), 0.45 * s, a * (1 - ph))

def ear(ctx, x, y, s, T, wax=None, k=1.0):
    """Oreille (vue de côté), dessin simplifié ; wax : « dry » (flocons beiges) | « sticky » (ambre qui coule, façon miel)."""
    for d in (0.06 * s, 0.0):
        col = LINE if d else None
        ctx.new_path(); ell(ctx, x, y - 0.18 * s, 0.86 * s + d, 1.22 * s + d); ctx.new_sub_path(); ctx.arc(x - 0.06 * s, y + 0.90 * s, 0.46 * s + d, 0, 2 * math.pi)
        if col: rgba(ctx, LINE, 1); ctx.fill()
        else:
            g = cairo.RadialGradient(x - 0.3 * s, y - 0.5 * s, 0.1 * s, x, y, 1.4 * s); g.add_color_stop_rgb(0, *mix(SKIN, WHITE, 0.3)); g.add_color_stop_rgb(0.7, *SKIN); g.add_color_stop_rgb(1, *SKIN_D)
            ctx.set_source(g); ctx.fill()
    ctx.new_path(); ctx.arc(x + 0.06 * s, y - 0.22 * s, 0.64 * s, -2.5, 1.25); ctx.set_line_width(0.14 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, SKIN_D, 1); ctx.stroke()
    ctx.new_path(); ctx.arc(x + 0.02 * s, y - 0.10 * s, 0.38 * s, -2.2, 0.9); ctx.set_line_width(0.10 * s); rgba(ctx, mix(SKIN_D, (0.6, 0.3, 0.3), 0.2), 1); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.14 * s, y + 0.22 * s, 0.34 * s, 0.36 * s); rgba(ctx, SKIN_D, 1); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.20 * s, y + 0.24 * s, 0.15 * s, 0.19 * s); rgba(ctx, (0.40, 0.16, 0.16), 1); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.56 * s, y + 0.22 * s, 0.15 * s, 0.22 * s); rgba(ctx, SKIN, 1); ctx.fill_preserve(); ctx.set_line_width(0.04 * s); rgba(ctx, SKIN_D, 1); ctx.stroke()
    if wax == "dry":
        rr = _rnd.Random(5)
        for i in range(9):
            ph = (T * 0.45 + rr.random()) % 1.0
            fx = x - 0.20 * s + rr.uniform(-0.25, 0.25) * s + 0.15 * s * math.sin(T * 2 + i)
            fy = y + 0.30 * s + ph * 1.8 * s
            ctx.save(); ctx.translate(fx, fy); ctx.rotate(T * 2 + i)
            ctx.new_path(); ctx.move_to(-0.09 * s, -0.05 * s); ctx.line_to(0.08 * s, -0.08 * s); ctx.line_to(0.10 * s, 0.05 * s); ctx.line_to(-0.04 * s, 0.08 * s); ctx.close_path()
            rgba(ctx, WAXD, k * (1 - ph)); ctx.fill_preserve(); ctx.set_line_width(0.02 * s); rgba(ctx, WAXD_D, k * (1 - ph)); ctx.stroke(); ctx.restore()
        for (dx, dy) in ((-0.30, 0.16), (-0.12, 0.34), (-0.24, 0.38)):
            ctx.new_path(); ell(ctx, x + dx * s, y + dy * s, 0.07 * s, 0.05 * s, 0.4); rgba(ctx, WAXD, k); ctx.fill()
    elif wax == "sticky":
        dl = 0.35 * s + 0.25 * s * (0.5 + 0.5 * math.sin(T * 1.5))
        ctx.new_path(); ctx.move_to(x - 0.30 * s, y + 0.30 * s); ctx.curve_to(x - 0.32 * s, y + 0.30 * s + dl, x - 0.12 * s, y + 0.30 * s + dl, x - 0.14 * s, y + 0.30 * s)
        ctx.close_path(); rgba(ctx, WAXS, k); ctx.fill()
        circle(ctx, x - 0.22 * s, y + 0.30 * s + dl, 0.08 * s, WAXS, k)
        ctx.new_path(); ell(ctx, x - 0.20 * s, y + 0.26 * s, 0.17 * s, 0.13 * s); rgba(ctx, WAXS, k); ctx.fill()
        ctx.new_path(); ell(ctx, x - 0.25 * s, y + 0.21 * s, 0.06 * s, 0.03 * s, -0.4); rgba(ctx, WHITE, 0.8 * k); ctx.fill()

def honey_blob(ctx, x, y, s, T):
    """Cérumen « collant » en gros plan (ambre brillant qui s'étire)."""
    st = 0.25 * s * (0.5 + 0.5 * math.sin(T * 2))
    ctx.new_path(); ell(ctx, x, y, 0.9 * s, 0.62 * s); ctx.new_sub_path(); ctx.arc(x + 0.25 * s, y + 0.55 * s + st, 0.30 * s, 0, 2 * math.pi)
    g = cairo.RadialGradient(x - 0.3 * s, y - 0.3 * s, 0.05 * s, x, y, 1.0 * s); g.add_color_stop_rgb(0, 1.0, 0.92, 0.55); g.add_color_stop_rgb(0.6, *WAXS); g.add_color_stop_rgb(1, *WAXS_D)
    ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.35 * s, y - 0.25 * s, 0.22 * s, 0.10 * s, -0.4); rgba(ctx, WHITE, 0.75); ctx.fill()

def flakes(ctx, x, y, s, T):
    """Cérumen « sec » en gros plan (flocons beiges)."""
    rr = _rnd.Random(9)
    for i in range(11):
        fx = x + rr.uniform(-1, 1) * s; fy = y + rr.uniform(-0.7, 0.7) * s + 0.05 * s * math.sin(T * 3 + i)
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(rr.random() * 6 + 0.3 * math.sin(T * 2 + i)); sz = rr.uniform(0.18, 0.32) * s
        ctx.new_path(); ctx.move_to(-sz, -0.5 * sz); ctx.line_to(0.8 * sz, -0.8 * sz); ctx.line_to(sz, 0.5 * sz); ctx.line_to(-0.4 * sz, 0.8 * sz); ctx.close_path()
        rgba(ctx, WAXD, 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, WAXD_D, 1); ctx.stroke(); ctx.restore()

def dna(ctx, x, y, w, h, T, a=1.0):
    """Double hélice d'ADN qui tourne."""
    n = 60; cols = (PINK, YEL, CYAN, GREEN)
    P = [(y - h / 2 + h * i / (n - 1), T * 2.2 + i * 0.32) for i in range(n)]
    for i in range(0, n, 4):   # barreaux
        yy, th = P[i]
        xa, xb = x + w / 2 * math.sin(th), x + w / 2 * math.sin(th + math.pi)
        ctx.new_path(); ctx.move_to(xa, yy); ctx.line_to(xb, yy); ctx.set_line_width(0.07 * w + 6 * U); rgba(ctx, LINE, a); ctx.stroke()
        ctx.new_path(); ctx.move_to(xa, yy); ctx.line_to(x, yy); ctx.set_line_width(0.07 * w); rgba(ctx, cols[(i // 4) % 4], a); ctx.stroke()
        ctx.new_path(); ctx.move_to(x, yy); ctx.line_to(xb, yy); rgba(ctx, cols[(i // 4 + 2) % 4], a); ctx.stroke()
    for off, col in ((0.0, PURPLE), (math.pi, CORAL)):
        ctx.new_path()
        for (yy, th) in P: ctx.line_to(x + w / 2 * math.sin(th + off), yy)
        ctx.set_line_width(0.12 * w + 8 * U); rgba(ctx, LINE, a); ctx.stroke_preserve(); ctx.set_line_width(0.12 * w); rgba(ctx, col, a); ctx.stroke()

def bed(ctx, x, y, w, T, sleeper):
    """Lit (vu de face, de côté) ; sleeper(ctx, hx, hy, hs) dessine la tête sur l'oreiller."""
    rrect(ctx, x - 0.55 * w, y - 0.42 * w, 0.12 * w, 0.62 * w, 0.05 * w); rgba(ctx, (0.62, 0.36, 0.95), 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in (-1, 1):
        ctx.rectangle(x + sgn * 0.47 * w - 0.025 * w, y + 0.05 * w, 0.05 * w, 0.16 * w); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, x - 0.48 * w, y - 0.06 * w, 0.98 * w, 0.14 * w, 0.04 * w); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    rrect(ctx, x - 0.44 * w, y - 0.17 * w, 0.24 * w, 0.13 * w, 0.06 * w); rgba(ctx, (0.98, 0.95, 1.0), 1); ctx.fill_preserve(); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    sleeper(ctx, x - 0.32 * w, y - 0.16 * w, 0.10 * w)
    br = 0.012 * w * math.sin(T * 2.2)
    ctx.new_path(); ctx.move_to(x - 0.20 * w, y + 0.08 * w); ctx.line_to(x - 0.20 * w, y - 0.10 * w - br)
    ctx.curve_to(x + 0.05 * w, y - 0.17 * w - br, x + 0.30 * w, y - 0.10 * w, x + 0.50 * w, y - 0.08 * w); ctx.line_to(x + 0.50 * w, y + 0.08 * w); ctx.close_path()
    g = cairo.LinearGradient(0, y - 0.17 * w, 0, y + 0.08 * w); g.add_color_stop_rgb(0, 0.40, 0.62, 1.0); g.add_color_stop_rgb(1, 0.20, 0.36, 0.86)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    for i in range(5):
        star_path(ctx, x - 0.10 * w + i * 0.13 * w, y - 0.04 * w + 0.03 * w * (i % 2), 0.022 * w); rgba(ctx, YEL, 1); ctx.fill()

def zzz(ctx, x, y, s, T, a=1.0):
    for i in range(3):
        ph = (T * 0.6 + i / 3) % 1.0
        text(ctx, "z", x + ph * 0.8 * s, y - ph * 1.6 * s, (0.4 + 0.5 * ph) * s, WHITE, a * (1 - ph))

def night_bg(ctx, T):
    vgrad(ctx, (0.10, 0.10, 0.42), (0.30, 0.16, 0.62))
    for i, (fx, fy, s_, ph) in enumerate(SPK):
        star_path(ctx, W * fx, H * fy * 0.9, 12 * U * s_); rgba(ctx, WHITE, 0.45 + 0.4 * math.sin(T * 2.6 + ph)); ctx.fill()

def window(ctx, x, y, w, T, night=False):
    """Fenêtre : lever de soleil (matin) ou lune (nuit)."""
    rrect(ctx, x - w / 2 - 14 * U, y - w / 2 - 14 * U, w + 28 * U, w + 28 * U, 18 * U); rgba(ctx, WHITE, 1); ctx.fill_preserve(); ctx.set_line_width(7 * U); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.save(); ctx.rectangle(x - w / 2, y - w / 2, w, w); ctx.clip()
    if night:
        vgrad(ctx, (0.05, 0.05, 0.25), (0.18, 0.12, 0.45), y - w / 2, y + w / 2)
        moon(ctx, x + w * 0.12, y - w * 0.10, w * 0.22)
        for i in range(5): star_path(ctx, x - w * 0.35 + i * 0.17 * w, y + w * (0.18 - 0.1 * (i % 2)), 8 * U); rgba(ctx, WHITE, 0.9); ctx.fill()
    else:
        vgrad(ctx, (1.0, 0.75, 0.45), (1.0, 0.45, 0.55), y - w / 2, y + w / 2)
        circle(ctx, x, y + w * 0.22, w * 0.25, (1.0, 0.92, 0.30), 1); glow(ctx, x, y + w * 0.22, w * 0.45, YEL, 0.5)
        ctx.rectangle(x - w / 2, y + w * 0.30, w, w * 0.2); rgba(ctx, (0.35, 0.75, 0.45), 1); ctx.fill()
    ctx.restore()
    ctx.rectangle(x - 5 * U, y - w / 2, 10 * U, w); ctx.rectangle(x - w / 2, y - 5 * U, w, 10 * U); rgba(ctx, WHITE, 1); ctx.fill()

def shower_head(ctx, x, y, s, T, on=1.0, spread=1.2, length=3.0, tilt=0.0):
    """Pommeau de douche (x, y) + jets d'eau vers le bas."""
    tube(ctx, [(x - 1.2 * s, y - 1.5 * s), (x - 1.2 * s, y - 0.5 * s), (x - 0.3 * s, y - 0.2 * s)], 0.22 * s, (0.80, 0.84, 0.92))
    ctx.new_path(); ctx.move_to(x - 0.65 * s, y); ctx.line_to(x + 0.65 * s, y); ctx.line_to(x + 0.35 * s, y - 0.45 * s); ctx.line_to(x - 0.35 * s, y - 0.45 * s); ctx.close_path()
    rgba(ctx, (0.86, 0.90, 0.98), 1); ctx.fill_preserve(); ctx.set_line_width(0.08 * s); rgba(ctx, LINE, 1); ctx.stroke()
    if on > 0:
        for i in range(13):
            ang = math.pi / 2 + tilt + (i - 6) * 0.06 * spread
            for j in range(4):
                ph = (T * 2.0 + j / 4 + i * 0.13) % 1.0
                d0 = (0.2 + ph * length) * s
                ctx.new_path(); ctx.move_to(x + math.cos(ang) * d0, y + math.sin(ang) * d0); ctx.line_to(x + math.cos(ang) * (d0 + 0.35 * s), y + math.sin(ang) * (d0 + 0.35 * s))
                ctx.set_line_width(0.13 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.10, 0.40, 0.85), on * 0.55 * (1 - ph * 0.5)); ctx.stroke_preserve()
                ctx.set_line_width(0.07 * s); rgba(ctx, WHITE, on * 0.95 * (1 - ph * 0.5)); ctx.stroke()

def suds(ctx, x, y, s, T, n=7, a=1.0):
    for i in range(n):
        bx = x + s * math.cos(i * 2.4) * (0.6 + 0.4 * (i % 2)); by = y + s * 0.5 * math.sin(i * 1.7) - 0.15 * s * math.sin(T * 2 + i)
        br = s * (0.18 + 0.08 * (i % 3))
        circle(ctx, bx, by, br, WHITE, 0.75 * a); ctx.new_path(); ctx.arc(bx, by, br, 0, 2 * math.pi); ctx.set_line_width(4 * U); rgba(ctx, (0.45, 0.75, 1.0), 0.8 * a); ctx.stroke()
        ctx.new_path(); ctx.arc(bx - br * 0.35, by - br * 0.35, br * 0.25, 0, 2 * math.pi); rgba(ctx, WHITE, a); ctx.fill()

def curtain(ctx, x0, x1, y0, y1, T, col=(0.40, 0.88, 0.85), rod=True):
    n = 7; w = (x1 - x0) / n
    for i in range(n):
        ctx.new_path(); ctx.move_to(x0 + i * w, y0); ctx.curve_to(x0 + (i + 0.3) * w, y0 + (y1 - y0) * 0.5, x0 + (i + 0.1) * w, y1 - 40 * U, x0 + (i + 0.2) * w, y1)
        ctx.line_to(x0 + (i + 1.2) * w, y1); ctx.curve_to(x0 + (i + 1.1) * w, y1 - 40 * U, x0 + (i + 1.3) * w, y0 + (y1 - y0) * 0.5, x0 + (i + 1) * w, y0); ctx.close_path()
        rgba(ctx, mix(col, WHITE, 0.25 if i % 2 else 0.0), 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 0.8); ctx.stroke()
    if rod: ctx.rectangle(x0 - 20 * U, y0 - 12 * U, x1 - x0 + 40 * U, 24 * U); rgba(ctx, (0.75, 0.78, 0.90), 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()

def steam(ctx, x, y, s, T, a=0.6):
    for i in range(5):
        ph = (T * 0.35 + i / 5) % 1.0
        circle(ctx, x + s * math.sin(i * 2.1 + T * 0.5) * 1.5, y - ph * 2.0 * s, s * (0.4 + 0.6 * ph), WHITE, a * 0.35 * math.sin(math.pi * ph))

def mini_person(ctx, x, y, s, T, who=1, expr="smile", ph=0.0):
    sk, skd, hr, sh, shd, st = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
                                3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "short"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short")}[who]
    torso(ctx, x, y, s, sh, shd)
    head(ctx, x, y, s, T + ph, expr, (0, 0), 0.0, hr, sk, skd, st)

# ---------------------------------------------------------------- titres d'étape : progression 1-2-3-4
def progress(ctx, T, a=1.0):
    if a <= 0: return
    cur = 0
    for i, t0 in enumerate(CH):
        if T >= t0: cur = i + 1
    if cur == 0: return
    y = H * 0.262; r = 27 * U; gap = 92 * U; x0 = W * 0.46 - 1.5 * gap
    for i in range(4):
        x = x0 + i * gap; n = i + 1
        if n < cur: col, fg, rr = GREEN, DARK, r
        elif n == cur: col, fg, rr = YEL, DARK, r * (1.22 + 0.06 * math.sin(T * 6))
        else: col, fg, rr = WHITE, DARK, r * 0.9
        circle(ctx, x, y, rr + 6 * U, LINE, a); circle(ctx, x, y, rr, col, a * (1.0 if n <= cur else 0.75))
        text(ctx, "✓" if n < cur else str(n), x, y + 1 * U, rr * 1.05, fg, a)


# ---------------------------------------------------------------- décors et compositions réutilisées
GX = W * 0.46
def _zoomed(fn, z, fx, fy, off=0.0):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

SEC = (0.0, H * 0.31, W, H * 0.42)                  # coupe de peau standard (surface à 0,31 H ; glandes vers 0,57 H)
def sec_xy(fx, fy): return (SEC[0] + fx * SEC[2], SEC[1] + fy * SEC[3])
P_FOL = sec_xy(FOL, 0.22)                           # ouverture du follicule
P_APO = sec_xy(*APOC)
P_ECC = sec_xy(ECCS[0][0], 0.30)
P_PORE = sec_xy(ECCS[1][0], 0.0)
SIMPL = "Simplified illustration"

def _focus(fn, z, p, t=(0.46, 0.48), off=0.0):
    """Zoom z (de z[0] à z[1]) sur le point p (pixels), amené vers t (fractions de W, H) sans laisser de bord vide."""
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        tx = clamp(W * t[0], W - zz * (W - p[0]), zz * p[0]); ty = clamp(H * t[1], H - zz * (H - p[1]), zz * p[1])
        ctx.save(); ctx.translate(tx, ty); ctx.scale(zz, zz); ctx.translate(-p[0], -p[1])
        fn(ctx, T, lt + off, k); ctx.restore()
    return d

def bathroom(ctx, T, pal="cyan", fl=0.80):
    pbg(ctx, T, pal, 0.50, 0.40)
    n = 8; tw = W / n
    for i in range(n + 1): ctx.rectangle(i * tw - 2 * U, 0, 4 * U, H * fl)
    for j in range(int(H * fl / tw) + 1): ctx.rectangle(0, j * tw - 2 * U, W, 4 * U)
    rgba(ctx, WHITE, 0.16); ctx.fill()
    curtain(ctx, -0.06 * W, W * 0.17, H * 0.24, H * fl, T)
    floor(ctx, H * fl, T)
    steam(ctx, W * 0.14, H * 0.50, 70 * U, T, 0.8)

def sec(ctx, T, o, pal="peach"):
    pbg(ctx, T, pal)
    section(ctx, T, *SEC, o)
    _TAG[0] = SIMPL

OG = (W * 0.40, H * 0.425, W * 0.20)              # la fille de l'image 1
def open_girl(ctx, T, expr="gross", green=0.5, stink=1.0, towel=True):
    x, y, s = OG
    pit = girl(ctx, x, y, s, T, expr, "sniff", towel=towel, green=green, drops=1.0 if towel else 0.0)
    if stink > 0:
        glow(ctx, pit[0], pit[1], 0.45 * s, STINK, 0.45 * stink)
        stink_lines(ctx, pit[0], pit[1] - 0.05 * s, 0.48 * s, T, stink, 3, -2.45)
    return pit

def tick_mark(ctx, x, y, r, a=1.0):
    draw_emoji(ctx, "check", x, y, r, a)

def neq(ctx, x, y, r, a=1.0, col=CORAL):
    """Signe « ≠ » dans une pastille."""
    if a <= 0: return
    circle(ctx, x, y, r + 8 * U, LINE, a); circle(ctx, x, y, r, WHITE, a)
    for dy in (-0.22, 0.22):
        rrect(ctx, x - 0.55 * r, y + dy * r - 0.09 * r, 1.10 * r, 0.18 * r, 0.09 * r); rgba(ctx, col, a); ctx.fill()
    ctx.new_path(); ctx.move_to(x + 0.32 * r, y - 0.62 * r); ctx.line_to(x - 0.32 * r, y + 0.62 * r)
    ctx.set_line_width(0.16 * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, a); ctx.stroke()

def halo(ctx, x, y, r, T):
    ctx.new_path(); ell(ctx, x, y + 0.05 * r * math.sin(T * 3), r, 0.28 * r); ctx.set_line_width(0.16 * r); rgba(ctx, GOLD, 1); ctx.stroke()
    glow(ctx, x, y, r * 1.6, YEL, 0.35)

# ---------------------------------------------------------------- 0. L'ACCROCHE
def sh_open(ctx, T, lt, k):         # image 1 : à peine sortie de la douche, elle sent son aisselle… et ça pue déjà
    z = lerp(1.16, 1.22, ease(k))
    ctx.save(); ctx.translate(W * 0.46, H * 0.47); ctx.scale(z, z); ctx.translate(-W * 0.48, -H * 0.47)
    bathroom(ctx, T, "cyan")
    open_girl(ctx, T, "gross", 0.45 + 0.25 * k)
    ctx.restore()

PIT = (OG[0] + 1.34 * OG[2], OG[1] + 1.26 * OG[2])
def sh_pit(ctx, T, lt, k):          # « your armpits already smell » : gros plan, le nuage d'odeur en sort
    z = lerp(1.85, 2.0, ease(k))
    ctx.save(); ctx.translate(W * 0.40, H * 0.56); ctx.scale(z, z); ctx.translate(-PIT[0], -PIT[1])
    bathroom(ctx, T, "cyan"); open_girl(ctx, T, "gross", 0.7, 1.0)
    ctx.restore()
    a = ease(pk(lt, 0.05, 0.35))
    stink_cloud(ctx, W * 0.70, H * 0.58, 0.12 * W, T, "sly", 1.0, 0.4 + 0.6 * a)

def sh_green(ctx, T, lt, k):        # elle verdit
    x, y, s = OG; hx, hy = x + 0.12 * s, y + 0.06 * s
    z = lerp(1.65, 1.78, ease(k))
    ctx.save(); ctx.translate(GX, H * 0.47); ctx.scale(z, z); ctx.translate(-hx, -hy)
    bathroom(ctx, T, "lime"); open_girl(ctx, T, "shock", lerp(0.5, 1.0, ease(pk(lt, 0, 0.8))))
    ctx.restore()
    draw_emoji(ctx, "nausea", W * 0.12, H * 0.34, 150 * U * ease(pk(lt, 0.25, 0.3)))

def sh_notsweat(ctx, T, lt, k):     # « and it's not your sweat » : la goutte de sueur, innocente
    pbg(ctx, T, "sky", rays=True)
    a = ease(pk(lt, 0.0, 0.35))
    glow(ctx, GX, H * 0.50, W * 0.38, WHITE, 0.45)
    drop(ctx, GX, H * 0.52, W * 0.15 * (0.6 + 0.4 * a), T, "happy")
    halo(ctx, GX, H * 0.34, W * 0.11, T)
    draw_emoji(ctx, "check", GX + 0.24 * W, H * 0.60, 170 * U * ease(pk(lt, 0.45, 0.3)))
    sparkles(ctx, GX, H * 0.50, W * 0.30, H * 0.13, T, 5, a, 60)

def why_lens(ctx, T, lt, nb=3, pal="lav"):
    pbg(ctx, T, pal)
    section(ctx, T, 0, H * 0.52, W, H * 0.40, {})
    mx, my = GX + 0.04 * W * math.sin(T * 1.4), H * 0.47
    def inside(c):
        section(c, T, 0, H * 0.52, W, H * 0.40, {})
        for i, dx in enumerate((-0.055, 0.0, 0.055)[:nb]):
            bug(c, mx + dx * W, H * 0.52 - 0.040 * W + 0.006 * W * (i % 2), 0.024 * W, T, "happy", i * 1.1, wave=(i == 1))
    magnifier(ctx, mx, my, W * 0.22, T, inside, 2.3)
    _TAG[0] = SIMPL

def sh_why(ctx, T, lt, k):          # « here's why » : sous la loupe, des bactéries
    why_lens(ctx, T, lt, 3, "lav")

# ---------------------------------------------------------------- 1. LA PROMESSE : 4 choses en 2 minutes
def sh_promise(ctx, T, lt, k):      # « in two minutes »
    pbg(ctx, T, "sun", rays=True)
    a = ease(pk(lt, 0, 0.3))
    lcd(ctx, GX, H * 0.46, W * 0.56 * (0.7 + 0.3 * a), max(0, 120 - lt), CYAN, a)
    draw_emoji(ctx, "stopwatch", GX + 0.30 * W, H * 0.37, 190 * U * a)

CARDS = [(("microbe", "nose"), CORAL), (("shower", "cross"), CYAN), (("alarm", "moon"), YEL), (("ear", "question"), PINK)]
def cards(ctx, T, lt, nrev, cur, pal="sun"):
    pbg(ctx, T, pal, rays=True)
    cw, ch = W * 0.31, H * 0.15
    order = [i for i in range(4) if i != cur] + ([cur] if cur >= 0 else [])
    for i in order:
        cx_ = GX + (-1 if i % 2 == 0 else 1) * 0.175 * W; cy_ = H * (0.39 if i < 2 else 0.58)
        app = ease(pk(lt, 0.12 * i, 0.30)) if nrev == 0 else 1.0
        if app <= 0: continue
        rev = i < nrev; sx = 1.0
        if i == nrev - 1:   # la carte qui se retourne
            f = pk(lt, 0.0, 0.40); sx = abs(math.cos(math.pi * f)); rev = f > 0.5
        sc = app * (1.0 + (0.12 + 0.02 * math.sin(T * 5) if i == cur else 0.0))
        ctx.save(); ctx.translate(cx_, cy_); ctx.scale(sc * max(sx, 0.02), sc)
        if i == cur: glow(ctx, 0, 0, cw * 0.95, CARDS[i][1], 0.55)
        rrect(ctx, -cw / 2 - 9 * U, -ch / 2 - 9 * U, cw + 18 * U, ch + 18 * U, 40 * U); rgba(ctx, LINE, 1); ctx.fill()
        rrect(ctx, -cw / 2, -ch / 2, cw, ch, 34 * U)
        if rev:
            c0 = CARDS[i][1]; g = cairo.LinearGradient(0, -ch / 2, 0, ch / 2); g.add_color_stop_rgb(0, *mix(c0, WHITE, 0.45)); g.add_color_stop_rgb(1, *c0)
            ctx.set_source(g); ctx.fill()
            e1, e2 = CARDS[i][0]
            draw_emoji(ctx, e1, -cw * 0.18, ch * 0.06, ch * 0.52); draw_emoji(ctx, e2, cw * 0.22, ch * 0.10, ch * 0.42)
        else:
            rgba(ctx, WHITE, 1); ctx.fill()
            poster_text(ctx, "?", 0, 0, ch * 0.62, PURPLE)
        circle(ctx, -cw / 2 + 44 * U, -ch / 2 + 44 * U, 40 * U, LINE, 1); circle(ctx, -cw / 2 + 44 * U, -ch / 2 + 44 * U, 33 * U, YEL, 1)
        text(ctx, str(i + 1), -cw / 2 + 44 * U, -ch / 2 + 44 * U, 44 * U, DARK)
        ctx.restore()

def sh_cards0(ctx, T, lt, k): cards(ctx, T, lt, 0, -1)
def sh_card1(ctx, T, lt, k): cards(ctx, T, lt, 1, 0, "pink")
def sh_card2(ctx, T, lt, k): cards(ctx, T, lt, 2, 1, "sky")
def sh_card3(ctx, T, lt, k): cards(ctx, T, lt, 3, 2, "sun")
def sh_card4(ctx, T, lt, k): cards(ctx, T, lt, 4, 3, "lav")

def chap(n, pal, emo_, col):
    def f(ctx, T, lt, k):
        pbg(ctx, T, pal, rays=True)
        a = ease(pk(lt, 0, 0.35)); y = H * 0.47
        r = W * 0.165 * (0.55 + 0.45 * a)
        glow(ctx, GX, y, r * 2.3, col, 0.55)
        circle(ctx, GX, y, r + 12 * U, LINE, 1); circle(ctx, GX, y, r, col, 1)
        circle(ctx, GX - 0.30 * r, y - 0.35 * r, 0.30 * r, WHITE, 0.35)
        poster_text(ctx, str(n), GX, y + 0.02 * r, r * 1.35, WHITE)
        draw_emoji(ctx, emo_, GX + r * 1.05, y + r * 0.80, r * 0.95 * a)
        sparkles(ctx, GX, y, r * 1.6, r * 1.3, T, 6, a, 60)
    return f

# ---------------------------------------------------------------- 2. CE QUI FAIT L'ODEUR
def sh_glands(ctx, T, lt, k):       # « two kinds of sweat glands »
    ge = 0.55 * ease(pk(lt, 0.2, 0.3)) * (0.7 + 0.3 * math.sin(T * 5))
    ga = 0.55 * ease(pk(lt, 0.8, 0.3)) * (0.7 + 0.3 * math.sin(T * 5 + 1))
    sec(ctx, T, {"glow_ecc": ge, "glow_apo": ga}, "peach")
    for (px, py), lab, col, t0 in ((sec_xy(0.22, 0.42), "1", ECC, 0.2), (sec_xy(APOC[0] + 0.10, 0.40), "2", APO, 0.8)):
        a = ease(pk(lt, t0, 0.3))
        if a > 0:
            circle(ctx, px, py, 52 * U * a + 8 * U, LINE, 1); circle(ctx, px, py, 52 * U * a, col, 1); text(ctx, lab, px, py, 64 * U * a, WHITE)

def sh_water(ctx, T, lt, k):        # « most of them pump out water and salt »
    sec(ctx, T, {"eccdrops": 1.0, "glow_ecc": 0.35}, "sky")
_sh_water_f = _focus(sh_water, (1.45, 1.55), sec_xy(0.22, 0.30), (0.46, 0.50))
def sh_water_z(ctx, T, lt, k):
    _sh_water_f(ctx, T, lt, k)
    draw_emoji(ctx, "droplets", W * 0.78, H * 0.36, 150 * U * ease(pk(T, WT("water") - 0.05, 0.3)))
    draw_emoji(ctx, "salt", W * 0.78, H * 0.52, 150 * U * ease(pk(T, WT("salt") - 0.05, 0.3)))

def sh_cool(ctx, T, lt, k):         # « to cool you down »
    pbg(ctx, T, "sun", rays=True)
    x, y, s = GX, H * 0.42, W * 0.18
    girl(ctx, x, y, s, T, "focus", "down")
    for i in range(4):
        ph = (T * 0.8 + i / 4) % 1
        drop(ctx, x + (-0.7 + 0.45 * i) * s, y - 0.55 * s + 0.9 * s * ph, 0.10 * s, T, faced=False, a=1 - ph)
    for i in range(5):   # souffle frais
        ph = (T * 1.2 + i / 5) % 1
        ctx.new_path(); ctx.move_to(W * (0.05 + 0.25 * ph), H * (0.38 + 0.05 * i)); ctx.rel_curve_to(60 * U, -30 * U, 120 * U, 30 * U, 180 * U, 0)
        ctx.set_line_width(12 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, (0.75, 0.95, 1.0), 0.8 * math.sin(math.pi * ph)); ctx.stroke()
    draw_emoji(ctx, "snow", W * 0.16, H * 0.56, 170 * U * ease(pk(lt, 0.15, 0.3)))
    draw_emoji(ctx, "hot", W * 0.76, H * 0.36, 150 * U * ease(pk(lt, 0.0, 0.3)))

def sh_special(ctx, T, lt, k):      # « but your armpits also have special ones »
    ga = 0.45 + 0.25 * math.sin(T * 6)
    sec(ctx, T, {"glow_apo": ga}, "lav")
    sparkles(ctx, P_APO[0], P_APO[1], W * 0.13, W * 0.10, T, 6, ease(pk(lt, 0.2, 0.3)), 60)
sh_special_z = _focus(sh_special, (1.45, 1.55), P_APO, (0.50, 0.50), 1.0)

def sh_wake(ctx, T, lt, k):         # « they wake up at puberty »
    awake = T >= WT("wake") - 0.05
    o = {"glow_apo": (0.6 + 0.3 * math.sin(T * 8)) if awake else 0.1, "gland_face": "joy" if awake else "sleep"}
    sec(ctx, T, o, "pink" if awake else "lav")
    if not awake: zzz(ctx, P_APO[0] + 0.06 * W, P_APO[1] - 0.05 * W, 40 * U, T)
    else:
        a = ease(pk(T, WT("wake") - 0.05, 0.25)); sh_ = 8 * U * math.sin(T * 50)
        draw_emoji(ctx, "alarm", P_APO[0] - 0.12 * W + sh_, P_APO[1] - 0.12 * W, 110 * U * a)
sh_wake_z = _focus(sh_wake, (1.75, 1.85), P_APO, (0.48, 0.50))

def sh_stress(ctx, T, lt, k):       # « and they fire when you're stressed »
    pbg(ctx, T, "coral", rays=True)
    x, y, s = GX, H * 0.43, W * 0.15
    girl(ctx, x, y, s, T, "shock", "down", shake=1.0)
    for i, (dx, dy) in enumerate(((-1.5, -0.6), (1.5, -0.8), (-1.3, 0.6))):
        draw_emoji(ctx, "bolt", x + dx * s, y + dy * s + 10 * U * math.sin(T * 9 + i), 120 * U)
    draw_emoji(ctx, "test", x - 1.55 * s, y + 1.75 * s, 160 * U * ease(pk(lt, 0.1, 0.3)))
    for i, sgn in enumerate((-1, 1)):   # gouttes violettes (sueur « spéciale ») sous les bras
        ph = (T * 1.1 + i * 0.5) % 1
        drop(ctx, x + sgn * 1.25 * s, y + 1.45 * s + 0.5 * s * ph, 0.13 * s, T, faced=False, col=APO, a=1 - ph)

def sh_twist(ctx, T, lt, k):        # « here's the twist »
    pbg(ctx, T, "pink")
    burst(ctx, GX, H * 0.48, W * 0.36, T)
    drop(ctx, GX, H * 0.50, W * 0.13 * (0.6 + 0.4 * ease(pk(lt, 0, 0.3))), T, "sly", col=APO)

def sh_nosmell(ctx, T, lt, k):      # « this sweat has no smell at all »
    pbg(ctx, T, "mint", rays=True)
    sn = 1 + 0.08 * math.sin(T * 9)
    draw_emoji(ctx, "nose", W * 0.24, H * 0.48, 330 * U * sn)
    drop(ctx, W * 0.66, H * 0.50, W * 0.12, T, "happy", col=APO)
    for i in range(3):   # l'air aspiré vers le nez : propre, sans odeur
        ph = (T * 1.4 + i / 3) % 1
        circle(ctx, lerp(W * 0.56, W * 0.33, ph), H * (0.46 + 0.03 * i), 14 * U * (1 - ph), WHITE, 0.8 * (1 - ph))
    a = ease(pk(T, WT("no", 0) - 0.05, 0.25))
    draw_emoji(ctx, "check", W * 0.70, H * 0.33, 150 * U * a)
sh_nosmell_z = _zoomed(sh_nosmell, (1.12, 1.18), 0.46, 0.46, 0.8)

def sh_bugs_lens(ctx, T, lt, k):    # « the smell is made by tiny bacteria »
    why_lens(ctx, T, lt, 3, "mint")

def sh_bugs_skin(ctx, T, lt, k):    # « on your skin »
    sec(ctx, T, {"bugs": 6, "wave": True}, "sky")
sh_bugs_z = _focus(sh_bugs_skin, (1.9, 2.0), sec_xy(0.30, 0.0), (0.46, 0.46))
sh_bugs_z2 = _focus(sh_bugs_skin, (2.1, 2.2), sec_xy(0.72, 0.0), (0.46, 0.46), 0.7)

def sh_wanted(ctx, T, lt, k):       # « a key culprit »
    pbg(ctx, T, "coral", rays=True)
    a = ease(pk(lt, 0, 0.3)); x, y = GX, H * 0.48
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.04 + 0.02 * math.sin(T * 2)); ctx.scale(0.7 + 0.3 * a, 0.7 + 0.3 * a)
    pw, ph_ = W * 0.56, H * 0.34
    rrect(ctx, -pw / 2 - 10 * U, -ph_ / 2 - 10 * U, pw + 20 * U, ph_ + 20 * U, 20 * U); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, -pw / 2, -ph_ / 2, pw, ph_, 14 * U); rgba(ctx, (0.99, 0.90, 0.68), 1); ctx.fill()
    poster_text(ctx, "WANTED", 0, -ph_ * 0.37, 110 * U, CORAL)
    bug(ctx, 0, ph_ * 0.05, W * 0.075, T, "sly")
    text(ctx, "FOR ARMPIT STINK", 0, ph_ * 0.39, 44 * U, LINE)
    ctx.restore()
    _TAG[0] = SIMPL

def sh_name(ctx, T, lt, k):         # « Staphylococcus hominis »
    pbg(ctx, T, "lav")
    x, y = GX, H * 0.50
    ctx.new_path(); ctx.move_to(x - 0.08 * W, H * 0.26); ctx.line_to(x + 0.08 * W, H * 0.26); ctx.line_to(x + 0.34 * W, H * 0.66); ctx.line_to(x - 0.34 * W, H * 0.66); ctx.close_path()
    g = cairo.LinearGradient(0, H * 0.26, 0, H * 0.66); g.add_color_stop_rgba(0, 1, 1, 0.85, 0.55); g.add_color_stop_rgba(1, 1, 1, 0.85, 0.10); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, x, H * 0.65, 0.34 * W, 0.035 * H); rgba(ctx, WHITE, 0.35); ctx.fill()
    bug(ctx, x, y, W * 0.11 * (0.7 + 0.3 * ease(pk(lt, 0, 0.3))), T, "happy", wave=True)
    sparkles(ctx, x, y, W * 0.30, H * 0.10, T, 5, 1.0, 55)
    _TAG[0] = SIMPL

SWEATMOL = (APO, PINK, YEL)
def sh_eat(ctx, T, lt, k):          # « it swallows one molecule from your sweat »
    pbg(ctx, T, "mint", rays=True)
    bx, by, s = GX - 0.12 * W, H * 0.50, W * 0.13
    f = pk(lt, 0.15, 0.75)
    bug(ctx, bx, by, s, T, "eat" if f < 1 else "happy")
    if f < 1:
        mx, my = lerp(W * 0.80, bx, f), lerp(H * 0.38, by + 0.40 * s, f) - 0.10 * H * math.sin(math.pi * f)
        molecule(ctx, mx, my, W * 0.07 * (1 - 0.6 * f), T, SWEATMOL)
    _TAG[0] = SIMPL
def sh_chew(ctx, T, lt, k):         # « …from your sweat » : il mâche
    pbg(ctx, T, "lime")
    s = W * 0.14 * (1 + 0.06 * math.sin(T * 14))
    bug(ctx, GX, H * 0.50, s, T, "joy")
    draw_emoji(ctx, "drop", GX + 0.24 * W, H * 0.36, 110 * U)
    _TAG[0] = SIMPL

def sh_burp(ctx, T, lt, k):         # « and spits out a sulfur compound »
    pbg(ctx, T, "lime", rays=True)
    bx, by, s = GX - 0.16 * W, H * 0.53, W * 0.12
    t_b = WT("spits") - 0.05
    bug(ctx, bx, by, s, T, "burp" if T >= t_b else "sly")
    if T >= t_b:
        for i in range(4):
            ph = clamp((T - t_b) * 0.55 + i * 0.22) % 1.0 if T - t_b > 0.5 else clamp((T - t_b) * 1.5 - i * 0.18)
            mx, my = bx + 0.6 * s + ph * 0.45 * W, by - 0.2 * s - ph * 0.15 * H + 0.03 * H * math.sin(T * 3 + i)
            molecule(ctx, mx, my, W * 0.055, T + i, (YEL, STINK, YEL), center="S", a=clamp(ph * 6) * (1 - ph ** 4))
        stink_lines(ctx, bx + 0.7 * s, by - 0.6 * s, 0.8 * s, T, 1.0, 3, -0.9)
    _TAG[0] = SIMPL
sh_burp_z = _zoomed(sh_burp, (1.15, 1.22), 0.46, 0.48, 1.0)

def sh_stink(ctx, T, lt, k):        # « that's the stink! »
    bathroom(ctx, T, "lime")
    open_girl(ctx, T, "gross", 0.9)
    stink_cloud(ctx, W * 0.80, H * 0.61, 0.11 * W, T, "sly", 1.0, 0.6 + 0.4 * ease(pk(lt, 0, 0.3)))

def sh_lab(ctx, T, lt, k):          # « scientists traced this trick back… »
    lab_bg(ctx, T)
    kid(ctx, W * 0.58, H * 0.42, W * 0.14, T, "focus", "down", who=3, coat=True, goggles=True)
    draw_emoji(ctx, "micro", W * 0.24, H * 0.52, 330 * U)
    bug(ctx, W * 0.24, H * 0.36, W * 0.04, T, "happy", wave=True)

def sh_rewind(ctx, T, lt, k):       # « about sixty million years »
    pbg(ctx, T, "sky", rays=True)
    wall_clock(ctx, GX, H * 0.48, W * 0.20, -T * 3.0, 1.0)
    for i in range(5):   # pages de calendrier qui s'envolent
        ph = (T * 0.9 + i / 5) % 1
        ang = i * 1.3 + 0.5
        draw_emoji(ctx, "calendar", GX + math.cos(ang) * W * (0.18 + 0.25 * ph), H * 0.48 + math.sin(ang) * W * (0.18 + 0.25 * ph), 110 * U * (1 - 0.4 * ph), 1 - ph)

def sh_ancient(ctx, T, lt, k):      # « long before humans existed »
    vgrad(ctx, (1.0, 0.78, 0.50), (0.95, 0.40, 0.35))
    glow(ctx, W * 0.70, H * 0.36, W * 0.30, YEL, 0.5)
    ctx.rectangle(0, H * 0.60, W, H * 0.40); rgba(ctx, (0.30, 0.62, 0.28), 1); ctx.fill()
    draw_emoji(ctx, "volcano", W * 0.22, H * 0.48, 380 * U)
    for i, (fx, sz) in enumerate(((0.08, 210), (0.86, 260), (0.40, 170))):
        draw_emoji(ctx, "palm" if i != 2 else "fern", W * fx, H * 0.56, sz * U)
    bug(ctx, GX + 0.06 * W, H * 0.56, W * 0.07, T, "happy", wave=True)
    a = ease(pk(lt, 0.25, 0.3))
    draw_emoji(ctx, "person", W * 0.74, H * 0.47, 230 * U * a); draw_emoji(ctx, "no", W * 0.74, H * 0.47, 270 * U * a, 0.9 * a)
    _TAG[0] = SIMPL
sh_ancient_z = _zoomed(sh_ancient, (1.10, 1.16), 0.55, 0.52, 0.9)

# ---------------------------------------------------------------- 3. POURQUOI LA DOUCHE NE SUFFIT PAS
def shower_girl(ctx, T, pal="sky", expr="joy"):
    bathroom(ctx, T, pal)
    x, y, s = GX + 0.02 * W, H * 0.45, W * 0.17
    kid(ctx, x, y, s, T, expr, "up", who=5)
    suds(ctx, x, y - 0.90 * s, 0.60 * s, T, 8)
    curtain(ctx, x - 2.3 * s, x + 2.3 * s, y + 1.20 * s, H * 0.80, T, (0.98, 0.58, 0.86), rod=False)
    shower_head(ctx, W * 0.74, H * 0.32, 80 * U, T, 1.0, 1.0, 4.6, tilt=0.85)

def sh_shower(ctx, T, lt, k): shower_girl(ctx, T, "sky")
sh_shower_z = _zoomed(sh_shower, (1.15, 1.20), 0.46, 0.45, 1.0)

def sh_wash(ctx, T, lt, k):         # « soap washes away many bacteria on the surface »
    sec(ctx, T, {"bugs": 6, "water": 1.0, "bugs_off": 0.25 * ease(k)}, "sky")
    draw_emoji(ctx, "soap", W * 0.80, H * 0.25, 150 * U)
def sh_wash2(ctx, T, lt, k):
    sec(ctx, T, {"bugs": 6, "water": 1.0, "bugs_off": lerp(0.15, 0.6, ease(k))}, "cyan")
sh_wash_z = _focus(sh_wash2, (1.35, 1.40), sec_xy(0.40, 0.0), (0.46, 0.46))

def sh_hide(ctx, T, lt, k):         # « but others hide deeper, inside your hair follicles »
    sec(ctx, T, {"water": 0.8, "deep": 4, "deep_mood": "hide"}, "lav")
sh_hide_z = _focus(sh_hide, (1.75, 1.80), sec_xy(FOL, 0.30), (0.46, 0.48))
def sh_hide2(ctx, T, lt, k):
    sh_hide(ctx, T, lt, k)
    draw_emoji(ctx, "hide", P_FOL[0] + 0.12 * W, P_FOL[1] + 0.02 * H, 90 * U * ease(pk(lt, 0.1, 0.3)))
sh_hide_z2 = _focus(sh_hide2, (2.25, 2.35), sec_xy(FOL, 0.36), (0.46, 0.48))

DAYS = "MTWTFSS"
def sh_chart(ctx, T, lt, k):        # « your skin's bacteria stay remarkably stable »
    pbg(ctx, T, "mint")
    x0, x1, yb, ht = W * 0.12, W * 0.82, H * 0.62, H * 0.24
    rrect(ctx, x0 - 40 * U, yb - ht - 60 * U, x1 - x0 + 80 * U, ht + 140 * U, 30 * U); rgba(ctx, WHITE, 0.92); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    bw = (x1 - x0) / 7
    for i in range(7):
        a = ease(pk(lt, 0.08 * i, 0.25)); hh = ht * 0.62 * a
        xx = x0 + i * bw + bw * 0.15
        rrect(ctx, xx, yb - hh, bw * 0.70, hh, 12 * U); rgba(ctx, BUG, 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, LINE, 1); ctx.stroke()
        if a > 0.9: bug(ctx, xx + bw * 0.35, yb - hh - 0.030 * W, 0.022 * W, T, "happy", i)
        text(ctx, DAYS[i], xx + bw * 0.35, yb + 42 * U, 44 * U, LINE)
        draw_emoji(ctx, "shower", xx + bw * 0.35, yb - ht - 10 * U, 56 * U, a)
    _TAG[0] = SIMPL
sh_chart_z = _zoomed(sh_chart, (1.12, 1.18), 0.46, 0.50, 1.0)

def sh_calendar(ctx, T, lt, k):     # « even with daily washing »
    pbg(ctx, T, "peach", rays=True)
    x, y = GX, H * 0.48
    flip = (lt * 4.0) % 1.0
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, 1.0 - 0.6 * math.sin(math.pi * flip) ** 4)
    draw_emoji(ctx, "calendar", 0, 0, 420 * U); ctx.restore()
    draw_emoji(ctx, "shower", x - 0.28 * W, y + 0.10 * H, 150 * U * (0.9 + 0.1 * math.sin(T * 8)))
    bug(ctx, x + 0.17 * W, y - 0.10 * H, W * 0.06, T, "sly")
    _TAG[0] = SIMPL

def sh_again(ctx, T, lt, k):        # « as soon as you sweat again »
    sec(ctx, T, {"deep": 4, "deep_mood": "happy", "apodrops": 1.0, "glow_apo": 0.4}, "pink")
sh_again_z = _focus(sh_again, (1.5, 1.55), sec_xy(0.66, 0.36), (0.46, 0.48))

def sh_work(ctx, T, lt, k):         # « they get right back to work »
    sec(ctx, T, {"deep": 4, "deep_mood": "joy", "apodrops": 1.0, "hat": True}, "lime")
    stink_lines(ctx, P_FOL[0], SEC[1], 30 * U, T, 1.0, 3, -1.57)
sh_work_z = _focus(sh_work, (1.8, 1.9), sec_xy(FOL, 0.20), (0.46, 0.50))

def sh_bonus(ctx, T, lt, k):        # « bonus »
    pbg(ctx, T, "pink", rays=True)
    burst(ctx, GX, H * 0.48, W * 0.33 * (0.7 + 0.3 * ease(pk(lt, 0, 0.25))), T, YEL, PURPLE)
    poster_text(ctx, "BONUS", GX, H * 0.48, 160 * U, WHITE, W * 0.50)
    sparkles(ctx, GX, H * 0.48, W * 0.36, H * 0.15, T, 7, 1.0, 70)

def sh_half(ctx, T, lt, k):         # « in about half of people »
    pbg(ctx, T, "sky")
    for i, x in enumerate((W * 0.27, W * 0.67)):
        hl = i == 0 and lt > 0.35
        if hl: glow(ctx, x, H * 0.50, W * 0.25, YEL, 0.7)
        mini_person(ctx, x, H * 0.42, W * 0.14, T, 2 if i == 0 else 3, "happy" if hl else "smile", i)
    draw_emoji(ctx, "point", W * 0.27, H * 0.31, 140 * U * ease(pk(lt, 0.35, 0.25)))

def sh_lr(ctx, T, lt, k):           # « the left and right armpits even host different bacteria »
    pbg(ctx, T, "peach", rays=True)
    x, y, s = GX, H * 0.42, W * 0.16
    kid(ctx, x, y, s, T, "shock", "up")
    a = ease(pk(lt, 0.2, 0.3))
    for j in range(3):
        bug(ctx, x - 1.35 * s - 0.20 * s * j, y + 1.25 * s + 0.45 * s * (j - 1), 0.21 * s * a, T, "happy", j)
        rod(ctx, x + 1.40 * s + 0.20 * s * j, y + 1.25 * s + 0.45 * s * (j - 1), 0.20 * s * a, T, "happy", j, 0.6)
    neq(ctx, x, y + 1.85 * s, 0.32 * s, a)
    _TAG[0] = SIMPL
def sh_faceoff(ctx, T, lt, k):      # « …different bacteria » : face-à-face
    pbg(ctx, T, "lav", rays=True)
    bug(ctx, W * 0.20, H * 0.49, W * 0.11, T, "grump", look=(0.8, 0))
    rod(ctx, W * 0.72, H * 0.49, W * 0.12, T, "grump", 1.0, 0.0)
    neq(ctx, GX, H * 0.47, 80 * U, 1.0)
    _TAG[0] = SIMPL

# ---------------------------------------------------------------- 4. L'ERREUR DE TIMING
def sh_vs(ctx, T, lt, k):           # « deodorant and antiperspirant are not the same thing »
    pbg(ctx, T, "lav", rays=True)
    a1 = ease(pk(lt, 0, 0.3)); a2 = ease(pk(T, WT("antiperspirant") - 0.05, 0.3))
    stick(ctx, W * 0.23, H * 0.49, W * 0.105 * (0.6 + 0.4 * a1), T, "deo", "happy", -0.08, a1)
    stick(ctx, W * 0.69, H * 0.49, W * 0.105 * (0.6 + 0.4 * a2), T, "anti", "happy", 0.08, a2)
    neq(ctx, GX, H * 0.45, 64 * U, ease(pk(T, WT("not", 1) - 0.05, 0.25)))
sh_vs_z = _zoomed(sh_vs, (1.10, 1.16), 0.46, 0.48, 1.7)

def sh_deo(ctx, T, lt, k):          # « deodorant fights the smell »
    pbg(ctx, T, "pink", rays=True)
    stick(ctx, W * 0.20, H * 0.53, W * 0.09, T, "deo", "joy", 0.35, 1.0, cap_on=False)
    f = ease(pk(lt, 0.7, 1.3))
    spray_mist(ctx, W * 0.30, H * 0.43, W * 0.16, T, -0.35, DEO, 1.0, flowers=True)
    stink_cloud(ctx, lerp(W * 0.68, W * 1.05, f), lerp(H * 0.42, H * 0.30, f), W * 0.10, T, "shock", 1 - f * 0.8, 1 - 0.4 * f)
    draw_emoji(ctx, "flower", W * 0.66, H * 0.52, 130 * U * f)

def sh_plug(ctx, T, lt, k):         # « antiperspirant plugs your sweat ducts for a while »
    kp = pk(T, WT("plugs") - 0.10, 0.45)
    sec(ctx, T, {"eccdrops": 1.0, "plug": kp}, "cyan")
sh_plug_z = _focus(sh_plug, (1.7, 1.75), sec_xy(0.22, 0.12), (0.46, 0.48), 0.6)

def morning_room(ctx, T, pal="sun"):
    pbg(ctx, T, pal)
    window(ctx, W * 0.70, H * 0.38, W * 0.26, T, night=False)
    floor(ctx, H * 0.78, T)

def sh_morning(ctx, T, lt, k):      # « many people put it on in the morning »
    morning_room(ctx, T, "sun")
    girl(ctx, W * 0.34, H * 0.44, W * 0.17, T, "flat", "down", towel=True)
    sh_ = 10 * U * math.sin(T * 45)
    draw_emoji(ctx, "alarm", W * 0.72 + sh_, H * 0.60, 170 * U)

def sh_wet(ctx, T, lt, k):          # « right after a shower »
    bathroom(ctx, T, "sky")
    x, y, s = OG
    def stick_prop(c, hx, hy): stick(c, hx + 0.10 * s, hy - 0.30 * s, 0.22 * s, T, "anti", "happy", -0.7, 1.0, cap_on=False)
    girl(ctx, x, y, s, T, "smile", "spray", towel=True, drops=1.0, prop=stick_prop)
    for i in range(4):   # peau encore mouillée
        ph = (T * 0.9 + i / 4) % 1
        drop(ctx, PIT[0] + (0.1 * i - 0.15) * s, PIT[1] + 0.4 * s * ph, 0.08 * s, T, faced=False, a=1 - ph)
    draw_emoji(ctx, "droplets", W * 0.80, H * 0.33, 130 * U * ease(pk(lt, 0.2, 0.3)))

def sh_derm(ctx, T, lt, k):         # « but dermatologists often recommend »
    lab_bg(ctx, T, (0.95, 0.55, 0.70))
    kid(ctx, W * 0.40, H * 0.42, W * 0.14, T, "happy", "down", who=2, coat=True)
    draw_emoji(ctx, "clipboard", W * 0.72, H * 0.50, 280 * U)
    draw_emoji(ctx, "bulb", W * 0.70, H * 0.33, 120 * U * ease(pk(lt, 0.3, 0.3)))
sh_derm_z = _zoomed(sh_derm, (1.12, 1.18), 0.46, 0.45, 1.2)

def sh_night(ctx, T, lt, k):        # « antiperspirant at night »
    night_bg(ctx, T)
    moon(ctx, W * 0.72, H * 0.36, W * 0.09)
    stick(ctx, W * 0.38, H * 0.51, W * 0.11 * (0.7 + 0.3 * ease(pk(lt, 0, 0.3))), T, "anti", "happy", -0.05, 1.0, cap_hat=True)

def sh_dry(ctx, T, lt, k):          # « on dry skin »
    sec(ctx, T, {"plug": 0.25 * ease(k), "night": True}, "lav")
    stick(ctx, W * 0.86, H * 0.235, W * 0.045, T, "anti", "happy", 0.5, 1.0, cap_on=False)
    draw_emoji(ctx, "check", W * 0.70, H * 0.29, 120 * U * ease(pk(lt, 0.2, 0.3)))

def sleeper_girl(c, hx, hy, hs):
    head(c, hx, hy - 0.2 * hs, hs, TNOW, "sleep", (0, 0), 0.0, HAIR, SKIN, SKIN_D, "bun")
def sleeper_anti(c, hx, hy, hs):
    stick(c, hx + 0.15 * hs, hy - 0.15 * hs, 0.78 * hs, TNOW, "anti", "sleep", 1.45, 1.0, cap_hat=True, sleep=True)

def sh_bed(ctx, T, lt, k):          # « you sweat less while you sleep »
    night_bg(ctx, T)
    window(ctx, W * 0.74, H * 0.36, W * 0.22, T, night=True)
    bed(ctx, W * 0.54, H * 0.58, W * 0.88, T, sleeper_girl)
    zzz(ctx, W * 0.30, H * 0.44, 70 * U, T)

def sh_settle(ctx, T, lt, k):       # « so it has time to plug your sweat ducts »
    kp = lerp(0.2, 1.0, ease(pk(lt, 0.1, 1.6)))
    sec(ctx, T, {"plug": kp, "night": True, "eccdrops": 0.6}, "lav")
    moon(ctx, W * 0.78, H * 0.24, W * 0.05)
sh_settle_z = _focus(sh_settle, (1.55, 1.6), sec_xy(0.40, 0.10), (0.46, 0.48), 1.0)

def sh_still(ctx, T, lt, k):        # « and it keeps working, even after your morning shower »
    sec(ctx, T, {"plug": 1.0, "water": 1.0, "eccdrops": 0.6}, "sky")
    draw_emoji(ctx, "lock", W * 0.80, H * 0.25, 120 * U * ease(pk(lt, 0.2, 0.3)))

def sh_fresh(ctx, T, lt, k):        # « …even after your morning shower » : fraîche toute la journée
    pbg(ctx, T, "mint", rays=True)
    x, y, s = GX, H * 0.44, W * 0.15
    kid(ctx, x, y, s, T, "joy", "up")
    sparkles(ctx, x, y + 0.8 * s, 1.9 * s, 1.5 * s, T, 6, 1.0, 70)
    for i, (dx, dy) in enumerate(((-1.6, 1.3), (1.6, 1.3))):
        draw_emoji(ctx, "flower", x + dx * s, y + dy * s, 110 * U * (0.9 + 0.1 * math.sin(T * 5 + i)))
sh_fresh_z = _zoomed(sh_fresh, (1.12, 1.18), 0.46, 0.44, 1.0)

# ---------------------------------------------------------------- 5. LE TEST DU CÉRUMEN
def sh_gene(ctx, T, lt, k):         # « one gene… »
    pbg(ctx, T, "lav", rays=True)
    dna(ctx, GX, H * 0.47, W * 0.20, H * 0.30, T, ease(pk(lt, 0, 0.3)))
    pill(ctx, "ABCC11", GX, H * 0.655, YEL, 50, ease(pk(lt, 0.3, 0.3)))

def sh_link(ctx, T, lt, k):         # « …shapes both your earwax and your armpit smell »
    pbg(ctx, T, "sky")
    dna(ctx, GX, H * 0.40, W * 0.12, H * 0.18, T)
    a1 = ease(pk(T, WT("earwax", 1) - 0.05, 0.3)); a2 = ease(pk(T, WT("armpit") - 0.05, 0.3))
    for (tx, ty), a in (((W * 0.22, H * 0.56), a1), ((W * 0.70, H * 0.56), a2)):
        if a <= 0: continue
        ctx.new_path(); ctx.move_to(GX, H * 0.48); ctx.line_to(lerp(GX, tx, a), lerp(H * 0.48, ty - 0.06 * H, a))
        ctx.set_dash([18 * U, 14 * U]); ctx.set_line_width(10 * U); rgba(ctx, WHITE, 0.9); ctx.stroke(); ctx.set_dash([])
    if a1 > 0: ear(ctx, W * 0.22, H * 0.58, W * 0.085 * a1, T)
    if a2 > 0:
        stink_cloud(ctx, W * 0.70, H * 0.58, W * 0.08, T, "happy", a2, a2)
sh_link_z = _zoomed(sh_link, (1.12, 1.18), 0.46, 0.50, 1.0)

def sh_dryear(ctx, T, lt, k):       # « if your earwax is dry and flaky »
    pbg(ctx, T, "peach", rays=True)
    ear(ctx, GX - 0.02 * W, H * 0.45, W * 0.19, T, "dry", ease(pk(T, WT("dry") - 0.05, 0.3)))
def sh_flakes(ctx, T, lt, k):
    pbg(ctx, T, "sun")
    flakes(ctx, GX, H * 0.48, W * 0.26, T)
    pill(ctx, "DRY & FLAKY", GX, H * 0.64, WHITE, 50, ease(pk(lt, 0.1, 0.25)))

def sh_little(ctx, T, lt, k):       # « your armpits probably make very little odor »
    bathroom(ctx, T, "mint")
    open_girl(ctx, T, "happy", 0.0, 0.0)
    sparkles(ctx, PIT[0], PIT[1] - 0.05 * H, W * 0.12, W * 0.08, T, 5, 1.0, 60)
    draw_emoji(ctx, "flower", PIT[0] + 0.10 * W, PIT[1] - 0.10 * H, 110 * U)
sh_little_z = _zoomed(sh_little, (1.25, 1.32), 0.55, 0.47, 1.0)

def sh_asia(ctx, T, lt, k):         # « dry earwax is very common in East Asia »
    pbg(ctx, T, "sky", rays=True)
    draw_emoji(ctx, "asia", GX, H * 0.48, 430 * U * (0.85 + 0.15 * ease(pk(lt, 0, 0.3))))
    draw_emoji(ctx, "check", W * 0.76, H * 0.36, 150 * U * ease(pk(lt, 0.3, 0.25)))
sh_asia_z = _zoomed(sh_asia, (1.12, 1.18), 0.55, 0.43, 1.0)

def sh_europe(ctx, T, lt, k):       # « and rare in Europe »
    pbg(ctx, T, "coral", rays=True)
    draw_emoji(ctx, "europe", GX - 0.12 * W, H * 0.47, 360 * U)
    honey_blob(ctx, GX + 0.22 * W, H * 0.55, W * 0.12, T)
    pill(ctx, "STICKY", GX + 0.22 * W, H * 0.43, YEL, 46, ease(pk(lt, 0.3, 0.25)))

def sh_uk(ctx, T, lt, k):           # « in a big British study »
    pbg(ctx, T, "lav", rays=True)
    draw_emoji(ctx, "uk", GX - 0.12 * W, H * 0.45, 300 * U)
    draw_emoji(ctx, "clipboard", GX + 0.20 * W, H * 0.52, 260 * U * ease(pk(lt, 0.15, 0.3)))

PEOPLE = [(2, 0.12), (3, 0.29), (1, 0.46), (4, 0.63), (3, 0.80)]
def people_row(ctx, T, lt, mode):
    pbg(ctx, T, "sky" if mode != "spray" else "pink")
    y, s = H * 0.45, W * 0.065
    for i, (who, fx) in enumerate(PEOPLE):
        x = W * fx; hl = i < 4 and (mode != "count" or lt > 0.25 + 0.18 * i)
        if hl and mode == "count": glow(ctx, x, y + 1.2 * s, 2.0 * s, YEL, 0.6)
        mini_person(ctx, x, y, s, T, who, "happy" if hl else "smile", i)
        if mode in ("ear", "spray", "count") and (mode != "count" or True):
            if mode == "ear": draw_emoji(ctx, "ear", x, y - 1.75 * s, 85 * U * ease(pk(lt, 0.1 * i, 0.25)))
        if mode == "count" and hl: tick_mark(ctx, x, y - 1.70 * s, 70 * U, 1.0)
        if mode == "spray" and i < 4:
            stick(ctx, x + 0.95 * s, y + 1.40 * s, 0.22 * s, T, "deo", "happy", -0.6, 1.0, cap_on=False)
            spray_mist(ctx, x + 0.75 * s, y + 0.95 * s, 0.9 * s, T + i * 0.3, -2.3, DEO, 1.0)
    if mode == "count":
        n = sum(1 for i in range(4) if lt > 0.25 + 0.18 * i)
        poster_text(ctx, f"{n}/5", GX, H * 0.64, 130 * U, YEL)

def sh_count(ctx, T, lt, k): people_row(ctx, T, lt, "count")
def sh_ears(ctx, T, lt, k): people_row(ctx, T, lt, "ear")
def sh_spray(ctx, T, lt, k): people_row(ctx, T, lt, "spray")

def sh_shrug(ctx, T, lt, k):        # « many of them probably didn't need it »
    pbg(ctx, T, "sun", rays=True)
    draw_emoji(ctx, "shrug", GX, H * 0.47, 420 * U * (0.85 + 0.15 * ease(pk(lt, 0, 0.3))))
    stick(ctx, W * 0.20, H * 0.56, W * 0.05, T, "deo", "worry", -0.2)
    draw_emoji(ctx, "question", W * 0.20, H * 0.40, 100 * U)

# ---------------------------------------------------------------- 6. LA LEÇON + LA QUESTION
def sh_lesson(ctx, T, lt, k):       # « so remember: antiperspirant at night, on dry skin »
    night_bg(ctx, T)
    moon(ctx, W * 0.76, H * 0.40, W * 0.07)
    bed(ctx, W * 0.54, H * 0.60, W * 0.88, T, sleeper_anti)
    zzz(ctx, W * 0.30, H * 0.48, 70 * U, T)
sh_lesson_z = _zoomed(sh_lesson, (1.12, 1.18), 0.40, 0.56, 1.0)
sh_lesson_z2 = _zoomed(sh_lesson, (1.30, 1.36), 0.36, 0.58, 2.0)

def sh_choice(ctx, T, lt, k):       # « now, what's your earwax: dry or sticky? »
    pbg(ctx, T, "pink", rays=True)
    for i, (lab, col, wax) in enumerate((("DRY", WAXD, "dry"), ("STICKY", WAXS, "sticky"))):
        x = W * (0.25 if i == 0 else 0.67); y = H * 0.52
        a = ease(pk(lt, 0.15 * i, 0.3))
        if a <= 0: continue
        cw, ch = W * 0.36, H * 0.25
        ctx.save(); ctx.translate(x, y); ctx.scale(a, a); ctx.rotate((-0.03 if i == 0 else 0.03) + 0.01 * math.sin(T * 3 + i))
        rrect(ctx, -cw / 2 - 9 * U, -ch / 2 - 9 * U, cw + 18 * U, ch + 18 * U, 40 * U); rgba(ctx, LINE, 1); ctx.fill()
        rrect(ctx, -cw / 2, -ch / 2, cw, ch, 34 * U); rgba(ctx, WHITE, 1); ctx.fill()
        ear(ctx, -cw * 0.02, -ch * 0.08, W * 0.075, T, wax)
        pill(ctx, lab, 0, ch * 0.36, col, 44)
        circle(ctx, -cw / 2 + 10 * U, -ch / 2 + 10 * U, 50 * U, LINE, 1); circle(ctx, -cw / 2 + 10 * U, -ch / 2 + 10 * U, 42 * U, YEL, 1)
        text(ctx, str(i + 1), -cw / 2 + 10 * U, -ch / 2 + 10 * U, 56 * U, DARK)
        ctx.restore()
sh_choice_dry = _zoomed(sh_choice, (1.28, 1.34), 0.25, 0.52, 1.0)
sh_choice_sticky = _zoomed(sh_choice, (1.28, 1.34), 0.67, 0.52, 1.5)

def sh_final(ctx, T, lt, k):        # « tell me in the comments! » : retour à l'image 1 (boucle)
    bathroom(ctx, T, "cyan")
    open_girl(ctx, T, "joy", 0.0, 0.0)
    draw_emoji(ctx, "comment", W * 0.22, H * 0.40, 190 * U * (0.9 + 0.1 * math.sin(T * 6)) * ease(pk(lt, 0, 0.3)))

# ---------------------------------------------------------------- liste des plans (un nouveau plan toutes les ~1,8 s)
_TAG = [False]
SHOTS = [
    (0.0, sh_open),                                                  # image 1 : sortie de douche, elle se sent… ça pue
    (A(3), sh_pit),                                                  # « your armpits already smell »
    (A(6), sh_green),                                                # « …again »
    (A(8), sh_notsweat),                                             # « and it's not your sweat »
    (A(13), sh_why),                                                 # « here's why »
    (A(15), sh_promise),                                             # « in two minutes »
    (A(20), sh_cards0),                                              # « four things »
    (A(22), sh_card1), (A(27), sh_card2),
    (A(30), _zoomed(sh_card2, (1.10, 1.15), 0.63, 0.41, 1.0)),
    (A(33), sh_card3),
    (A(37), _zoomed(sh_card3, (1.10, 1.15), 0.46, 0.55, 1.0)),
    (A(39), sh_card4),
    (A(42), _zoomed(sh_card4, (1.10, 1.15), 0.63, 0.58, 1.0)),
    (A(44), chap(1, "pink", "microbe", CORAL)),
    (A(46), _zoomed(chap(1, "pink", "microbe", CORAL), (1.12, 1.18), 0.46, 0.47, 1.0)),
    (A(50), sh_glands),
    (A(57), sh_water_z),
    (A(65), sh_cool),
    (A(69), sh_special),
    (A(74), sh_special_z),
    (A(76), sh_wake_z),
    (A(82), sh_stress),
    (A(87), sh_twist),
    (A(90), sh_nosmell),
    (A(93), sh_nosmell_z),
    (A(97), sh_bugs_lens),
    (A(102), sh_bugs_z),
    (A(105), sh_bugs_z2),
    (A(107), sh_wanted),
    (A(110), sh_name),
    (A(112), sh_eat),
    (A(116), sh_chew),
    (A(119), sh_burp),
    (A(123), sh_burp_z),
    (A(125), sh_stink),
    (A(128), sh_lab),
    (A(133), sh_rewind),
    (A(135), _zoomed(sh_rewind, (1.15, 1.22), 0.46, 0.48, 1.0)),
    (A(137), sh_ancient),
    (A(139), sh_ancient_z),
    (A(141), chap(2, "sky", "shower", CYAN)),
    (A(143), sh_shower),
    (A(146), sh_shower_z),
    (A(149), sh_wash),
    (A(153), sh_wash_z),
    (A(157), sh_hide_z),
    (A(161), sh_hide_z2),
    (A(165), sh_chart),
    (A(169), sh_chart_z),
    (A(171), sh_calendar),
    (A(175), sh_again_z),
    (A(182), sh_work_z),
    (A(188), sh_bonus),
    (A(189), sh_half),
    (A(194), sh_lr),
    (A(201), sh_faceoff),
    (A(203), chap(3, "sun", "alarm", YEL)),
    (A(206), _zoomed(chap(3, "sun", "alarm", YEL), (1.12, 1.18), 0.46, 0.47, 1.0)),
    (A(208), sh_vs),
    (A(212), sh_vs_z),
    (A(216), sh_deo),
    (A(220), sh_plug),
    (A(224), sh_plug_z),
    (A(228), sh_morning),
    (A(236), sh_wet),
    (A(240), sh_derm),
    (A(243), sh_derm_z),
    (A(244), sh_night),
    (A(247), sh_dry),
    (A(250), sh_bed),
    (A(256), sh_settle),
    (A(261), sh_settle_z),
    (A(265), sh_still),
    (A(269), sh_fresh),
    (A(272), sh_fresh_z),
    (A(274), chap(4, "pink", "ear", PINK)),
    (A(277), _zoomed(chap(4, "pink", "ear", PINK), (1.12, 1.18), 0.46, 0.47, 1.0)),
    (A(279), sh_gene),
    (A(282), sh_link),
    (A(286), sh_link_z),
    (A(289), sh_dryear),
    (A(294), sh_flakes),
    (A(296), sh_little),
    (A(300), sh_little_z),
    (A(303), sh_asia),
    (A(308), sh_asia_z),
    (A(311), sh_europe),
    (A(315), sh_uk),
    (A(320), sh_count),
    (A(326), sh_ears),
    (A(331), sh_spray),
    (A(334), sh_shrug),
    (A(341), sh_lesson),
    (A(344), sh_lesson_z),
    (A(349), sh_lesson_z2),
    (A(350), sh_choice),
    (A(353), sh_choice_dry),
    (A(355), sh_choice_sticky),
    (A(356), sh_final),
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
CH = [A(44), A(141), A(203), A(274)]
def titles(ctx, T):
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    if e <= 0: return
    Y1, Y2 = H * 0.115, H * 0.195
    def show(a, b): return (1.0 if a <= 0 and T < b - 0.12 else pk(T, a)) * (1 - pk(T, b - 0.12, 0.12)) * e
    def ttl(s, y, size, col, a, b, emoji=None): title(ctx, s, y, size, col, show(a, b), emoji)
    # accroche : ≤ 3 mots pendant la 1re seconde
    ttl("STILL SMELLY", Y1, 215, STINK, -1, A(8), "nausea")
    ttl("AFTER A SHOWER", Y2, 165, WHITE, 1.0, A(8), "shower")
    ttl("NOT YOUR SWEAT", Y1, 190, CYAN, A(8), A(13), "drop")
    ttl("HERE'S WHY", Y1, 240, YEL, A(13), A(15), "mag")
    # promesse
    ttl("IN 2 MINUTES", Y1, 215, WHITE, A(15), A(22), "stopwatch")
    ttl("4 THINGS", Y2, 190, YEL, A(20), A(22))
    ttl("WHAT MAKES IT", Y1, 200, CORAL, A(22), A(27), "microbe")
    ttl("WHY SHOWERS FAIL", Y1, 180, CYAN, A(27), A(33), "shower")
    ttl("THE TIMING MISTAKE", Y1, 165, YEL, A(33), A(39), "alarm")
    ttl("THE EARWAX TEST", Y1, 180, PINK, A(39), A(44), "ear")
    # 1. ce qui fait l'odeur
    ttl("WHAT MAKES", Y1, 215, WHITE, A(44), A(50))
    ttl("THE SMELL", Y2, 200, CORAL, A(46), A(50), "nose")
    ttl("2 KINDS", Y1, 230, YEL, A(50), A(57))
    ttl("OF SWEAT GLANDS", Y2, 160, WHITE, A(52), A(57))
    ttl("WATER + SALT", Y1, 210, CYAN, A(57), A(69), "salt")
    ttl("TO COOL YOU DOWN", Y2, 160, WHITE, A(65), A(69), "snow")
    ttl("ARMPITS", Y1, 235, PINK, A(69), A(76))
    ttl("SPECIAL GLANDS", Y2, 170, PURPLE, A(73), A(76), "sparkles")
    ttl("PUBERTY", Y1, 235, PINK, A(76), A(82))
    ttl("WAKES THEM UP", Y2, 170, WHITE, A(77), A(82), "alarm")
    ttl("STRESS", Y1, 245, CORAL, A(82), A(87), "anxious")
    ttl("FIRES THEM", Y2, 185, WHITE, A(83), A(87), "bolt")
    ttl("PLOT TWIST!", Y1, 240, YEL, A(87), A(90), "bang")
    ttl("THIS SWEAT", Y1, 230, PURPLE, A(90), A(97))
    ttl("HAS NO SMELL", Y2, 180, GREEN, A(92), A(97), "check")
    ttl("BACTERIA", Y1, 245, GREEN, A(97), A(107), "microbe")
    ttl("ON YOUR SKIN", Y2, 175, WHITE, A(104), A(107))
    ttl("THE CULPRIT", Y1, 230, CORAL, A(107), A(110), "warning")
    ttl("STAPHYLOCOCCUS", Y1, 175, PURPLE, A(110), A(112))
    ttl("HOMINIS", Y2, 185, WHITE, A(111), A(112))
    ttl("IT SWALLOWS", Y1, 220, YEL, A(112), A(119))
    ttl("A SWEAT MOLECULE", Y2, 150, WHITE, A(114), A(119), "drop")
    ttl("SPITS OUT", Y1, 230, STINK, A(119), A(125))
    ttl("SULFUR", Y2, 200, YEL, A(122), A(125), "nausea")
    ttl("THAT'S THE STINK!", Y1, 180, STINK, A(125), A(128), "nausea")
    ttl("TRACED BACK", Y1, 225, CYAN, A(128), A(133), "micro")
    ttl("60 MILLION", Y1, 230, YEL, A(133), A(137))
    ttl("YEARS AGO", Y2, 185, WHITE, A(135), A(137), "hourglass")
    ttl("BEFORE HUMANS", Y1, 200, CORAL, A(137), A(141), "volcano")
    # 2. la douche
    ttl("WHY SHOWERS", Y1, 215, CYAN, A(141), A(149))
    ttl("CAN'T STOP IT", Y2, 180, WHITE, A(145), A(149), "cross")
    ttl("SOAP WASHES", Y1, 215, PINK, A(149), A(157), "soap")
    ttl("THE SURFACE", Y2, 175, WHITE, A(155), A(157))
    ttl("OTHERS HIDE", Y1, 215, PURPLE, A(157), A(165), "hide")
    ttl("IN HAIR FOLLICLES", Y2, 150, WHITE, A(161), A(165))
    ttl("THEY STAY", Y1, 230, GREEN, A(165), A(175))
    ttl("EVEN AFTER WASHING", Y2, 140, WHITE, A(171), A(175), "shower")
    ttl("YOU SWEAT AGAIN", Y1, 190, CYAN, A(175), A(188), "droplets")
    ttl("BACK TO WORK", Y2, 170, YEL, A(182), A(188), "hat")
    ttl("BONUS", Y1, 250, YEL, A(188), A(194), "star")
    ttl("1 IN 2 PEOPLE", Y2, 175, WHITE, A(189), A(194), "people")
    ttl("LEFT ≠ RIGHT", Y1, 220, CORAL, A(194), A(203))
    ttl("DIFFERENT BACTERIA", Y2, 140, WHITE, A(200), A(203), "microbe")
    # 3. le timing
    ttl("THE TIMING", Y1, 225, YEL, A(203), A(208))
    ttl("MISTAKE", Y2, 200, CORAL, A(206), A(208), "alarm")
    ttl("DEODORANT ≠", Y1, 200, PINK, A(208), A(216))
    ttl("ANTIPERSPIRANT", Y2, 165, CYAN, A(210), A(216))
    ttl("DEODORANT", Y1, 220, PINK, A(216), A(220))
    ttl("FIGHTS THE SMELL", Y2, 155, WHITE, A(217), A(220), "flower")
    ttl("ANTIPERSPIRANT", Y1, 185, CYAN, A(220), A(228))
    ttl("PLUGS SWEAT DUCTS", Y2, 145, WHITE, A(221), A(228), "lock")
    ttl("MORNING?", Y1, 240, YEL, A(228), A(240), "alarm")
    ttl("AFTER A SHOWER", Y2, 165, WHITE, A(236), A(240), "droplets")
    ttl("DERMATOLOGISTS", Y1, 170, PINK, A(240), A(250))
    ttl("AT NIGHT", Y2, 195, CYAN, A(244), A(247), "moon")
    ttl("ON DRY SKIN", Y2, 180, GREEN, A(247), A(250), "check")
    ttl("YOU SWEAT LESS", Y1, 195, CYAN, A(250), A(256))
    ttl("WHILE YOU SLEEP", Y2, 160, WHITE, A(253), A(256), "sleep")
    ttl("TIME TO PLUG", Y1, 210, CYAN, A(256), A(265))
    ttl("YOUR SWEAT DUCTS", Y2, 150, WHITE, A(262), A(265), "lock")
    ttl("STILL WORKS", Y1, 220, GREEN, A(265), A(274), "muscle")
    ttl("AFTER YOUR SHOWER", Y2, 145, WHITE, A(269), A(274), "shower")
    # 4. le cérumen
    ttl("THE EARWAX", Y1, 225, PINK, A(274), A(279))
    ttl("TEST", Y2, 220, YEL, A(277), A(279), "ear")
    ttl("ONE GENE", Y1, 240, PURPLE, A(279), A(289), "dna")
    ttl("EARWAX + ARMPITS", Y2, 150, WHITE, A(282), A(289))
    ttl("DRY EARWAX", Y1, 225, YEL, A(289), A(303), "ear")
    ttl("= LITTLE ODOR", Y2, 175, GREEN, A(296), A(303), "flower")
    ttl("COMMON", Y1, 240, GREEN, A(303), A(311))
    ttl("IN EAST ASIA", Y2, 180, WHITE, A(308), A(311), "asia")
    ttl("RARE", Y1, 250, CORAL, A(311), A(315))
    ttl("IN EUROPE", Y2, 185, WHITE, A(313), A(315), "europe")
    ttl("BRITISH STUDY", Y1, 200, CYAN, A(315), A(320), "uk")
    ttl("4 OUT OF 5", Y1, 230, YEL, A(320), A(334))
    ttl("USED DEODORANT", Y2, 160, WHITE, A(331), A(334))
    ttl("DIDN'T NEED IT", Y1, 205, CORAL, A(334), A(341), "shrug")
    # l'enseignement, en grand jusqu'à l'écran de fin
    ttl("ANTIPERSPIRANT", Y1, 185, CYAN, A(341), 1e9)
    ttl("AT NIGHT", Y2, 205, YEL, A(344), 1e9, "moon")
    if T >= A(346):
        pill(ctx, "ON DRY SKIN", W * 0.46, H * 0.275, GREEN, 54, pk(T, A(346)) * e, emoji="check")
    if T >= A(350):
        pill(ctx, "DRY OR STICKY?", W * 0.46, H * 0.335, WHITE, 50, pk(T, A(350)) * e, emoji="ear")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = False
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    if _TAG[0]: tag(ctx, _TAG[0], e)
    if CH[0] <= T < A(341): progress(ctx, T, e)
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "promise", "glands", "bacteria", "shower", "mistake", "earwax", "lesson")}
SHORT_SCENES = ["hook", "promise", "glands", "bacteria", "shower", "mistake", "earwax", "lesson"]

def cover(ctx):
    """Affiche = titre = accroche : « YOUR SHOWER CAN'T STOP » / « ARMPIT SMELL 😳 » ; elle sent son aisselle en sortant de la douche.
    Essentiel entre 14 % et 86 % de H."""
    T = 0.45
    ctx.save(); ctx.translate(W * 0.50, H * 0.47); ctx.scale(1.14, 1.14); ctx.translate(-W * 0.50, -H * 0.44)
    bathroom(ctx, T, "cyan"); open_girl(ctx, T, "gross", 0.6)
    ctx.restore()
    stink_cloud(ctx, W * 0.875, H * 0.575, W * 0.085, T, "grump", 1.0)   # le nuage d'odeur, à côté de l'aisselle
    scrim(ctx, 0.33, 0.55)
    poster_text(ctx, "YOUR SHOWER", W * 0.5, H * 0.185, 175 * U, YEL, W * 0.90)
    poster_text(ctx, "CAN'T STOP", W * 0.5, H * 0.262, 190 * U, WHITE, W * 0.90)
    ctx.rectangle(0, H * 0.655, W, H * 0.20); rgba(ctx, (0.04, 0.10, 0.02), 0.50); ctx.fill()
    size = 185 * U; font(ctx, size); tw = min(ctx.text_extents("ARMPIT SMELL").width, W * 0.74)
    poster_text(ctx, "ARMPIT SMELL", W * 0.5 - 80 * U, H * 0.712, size, STINK, W * 0.74)
    draw_emoji(ctx, "flushed", W * 0.5 - 80 * U + tw / 2 + 100 * U, H * 0.712, 160 * U)
    pill(ctx, "IT'S NOT YOUR SWEAT", W * 0.5, H * 0.805, WHITE, 54, 1.0, emoji="microbe")

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("shower", 0.0, 0.30)                  # image 1 : la douche coule encore
_f("sniff1", 0.55, 0.85)                 # elle renifle son aisselle
_f("stink", A(5), 0.40)                  # beurk
_s("whoosh", A(8) - 0.08, 0.5)
_s("whoosh", A(13) - 0.08, 0.6); _s("shimmer", A(13) + 0.1, 0.8)
for i in range(4): _s("tick", A(15) + 0.25 * i, 0.9)
for i in range(4): _s("tick", A(20) + 0.12 * i + 0.05, 0.8)
for a_ in (22, 27, 33, 39): _s("ding", A(a_) + 0.15, 0.6)
for a_ in (44, 141, 203, 274): _s("riser", A(a_) - 0.9, 0.5, dur=0.9); _s("hit", A(a_), 0.8)
_s("whoosh", A(50) - 0.08, 0.5); _f("bubbles", A(57), 0.30)
_s("whoosh", A(65) - 0.08, 0.5)
_s("shimmer", A(69) + 0.2, 0.9)
_f("alarm", WT("wake") - 0.05, 0.55)
_s("heartbeat", A(82), 0.9, dur=1.8)
_s("hit", A(87), 0.9)
_f("sniff1", A(90) + 0.1, 0.6); _s("ding", A(93), 0.7)
_s("shimmer", A(97), 0.8); _f("bubbles", A(97) + 0.2, 0.25)
_s("whoosh", A(107) - 0.08, 0.5)
_s("shimmer", A(110), 0.9)
_f("gulp", WT("swallows") + 0.1, 0.85)
_f("belch", WT("spits") - 0.05, 0.90)
_f("stink", A(125), 0.35); _f("sniff1", A(125) + 0.45, 0.6)
_s("whoosh", A(128) - 0.08, 0.5)
_s("whoosh", A(133) - 0.08, 0.6, dur=0.8)
_s("whoosh", A(137) - 0.08, 0.5)
_f("shower", A(143), 0.30)
_f("shower", A(149), 0.30); _f("bubbles", A(149) + 0.4, 0.30)
_s("whoosh", A(157) - 0.08, 0.5)
for i in range(7): _s("tick", A(165) + 0.08 * i + 0.05, 0.8)
_s("whoosh", A(171) - 0.08, 0.4)
_f("bubbles", A(175), 0.25)
_s("ding", A(182) + 0.1, 0.6)
_s("shimmer", A(188), 1.0); _s("hit", A(188), 0.6)
_s("whoosh", A(194) - 0.08, 0.5)
_s("hit", A(201), 0.6)
_s("whoosh", A(208) - 0.08, 0.5)
_f("spray", A(216) + 0.25, 0.70)
_f("pop", WT("plugs") + 0.2, 0.75)
_f("alarm", A(228), 0.50)
_f("spray", A(236) + 0.1, 0.45)
_s("whoosh", A(240) - 0.08, 0.5)
_s("shimmer", A(244), 0.9)
_f("snore", A(250), 0.55)
_f("pop", WT("plug") + 0.1, 0.6)
_f("shower", A(265), 0.30)
_s("shimmer", A(269) + 0.1, 1.0)
_s("shimmer", A(279), 0.9)
_s("whoosh", A(289) - 0.08, 0.5)
_s("whoosh", A(303) - 0.08, 0.5)
_s("whoosh", A(315) - 0.08, 0.5)
for i in range(4): _s("tick", A(320) + 0.25 + 0.18 * i, 0.9)
_f("spray", A(331), 0.45)
_s("whoosh", A(341) - 0.08, 0.5)
_s("ding", A(349) + 0.2, 0.6)
_f("squish", A(355), 0.80)
_s("ding", A(356) + 0.2, 0.7)
