exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 066 (Short seul, 9:16, ≈ 35 s) — « Sorry Guys, Beauty Goes to Your Sister 😏 », en DESSINS MAISON.
# Idée de Nazik (2026-12-10, d'après une vidéo TikTok en français sur une célébrité et son fils) : on n'utilise AUCUNE personne
# réelle, seulement une famille inventée (personnages mignons aux grands yeux des ép. 063–065). Accroche « hyper prometteuse »
# (règle du 2026-12-10) : le fait surprenant dès la 1re phrase et dès l'image 1 (fille ✓, fils ✗).
# Faits : la beauté du père et de la mère prédit celle des filles, pas celle des fils ; pères et fils se ressemblent en masculinité
# (Cornwell & Perrett, Animal Behaviour 76: 1843–1853, 2008, Université de St Andrews) ; la masculinité du visage masculin n'est pas
# liée à sa beauté, et les hommes au visage très masculin ont tendance à avoir des sœurs plus masculines et jugées moins belles
# (Lee et al., Psychological Science 25(2): 476–484, 2014 : 411 vrais jumeaux, 782 faux jumeaux, 106 frères et sœurs = 1 299 personnes) ;
# la beauté reste en bonne partie héréditaire dans les deux sexes (Mitchem et al., Behavior Genetics 2014) → formulation prudente.
# Voix Jessica (Runway eleven_v4) ; mots horodatés = build/words.json (faster-whisper ; add_words.py les ajoute à timeline.json).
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
    if a <= 0 or h <= 0.5: return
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

def head(ctx, x, y, s, T, expr="smile", look=(0, 0), lid=0.0, hair=HAIR, skin=SKIN, skin_d=SKIN_D, style="bun", goggles=False, tilt=0.0, masc=0.0, lashes=False):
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
    elif style == "long":   # cheveux longs jusqu'aux épaules (la maman)
        ctx.new_path(); ctx.move_to(x - 1.05 * s, y - 0.25 * s)
        ctx.curve_to(x - 1.30 * s, y + 0.55 * s, x - 1.22 * s, y + 1.25 * s, x - 0.88 * s, y + 1.50 * s); ctx.line_to(x + 0.88 * s, y + 1.50 * s)
        ctx.curve_to(x + 1.22 * s, y + 1.25 * s, x + 1.30 * s, y + 0.55 * s, x + 1.05 * s, y - 0.25 * s)
        ctx.curve_to(x + 1.02 * s, y - 1.25 * s, x - 1.02 * s, y - 1.25 * s, x - 1.05 * s, y - 0.25 * s); ctx.close_path()
        ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(x + sgn * 1.02 * s, y + 0.2 * s); ctx.curve_to(x + sgn * 1.12 * s, y + 0.7 * s, x + sgn * 1.05 * s, y + 1.1 * s, x + sgn * 0.90 * s, y + 1.35 * s)
            ctx.set_line_width(0.04 * s); rgba(ctx, WHITE, 0.22); ctx.stroke()
        heart_path(ctx, x + 0.62 * s, y - 0.78 * s, 0.13 * s); rgba(ctx, PINK, 1); ctx.fill_preserve(); ctx.set_line_width(0.025 * s); rgba(ctx, LINE, 0.8); ctx.stroke()
    elif style == "quiff":   # banane de beau gosse (le papa)
        ctx.new_path(); ctx.move_to(x - 0.82 * s, y - 0.50 * s)
        ctx.curve_to(x - 0.80 * s, y - 1.35 * s, x + 0.05 * s, y - 1.62 * s, x + 0.72 * s, y - 1.34 * s)
        ctx.curve_to(x + 1.08 * s, y - 1.18 * s, x + 1.04 * s, y - 0.72 * s, x + 0.86 * s, y - 0.48 * s); ctx.close_path()
        ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(x - 0.40 * s, y - 1.15 * s); ctx.curve_to(x - 0.10 * s, y - 1.42 * s, x + 0.35 * s, y - 1.42 * s, x + 0.62 * s, y - 1.22 * s)
        ctx.set_line_width(0.05 * s); rgba(ctx, WHITE, 0.30); ctx.stroke()
    else:                # deux macarons sur les côtés
        for sgn in (-1, 1):
            ctx.new_path(); ctx.arc(x + sgn * 0.88 * s, y - 0.62 * s, 0.32 * s, 0, 2 * math.pi); ctx.set_source(hg); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    for sgn in ((-1, 1) if style != "long" else ()):   # oreilles
        circle(ctx, x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, skin_d, 1)
        ctx.new_path(); ctx.arc(x + sgn * 0.93 * s, y + 0.12 * s, 0.19 * s, 0, 2 * math.pi); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        circle(ctx, x + sgn * 0.95 * s, y + 0.12 * s, 0.09 * s, mix(skin_d, (1.0, 0.45, 0.45), 0.4), 1)
    face_path(ctx, x, y, s, masc)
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
        bw_ = 0.12 + 0.07 * masc
        ctx.new_path(); ctx.move_to(-bw_ * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s * (1 - 0.6 * min(masc, 1)), 0.04 * s, -0.04 * s * (1 - 0.6 * min(masc, 1)), bw_ * s, 0.02 * s)
        ctx.set_line_width((0.05 + 0.08 * masc) * s); rgba(ctx, hair, 1); ctx.stroke(); ctx.restore()
        if lashes and mode == "open": draw_lashes(ctx, ex, ey, s, sgn)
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
def kid(ctx, x, y, s, T, expr="smile", arms="tickle", k=0.0, who=1, bottom=None, shake=0.0, look=(0, 0), wig=1.0, coat=False, goggles=False, tgt=None, masc=0.0, lashes=None):
    """Personnage mignon (who=1 : chignon, sweat orange ; who=2 : l'ami, macarons, sweat turquoise)."""
    sk, skd, hr, sh, shd, st = {1: (SKIN, SKIN_D, HAIR, SHIRT, SHIRT_D, "bun"), 2: (SKIN2, SKIN2_D, HAIR2, SHIRT2, SHIRT2_D, "puffs"),
                                3: (SKIN3, SKIN3_D, HAIR3, SHIRT3, SHIRT3_D, "quiff"), 4: (SKIN2, SKIN2_D, HAIR2, SHIRT4, SHIRT4_D, "short"),
                                5: (SKIN, SKIN_D, GREYH, SHIRT5, SHIRT5_D, "short"), 6: (SKIN, SKIN_D, HAIR, BLAZ, BLAZ_D, "bun"),
                                7: (SKIN, SKIN_D, HAIR, DRESS, DRESS_D, "long"), 8: (SKIN, SKIN_D, HAIR, GOLDT, GOLDT_D, "puffs"),
                                9: (SKIN3, SKIN3_D, HAIR3, SHIRT4, SHIRT4_D, "short")}[who]
    if lashes is None: lashes = who in (7, 8)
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
        elif arms == "flex":   # biceps contractés, poings levés
            el = (x + sgn * 1.75 * s, y + 1.20 * s); hd = (x + sgn * 1.55 * s, y + 0.35 * s + 0.05 * s * math.sin(T * 9))
            limb(ctx, [sh_, el, hd], 0.34 * s, sh)
            circle(ctx, x + sgn * 1.55 * s, y + 1.02 * s, 0.24 * s, LINE, 1); circle(ctx, x + sgn * 1.55 * s, y + 1.02 * s, 0.19 * s, sh, 1)
            hand(ctx, hd[0], hd[1], 0.21 * s, sk)
        elif arms in ("pointR", "pointL") and sgn == (1 if arms == "pointR" else -1):   # bras tendu qui montre l'autre
            hd = (x + sgn * 2.05 * s, y + 0.95 * s + 0.04 * s * math.sin(T * 8)); el = (x + sgn * 1.55 * s, y + 1.25 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
            ctx.new_path(); ctx.move_to(hd[0], hd[1]); ctx.line_to(hd[0] + sgn * 0.32 * s, hd[1] - 0.02 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(0.13 * s + 7 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.13 * s); rgba(ctx, sk, 1); ctx.stroke()
        else:   # bras le long du corps
            el = (x + sgn * 1.38 * s, y + 1.95 * s); hd = (x + sgn * 1.32 * s, y + 2.45 * s)
            limb(ctx, [sh_, el, hd], 0.32 * s, sh); hand(ctx, hd[0], hd[1], 0.19 * s, sk)
    head(ctx, x, y, s, T, expr, look, 0.0, hr, sk, skd, st, goggles, 0.0, masc, lashes)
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

# ================================================================ ép. 066 : « Sorry Guys, Beauty Goes to Your Sister »
DRESS, DRESS_D = (1.0, 0.42, 0.66), (0.82, 0.18, 0.46)       # robe rose (la maman)
GOLDT, GOLDT_D = (1.0, 0.82, 0.22), (0.95, 0.56, 0.06)       # haut doré (la fille)
FLAGB = (0.0, 0.37, 0.74)

def face_path(ctx, x, y, s, m=0.0):
    """Contour du visage : ovale (m = 0) ou mâchoire de plus en plus carrée (m = masculinité, 0 → 1,6)."""
    ctx.new_path()
    if m <= 0: ell(ctx, x, y, 1.0 * s, 0.94 * s); return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, 0.94 * s); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore()
    _jaw_lower(ctx, x, y, s, m); ctx.close_path()

def _jaw_lower(ctx, x, y, s, m, start=False):
    m1 = min(m, 1.6)
    yb = y + (0.94 + 0.10 * m1) * s; c = max(0.12, 0.42 - 0.16 * m1); wj = 1.0 + 0.04 * m1
    if start: ctx.move_to(x + wj * s, y + 0.30 * s)
    else: ctx.line_to(x + wj * s, y + 0.30 * s)
    ctx.curve_to(x + wj * s, yb - 0.30 * c * s, x + (wj - 0.4 * c) * s, yb, x + (wj - c) * s, yb)
    ctx.line_to(x - (wj - c) * s, yb)
    ctx.curve_to(x - (wj - 0.4 * c) * s, yb, x - wj * s, yb - 0.30 * c * s, x - wj * s, y + 0.30 * s)

def draw_lashes(ctx, ex, ey, s, sgn):
    rx, ry = 0.22 * s * 1.10, 0.27 * s * 1.08
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(0.045 * s); rgba(ctx, LINE, 1)
    for th in (0.45, 0.85, 1.22):
        px_, py_ = ex + sgn * rx * math.sin(th), ey - ry * math.cos(th)
        ctx.new_path(); ctx.move_to(px_, py_); ctx.line_to(px_ + sgn * 0.12 * s * math.sin(th + 0.3), py_ - 0.12 * s * math.cos(th + 0.3)); ctx.stroke()

def beauty_stream(ctx, x0, y0, x1, y1, T, bend=0.0, a=1.0, n=28, miss=0.0, speed=0.9):
    """Flux d'étoiles dorées et roses de (x0, y0) vers (x1, y1) ; miss ≠ 0 : le flux fait un écart au dernier moment et rate la cible."""
    cxp, cyp = (x0 + x1) / 2 + bend, (y0 + y1) / 2 - abs(bend) * 0.3
    for i in range(n):
        u = (T * speed + i / n) % 1
        bx = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cxp + u * u * x1
        by = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cyp + u * u * y1
        if miss: bx += miss * max(0.0, u - 0.55) ** 2 * 5.0; by -= abs(miss) * max(0.0, u - 0.55) ** 2 * 0.9
        r = (13 + 7 * math.sin(i * 1.7 + T * 6)) * U
        al = a * (0.35 + 0.65 * math.sin(math.pi * u))
        star_path(ctx, bx, by, r * 1.9); rgba(ctx, LINE, 0.35 * al); ctx.fill()
        star_path(ctx, bx, by, r * 1.5); rgba(ctx, (YEL, PINK, WHITE)[i % 3], al); ctx.fill()

def frame_box(ctx, x, y, w, h, col, a=1.0):
    rrect(ctx, x - w / 2 - 16 * U, y - h / 2 - 16 * U, w + 32 * U, h + 32 * U, 30 * U); rgba(ctx, LINE, a); ctx.fill()
    rrect(ctx, x - w / 2 - 9 * U, y - h / 2 - 9 * U, w + 18 * U, h + 18 * U, 26 * U); rgba(ctx, col, a); ctx.fill()
    rrect(ctx, x - w / 2 + 9 * U, y - h / 2 + 9 * U, w - 18 * U, h - 18 * U, 18 * U)
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgb(0, 0.86, 0.95, 1.0); g.add_color_stop_rgb(1, 1.0, 1.0, 1.0)
    ctx.set_source(g); ctx.fill()

def portrait(ctx, x, y, w, h, who, T, expr="smile", col=CYAN, masc=0.0, a=1.0, sc=1.0, dx=0.0, sungl=False):
    """Photo encadrée d'un personnage (buste), qui « claque » à l'apparition (sc)."""
    if a <= 0 or sc <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.translate(-x, -y)
    frame_box(ctx, x, y, w, h, col, a)
    ctx.save(); rrect(ctx, x - w / 2 + 9 * U, y - h / 2 + 9 * U, w - 18 * U, h - 18 * U, 18 * U); ctx.clip()
    s = min(w, h * 1.6) * 0.20
    SUNGL[0] = sungl
    kid(ctx, x + dx, y - h * 0.08, s, T, expr, "down", who=who, bottom=y + h / 2, masc=masc)
    SUNGL[0] = False
    ctx.restore(); ctx.restore()

def rating(ctx, x, y, n, size, k=1.0, a=1.0):
    """5 étoiles (n pleines) qui apparaissent l'une après l'autre (k)."""
    for i in range(5):
        kk = ease(clamp(k * 5.5 - i))
        if kk <= 0: continue
        sx = x + (i - 2) * size * 2.35; r = size * (0.5 + 0.5 * kk)
        star_path(ctx, sx, y, r * 1.22); rgba(ctx, LINE, a); ctx.fill()
        star_path(ctx, sx, y, r); rgba(ctx, YEL if i < n else (0.80, 0.84, 0.92), a); ctx.fill()

def fat_arrow(ctx, x0, y0, x1, y1, col, w=26, a=1.0, dashed=False, broken=0.0):
    ang = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); hl = w * 2.2 * U
    ctx.save(); ctx.translate(x0, y0); ctx.rotate(ang)
    segs = [(0, L - hl)]
    if broken > 0: g0 = (L - hl) * 0.38; segs = [(0, g0), (g0 + (L - hl) * 0.30 * broken, L - hl)]
    for lw, c in ((w * U + 12 * U, LINE), (w * U, col)):
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, c, a)
        ctx.set_dash([w * 1.4 * U, w * 1.1 * U] if dashed else [])
        for (p, q) in segs:
            ctx.new_path(); ctx.move_to(p, 0); ctx.line_to(q, 0); ctx.stroke()
        ctx.set_dash([])
    for gr, c in ((10 * U, LINE), (0, col)):
        ctx.new_path(); ctx.move_to(L + gr * 0.6, 0); ctx.line_to(L - hl - gr, -hl * 0.75 - gr); ctx.line_to(L - hl - gr, hl * 0.75 + gr); ctx.close_path()
        rgba(ctx, c, a); ctx.fill()
    ctx.restore()

def saltire(ctx, x0, y0, w, h):
    ctx.rectangle(x0, y0, w, h); rgba(ctx, FLAGB, 1); ctx.fill()
    ctx.save(); ctx.rectangle(x0, y0, w, h); ctx.clip()
    ctx.set_line_width(h * 0.20); rgba(ctx, WHITE, 1)
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + w, y0 + h); ctx.move_to(x0 + w, y0); ctx.line_to(x0, y0 + h); ctx.stroke()
    ctx.restore()

def flag(ctx, x, y, w, h, T):
    """Drapeau écossais qui flotte au vent, sur son mât."""
    x0, y0 = x - w / 2, y - h / 2
    rrect(ctx, x0 - 34 * U, y0 - 40 * U, 22 * U, h * 2.9, 10 * U); rgba(ctx, LINE, 1); ctx.fill()
    rrect(ctx, x0 - 30 * U, y0 - 36 * U, 14 * U, h * 2.9, 7 * U); rgba(ctx, (0.85, 0.86, 0.92), 1); ctx.fill()
    circle(ctx, x0 - 23 * U, y0 - 44 * U, 20 * U, GOLDS, 1)
    N = 36
    for i in range(N):
        u = i / N; wv = 20 * U * math.sin(T * 5.5 - u * 6.5) * (0.25 + u)
        sh = 0.10 * math.sin(T * 5.5 - u * 6.5 - 0.8)
        ctx.save(); ctx.rectangle(x0 + w * u, y0 + wv - 2 * U, w / N + 1.5, h + 4 * U); ctx.clip(); ctx.translate(0, wv)
        rrect(ctx, x0 - 8 * U, y0 - 8 * U, w + 16 * U, h + 16 * U, 6 * U); rgba(ctx, LINE, 1); ctx.fill()
        saltire(ctx, x0, y0, w, h)
        ctx.rectangle(x0, y0, w, h); rgba(ctx, (1, 1, 1) if sh > 0 else (0, 0, 0), abs(sh)); ctx.fill()
        ctx.restore()

def mini_family(ctx, x, y, w, h, T, girl=True, col=CYAN, rot=0.0, sc=1.0):
    """Photo de famille encadrée (têtes seules) : papa, maman et un enfant."""
    if sc <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc); ctx.translate(-x, -y)
    frame_box(ctx, x, y, w, h, col)
    ctx.save(); rrect(ctx, x - w / 2 + 9 * U, y - h / 2 + 9 * U, w - 18 * U, h - 18 * U, 18 * U); ctx.clip()
    s = h * 0.19
    head(ctx, x - w * 0.24, y - h * 0.08, s, T, "smile", hair=HAIR3, skin=SKIN3, skin_d=SKIN3_D, style="quiff", masc=0.5)
    head(ctx, x + w * 0.24, y - h * 0.08, s * 0.96, T, "happy", hair=HAIR, style="long", lashes=True)
    if girl: head(ctx, x, y + h * 0.20, s * 0.80, T, "joy", hair=HAIR, style="puffs", lashes=True)
    else: head(ctx, x, y + h * 0.20, s * 0.80, T, "smile", hair=HAIR3, skin=SKIN3, skin_d=SKIN3_D, style="short")
    ctx.restore(); ctx.restore()

def gene_ball(ctx, x, y, r, col, rot=0.0):
    circle(ctx, x, y, r * 1.14, LINE, 1); circle(ctx, x, y, r, col, 1)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.set_line_width(r * 0.14); rgba(ctx, WHITE, 0.95)
    for ph in (0, math.pi):
        ctx.new_path()
        for j in range(13):
            v = -0.62 + 1.24 * j / 12; ctx.line_to(r * 0.32 * math.sin(v * 5 + ph), v * r)
        ctx.stroke()
    ctx.restore()
    circle(ctx, x - r * 0.35, y - r * 0.38, r * 0.18, WHITE, 0.75)

def gene_globe(ctx, x, y, r, T):
    """Machine de loterie : une sphère de verre où tournent des boules d'ADN."""
    ctx.new_path(); ctx.move_to(x - r * 0.55, y + r * 1.45); ctx.line_to(x - r * 0.25, y + r * 0.95); ctx.line_to(x + r * 0.25, y + r * 0.95); ctx.line_to(x + r * 0.55, y + r * 1.45); ctx.close_path()
    rgba(ctx, CORAL, 1); ctx.fill_preserve(); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke()
    circle(ctx, x, y, r * 1.04, LINE, 1)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.add_color_stop_rgba(0, 1, 1, 1, 0.75); g.add_color_stop_rgba(1, 0.75, 0.90, 1.0, 0.55)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for j in range(14):
        sp = 3.2 * (1 + 0.25 * (j % 3)); an = T * sp + j * 2.4; rr = r * (0.18 + 0.58 * ((j * 0.37) % 1))
        gene_ball(ctx, x + rr * math.cos(an), y + rr * math.sin(an) * 0.9, r * 0.17, PHOTO_COLS[j % 7], an)
    ctx.new_path(); ctx.arc(x, y, r * 0.86, 3.5, 4.4); ctx.set_line_width(r * 0.07); rgba(ctx, WHITE, 0.8); ctx.stroke()
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()

def neq(ctx, x, y, s, T, a=1.0):
    """Gros signe « ≠ » néon."""
    for lw, c, al in ((s * 0.34, LINE, 1.0), (s * 0.22, YEL, 1.0)):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(lw); rgba(ctx, c, al * a)
        ctx.new_path(); ctx.move_to(x - s * 0.7, y - s * 0.28); ctx.line_to(x + s * 0.7, y - s * 0.28)
        ctx.move_to(x - s * 0.7, y + s * 0.28); ctx.line_to(x + s * 0.7, y + s * 0.28)
        ctx.move_to(x + s * 0.38, y - s * 0.85); ctx.line_to(x - s * 0.38, y + s * 0.85); ctx.stroke()

def badge_circle(ctx, x, y, r, col, T):
    glow(ctx, x, y, r * 1.7, col, 0.45)
    circle(ctx, x, y, r * 1.06, LINE, 1)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.45)); g.add_color_stop_rgb(1, *col)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

def hearts_up(ctx, x, y, w, T, n=7, a=1.0):
    for i in range(n):
        ph = (T * 0.45 + i / n) % 1
        hx = x + w * ((i * 0.37) % 1 - 0.5) + 14 * U * math.sin(T * 3 + i); hy = y - ph * H * 0.18
        heart_path(ctx, hx, hy, (22 + 10 * (i % 3)) * U); rgba(ctx, (PINK, CORAL, (1, 0.6, 0.8))[i % 3], a * math.sin(math.pi * ph)); ctx.fill()

# ---------------------------------------------------------------- plans
def family(ctx, T, dy=0.0, badges=1.0, bg=True, bot=None):
    """Portrait de famille (image 1 et dernière image) : la fille rayonne (✓), le fils est tout ordinaire (✗)."""
    if bg: pbg(ctx, T, "lav", 0.5, 0.40, rays=True)
    H_ = H if bot is None else bot
    gx, gy, ks = W * 0.71, H * (0.565 + dy), W * 0.10
    glow(ctx, gx, gy, W * 0.32, YEL, 0.55 + 0.10 * math.sin(T * 4))
    SUNGL[0] = False
    kid(ctx, W * 0.27, H * (0.36 + dy), W * 0.118, T, "smile", "down", who=3, bottom=H_, masc=0.5)
    kid(ctx, W * 0.655, H * (0.37 + dy), W * 0.112, T, "happy", "down", who=7, bottom=H_)
    sparkles(ctx, W * 0.46, H * (0.33 + dy), W * 0.32, H * 0.05, T, 5, 0.6, 60)
    sx_ = W * 0.20
    kid(ctx, sx_, H * (0.568 + dy), ks, T, "flat", "down", who=9, bottom=H_)
    kid(ctx, gx, gy, ks, T, "joy", "up", who=8, bottom=H_)
    sparkles(ctx, gx, gy, W * 0.19, H * 0.065, T, 6, 1.0, 72)
    if badges > 0:
        draw_emoji(ctx, "crown", gx, gy - ks * 1.18, 130 * U, badges)
        draw_emoji(ctx, "check", gx + ks * 1.75, gy + ks * 0.55, 130 * U, badges)
        draw_emoji(ctx, "cross", sx_ + ks * 1.55, gy + ks * 0.55, 120 * U, badges)
        qy = H * (0.568 + dy) - ks * 1.45 - 10 * U * abs(math.sin(T * 4))
        draw_emoji(ctx, "question", sx_, qy, 105 * U, badges)

def sh_family(ctx, T, lt, k): family(ctx, T)

def sh_parents(ctx, T, lt, k):        # « beautiful parents » : papa beau gosse (lunettes de soleil), maman rayonnante
    pbg(ctx, T, "pink", 0.5, 0.45, rays=True)
    hearts_up(ctx, W * 0.46, H * 0.62, W * 0.80, T)
    SUNGL[0] = True
    kid(ctx, W * 0.28, H * 0.45, W * 0.15, T, "happy", "down", who=3, bottom=H, masc=0.5)
    SUNGL[0] = False
    kid(ctx, W * 0.66, H * 0.46, W * 0.145, T, "happy", "down", who=7, bottom=H)
    sparkles(ctx, W * 0.46, H * 0.43, W * 0.42, H * 0.12, T, 7, 1.0, 80)

def sh_pass(ctx, T, lt, k):           # « pass their beauty to their daughters » : la beauté coule des parents vers la fille
    pbg(ctx, T, "sun", 0.5, 0.55, rays=True)
    dx_, dy_ = W * 0.46, H * 0.565
    glow(ctx, dx_, dy_, W * 0.34, YEL, 0.35 + 0.35 * ease(k))
    kid(ctx, W * 0.27, H * 0.318, W * 0.075, T, "happy", "down", who=3, bottom=H * 0.48, masc=0.5)
    kid(ctx, W * 0.65, H * 0.322, W * 0.072, T, "happy", "down", who=7, bottom=H * 0.48)
    kid(ctx, dx_, dy_, W * 0.12, T, "joy", "up", who=8, bottom=H)
    beauty_stream(ctx, W * 0.27, H * 0.36, dx_ - W * 0.02, dy_ - W * 0.04, T, bend=-W * 0.10)
    beauty_stream(ctx, W * 0.65, H * 0.36, dx_ + W * 0.02, dy_ - W * 0.04, T + 0.37, bend=W * 0.10)
    sparkles(ctx, dx_, dy_, W * 0.24, H * 0.07, T, 6, ease(k), 70)

def sh_daughter(ctx, T, lt, k):       # « …daughters » : la fille, couronne et paillettes
    pbg(ctx, T, "peach", 0.5, 0.45, rays=True)
    x, y, s = W * 0.46, H * 0.48, W * 0.18
    glow(ctx, x, y, W * 0.45, YEL, 0.6)
    kid(ctx, x, y, s, T, "joy", "up", who=8, bottom=H)
    draw_emoji(ctx, "crown", x, y - s * 1.30 - 8 * U * math.sin(T * 5), 210 * U)
    sparkles(ctx, x, y, W * 0.40, H * 0.13, T, 7, 1.0, 85)
    draw_emoji(ctx, "check", x + s * 1.95, y + s * 1.6, 170 * U)

def sh_son(ctx, T, lt, k):            # « …not their sons » : le flux de beauté fait un écart et rate le fils
    pbg(ctx, T, "cyan", 0.5, 0.45)
    x, y, s = W * 0.46, H * 0.49, W * 0.17
    beauty_stream(ctx, W * 0.05, H * 0.27, x, y - s * 0.2, T, bend=W * 0.05, miss=W * 2.2, speed=1.1)
    kid(ctx, x, y, s, T, "shock" if lt > 0.25 else "flat", "down", who=9, bottom=H)
    qy = y - s * 1.55 - 14 * U * abs(math.sin(T * 4))
    draw_emoji(ctx, "question", x + s * 0.2, qy, 150 * U)
    draw_emoji(ctx, "cross", x + s * 1.85, y + s * 1.0, 170 * U)

def sh_lab(ctx, T, lt, k):            # « Scientists… » : une chercheuse examine les photos à la loupe
    lab_bg(ctx, T)
    x, y, s = W * 0.33, H * 0.47, W * 0.14
    kid(ctx, x, y, s, T, "focus", "reach", who=1, bottom=H, coat=True, goggles=True)
    mini_family(ctx, W * 0.70, H * 0.47, W * 0.30, H * 0.12, T, True, PINK, 0.06)
    hx, hy = x + 2.00 * s, y + 1.45 * s
    draw_emoji(ctx, "mag", hx + W * 0.06, hy - W * 0.10 + 10 * U * math.sin(T * 3), 230 * U)
    _TAG[0] = "Cornwell & Perrett, Animal Behaviour, 2008"

def sh_scot(ctx, T, lt, k):           # « …in Scotland » : drapeau écossais + deux chercheuses
    pbg(ctx, T, "sky", 0.5, 0.40, rays=True)
    clouds(ctx, T, (0.27, 0.36), 0.8)
    flag(ctx, W * 0.50, H * 0.355, W * 0.54, H * 0.135, T)
    kid(ctx, W * 0.26, H * 0.595, W * 0.095, T, "happy", "up", who=1, bottom=H, coat=True)
    kid(ctx, W * 0.68, H * 0.60, W * 0.092, T, "joy", "down", who=2, bottom=H, coat=True, goggles=True)
    _TAG[0] = "University of St Andrews · Cornwell & Perrett, 2008"

def sh_photos(ctx, T, lt, k):         # « …saw it in family photos » : un mur de photos de famille qui apparaissent
    pbg(ctx, T, "mint", 0.5, 0.45, rays=True)
    pos = ((0.27, 0.305, -0.05, True), (0.66, 0.315, 0.04, False), (0.26, 0.455, 0.03, False), (0.67, 0.465, -0.04, True), (0.28, 0.605, -0.03, True), (0.66, 0.612, 0.05, False))
    for i, (fx, fy, rot, girl) in enumerate(pos):
        mini_family(ctx, W * fx, H * fy, W * 0.34, H * 0.115, T + i * 0.4, girl, PHOTO_COLS[i], rot, pop(lt, 0.10 + i * 0.13))
    if lt < 0.22: ctx.rectangle(0, 0, W, H); rgba(ctx, WHITE, 0.7 * (1 - lt / 0.22)); ctx.fill()   # flash
    _TAG[0] = "Cornwell & Perrett, Animal Behaviour, 2008"

# schéma simplifié : parents → fille ✓, parents → fils ?
CPL = (0.46, 0.315, 0.56, 0.11)
DGT = (0.24, 0.535, 0.30, 0.14)
SON = (0.68, 0.535, 0.30, 0.14)
def diagram(ctx, T, lt, stage):
    pbg(ctx, T, "sky", 0.5, 0.45)
    cx, cy, cw, ch = CPL
    frame_box(ctx, W * cx, H * cy, W * cw, H * ch, PINK)
    ctx.save(); rrect(ctx, W * (cx - cw / 2) + 9 * U, H * (cy - ch / 2) + 9 * U, W * cw - 18 * U, H * ch - 18 * U, 18 * U); ctx.clip()
    s = H * ch * 0.21
    kid(ctx, W * (cx - cw * 0.22), H * cy - H * ch * 0.06, s, T, "happy", "down", who=3, bottom=H * (cy + ch / 2), masc=0.5)
    kid(ctx, W * (cx + cw * 0.22), H * cy - H * ch * 0.05, s * 0.96, T, "happy", "down", who=7, bottom=H * (cy + ch / 2))
    ctx.restore()
    sparkles(ctx, W * cx, H * cy, W * cw * 0.55, H * ch * 0.45, T, 4, 0.8, 55)
    rating(ctx, W * cx, H * (cy + ch / 2 + 0.026), 5, 26 * U, 1.0 if stage else prog(lt, 0.15, 0.9))
    if stage >= 1:
        k1 = 1.0 if stage > 1 else prog(lt, 0.0, 0.35)
        fat_arrow(ctx, W * (cx - 0.10), H * 0.405, W * (DGT[0] + 0.03), H * (DGT[1] - DGT[3] / 2 - 0.012), GREEN, 24, k1)
        dx, dy, dw, dh = DGT
        glow(ctx, W * dx, H * dy, W * 0.22, YEL, 0.45 * k1)
        portrait(ctx, W * dx, H * dy, W * dw, H * dh, 8, T, "joy", GREEN, sc=pop(lt, 0.1) if stage == 1 else 1.0)
        rating(ctx, W * dx, H * (dy + dh / 2 + 0.03), 5, 24 * U, prog(lt, 0.35, 1.0) if stage == 1 else 1.0)
        draw_emoji(ctx, "check", W * (dx + dw / 2), H * (dy - dh / 2), 120 * U, k1)
    if stage >= 2:
        k2 = 1.0 if stage > 2 else prog(lt, 0.0, 0.35)
        bro = prog(lt, 0.1, 0.5) if stage == 3 else 0.0
        fat_arrow(ctx, W * (cx + 0.10), H * 0.405, W * (SON[0] - 0.03), H * (SON[1] - SON[3] / 2 - 0.012), CORAL if stage == 3 else (0.85, 0.88, 0.95), 24, k2, dashed=True, broken=bro)
        sx, sy, sw, sh = SON
        portrait(ctx, W * sx, H * sy, W * sw, H * sh, 9, T, "shock" if stage == 3 else "flat", CORAL, sc=pop(lt, 0.1) if stage == 2 else 1.0)
        n = 1 + int((T * 7) % 5)
        rating(ctx, W * sx, H * (sy + sh / 2 + 0.03), n, 24 * U, 1.0)
        if stage == 2: draw_emoji(ctx, "question", W * (sx + sw / 2), H * (sy - sh / 2), 120 * U)
        else:
            mxa, mya = W * (cx + 0.10 + (SON[0] - 0.03 - cx - 0.10) * 0.55), H * (0.405 + (SON[1] - SON[3] / 2 - 0.012 - 0.405) * 0.55)
            draw_emoji(ctx, "cross", mxa, mya, 130 * U * pop(lt, 0.25))
    _TAG[0] = "Simplified diagram · Cornwell & Perrett, 2008"
def sh_diag0(ctx, T, lt, k): diagram(ctx, T, lt, 0)
def sh_diag1(ctx, T, lt, k): diagram(ctx, T, lt, 1)
def sh_diag2(ctx, T, lt, k): diagram(ctx, T, lt, 2)
def sh_diag3(ctx, T, lt, k): diagram(ctx, T, lt, 3)

def sh_dadson(ctx, T, lt, k):         # « What dads and sons shared » : papa et fils, même mâchoire
    pbg(ctx, T, "sky", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.29, H * 0.43, W * 0.13, T, "smile", "down", who=3, bottom=H, masc=0.9)
    kid(ctx, W * 0.67, H * 0.50, W * 0.105, T, "smile", "down", who=9, bottom=H, masc=0.9)
    for (x, y, s) in ((W * 0.29, H * 0.43, W * 0.13), (W * 0.67, H * 0.50, W * 0.105)):
        ctx.new_path(); _jaw_lower(ctx, x, y, s, 0.9, True)
        ctx.set_line_width(14 * U); rgba(ctx, CYAN, 0.55 + 0.35 * math.sin(T * 8)); ctx.stroke()
    draw_emoji(ctx, "point", W * 0.48, H * 0.40, 110 * U)

def sh_flex(ctx, T, lt, k):           # « masculinity » : papa et fils montrent leurs muscles
    pbg(ctx, T, "coral", 0.5, 0.45, rays=True)
    motion_lines(ctx, W * 0.29, H * 0.47, W * 0.26, T, 0.5, WHITE, 10)
    kid(ctx, W * 0.29, H * 0.45, W * 0.12, T, "happy", "flex", who=3, bottom=H, masc=1.0)
    kid(ctx, W * 0.68, H * 0.51, W * 0.10, T, "happy", "flex", who=9, bottom=H, masc=1.0)
    draw_emoji(ctx, "muscle", W * 0.29 + W * 0.12 * 1.9, H * 0.45 - W * 0.02, 120 * U)
    draw_emoji(ctx, "muscle", W * 0.68 + W * 0.10 * 1.9, H * 0.51 - W * 0.02, 100 * U)

BIG = (0.46, 0.465, 0.27)
def head_close(ctx, T, lt, k, hi="jaw"):
    pbg(ctx, T, "sun", 0.5, 0.45, rays=True)
    x, y, s = W * BIG[0], H * BIG[1], W * BIG[2]
    kid(ctx, x, y, s, T, "smile", "down", who=3, bottom=H, masc=1.0)
    p = 0.6 + 0.4 * math.sin(T * 7)
    if hi == "jaw":
        ctx.new_path(); _jaw_lower(ctx, x, y, s, 1.0, True)
        ctx.set_line_width(46 * U); rgba(ctx, CYAN, 0.25 * p); ctx.stroke_preserve()
        ctx.set_line_width(18 * U); rgba(ctx, CYAN, 0.9); ctx.stroke()
        for sgn in (-1, 1):
            fat_arrow(ctx, x + sgn * s * 1.85, y + s * 1.55, x + sgn * s * 1.10, y + s * 0.95, YEL, 22, 1.0)
    else:
        for sgn in (-1, 1):   # sourcils surlignés (halo jaune), puis redessinés par-dessus
            ex, by = x + sgn * 0.40 * s, y + 0.12 * s - 0.42 * s
            ctx.save(); ctx.translate(ex, by); ctx.rotate(sgn * 0.10)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_path(); ctx.move_to(-0.19 * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.016 * s, 0.04 * s, -0.016 * s, 0.19 * s, 0.02 * s)
            ctx.set_line_width(0.40 * s); rgba(ctx, YEL, 0.30 * p); ctx.stroke_preserve()
            ctx.set_line_width(0.24 * s); rgba(ctx, YEL, 1); ctx.stroke_preserve()
            ctx.set_line_width(0.13 * s); rgba(ctx, HAIR3, 1); ctx.stroke(); ctx.restore()
            fat_arrow(ctx, ex + sgn * s * 0.50, by - s * 0.85, ex + sgn * s * 0.08, by - s * 0.17, YEL, 20, 1.0)
def sh_jaw(ctx, T, lt, k): head_close(ctx, T, lt, k, "jaw")
def sh_brow(ctx, T, lt, k): head_close(ctx, T, lt, k, "brow")

def sh_neq(ctx, T, lt, k):            # « But masculine isn't the same as beautiful »
    pbg(ctx, T, "lav", 0.5, 0.45, rays=True)
    badge_circle(ctx, W * 0.225, H * 0.45, W * 0.155, CORAL, T)
    draw_emoji(ctx, "muscle", W * 0.225, H * 0.45, 215 * U * (1 + 0.06 * math.sin(T * 6)))
    badge_circle(ctx, W * 0.695, H * 0.45, W * 0.155, PINK, T)
    draw_emoji(ctx, "sparkles", W * 0.695, H * 0.45, 215 * U * (1 + 0.06 * math.sin(T * 6 + 1)))
    neq(ctx, W * 0.46, H * 0.45, W * 0.085 * pop(lt, 0.55), T)
    pill(ctx, "MASCULINE", W * 0.225, H * 0.555, CORAL, 40, prog(lt, 0.1, 0.4))
    pill(ctx, "BEAUTIFUL", W * 0.695, H * 0.555, PINK, 40, prog(lt, 0.6, 0.9))
    _TAG[0] = "Lee et al., Psychological Science, 2014"

def sh_twins(ctx, T, lt, k):          # « And in a twin study » : un frère et une sœur jumeaux
    pbg(ctx, T, "mint", 0.5, 0.45, rays=True)
    kid(ctx, W * 0.30, H * 0.47, W * 0.12, T, "happy", "down", who=9, bottom=H)
    kid(ctx, W * 0.62, H * 0.47, W * 0.12, T, "happy", "down", who=8, bottom=H)
    draw_emoji(ctx, "twins", W * 0.46, H * 0.335 + 10 * U * math.sin(T * 4), 150 * U)
    _TAG[0] = "Lee et al., 2014 · 1,299 twins & siblings"

def sh_bigjaw(ctx, T, lt, k):         # « men with very masculine faces » : le frère, mâchoire XXL
    pbg(ctx, T, "coral", 0.5, 0.45, rays=True)
    x, y, s = W * 0.46, H * 0.46, W * 0.155
    motion_lines(ctx, x, y + s * 0.4, W * 0.36, T, 0.55, WHITE, 12)
    SUNGL[0] = True
    kid(ctx, x, y, s, T, "happy", "flex", who=9, bottom=H, masc=1.6)
    SUNGL[0] = False
    draw_emoji(ctx, "fire", x - s * 1.55, y - s * 0.55, 120 * U)
    draw_emoji(ctx, "muscle", x + s * 1.55, y - s * 0.55, 120 * U)
    _TAG[0] = "Lee et al., Psychological Science, 2014"

def sh_sister(ctx, T, lt, k):         # « tended to have less beautiful sisters » : la masculinité « déborde » sur la sœur
    pbg(ctx, T, "sky", 0.5, 0.45, rays=True)
    kk = ease(k)
    kid(ctx, W * 0.26, H * 0.47, W * 0.115, T, "happy", "flex", who=9, bottom=H, masc=1.6)
    for i in range(5):   # petits biceps qui volent du frère vers la sœur
        ph = (T * 0.8 + i / 5) % 1
        draw_emoji(ctx, "muscle", lerp(W * 0.36, W * 0.62, ph), H * (0.38 - 0.06 * math.sin(math.pi * ph)), 70 * U, math.sin(math.pi * ph))
    kid(ctx, W * 0.68, H * 0.48, W * 0.11, T, "shock" if lt > 0.6 else "flat", "down", who=8, bottom=H, masc=0.8 * kk)
    draw_emoji(ctx, "unamused", W * 0.68 + W * 0.11 * 1.45, H * 0.48 - W * 0.11 * 1.1, 110 * U)
    _TAG[0] = "Lee et al., Psychological Science, 2014"

def sh_shuffle(ctx, T, lt, k):        # « Every child gets a new shuffle of genes » : la loterie des gènes
    pbg(ctx, T, "lav", 0.5, 0.40, rays=True)
    gx, gy, gr = W * 0.46, H * 0.40, W * 0.17
    for i, (tx, side) in enumerate(((0.20, -1), (0.72, 1))):
        ph = (T * 1.2 + i * 0.5) % 1
        bx = lerp(gx + side * gr * 0.5, W * tx, ph); by = lerp(gy + gr * 1.4, H * 0.555, ph) - H * 0.04 * math.sin(math.pi * ph)
        gene_ball(ctx, bx, by, W * 0.03, PHOTO_COLS[(int(T * 1.2) + i * 3) % 7], T * 4)
    gene_globe(ctx, gx, gy, gr, T)
    kid(ctx, W * 0.20, H * 0.615, W * 0.078, T, "joy", "up", who=9, bottom=H)
    kid(ctx, W * 0.72, H * 0.615, W * 0.078, T, "joy", "up", who=8, bottom=H)
    _TAG[0] = "Simplified illustration"

def sh_tag(ctx, T, lt, k):            # « Tag your sibling who got the beauty genes! » : frère et sœur se montrent du doigt
    pbg(ctx, T, "pink", 0.5, 0.50, rays=True)
    kid(ctx, W * 0.215, H * 0.53, W * 0.105, T, "joy", "pointR", who=9, bottom=H)
    kid(ctx, W * 0.705, H * 0.53, W * 0.105, T, "joy", "pointL", who=8, bottom=H)
    sparkles(ctx, W * 0.705, H * 0.53, W * 0.16, H * 0.06, T, 5, 0.9, 60)
    _TAG[0] = "Simplified illustration"

def sh_final(ctx, T, lt, k):         # retour à l'image 1 (boucle), un peu plus petite pour laisser la place aux bandeaux
    pbg(ctx, T, "lav", 0.5, 0.40, rays=True)
    ctx.save(); ctx.translate(W * 0.46, H * 0.68); ctx.scale(0.74, 0.74); ctx.translate(-W * 0.46, -H * 0.68); family(ctx, T, bg=False, bot=H * 1.14); ctx.restore()

def WTm(word, n=0, d=0.05): return WT(word, n) - d
A_beau = WTm("beautiful", 0); A_pass = WTm("pass"); A_dau = WTm("daughters", 0); A_not = WTm("not")
B_sci = WTm("scientists"); B_scot = WTm("scotland"); B_fam = WTm("family"); B_beau = WTm("beautiful", 1); B_pred = WTm("predicted")
B_sons = WTm("sons", 1); B_no = WTm("no")
C_what = WTm("what"); C_masc = WTm("masculinity"); C_sq = WTm("square"); C_str = WTm("strong"); C_but = WTm("but"); C_isnt = WTm("isn't")
D_and = WTm("and", 2); D_men = WTm("men"); D_tend = WTm("tended"); D_sis = WTm("sisters")
E_every = WTm("every"); E_new = WTm("new"); E_shuf = WTm("shuffle"); E_tag = WTm("tag"); E_who = WTm("who"); E_beau = WTm("beauty", 1)

SHOTS = [
    (0.0,     _zoomed(sh_family, (1.00, 1.05), 0.46, 0.45)),   # image 1 : la fille ✓, le fils ✗
    (A_beau,  sh_parents),
    (A_pass,  sh_pass),
    (A_dau,   sh_daughter),
    (A_not,   sh_son),
    (B_sci,   sh_lab),
    (B_scot,  sh_scot),
    (B_fam,   sh_photos),
    (B_beau,  sh_diag0),
    (B_pred,  sh_diag1),
    (B_sons,  sh_diag2),
    (B_no,    _zoomed(sh_diag3, (1.08, 1.13), 0.62, 0.27)),
    (C_what,  sh_dadson),
    (WTm("shared"), _zoomed(sh_dadson, (1.12, 1.18), 0.48, 0.50, off=1.0)),
    (C_masc,  sh_flex),
    (C_sq,    sh_jaw),
    (C_str,   _zoomed(sh_brow, (1.45, 1.55), 0.46, 0.40)),
    (C_but,   sh_neq),
    (C_isnt,  _zoomed(sh_neq, (1.05, 1.09), 0.46, 0.45, off=1.0)),
    (D_and,   sh_twins),
    (D_men,   sh_bigjaw),
    (D_tend,  sh_sister),
    (D_sis,   _zoomed(sh_sister, (1.12, 1.18), 0.62, 0.48, off=1.6)),
    (E_every, sh_shuffle),
    (E_shuf,  _zoomed(sh_shuffle, (1.10, 1.16), 0.46, 0.45, off=1.0)),
    (E_tag,   sh_tag),
    (E_beau,  sh_final),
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
    title(ctx, "SORRY GUYS", Y1, 230, YEL, show(-1, A_beau), "smirk")
    title(ctx, "BEAUTIFUL", Y1, 220, PINK, show(A_beau, A_pass))
    title(ctx, "PARENTS", Y2, 180, WHITE, show(WTm("parents"), A_pass), "hearteyes")
    title(ctx, "PASS THEIR", Y1, 200, WHITE, show(A_pass, A_dau))
    title(ctx, "BEAUTY", Y2, 200, YEL, show(WTm("beauty", 0), A_dau), "sparkles")
    title(ctx, "TO DAUGHTERS", Y1, 190, GREEN, show(A_dau, A_not), "check")
    title(ctx, "NOT SONS", Y1, 240, CORAL, show(A_not, B_sci), "cross")
    title(ctx, "SCIENTISTS", Y1, 210, CYAN, show(B_sci, B_scot), "microscope")
    title(ctx, "IN SCOTLAND", Y1, 200, WHITE, show(B_scot, B_fam), "scot")
    title(ctx, "FAMILY PHOTOS", Y1, 180, YEL, show(B_fam, B_beau), "camera")
    title(ctx, "BEAUTIFUL", Y1, 220, PINK, show(B_beau, B_sons))
    title(ctx, "MOMS & DADS", Y2, 170, WHITE, show(WTm("moms"), B_pred))
    title(ctx, "= DAUGHTERS", Y2, 170, GREEN, show(B_pred, B_sons), "check")
    title(ctx, "SONS?", Y1, 250, CORAL, show(B_sons, C_what), "thinking")
    title(ctx, "NO CLEAR LINK", Y2, 160, WHITE, show(B_no, C_what), "cross")
    title(ctx, "DADS & SONS", Y1, 210, CYAN, show(C_what, C_masc))
    title(ctx, "SHARED...", Y2, 170, WHITE, show(WTm("shared"), C_masc))
    title(ctx, "MASCULINITY", Y1, 200, CORAL, show(C_masc, C_sq), "muscle")
    title(ctx, "SQUARE JAW", Y1, 220, CYAN, show(C_sq, C_str))
    title(ctx, "STRONG BROW", Y1, 210, YEL, show(C_str, C_but))
    title(ctx, "MASCULINE", Y1, 220, CORAL, show(C_but, D_and), "muscle")
    title(ctx, "≠ BEAUTIFUL", Y2, 190, PINK, show(C_isnt, D_and), "sparkles")
    title(ctx, "TWIN STUDY", Y1, 220, GREEN, show(D_and, D_men), "twins")
    title(ctx, "VERY", Y1, 230, WHITE, show(D_men, D_tend))
    title(ctx, "MASCULINE", Y2, 200, CORAL, show(WTm("very"), D_tend), "muscle")
    title(ctx, "LESS BEAUTIFUL", Y1, 180, PINK, show(D_tend, E_every))
    title(ctx, "SISTERS", Y2, 200, WHITE, show(D_sis, E_every), "flushed")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "EVERY CHILD =", Y1, 190, YEL, show(E_every, 1e9))
    title(ctx, "NEW GENE SHUFFLE", Y2, 150, CYAN, show(E_new, 1e9), "dna")
    if T >= E_tag:
        pill(ctx, "TAG YOUR SIBLING", W * 0.46, H * 0.275, CYAN, 52, pk(T, E_tag) * e, emoji="point")
    if T >= E_who:
        pill(ctx, "WHO GOT THE BEAUTY GENES", W * 0.46, H * 0.335, WHITE, 46, pk(T, E_who) * e, emoji="dna")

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
SCENES = {sc: _mk(sc) for sc in ("hook", "study", "jaw", "twist", "lesson")}
SHORT_SCENES = ["hook", "study", "jaw", "twist", "lesson"]

def cover(ctx):
    """Affiche : la famille (la fille couronnée qui brille, le fils ✗) ; « SORRY GUYS 😏 » + bandeau « SHE GOT THE BEAUTY ✨ ».
    Tout l'essentiel entre 14 % et 86 % de H (grilles Instagram / TikTok)."""
    T = 0.42
    family(ctx, T, dy=0.09)
    scrim(ctx, 0.40, 0.62)
    font(ctx, 200 * U); tw = ctx.text_extents("SORRY GUYS").width; eh = 190 * U
    ew = emo("smirk").get_width() * eh / emo("smirk").get_height() + 36 * U
    f = min(1.0, W * 0.92 / (tw + ew)); x0 = W * 0.5 - (tw + ew) * f / 2
    poster_text(ctx, "SORRY GUYS", x0 + tw * f / 2, H * 0.190, 200 * U * f, YEL)
    draw_emoji(ctx, "smirk", x0 + tw * f + ew * f - (ew * f - 36 * U * f) / 2, H * 0.185, eh * f)
    poster_text(ctx, "BEAUTY GOES TO", W * 0.5, H * 0.262, 112 * U, WHITE, W * 0.92)
    poster_text(ctx, "YOUR SISTER", W * 0.5, H * 0.318, 124 * U, PINK, W * 0.92)
    pill(ctx, "SHE GOT THE BEAUTY", W * 0.5, H * 0.815, YEL, 66, 1.0, emoji="sparkles")
