exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 078 (Short seul, 9:16, ≈ 32 s de voix) — « Christmas Baubles Began as Apples 🍎 », en DESSINS MAISON (aucune image d'IA).
# Sujet validé par Nazik (2026-12-19) ; accroche A : « The shiny balls on your Christmas tree started as real apples! Here's the story. »
# Faits (sources dans meta_en.json) : le « sapin du paradis » décoré de pommes des mystères médiévaux d'Adam et Ève (origine probable, au conditionnel :
# « likely ») ; les familles allemandes l'adoptent chez elles avec pommes, noix et douceurs ; vers 1848, les souffleurs de verre de Lauscha fabriquent
# les premières décorations en verre (fruits et noix) ; en 1848, l'Illustrated London News montre l'arbre de la reine Victoria à Windsor, et la mode
# gagne la Grande-Bretagne puis l'Amérique (Godey's Lady's Book, 1850). Le journal dessiné est une illustration, pas la gravure d'origine (aucun visage).
# Voix Jessica (Runway eleven_v4) en une seule prise ; mots horodatés = build/words.json (faster-whisper + calage ; add_words.py).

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

def _sm(x): x = clamp(x); return x * x * (3 - 2 * x)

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


def big_x(ctx, x, y, r, k):
    """Grande croix rouge qui se dessine (k : 0..1)."""
    if k <= 0: return
    for i, (dx0, dy0, dx1, dy1) in enumerate(((-1, -1, 1, 1), (1, -1, -1, 1))):
        kk = clamp(k * 2 - i)
        if kk <= 0: continue
        x1, y1 = x + r * lerp(dx0, dx1, kk), y + r * lerp(dy0, dy1, kk)
        for col, lw in (((0, 0, 0), 0.34 * r), (RED, 0.22 * r)):
            ctx.new_path(); ctx.move_to(x + dx0 * r, y + dy0 * r); ctx.line_to(x1, y1); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, col, 1); ctx.stroke()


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
# ================================================================ ép. 076 : le PÈRE NOËL et ses origines
SRED, SRED_D = (0.95, 0.13, 0.17), (0.60, 0.03, 0.09)
TAN, TAN_D = (0.84, 0.66, 0.44), (0.58, 0.40, 0.22)
SBLUE, SBLUE_D = (0.24, 0.50, 0.98), (0.08, 0.20, 0.62)
SGRN, SGRN_D = (0.20, 0.74, 0.40), (0.05, 0.40, 0.18)

SNOW = [(_rnd.Random(76 + i).random(), _rnd.Random(176 + i).random(), _rnd.Random(276 + i).uniform(0.5, 1.2)) for i in range(40)]
def snow(ctx, T, a=0.9, sp=0.06):
    for (fx, fy, r) in SNOW:
        y_ = (fy + T * sp * r) % 1.0
        dot(ctx, W * fx + 18 * U * math.sin(T * 1.5 + fx * 9), H * y_, 9 * U * r, WHITE, a * (0.5 + 0.5 * r))

def night_bg(ctx, T, c0=(0.16, 0.20, 0.52), c1=(0.03, 0.04, 0.16), moon_xy=(0.76, 0.20)):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c0); ctx.set_source(g); ctx.paint()
    stars(ctx, T); moon(ctx, W * moon_xy[0], H * moon_xy[1], W * 0.075)


# ================================================================ ép. 077 : les rennes (dessins maison)
FUR, FUR_DK = (0.76, 0.50, 0.28), (0.48, 0.29, 0.15)        # pelage du renne
MUZ, MUZ_D = (0.99, 0.90, 0.76), (0.86, 0.70, 0.54)          # museau, poitrail
ANT, ANT_D = (1.0, 0.92, 0.74), (0.80, 0.64, 0.42)           # bois
RNOSE, RNOSE_D = (1.0, 0.16, 0.20), (0.62, 0.0, 0.06)        # nez rouge de Rudolph
BOW, BOW_D = (1.0, 0.42, 0.72), (0.84, 0.16, 0.50)           # nœud rose

def pine(ctx, x, y, h, col=(0.10, 0.52, 0.42), a=1.0):
    """Sapin (3 étages) avec de la neige sur les branches ; (x, y) = pied du tronc."""
    ctx.push_group()
    ctx.rectangle(x - 0.05 * h, y - 0.12 * h, 0.10 * h, 0.12 * h); rgba(ctx, (0.40, 0.24, 0.14), 1); ctx.fill()
    for k in range(3):
        yb = y - 0.10 * h - k * 0.27 * h; w_ = (0.44 - 0.10 * k) * h
        ctx.new_path(); ctx.move_to(x - w_, yb); ctx.line_to(x, yb - 0.42 * h); ctx.line_to(x + w_, yb); ctx.close_path(); rgba(ctx, col, 1); ctx.fill()
        ctx.new_path(); ctx.move_to(x - 0.55 * w_, yb - 0.17 * h); ctx.line_to(x, yb - 0.42 * h); ctx.line_to(x + 0.55 * w_, yb - 0.17 * h)
        ctx.curve_to(x + 0.2 * w_, yb - 0.12 * h, x - 0.2 * w_, yb - 0.22 * h, x - 0.55 * w_, yb - 0.17 * h); rgba(ctx, WHITE, 0.92); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

TREES = [(0.06, 0.62, 0.20), (0.20, 0.60, 0.15), (0.80, 0.61, 0.18), (0.95, 0.60, 0.22), (0.34, 0.595, 0.10), (0.66, 0.595, 0.11)]
def hills(ctx, y0, col=(0.97, 0.99, 1.0), col_d=(0.78, 0.87, 0.98)):
    ctx.new_path(); ell(ctx, W * 0.15, H * y0 + 0.09 * H, W * 0.75, 0.11 * H); rgba(ctx, col_d, 1); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.85, H * y0 + 0.10 * H, W * 0.80, 0.12 * H); rgba(ctx, mix(col, col_d, 0.35), 1); ctx.fill()
    ctx.rectangle(0, H * y0 + 0.07 * H, W, H); rgba(ctx, col, 1); ctx.fill()
    ctx.rectangle(0, H * y0 + 0.07 * H, W, 6 * U); rgba(ctx, WHITE, 0.9); ctx.fill()

def winter_bg(ctx, T, y0=0.62, night=False, trees=True, c0=(0.36, 0.72, 1.0), c1=(0.86, 0.95, 1.0), snow_a=0.85, snow_sp=0.06):
    if night: night_bg(ctx, T, moon_xy=(0.78, 0.30))
    else:
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(0.6, *c1); ctx.set_source(g); ctx.paint()
        glow(ctx, W * 0.46, H * 0.40, W * 0.70, WHITE, 0.45)
    if trees:
        for (fx, fy, fh) in TREES: pine(ctx, W * fx, H * fy, H * fh, (0.08, 0.42, 0.40) if night else (0.12, 0.58, 0.46), 0.95)
    hills(ctx, y0, (0.86, 0.90, 1.0) if night else (0.98, 0.99, 1.0), (0.60, 0.68, 0.92) if night else (0.78, 0.87, 0.98))
    snow(ctx, T, snow_a, snow_sp)


def phone(ctx, px, py, s):
    ctx.new_path(); rrect(ctx, px - 0.30 * s, py - 0.55 * s, 0.60 * s, 1.0 * s, 0.10 * s); ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.20, 0.24, 0.36), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, px - 0.24 * s, py - 0.47 * s, 0.48 * s, 0.82 * s, 0.06 * s); rgba(ctx, (0.55, 0.85, 1.0), 1); ctx.fill()

# ================================================================ ép. 078 : des pommes aux boules de verre (dessins maison)
RED = (1.0, 0.22, 0.28)
SRED, SRED_D = (0.95, 0.13, 0.17), (0.60, 0.03, 0.09)
APL, APL_D = (1.0, 0.20, 0.22), (0.66, 0.03, 0.10)          # pomme rouge
GLS, GLS_D = (0.96, 0.06, 0.16), (0.46, 0.0, 0.06)          # boule de verre rouge
GOLDB, GOLDB_D = (1.0, 0.80, 0.18), (0.70, 0.42, 0.0)
BLUEB, BLUEB_D = (0.30, 0.62, 1.0), (0.05, 0.18, 0.62)
PINKB, PINKB_D = (1.0, 0.42, 0.78), (0.66, 0.08, 0.44)
PURB, PURB_D = (0.68, 0.45, 1.0), (0.32, 0.10, 0.66)
GRNB, GRNB_D = (0.35, 0.92, 0.55), (0.04, 0.48, 0.22)
CAP, CAP_D = (1.0, 0.88, 0.40), (0.72, 0.50, 0.10)
STEMC = (0.45, 0.27, 0.12)
LEAFG, LEAFG_D = (0.45, 0.90, 0.32), (0.12, 0.52, 0.16)
FIR, FIR_D = (0.24, 0.82, 0.44), (0.03, 0.40, 0.25)
WOOD, WOOD_D = (0.84, 0.58, 0.32), (0.52, 0.31, 0.14)
INK = (0.24, 0.15, 0.08)
PAPER, PAPER_D = (1.0, 0.96, 0.84), (0.86, 0.76, 0.56)
REDT = (1.0, 0.30, 0.34)                                    # titres « pomme »
NUT, NUT_D = (0.80, 0.55, 0.28), (0.48, 0.28, 0.10)
COOK, COOK_D = (0.92, 0.62, 0.30), (0.62, 0.34, 0.12)

def fruit_path(ctx, x, y, r, sh):
    """sh = 0 : pomme (creux en haut, épaules plus larges, fossette en bas) ; sh = 1 : boule parfaite."""
    d = 1 - sh; ctx.new_path()
    for i in range(145):
        th = 2 * math.pi * i / 144
        dth = min(th, 2 * math.pi - th)
        bx = math.sin(th) * r * (1 + 0.08 * d * math.cos(th) + 0.04 * d)
        by = (-math.cos(th) * r * (1 - 0.05 * d) + 0.28 * d * r * math.exp(-(dth / 0.40) ** 2)
              - 0.06 * d * r * math.exp(-((th - math.pi) / 0.30) ** 2))
        ctx.line_to(x + bx, y + by)
    ctx.close_path()

SPECK = [(-0.45, 0.10), (-0.20, 0.45), (0.38, 0.30), (0.52, -0.10), (0.10, 0.62), (-0.55, -0.25), (0.25, -0.45), (-0.05, -0.30)]
def fruit(ctx, x, y, r, T, sh=0.0, gl=0.0, mood="happy", look=(0, 0), ph=0.0, a=1.0, hang=None, face_on=True,
          acol=(APL, APL_D), gcol=(GLS, GLS_D), cap=None, hot=0.0):
    """Pomme (sh = 0, gl = 0) → boule de Noël en verre (sh = 1, gl = 1) ; hang = y du point d'attache (fil doré) ;
    cap = attache dorée (par défaut : suit sh) ; hot = verre encore incandescent (orange)."""
    if a <= 0 or r < 2: return
    d = 1 - sh
    capk = clamp(sh * 1.4 - 0.2) if cap is None else cap
    stk = clamp(1 - capk * 1.6)
    ytop = y - r * (1 - 0.05 * d) + 0.28 * d * r
    ctx.push_group()
    if hang is not None:
        y_att = ytop - 0.30 * r * capk - 0.08 * r * stk
        ctx.new_path(); ctx.move_to(x, hang); ctx.line_to(x, y_att); ctx.set_line_width(max(4 * U, 0.04 * r)); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        ctx.set_line_width(max(2 * U, 0.022 * r)); rgba(ctx, CAP, 1); ctx.stroke()
    if stk > 0.02:      # pédoncule et feuille (la pomme)
        sk = stk
        ctx.new_path(); ctx.move_to(x, ytop + 0.05 * r)
        ctx.curve_to(x + 0.02 * r, ytop - 0.15 * r * sk, x + 0.10 * r * sk, ytop - 0.28 * r * sk, x + 0.14 * r * sk, ytop - 0.34 * r * sk)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(0.085 * r * sk + 2); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        ctx.set_line_width(0.05 * r * sk); rgba(ctx, STEMC, 1); ctx.stroke()
        ctx.save(); ctx.translate(x + 0.05 * r * sk, ytop - 0.15 * r * sk); ctx.rotate(-0.55 + 0.10 * math.sin(T * 2.2 + ph)); ctx.scale(sk, sk)
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(0.12 * r, -0.17 * r, 0.36 * r, -0.15 * r, 0.46 * r, -0.02 * r); ctx.curve_to(0.30 * r, 0.11 * r, 0.12 * r, 0.10 * r, 0, 0); ctx.close_path()
        ctx.set_line_width(0.045 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); gfill(ctx, 0.22 * r, -0.04 * r, 0.26 * r, LEAFG, LEAFG_D); ctx.fill()
        ctx.new_path(); ctx.move_to(0.04 * r, -0.01 * r); ctx.curve_to(0.16 * r, -0.06 * r, 0.28 * r, -0.05 * r, 0.40 * r, -0.02 * r); ctx.set_line_width(0.016 * r); rgba(ctx, LEAFG_D, 1); ctx.stroke()
        ctx.restore()
    c0 = mix(acol[0], gcol[0], gl); c1 = mix(acol[1], gcol[1], gl)
    fruit_path(ctx, x, y, r, sh); ctx.set_line_width(0.10 * r); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    fruit_path(ctx, x, y, r, sh); gfill(ctx, x, y, r, c0, c1); ctx.fill()
    if hot > 0:
        fruit_path(ctx, x, y, r, sh); g = cairo.RadialGradient(x, y, 0.1 * r, x, y, r)
        g.add_color_stop_rgba(0, 1.0, 0.95, 0.55, hot); g.add_color_stop_rgba(1, 1.0, 0.45, 0.08, hot); ctx.set_source(g); ctx.fill()
    if gl < 0.98:       # peau de pomme : points clairs et reflet doux
        for (sx, sy) in SPECK: dot(ctx, x + sx * r, y + sy * r, 0.025 * r, mix(c0, YEL, 0.6), 0.45 * (1 - gl))
        ctx.new_path(); ell(ctx, x - 0.40 * r, y - 0.28 * r, 0.12 * r, 0.22 * r, 0.45); rgba(ctx, WHITE, 0.45 * (1 - gl)); ctx.fill()
    if gl > 0.02:       # verre : reflet de fenêtre, liseré lumineux, étincelle
        ctx.new_path(); ell(ctx, x - 0.43 * r, y - 0.36 * r, 0.10 * r, 0.27 * r, 0.62); rgba(ctx, WHITE, 0.88 * gl); ctx.fill()
        dot(ctx, x - 0.20 * r, y - 0.66 * r * (1 - 0.1 * d), 0.055 * r, WHITE, 0.9 * gl)
        ctx.new_path(); ctx.arc(x, y, 0.86 * r, 0.08 * math.pi, 0.46 * math.pi); ctx.set_line_width(0.05 * r); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, WHITE, 0.50 * gl); ctx.stroke()
        tw_ = 0.13 * r * (0.65 + 0.35 * math.sin(T * 5 + ph))
        star_path(ctx, x - 0.30 * r, y - 0.56 * r, tw_, 4, 0.25); rgba(ctx, WHITE, gl); ctx.fill()
    if capk > 0.02:     # attache dorée + anneau
        cw, chh = 0.40 * r * capk, 0.24 * r * capk
        cy0 = ytop + 0.07 * r - chh
        ctx.new_path(); rrect(ctx, x - cw / 2, cy0, cw, chh, 0.05 * r * capk); ctx.set_line_width(0.06 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        g = cairo.LinearGradient(x - cw / 2, 0, x + cw / 2, 0); g.add_color_stop_rgb(0, *CAP_D); g.add_color_stop_rgb(0.35, *mix(CAP, WHITE, 0.45)); g.add_color_stop_rgb(1, *CAP_D)
        ctx.set_source(g); ctx.fill()
        for j in (-1, 0, 1):
            ctx.new_path(); ctx.move_to(x + j * 0.11 * r * capk, cy0 + 0.04 * r); ctx.line_to(x + j * 0.11 * r * capk, cy0 + chh - 0.03 * r); ctx.set_line_width(0.02 * r); rgba(ctx, CAP_D, 0.8); ctx.stroke()
        ctx.new_path(); ctx.arc(x, cy0 - 0.07 * r * capk, 0.07 * r * capk, 0, 2 * math.pi); ctx.set_line_width(0.05 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        ctx.set_line_width(0.028 * r); rgba(ctx, CAP, 1); ctx.stroke()
    if face_on: face(ctx, x, y + 0.10 * r, 0.62 * r, T, mood, look, skin=c0, ph=ph)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def nut(ctx, x, y, r, T, a=1.0, gold=False):
    """Noix (sur le sapin du paradis) ; gold = noix dorée."""
    c0, c1 = (GOLDB, GOLDB_D) if gold else (NUT, NUT_D)
    ctx.new_path(); ell(ctx, x, y, 0.82 * r, r); ctx.set_line_width(0.10 * r); rgba(ctx, LINE, a); ctx.stroke_preserve(); gfill(ctx, x, y, r, c0, c1); ctx.fill()
    ctx.new_path(); ctx.move_to(x, y - r); ctx.line_to(x, y + r); ctx.set_line_width(0.07 * r); rgba(ctx, c1, a); ctx.stroke()
    for s_ in (-1, 1):
        for k in range(3):
            ctx.new_path(); ctx.arc(x + s_ * 0.38 * r, y - 0.5 * r + k * 0.5 * r, 0.18 * r, 0, math.pi); ctx.set_line_width(0.05 * r); rgba(ctx, c1, 0.7 * a); ctx.stroke()
    ctx.new_path(); ell(ctx, x - 0.30 * r, y - 0.40 * r, 0.10 * r, 0.20 * r, 0.4); rgba(ctx, WHITE, 0.45 * a); ctx.fill()

def cookie(ctx, x, y, r, T, kind="star", a=1.0, ph=0.0):
    """Biscuit en pain d'épices (étoile ou cœur) avec glaçage blanc."""
    rot = 0.10 * math.sin(T * 1.8 + ph)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    def p():
        if kind == "star": star_path(ctx, 0, 0, r, 5, 0.52)
        else: heart_path(ctx, 0, -0.15 * r, 0.62 * r)
    p(); ctx.set_line_width(0.12 * r); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, a); ctx.stroke()
    p(); gfill(ctx, 0, 0, r, COOK, COOK_D); ctx.fill()
    ctx.save(); ctx.scale(0.78, 0.78); p(); ctx.restore(); ctx.set_line_width(0.06 * r); rgba(ctx, WHITE, 0.95 * a); ctx.stroke()
    for (dx, dy, c_) in ((-0.18, -0.05, RED), (0.18, 0.02, GRNB), (0.0, 0.22, GOLDB)): dot(ctx, dx * r, dy * r, 0.08 * r, c_, a)
    ctx.restore()

# ---- la branche de sapin (image 1) et les lumières floues de l'arbre
_rb8 = _rnd.Random(78)
LIGHTC = [(1.0, 0.82, 0.30), (1.0, 0.35, 0.40), (0.45, 1.0, 0.55), (0.50, 0.80, 1.0), (1.0, 0.55, 0.85)]
LIGHTS = [(_rb8.random(), _rb8.random(), _rb8.uniform(0.03, 0.09), _rb8.random() * 6.28, LIGHTC[i % 5]) for i in range(24)]
def tree_bg(ctx, T, c0=(0.12, 0.55, 0.45), c1=(0.01, 0.14, 0.15), cx=0.46, cy=0.42):
    g = cairo.RadialGradient(W * cx, H * cy, 10, W * cx, H * cy, H * 0.65)
    g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(1, *c1); ctx.set_source(g); ctx.paint()
    for (fx, fy, r, ph, c_) in LIGHTS:
        a_ = 0.30 + 0.14 * math.sin(T * 2.0 + ph)
        x_, y_ = W * fx, H * (fy * 0.9 + 0.02)
        glow(ctx, x_, y_, W * r * 1.6, c_, 0.30 * a_)
        circle(ctx, x_, y_, W * r, c_, a_)

NEEDLE = [(0.04, 0.38, 0.26), (0.10, 0.58, 0.36), (0.22, 0.76, 0.44)]
def branch(ctx, x0, y0, x1, y1, T, w=1.0, a=1.0, n=24, lights=True):
    """Branche de sapin (aiguilles en éventail) de (x0, y0) vers la pointe (x1, y1), qui ondule doucement."""
    ctx.push_group()
    ang = math.atan2(y1 - y0, x1 - x0)
    sw = 10 * U * math.sin(T * 1.3)
    def P(u): return (lerp(x0, x1, u) - math.sin(ang) * sw * u * u, lerp(y0, y1, u) + math.cos(ang) * sw * u * u)
    ctx.new_path()
    for i in range(21): ctx.line_to(*P(i / 20))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(30 * U * w); rgba(ctx, (0.28, 0.16, 0.07), 1); ctx.stroke()
    for pas, col in enumerate(NEEDLE):
        for i in range(n):
            u = (i + 0.33 * pas) / n
            px, py = P(u)
            ln = 135 * U * w * (1 - 0.45 * u)
            for sgn in (-1, 1):
                for j in range(3):
                    an = ang + sgn * (0.62 + 0.24 * j) + 0.05 * sgn * pas
                    ctx.new_path(); ctx.move_to(px, py); ctx.line_to(px + math.cos(an) * ln * (1 - 0.12 * j), py + math.sin(an) * ln * (1 - 0.12 * j))
                    ctx.set_line_width(10 * U * w); rgba(ctx, col, 1); ctx.stroke()
    if lights:
        for i in range(6):
            u = 0.12 + 0.15 * i; px, py = P(u)
            off = (1 if i % 2 else -1) * 70 * U * w
            c_ = LIGHTC[i % 5]; k_ = 0.6 + 0.4 * math.sin(T * 3 + i * 1.7)
            glow(ctx, px - math.sin(ang) * off, py + math.cos(ang) * off, 60 * U * w, c_, 0.55 * k_)
            circle(ctx, px - math.sin(ang) * off, py + math.cos(ang) * off, 13 * U * w, mix(c_, WHITE, 0.5), 1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def flash(ctx, x, y, r, k, col=YEL):
    """Éclair magique de la transformation (k : 0 → 1) : halo blanc, anneau qui s'élargit, rayons."""
    if not 0 < k < 1: return
    s_ = math.sin(math.pi * k)
    glow(ctx, x, y, r * (1.0 + 0.8 * k), WHITE, 0.85 * s_)
    ctx.new_path(); ctx.arc(x, y, r * (0.5 + 1.1 * k), 0, 2 * math.pi); ctx.set_line_width(26 * U * (1 - k)); rgba(ctx, col, 0.9 * (1 - k)); ctx.stroke()
    for i in range(12):
        an = i * math.pi / 6 + 0.2
        r0, r1 = r * (0.7 + 0.9 * k), r * (1.0 + 1.2 * k)
        ctx.new_path(); ctx.move_to(x + r0 * math.cos(an), y + r0 * math.sin(an)); ctx.line_to(x + r1 * math.cos(an), y + r1 * math.sin(an))
        ctx.set_line_width(16 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, WHITE, 0.9 * s_); ctx.stroke()

# ---- le sapin mignon
ORN = [(-0.34, 0.12), (0.34, 0.12), (-0.25, 0.30), (0.03, 0.31), (0.27, 0.29), (-0.17, 0.49), (0.19, 0.50), (0.01, 0.70)]
ORN_COL = [(GLS, GLS_D), (GOLDB, GOLDB_D), (BLUEB, BLUEB_D), (PINKB, PINKB_D), (GLS, GLS_D), (PURB, PURB_D), (GOLDB, GOLDB_D), (GRNB, GRNB_D)]
TLIGHTS = [(-0.20, 0.20), (0.18, 0.19), (-0.08, 0.40), (0.12, 0.42), (-0.28, 0.40), (0.30, 0.39), (0.0, 0.58), (-0.12, 0.62), (0.10, 0.80)]
def xtree(ctx, x, y, h, T, mood="happy", orn=None, face_on=True, star=True, pot=True, garland=True, tlights=True, ph=0.0, look=(0, 0), a=1.0, sway=1.0):
    """Sapin mignon : (x, y) = bas du tronc ; h ≈ hauteur jusqu'à la pointe.
    orn = fonction i -> dict(kind, sh, gl, k) ou None (pas de décorations)."""
    ctx.push_group()
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.018 * sway * math.sin(T * 1.6 + ph)); ctx.translate(-x, -y)
    if pot:
        pw, pph = 0.34 * h, 0.17 * h
        def pp():
            ctx.new_path(); ctx.move_to(x - pw / 2, y - 0.01 * h); ctx.line_to(x + pw / 2, y - 0.01 * h); ctx.line_to(x + 0.38 * pw, y + pph); ctx.line_to(x - 0.38 * pw, y + pph); ctx.close_path()
        outlined(ctx, pp, 0.018 * h, SRED, SRED_D, x - 0.1 * h, y + 0.05 * h, 0.25 * h)
        ctx.rectangle(x - pw / 2 + 0.01 * h, y + 0.035 * h, pw - 0.02 * h, 0.035 * h); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.rectangle(x - 0.05 * h, y - 0.12 * h, 0.10 * h, 0.12 * h); rgba(ctx, LINE, 1); ctx.fill()
    ctx.rectangle(x - 0.04 * h, y - 0.12 * h, 0.08 * h, 0.115 * h); rgba(ctx, (0.50, 0.30, 0.15), 1); ctx.fill()
    tiers = []
    for k in range(4):
        yb = y - 0.08 * h - k * 0.19 * h; w_ = (0.46 - 0.085 * k) * h; th = 0.33 * h
        tiers.append((yb, w_, th))
        def tp(yb=yb, w_=w_, th=th):
            ctx.new_path(); ctx.move_to(x - w_, yb)
            ctx.curve_to(x - 0.5 * w_, yb + 0.07 * h, x + 0.5 * w_, yb + 0.07 * h, x + w_, yb)
            ctx.curve_to(x + 0.55 * w_, yb - 0.35 * th, x + 0.15 * w_, yb - 0.75 * th, x, yb - th)
            ctx.curve_to(x - 0.15 * w_, yb - 0.75 * th, x - 0.55 * w_, yb - 0.35 * th, x - w_, yb); ctx.close_path()
        outlined(ctx, tp, 0.022 * h, FIR, FIR_D, x - 0.2 * w_, yb - 0.45 * th, 1.1 * w_)
        ctx.new_path(); ctx.move_to(x - 0.85 * w_, yb - 0.02 * h); ctx.curve_to(x - 0.4 * w_, yb + 0.035 * h, x + 0.4 * w_, yb + 0.035 * h, x + 0.85 * w_, yb - 0.02 * h)
        ctx.set_line_width(0.012 * h); rgba(ctx, mix(FIR, WHITE, 0.45), 0.7); ctx.stroke()
    if garland:
        ctx.new_path()
        for i in range(17):
            u = i / 16; gx = x + lerp(-0.27, 0.27, u) * h; gy = y - lerp(0.555, 0.47, u) * h + 0.045 * h * math.sin(math.pi * u)
            dot(ctx, gx, gy, 0.016 * h, GOLD, 1); dot(ctx, gx - 0.005 * h, gy - 0.005 * h, 0.006 * h, WHITE, 0.9)
    if tlights:
        for i, (lx, ly) in enumerate(TLIGHTS):
            c_ = LIGHTC[i % 5]; k_ = 0.55 + 0.45 * math.sin(T * 3.2 + i * 1.9 + ph)
            glow(ctx, x + lx * h, y - ly * h, 0.05 * h, c_, 0.6 * k_); circle(ctx, x + lx * h, y - ly * h, 0.012 * h, mix(c_, WHITE, 0.55), 1)
    if face_on: face(ctx, x, y - 0.155 * h, 0.17 * h, T, mood, look, skin=FIR, ph=ph)
    if orn:
        for i, (ox, oy) in enumerate(ORN):
            o = orn(i)
            if not o or o.get("k", 1) <= 0: continue
            ox_, oy_, r_ = x + ox * h, y - oy * h, o.get("r", 0.052) * h * o.get("k", 1)
            kind = o.get("kind", "fruit")
            if kind == "fruit":
                fruit(ctx, ox_, oy_ + r_ * 0.9, r_, T, o.get("sh", 1), o.get("gl", 1), face_on=False, hang=oy_ - 0.02 * h, gcol=ORN_COL[i], ph=i)
            elif kind == "nut":
                ctx.new_path(); ctx.move_to(ox_, oy_ - 0.02 * h); ctx.line_to(ox_, oy_ + 0.2 * r_); ctx.set_line_width(4 * U); rgba(ctx, CAP_D, 1); ctx.stroke()
                nut(ctx, ox_, oy_ + r_ * 0.95, r_ * 0.9, T, gold=(i % 2 == 0))
            else:
                ctx.new_path(); ctx.move_to(ox_, oy_ - 0.02 * h); ctx.line_to(ox_, oy_ + 0.2 * r_); ctx.set_line_width(4 * U); rgba(ctx, (1, 1, 1), 1); ctx.stroke()
                cookie(ctx, ox_, oy_ + r_ * 0.95, r_ * 1.1, T, "star" if i % 2 else "heart", ph=i)
            if o.get("fl", 0) > 0: flash(ctx, ox_, oy_ + r_, r_ * 1.2, o["fl"])
    if star:
        sx, sy = x, y - 0.08 * h - 3 * 0.19 * h - 0.33 * h - 0.02 * h
        glow(ctx, sx, sy, 0.16 * h, YEL, 0.55)
        rot = -math.pi / 2 + 0.12 * math.sin(T * 2 + ph)
        star_path(ctx, sx, sy, 0.085 * h, 5, 0.48, rot); ctx.set_line_width(0.02 * h); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        gfill(ctx, sx, sy, 0.085 * h, GOLDB, GOLDB_D); ctx.fill()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def wave(T, t0, i, n=8, span=0.55, dur=0.28):
    """Transformation en vague (du haut vers le bas) : progression 0 → 1 de la décoration i."""
    order = sorted(range(n), key=lambda j: -ORN[j][1])
    return pk(T, t0 + span * order.index(i) / max(n - 1, 1), dur)

# ---- la scène de théâtre médiévale
def stage(ctx, T, open_k=1.0, banner_k=0.0, mid=None):
    g = cairo.LinearGradient(0, 0, 0, H * 0.64); g.add_color_stop_rgb(0, 0.40, 0.18, 0.50); g.add_color_stop_rgb(1, 0.18, 0.06, 0.26); ctx.set_source(g); ctx.paint()
    for j in range(14):
        off = (j % 2) * 0.5
        for i in range(-1, 7):
            rrect(ctx, W * (i + off) / 6 + 6 * U, H * 0.045 * j + 6 * U, W / 6 - 12 * U, H * 0.045 - 12 * U, 14 * U); rgba(ctx, WHITE, 0.06); ctx.fill()
    glow(ctx, W * 0.46, H * 0.46, W * 0.62, YEL, 0.40)
    for tx in (0.22, 0.70):           # torches
        xx, yy = W * tx, H * 0.36
        ctx.rectangle(xx - 14 * U, yy, 28 * U, 90 * U); rgba(ctx, (0.15, 0.10, 0.08), 1); ctx.fill()
        fl = 1 + 0.12 * math.sin(T * 17 + tx * 9)
        glow(ctx, xx, yy - 30 * U, 170 * U, ORANGE, 0.55)
        ctx.new_path(); ctx.move_to(xx, yy - 95 * U * fl); ctx.curve_to(xx + 42 * U, yy - 40 * U, xx + 30 * U, yy + 5 * U, xx, yy + 5 * U)
        ctx.curve_to(xx - 30 * U, yy + 5 * U, xx - 42 * U, yy - 40 * U, xx, yy - 95 * U * fl); rgba(ctx, ORANGE, 1); ctx.fill()
        ctx.new_path(); ell(ctx, xx, yy - 18 * U, 16 * U, 30 * U * fl); rgba(ctx, YEL, 1); ctx.fill()
    # plancher en planches, vu de face
    fy0, fy1 = H * 0.615, H * 0.69
    g = cairo.LinearGradient(0, fy0, 0, fy1); g.add_color_stop_rgb(0, *WOOD_D); g.add_color_stop_rgb(1, *WOOD); ctx.set_source(g)
    ctx.rectangle(0, fy0, W, fy1 - fy0); ctx.fill()
    for i in range(-6, 13):
        ctx.new_path(); ctx.move_to(W * 0.46 + (i - 3) * W * 0.06, fy0); ctx.line_to(W * 0.46 + (i - 3) * W * 0.11, fy1); ctx.set_line_width(4 * U); rgba(ctx, WOOD_D, 0.8); ctx.stroke()
    ctx.rectangle(0, fy1, W, H - fy1); rgba(ctx, (0.32, 0.17, 0.08), 1); ctx.fill()
    ctx.rectangle(0, fy1, W, 16 * U); rgba(ctx, GOLD, 1); ctx.fill()
    if mid: mid()
    # rideaux rouges (s'ouvrent : open_k 0 → 1)
    for sgn in (-1, 1):
        cw = W * lerp(0.53, 0.15, ease(open_k))
        ex = 0 if sgn < 0 else W
        ix = ex - sgn * cw
        tie = H * 0.46
        def cp(ix=ix, ex=ex, cw=cw):
            ctx.new_path(); ctx.move_to(ex, 0); ctx.line_to(ix, 0)
            ctx.curve_to(ix, H * 0.25, ex - sgn * cw * 0.45, tie - H * 0.06, ex - sgn * cw * 0.50, tie)
            ctx.curve_to(ex - sgn * cw * 0.50, tie + H * 0.06, ix + sgn * cw * 0.05, H * 0.60, ex - sgn * cw * 1.08, H * 0.70)
            ctx.line_to(ex, H * 0.70); ctx.close_path()
        cp(); ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        g = cairo.LinearGradient(min(ex, ix), 0, max(ex, ix), 0)
        for j in range(9): g.add_color_stop_rgb(j / 8, *(SRED if j % 2 else SRED_D))
        ctx.set_source(g); ctx.fill()
        if open_k > 0.6:
            ctx.new_path(); ell(ctx, ex - sgn * cw * 0.50, tie, 34 * U, 20 * U); rgba(ctx, GOLD, clamp((open_k - 0.6) * 3)); ctx.fill()
    ctx.new_path(); ctx.move_to(0, 0); ctx.line_to(W, 0); ctx.line_to(W, H * 0.07)
    for i in range(8, -1, -1):
        ctx.curve_to(W * (i + 0.75) / 8, H * 0.105, W * (i + 0.25) / 8, H * 0.105, W * i / 8, H * 0.07)
    ctx.close_path(); ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, SRED_D, 1); ctx.fill()
    if banner_k > 0:                  # la banderole « ADAM & EVE »
        bx, by, bw, bh = W * 0.46, H * 0.268, W * 0.56, H * 0.062
        k = ease(banner_k); sc_ = 0.4 + 0.6 * k + 0.08 * math.sin(math.pi * k)
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(bx + sgn * bw * 0.40, by - bh / 2); ctx.line_to(bx + sgn * bw * 0.48, H * 0.09); ctx.set_line_width(6 * U); rgba(ctx, (0.8, 0.7, 0.5), k); ctx.stroke()
        ctx.save(); ctx.translate(bx, by); ctx.scale(sc_, sc_)
        ctx.new_path(); ctx.move_to(-bw / 2, -bh / 2); ctx.line_to(bw / 2, -bh / 2); ctx.line_to(bw / 2, bh / 2); ctx.line_to(bw * 0.44, bh * 0.30); ctx.line_to(bw * 0.38, bh / 2)
        ctx.line_to(-bw * 0.38, bh / 2); ctx.line_to(-bw * 0.44, bh * 0.30); ctx.line_to(-bw / 2, bh / 2); ctx.close_path()
        ctx.set_line_width(14 * U); rgba(ctx, LINE, k); ctx.stroke_preserve(); rgba(ctx, PAPER, k); ctx.fill()
        rrect(ctx, -bw / 2 + 16 * U, -bh / 2 + 14 * U, bw - 32 * U, bh - 28 * U, 8 * U); ctx.set_line_width(6 * U); rgba(ctx, GOLD, k); ctx.stroke()
        text(ctx, "ADAM & EVE", 0, 4 * U, 82 * U, SRED_D, k)
        ctx.restore()

def snake(ctx, x, y, s, T, a=1.0):
    """Petit serpent mignon qui sort de derrière le tronc (x, y = base), tête vers le haut à droite."""
    if a <= 0: return
    ctx.push_group()
    pts = []
    for i in range(30):
        u = i / 29
        pts.append((x + s * (0.1 + 1.0 * u + 0.25 * math.sin(u * 7 + T * 3)), y - s * (2.2 * u)))
    for lw, col in ((0.62 * s, LINE), (0.48 * s, (0.40, 0.88, 0.30))):
        ctx.new_path()
        for p_ in pts: ctx.line_to(*p_)
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, col, 1); ctx.stroke()
    for i in range(3, 27, 4): dot(ctx, pts[i][0], pts[i][1], 0.09 * s, (0.95, 0.85, 0.20), 1)
    hx, hy = pts[-1][0] + 0.15 * s, pts[-1][1] - 0.20 * s
    fk = 1 if math.sin(T * 6) > 0.4 else 0
    if fk:
        ctx.new_path(); ctx.move_to(hx + 0.4 * s, hy + 0.15 * s); ctx.line_to(hx + 0.85 * s, hy + 0.15 * s); ctx.line_to(hx + 1.0 * s, hy + 0.02 * s)
        ctx.move_to(hx + 0.85 * s, hy + 0.15 * s); ctx.line_to(hx + 1.0 * s, hy + 0.28 * s); ctx.set_line_width(0.08 * s); rgba(ctx, RED, 1); ctx.stroke()
    ctx.new_path(); ell(ctx, hx, hy, 0.55 * s, 0.45 * s); ctx.set_line_width(0.10 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve(); gfill(ctx, hx, hy, 0.55 * s, (0.45, 0.92, 0.35), (0.10, 0.55, 0.15)); ctx.fill()
    face(ctx, hx, hy - 0.04 * s, 0.50 * s, T, "happy", (0.5, 0), skin=(0.45, 0.92, 0.35), ph=2.0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

FLOW = [(_rb8.random(), _rb8.uniform(0.60, 0.68), _rb8.uniform(0.7, 1.2), i) for i in range(16)]
FLC = [(1.0, 0.45, 0.70), (1.0, 0.85, 0.20), (0.70, 0.50, 1.0), (1.0, 0.55, 0.30)]
def flower(ctx, x, y, r, col, T, ph=0.0):
    for k in range(5):
        an = k * 2 * math.pi / 5 + 0.3 * math.sin(T + ph)
        circle(ctx, x + 0.6 * r * math.cos(an), y + 0.6 * r * math.sin(an), 0.5 * r, col, 1)
    circle(ctx, x, y, 0.38 * r, YEL, 1)

def garden_bg(ctx, T):
    pbg(ctx, T, "mint", 0.46, 0.38, rays=True)
    ctx.new_path(); ell(ctx, W * 0.10, H * 0.70, W * 0.80, H * 0.12); rgba(ctx, (0.30, 0.78, 0.35), 1); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.90, H * 0.72, W * 0.85, H * 0.13); rgba(ctx, (0.22, 0.68, 0.30), 1); ctx.fill()
    ctx.rectangle(0, H * 0.66, W, H); rgba(ctx, (0.26, 0.72, 0.32), 1); ctx.fill()
    for (fx, fy, r, i) in FLOW: flower(ctx, W * fx, H * fy + 0.02 * H, 26 * U * r, FLC[i % 4], T, i)
    for i in range(5):            # papillons
        an = T * 0.9 + i * 1.3
        bx_, by_ = W * (0.15 + 0.17 * i) + 40 * U * math.sin(an * 1.7), H * (0.36 + 0.05 * math.sin(an + i))
        fl = abs(math.sin(T * 12 + i))
        for sgn in (-1, 1):
            ctx.new_path(); ell(ctx, bx_ + sgn * 18 * U * fl, by_, 20 * U * fl + 2, 26 * U); rgba(ctx, FLC[i % 4], 0.95); ctx.fill()
        dot(ctx, bx_, by_, 6 * U, LINE, 1)

# ---- la maison allemande (colombages) et la pièce chaude
def house(ctx, x, y, s, T, win_tree=True):
    """Maison à colombages enneigée ; (x, y) = bas du mur, au centre ; s = largeur du mur."""
    top = y - 0.62 * s
    cx_, cy_ = x + 0.30 * s, top - 0.45 * s     # cheminée et fumée
    ctx.rectangle(cx_ - 0.05 * s, cy_ - 0.05 * s, 0.10 * s, 0.30 * s); rgba(ctx, (0.55, 0.25, 0.18), 1); ctx.fill()
    for i in range(4):
        u = ((T * 0.35 + i * 0.25) % 1.0)
        circle(ctx, cx_ + 0.10 * s * math.sin(u * 4 + i), cy_ - 0.10 * s - u * 0.45 * s, 0.05 * s * (0.6 + u), WHITE, 0.55 * (1 - u))
    ctx.new_path(); ctx.move_to(x - 0.62 * s, top + 0.02 * s); ctx.line_to(x, top - 0.52 * s); ctx.line_to(x + 0.62 * s, top + 0.02 * s); ctx.close_path()
    ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.86, 0.24, 0.20), 1); ctx.fill()
    for j in range(1, 5):
        yy = top - 0.52 * s + j * 0.11 * s; hw = 0.62 * s * (j * 0.11 * s) / (0.54 * s)
        ctx.new_path(); ctx.move_to(x - hw, yy); ctx.line_to(x + hw, yy); ctx.set_line_width(5 * U); rgba(ctx, (0.62, 0.12, 0.10), 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - 0.64 * s, top + 0.03 * s); ctx.line_to(x, top - 0.55 * s); ctx.line_to(x + 0.64 * s, top + 0.03 * s)
    ctx.line_to(x + 0.55 * s, top + 0.03 * s); ctx.line_to(x, top - 0.45 * s); ctx.line_to(x - 0.55 * s, top + 0.03 * s); ctx.close_path(); rgba(ctx, WHITE, 1); ctx.fill()
    ctx.rectangle(x - s / 2, top, s, 0.62 * s); ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (1.0, 0.93, 0.80), 1); ctx.fill()
    beam = (0.40, 0.22, 0.12)
    for yy in (top, top + 0.31 * s, y):
        ctx.rectangle(x - s / 2, yy - 0.02 * s, s, 0.04 * s); rgba(ctx, beam, 1); ctx.fill()
    for xx in (-0.5, -0.17, 0.17, 0.5):
        ctx.rectangle(x + xx * s - 0.02 * s, top, 0.04 * s, 0.62 * s); rgba(ctx, beam, 1); ctx.fill()
    for (x0, x1) in ((-0.5, -0.17), (0.17, 0.5)):
        ctx.new_path(); ctx.move_to(x + x0 * s, top); ctx.line_to(x + x1 * s, top + 0.31 * s); ctx.move_to(x + x1 * s, top); ctx.line_to(x + x0 * s, top + 0.31 * s)
        ctx.set_line_width(0.035 * s); rgba(ctx, beam, 1); ctx.stroke()
    wy = top + 0.10 * s
    rrect(ctx, x - 0.11 * s, wy, 0.22 * s, 0.15 * s, 0.02 * s); rgba(ctx, YEL, 0.95); ctx.fill()
    glow(ctx, x, wy + 0.07 * s, 0.25 * s, YEL, 0.35)
    # grande fenêtre en bas à gauche, avec le sapin du paradis
    fx0, fy0, fw, fh = x - 0.45 * s, top + 0.36 * s, 0.26 * s, 0.22 * s
    rrect(ctx, fx0, fy0, fw, fh, 0.02 * s); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (1.0, 0.82, 0.40), 1); ctx.fill()
    glow(ctx, fx0 + fw / 2, fy0 + fh / 2, 0.30 * s, YEL, 0.45)
    if win_tree:
        ctx.save(); rrect(ctx, fx0, fy0, fw, fh, 0.02 * s); ctx.clip()
        xtree(ctx, fx0 + fw / 2, fy0 + fh - 0.01 * s, 0.19 * s, T, face_on=False, star=False, pot=False, garland=False, tlights=False,
              orn=lambda i: {"sh": 0, "gl": 0, "r": 0.075})
        ctx.restore()
    ctx.new_path(); ctx.move_to(fx0 + fw / 2, fy0); ctx.line_to(fx0 + fw / 2, fy0 + fh); ctx.set_line_width(8 * U); rgba(ctx, beam, 1); ctx.stroke()
    # porte
    dx0, dw, dh = x + 0.22 * s, 0.18 * s, 0.26 * s
    ctx.new_path(); ctx.move_to(dx0, y); ctx.line_to(dx0, y - dh + dw / 2); ctx.arc(dx0 + dw / 2, y - dh + dw / 2, dw / 2, math.pi, 2 * math.pi); ctx.line_to(dx0 + dw, y); ctx.close_path()
    ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.55, 0.30, 0.15), 1); ctx.fill()
    dot(ctx, dx0 + dw * 0.78, y - dh * 0.45, 0.014 * s, GOLD, 1)

def room_bg(ctx, T):
    g = cairo.LinearGradient(0, 0, 0, H * 0.64); g.add_color_stop_rgb(0, 1.0, 0.74, 0.50); g.add_color_stop_rgb(1, 0.95, 0.46, 0.32); ctx.set_source(g); ctx.paint()
    for i in range(13):
        ctx.rectangle(W * i / 12 - 6 * U, 0, 12 * U, H * 0.64); rgba(ctx, WHITE, 0.10); ctx.fill()
        for j in range(8): star_path(ctx, W * (i + 0.5) / 12, H * (0.05 + 0.08 * j), 12 * U, 4, 0.4); rgba(ctx, WHITE, 0.16); ctx.fill()
    glow(ctx, W * 0.46, H * 0.44, W * 0.60, YEL, 0.35)
    wx, wy, ww, wh = W * 0.05, H * 0.26, W * 0.22, H * 0.17          # fenêtre (nuit, neige)
    rrect(ctx, wx, wy, ww, wh, 16 * U); ctx.set_line_width(16 * U); rgba(ctx, (0.55, 0.30, 0.15), 1); ctx.stroke_preserve(); rgba(ctx, (0.12, 0.16, 0.45), 1); ctx.fill()
    ctx.save(); rrect(ctx, wx, wy, ww, wh, 16 * U); ctx.clip()
    for (fx, fy, r) in SNOW[:16]: dot(ctx, wx + ww * fx, wy + wh * ((fy + T * 0.08 * r) % 1.0), 6 * U * r, WHITE, 0.9)
    ctx.restore()
    ctx.new_path(); ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); ctx.move_to(wx, wy + wh / 2); ctx.line_to(wx + ww, wy + wh / 2); ctx.set_line_width(10 * U); rgba(ctx, (0.55, 0.30, 0.15), 1); ctx.stroke()
    ctx.rectangle(0, H * 0.64, W, H); rgba(ctx, WOOD, 1); ctx.fill()
    for i in range(9):
        ctx.new_path(); ctx.move_to(W * i / 8, H * 0.64); ctx.line_to(W * i / 8 + (i - 4) * W * 0.05, H); ctx.set_line_width(5 * U); rgba(ctx, WOOD_D, 0.8); ctx.stroke()
    ctx.rectangle(0, H * 0.635, W, 14 * U); rgba(ctx, (0.55, 0.30, 0.15), 1); ctx.fill()

# ---- 1848 : le village de Lauscha (montagnes, forêt, ateliers)
MOUNT = [(-0.05, 0.50, 0.32), (0.25, 0.44, 0.30), (0.62, 0.47, 0.34), (0.95, 0.43, 0.30)]
def village_bg(ctx, T):
    g = cairo.LinearGradient(0, 0, 0, H * 0.65); g.add_color_stop_rgb(0, 0.30, 0.20, 0.66); g.add_color_stop_rgb(1, 1.0, 0.60, 0.52); ctx.set_source(g); ctx.paint()
    stars(ctx, T, 0.6)
    for (mx, my, mw) in MOUNT:
        ctx.new_path(); ctx.move_to(W * (mx - mw), H * 0.66); ctx.line_to(W * mx, H * my); ctx.line_to(W * (mx + mw), H * 0.66); ctx.close_path(); rgba(ctx, (0.32, 0.30, 0.62), 1); ctx.fill()
        ctx.new_path(); ctx.move_to(W * (mx - mw * 0.30), H * (my + 0.045)); ctx.line_to(W * mx, H * my); ctx.line_to(W * (mx + mw * 0.30), H * (my + 0.045))
        ctx.line_to(W * (mx + mw * 0.12), H * (my + 0.035)); ctx.line_to(W * mx, H * (my + 0.05)); ctx.line_to(W * (mx - mw * 0.12), H * (my + 0.035)); ctx.close_path(); rgba(ctx, WHITE, 0.95); ctx.fill()
    for (fx, fy, fh) in TREES: pine(ctx, W * fx, H * (fy + 0.03), H * fh * 0.8, (0.10, 0.45, 0.40), 1)
    hills(ctx, 0.62, (0.98, 0.95, 1.0), (0.80, 0.78, 0.96))
    for i, hx in enumerate((0.10, 0.30, 0.72, 0.90)):          # petits ateliers aux fenêtres allumées
        hy = H * (0.665 + 0.01 * (i % 2)); hw = W * 0.12
        ctx.rectangle(W * hx - hw / 2, hy - hw * 0.6, hw, hw * 0.6); rgba(ctx, (0.55, 0.35, 0.30), 1); ctx.fill()
        ctx.new_path(); ctx.move_to(W * hx - hw * 0.62, hy - hw * 0.58); ctx.line_to(W * hx, hy - hw * 1.0); ctx.line_to(W * hx + hw * 0.62, hy - hw * 0.58); ctx.close_path(); rgba(ctx, WHITE, 1); ctx.fill()
        rrect(ctx, W * hx - hw * 0.22, hy - hw * 0.42, hw * 0.44, hw * 0.24, 4 * U); rgba(ctx, YEL, 0.5 + 0.5 * abs(math.sin(T * 2 + i))); ctx.fill()
        glow(ctx, W * hx, hy - hw * 0.30, hw * 0.6, ORANGE, 0.40)
    snow(ctx, T, 0.7)

# ---- l'atelier du souffleur de verre
APRON, APRON_D = (0.30, 0.55, 1.0), (0.12, 0.28, 0.72)
CAPG = (0.32, 0.30, 0.36)
def workshop_bg(ctx, T, shelf=True):
    g = cairo.RadialGradient(W * 0.62, H * 0.46, 10, W * 0.62, H * 0.46, H * 0.62)
    g.add_color_stop_rgb(0, 0.95, 0.50, 0.25); g.add_color_stop_rgb(1, 0.30, 0.08, 0.12); ctx.set_source(g); ctx.paint()
    for j in range(22):
        off = (j % 2) * 0.5
        for i in range(-1, 10):
            rrect(ctx, W * (i + off) / 9 + 5 * U, H * 0.03 * j + 5 * U, W / 9 - 10 * U, H * 0.03 - 10 * U, 6 * U); rgba(ctx, (0.25, 0.05, 0.05), 0.22); ctx.fill()
    if shelf:
        sy = H * 0.335
        ctx.rectangle(W * 0.04, sy, W * 0.92, 22 * U); rgba(ctx, WOOD_D, 1); ctx.fill(); ctx.rectangle(W * 0.04, sy, W * 0.92, 8 * U); rgba(ctx, WOOD, 1); ctx.fill()
        for i, (fx, kind) in enumerate(((0.10, "apple"), (0.24, "ball"), (0.38, "nut"), (0.56, "apple"), (0.70, "ball"), (0.86, "apple"))):
            r_ = W * 0.040; x_ = W * fx
            if kind == "nut": nut(ctx, x_, sy - r_ * 0.95, r_ * 0.85, T, gold=True)
            else:
                cols = [(GLS, GLS_D), (GOLDB, GOLDB_D), (BLUEB, BLUEB_D), (PINKB, PINKB_D), (GRNB, GRNB_D), (PURB, PURB_D)][i]
                fruit(ctx, x_, sy - r_ * 0.98, r_, T, 0 if kind == "apple" else 1, 1, face_on=False, gcol=cols, cap=1.0, ph=i)
    bench(ctx)

def bench(ctx):
    ctx.rectangle(0, H * 0.61, W, H); rgba(ctx, WOOD_D, 1); ctx.fill()
    ctx.rectangle(0, H * 0.61, W, 26 * U); rgba(ctx, WOOD, 1); ctx.fill()

def burner(ctx, x, y, s, T):
    ctx.rectangle(x - 0.25 * s, y - 0.10 * s, 0.50 * s, 0.10 * s); rgba(ctx, (0.45, 0.48, 0.55), 1); ctx.fill()
    ctx.rectangle(x - 0.07 * s, y - 0.45 * s, 0.14 * s, 0.38 * s); rgba(ctx, (0.62, 0.66, 0.74), 1); ctx.fill()
    fl = 1 + 0.10 * math.sin(T * 23) + 0.06 * math.sin(T * 37)
    glow(ctx, x, y - 0.75 * s, 0.9 * s, ORANGE, 0.55)
    for c_, w_, h_ in (((0.35, 0.55, 1.0), 0.20, 0.75), (ORANGE, 0.15, 0.60), (YEL, 0.08, 0.40)):
        ctx.new_path(); ctx.move_to(x, y - 0.45 * s - h_ * s * fl); ctx.curve_to(x + w_ * s, y - 0.55 * s - 0.4 * h_ * s, x + w_ * s, y - 0.47 * s, x, y - 0.45 * s)
        ctx.curve_to(x - w_ * s, y - 0.47 * s, x - w_ * s, y - 0.55 * s - 0.4 * h_ * s, x, y - 0.45 * s - h_ * s * fl); rgba(ctx, c_, 0.95); ctx.fill()

def glassblower(ctx, x, y, s, T, puff=1.0, tube_end=None):
    """Souffleur de verre mignon (personnage inventé) : tête en (x, y), rayon s ; il souffle dans un tube vers la droite."""
    # buste et tablier
    def bp():
        ctx.new_path(); ctx.move_to(x - 1.15 * s, y + 4.2 * s); ctx.curve_to(x - 1.25 * s, y + 1.6 * s, x - 0.9 * s, y + 0.95 * s, x, y + 0.95 * s)
        ctx.curve_to(x + 0.9 * s, y + 0.95 * s, x + 1.25 * s, y + 1.6 * s, x + 1.15 * s, y + 4.2 * s); ctx.close_path()
    outlined(ctx, bp, 0.10 * s, WHITE, (0.80, 0.84, 0.92), x - 0.3 * s, y + 1.6 * s, 1.6 * s)
    def ap():
        ctx.new_path(); ctx.move_to(x - 0.74 * s, y + 4.2 * s); ctx.line_to(x - 0.62 * s, y + 1.55 * s); ctx.line_to(x + 0.62 * s, y + 1.55 * s); ctx.line_to(x + 0.74 * s, y + 4.2 * s); ctx.close_path()
    outlined(ctx, ap, 0.08 * s, APRON, APRON_D, x - 0.2 * s, y + 2.2 * s, 1.2 * s)
    for sgn in (-1, 1):
        ctx.new_path(); ctx.move_to(x + sgn * 0.55 * s, y + 1.58 * s); ctx.line_to(x + sgn * 0.75 * s, y + 1.0 * s); ctx.set_line_width(0.10 * s); rgba(ctx, APRON_D, 1); ctx.stroke()
    # tête
    circle(ctx, x, y, 1.06 * s, LINE, 1); g = cairo.RadialGradient(x - 0.3 * s, y - 0.35 * s, 0.05 * s, x, y, 1.1 * s)
    g.add_color_stop_rgb(0, *mix(SKIN, WHITE, 0.4)); g.add_color_stop_rgb(0.6, *SKIN); g.add_color_stop_rgb(1, *SKIN_D); ctx.new_path(); ctx.arc(x, y, s, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    for sgn in (-1, 1):   # oreilles
        circle(ctx, x + sgn * 1.0 * s, y + 0.05 * s, 0.22 * s, LINE, 1); circle(ctx, x + sgn * 1.0 * s, y + 0.05 * s, 0.16 * s, SKIN_D, 1)
    # casquette plate
    ctx.new_path(); ctx.arc(x, y - 0.25 * s, 0.98 * s, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); ctx.set_line_width(0.09 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, CAPG, 1); ctx.fill()
    ctx.new_path(); ell(ctx, x + 0.75 * s, y - 0.30 * s, 0.55 * s, 0.13 * s, 0.08); rgba(ctx, LINE, 1); ctx.fill()
    dot(ctx, x, y - 1.18 * s, 0.10 * s, LINE, 1)
    # yeux (regardent la bulle) et joues gonflées
    for sgn in (-1, 1): eye(ctx, x + sgn * 0.34 * s, y + 0.02 * s, 0.95 * s, "open", T, (0.8, 0.2), 0.0, SKIN)
    pf = puff * (0.85 + 0.15 * math.sin(T * 7))
    for sgn in (-1, 1):
        cx_ = x + sgn * 0.55 * s; cy_ = y + 0.56 * s
        ctx.new_path(); ctx.arc(cx_, cy_, 0.24 * s * pf + 0.04 * s, 0, 2 * math.pi); ctx.set_line_width(0.05 * s); rgba(ctx, LINE, 0.7); ctx.stroke_preserve(); rgba(ctx, mix(SKIN, (1.0, 0.45, 0.50), 0.35), 1); ctx.fill()
    circle(ctx, x + 0.10 * s, y + 0.55 * s, 0.13 * s, LINE, 1); circle(ctx, x + 0.10 * s, y + 0.55 * s, 0.07 * s, MOUTH_R, 1)
    # bras tendus vers le tube
    if tube_end:
        tx, ty = tube_end
        ctx.new_path(); ctx.move_to(x + 0.10 * s, y + 0.55 * s); ctx.line_to(tx, ty); ctx.set_line_width(0.20 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke_preserve()
        ctx.set_line_width(0.12 * s); rgba(ctx, (0.80, 0.90, 1.0), 1); ctx.stroke()
        mx, my = x + 0.10 * s, y + 0.55 * s
        for (u, sx_, sy_) in ((0.30, x - 0.55 * s, y + 1.45 * s), (0.52, x + 0.80 * s, y + 1.35 * s)):
            hx, hy = lerp(mx, tx, u), lerp(my, ty, u)
            ctx.new_path(); ctx.move_to(sx_, sy_); ctx.curve_to(sx_ + 0.3 * s, sy_ + 0.5 * s, hx - 0.4 * s, hy + 0.7 * s, hx, hy + 0.10 * s)
            ctx.set_line_width(0.36 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.26 * s); rgba(ctx, WHITE, 1); ctx.stroke()
            circle(ctx, hx, hy + 0.02 * s, 0.19 * s, LINE, 1); circle(ctx, hx, hy + 0.02 * s, 0.135 * s, SKIN, 1)

def hot_glass(ctx, x, y, r, T):
    glow(ctx, x, y, r * 2.2, ORANGE, 0.6)
    circle(ctx, x, y, r + 6 * U, (0.55, 0.15, 0.0), 1)
    g = cairo.RadialGradient(x - 0.3 * r, y - 0.3 * r, 0.05 * r, x, y, r)
    g.add_color_stop_rgb(0, 1.0, 1.0, 0.75); g.add_color_stop_rgb(0.5, 1.0, 0.75, 0.25); g.add_color_stop_rgb(1, 1.0, 0.38, 0.06)
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, x - 0.4 * r, y - 0.35 * r, 0.10 * r, 0.24 * r, 0.6); rgba(ctx, WHITE, 0.8); ctx.fill()

# ---- le journal de Londres (1848)
def crown(ctx, x, y, s, a=1.0):
    def cp():
        ctx.new_path(); ctx.move_to(x - s, y + 0.45 * s); ctx.line_to(x - 1.05 * s, y - 0.45 * s); ctx.line_to(x - 0.5 * s, y + 0.0 * s); ctx.line_to(x, y - 0.65 * s)
        ctx.line_to(x + 0.5 * s, y); ctx.line_to(x + 1.05 * s, y - 0.45 * s); ctx.line_to(x + s, y + 0.45 * s); ctx.close_path()
    cp(); ctx.set_line_width(0.14 * s); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, a); ctx.stroke(); cp(); gfill(ctx, x, y, s, GOLDB, GOLDB_D); ctx.fill()
    for (dx, dy, c_) in ((-1.05, -0.48, RED), (0, -0.70, BLUEB), (1.05, -0.48, RED)): dot(ctx, x + dx * s, y + dy * s, 0.14 * s, c_, a)
    ctx.rectangle(x - s, y + 0.25 * s, 2 * s, 0.20 * s); rgba(ctx, mix(GOLDB, WHITE, 0.3), a); ctx.fill()
    for dx in (-0.5, 0, 0.5): dot(ctx, x + dx * s, y + 0.35 * s, 0.08 * s, RED, a)

def newspaper(ctx, x, y, w, T, crown_k=0.0, rot=0.0, sc=1.0):
    """Page de journal (illustration, pas la gravure d'origine) : un sapin décoré sur une table, une couronne au-dessus."""
    h = 1.30 * w
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc)
    rrect(ctx, -w / 2 + 14 * U, -h / 2 + 18 * U, w, h, 10 * U); rgba(ctx, (0, 0, 0), 0.30); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 10 * U); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2); g.add_color_stop_rgb(0, *PAPER); g.add_color_stop_rgb(1, *mix(PAPER, PAPER_D, 0.6)); ctx.set_source(g); ctx.fill()
    my = -h / 2 + 0.11 * w
    text(ctx, "THE LONDON NEWS", 0, my, 0.083 * w, INK, 1)
    for dy in (0.065, 0.082): ctx.rectangle(-0.44 * w, my + dy * w, 0.88 * w, 4 * U); rgba(ctx, INK, 1); ctx.fill()
    text(ctx, "DECEMBER 1848", 0, my + 0.115 * w, 0.034 * w, INK, 1)
    ctx.rectangle(-0.44 * w, my + 0.145 * w, 0.88 * w, 3 * U); rgba(ctx, INK, 1); ctx.fill()
    ex0, ey0, ew, eh = -0.42 * w, my + 0.18 * w, 0.84 * w, 0.66 * w          # la gravure
    rrect(ctx, ex0, ey0, ew, eh, 6 * U); rgba(ctx, (0.98, 0.90, 0.72), 1); ctx.fill_preserve(); ctx.set_line_width(5 * U); rgba(ctx, INK, 1); ctx.stroke()
    ctx.save(); rrect(ctx, ex0, ey0, ew, eh, 6 * U); ctx.clip()
    for i in range(40):
        ctx.new_path(); ctx.move_to(ex0 + i * ew / 30, ey0); ctx.line_to(ex0 + i * ew / 30 - ew * 0.3, ey0 + eh); ctx.set_line_width(2 * U); rgba(ctx, INK, 0.10); ctx.stroke()
    tx_, tyb = 0, ey0 + eh * 0.80                        # table et nappe
    ctx.rectangle(-0.30 * w, tyb, 0.60 * w, 0.05 * w); rgba(ctx, (0.62, 0.42, 0.25), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(-0.32 * w, tyb); ctx.line_to(0.32 * w, tyb); ctx.line_to(0.36 * w, ey0 + eh); ctx.line_to(-0.36 * w, ey0 + eh); ctx.close_path(); rgba(ctx, (0.85, 0.75, 0.58), 1); ctx.fill()
    th = eh * 0.66
    for k in range(4):
        yb = tyb - 0.02 * w - k * 0.19 * th; w_ = (0.42 - 0.08 * k) * th; tt = 0.32 * th
        ctx.new_path(); ctx.move_to(tx_ - w_, yb); ctx.line_to(tx_, yb - tt); ctx.line_to(tx_ + w_, yb); ctx.close_path()
        ctx.set_line_width(4 * U); rgba(ctx, INK, 1); ctx.stroke_preserve(); rgba(ctx, (0.50, 0.55, 0.38), 1); ctx.fill()
        for j in range(5):
            ctx.new_path(); ctx.move_to(tx_ - w_ * (0.9 - 0.15 * j), yb - 0.02 * th); ctx.line_to(tx_, yb - tt * 0.8); ctx.set_line_width(2 * U); rgba(ctx, INK, 0.35); ctx.stroke()
    for i, (cx_, cy_) in enumerate(((-0.26, 0.10), (0.25, 0.11), (-0.18, 0.30), (0.18, 0.31), (-0.10, 0.50), (0.11, 0.50), (0.0, 0.68))):
        px_, py_ = tx_ + cx_ * th, tyb - cy_ * th
        ctx.rectangle(px_ - 4 * U, py_ - 18 * U, 8 * U, 18 * U); rgba(ctx, WHITE, 1); ctx.fill()
        fl = 1 + 0.2 * math.sin(T * 14 + i * 2)
        glow(ctx, px_, py_ - 24 * U, 30 * U, YEL, 0.6)
        ctx.new_path(); ell(ctx, px_, py_ - 26 * U, 6 * U, 11 * U * fl); rgba(ctx, ORANGE, 1); ctx.fill()
    for (gx, c_) in ((-0.24, RED), (0.20, BLUEB), (0.02, GOLDB)):           # cadeaux
        rrect(ctx, gx * w - 0.04 * w, tyb - 0.07 * w, 0.08 * w, 0.07 * w, 3 * U); rgba(ctx, mix(c_, PAPER, 0.35), 1); ctx.fill_preserve(); ctx.set_line_width(3 * U); rgba(ctx, INK, 1); ctx.stroke()
    ctx.restore()
    if crown_k > 0:
        ck = 0.45 + 0.55 * ease(crown_k) + 0.14 * math.sin(math.pi * clamp(crown_k))
        cy_ = ey0 + eh * 0.13
        glow(ctx, 0, cy_, 0.20 * w, YEL, 0.7 * crown_k)
        crown(ctx, 0, cy_, 0.085 * w * ck, crown_k)
    text(ctx, "THE ROYAL CHRISTMAS TREE", 0, ey0 + eh + 0.045 * w, 0.040 * w, INK, 1)
    for col in range(3):                                  # colonnes de texte
        cx0 = -0.44 * w + col * 0.30 * w
        for j in range(5):
            ctx.rectangle(cx0, ey0 + eh + 0.09 * w + j * 0.028 * w, 0.27 * w * (0.7 if j == 4 else 1), 7 * U); rgba(ctx, INK, 0.35); ctx.fill()
    ctx.restore()

# ---- la Grande-Bretagne et l'Amérique
def uk_house(ctx, x, y, s, T, lit=0.0):
    """Maison anglaise en briques (x, y = bas au centre ; s = largeur)."""
    hh = 0.95 * s
    ctx.rectangle(x - s / 2, y - hh, s, hh); ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.78, 0.30, 0.22), 1); ctx.fill()
    for j in range(16):
        yy = y - hh + j * hh / 16
        ctx.new_path(); ctx.move_to(x - s / 2, yy); ctx.line_to(x + s / 2, yy); ctx.set_line_width(3 * U); rgba(ctx, (0.55, 0.18, 0.12), 0.6); ctx.stroke()
    ctx.rectangle(x - 0.55 * s, y - hh - 0.06 * s, 1.1 * s, 0.07 * s); rgba(ctx, (0.35, 0.36, 0.45), 1); ctx.fill()
    for cx_ in (-0.30, 0.30):
        ctx.rectangle(x + cx_ * s - 0.06 * s, y - hh - 0.20 * s, 0.12 * s, 0.15 * s); rgba(ctx, (0.62, 0.25, 0.18), 1); ctx.fill()
    for (wx, wy) in ((-0.25, 0.68), (0.25, 0.68), (-0.25, 0.36)):
        _win(ctx, x + wx * s, y - wy * s, 0.26 * s, 0.22 * s, lit, T)
    ctx.rectangle(x + 0.13 * s, y - 0.42 * s, 0.24 * s, 0.42 * s); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.08, 0.10, 0.14), 1); ctx.fill()
    dot(ctx, x + 0.32 * s, y - 0.22 * s, 0.015 * s, GOLD, 1)

def us_house(ctx, x, y, s, T, lit=0.0):
    """Maison américaine en bois avec porche (x, y = bas au centre ; s = largeur)."""
    hh = 0.62 * s
    ctx.new_path(); ctx.move_to(x - 0.58 * s, y - hh); ctx.line_to(x, y - hh - 0.42 * s); ctx.line_to(x + 0.58 * s, y - hh); ctx.close_path()
    ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.30, 0.36, 0.55), 1); ctx.fill()
    ctx.rectangle(x - s / 2, y - hh, s, hh); ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.62, 0.84, 1.0), 1); ctx.fill()
    for j in range(1, 12):
        yy = y - hh + j * hh / 12
        ctx.new_path(); ctx.move_to(x - s / 2, yy); ctx.line_to(x + s / 2, yy); ctx.set_line_width(3 * U); rgba(ctx, (0.40, 0.62, 0.85), 1); ctx.stroke()
    _win(ctx, x, y - hh - 0.15 * s, 0.20 * s, 0.14 * s, lit, T)
    for wx in (-0.27, 0.27): _win(ctx, x + wx * s, y - 0.40 * s, 0.24 * s, 0.22 * s, lit, T)
    ctx.rectangle(x - 0.10 * s, y - 0.36 * s, 0.20 * s, 0.36 * s); ctx.set_line_width(8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, SRED, 1); ctx.fill()
    ctx.rectangle(x - 0.55 * s, y - 0.06 * s, 1.1 * s, 0.06 * s); rgba(ctx, WHITE, 1); ctx.fill()

def _win(ctx, x, y, w, h, lit, T):
    rrect(ctx, x - w / 2, y - h / 2, w, h, 4 * U); ctx.set_line_width(8 * U); rgba(ctx, WHITE, 1); ctx.stroke_preserve()
    rgba(ctx, mix((0.18, 0.22, 0.45), (1.0, 0.85, 0.45), lit), 1); ctx.fill()
    if lit > 0:
        glow(ctx, x, y, w * 0.9, YEL, 0.45 * lit)
        ctx.save(); rrect(ctx, x - w / 2, y - h / 2, w, h, 4 * U); ctx.clip()
        xtree(ctx, x, y + h / 2 - 2 * U, h * 0.95 * min(1, lit * 1.2), T, face_on=False, star=True, pot=False, garland=False, tlights=False,
              orn=lambda i: {"sh": 1, "gl": 1, "r": 0.085} if i % 2 == 0 else None)
        ctx.restore()

# ================================================================ les plans (un nouveau plan toutes les ~1 à 2 s)
OX, OY, OR = W * 0.46, H * 0.475, W * 0.30            # image 1 : la pomme / la boule en très grand
M0, M1 = 0.18, 0.62                                    # la transformation pomme → boule (dans la 1re seconde)

def sh_open(ctx, T, lt, k, frozen=False):              # « The shiny balls on your Christmas tree… »
    tree_bg(ctx, T)
    branch(ctx, -W * 0.08, H * 0.205, W * 1.08, H * 0.165, T, 1.25)
    m = 0.0 if frozen else pk(T, M0, M1 - M0)
    pulse = 1 + 0.14 * math.sin(math.pi * clamp((T - M0) / (M1 - M0 + 0.15))) * (0 if frozen else 1)
    sw = 0.03 * math.sin(T * 1.6)
    ctx.save(); ctx.translate(OX, H * 0.19); ctx.rotate(sw); ctx.translate(-OX, -H * 0.19)
    glow(ctx, OX, OY, OR * 1.5, mix(YEL, WHITE, 0.3), 0.35 + 0.25 * m)
    scaled(ctx, OX, OY, pulse)
    mood = "joy" if 0.55 < m < 1 and T < M1 + 0.5 else "happy"
    fruit(ctx, OX, OY, OR, T, m, m, mood, (0, 0), hang=H * 0.19)
    ctx.restore()
    ctx.restore()
    if not frozen:
        flash(ctx, OX, OY, OR * 1.05, clamp((T - M0) / 0.55))
        sparkles(ctx, OX, OY, OR * 1.45, OR * 1.35, T, 7, pk(T, M0 + 0.2, 0.3), 80)

def ornaments_glass(i): return {"sh": 1, "gl": 1}
TX, TY, TH = W * 0.46, H * 0.63, H * 0.36             # le sapin mignon (plans 2 et 3)
def sh_tree(ctx, T, lt, k):                            # « …on your Christmas tree started as real apples! »
    tree_bg(ctx, T, (0.20, 0.42, 0.78), (0.04, 0.06, 0.24))
    t_w = A(8)                                         # les boules redeviennent des pommes, en vague
    def orn(i):
        u = wave(T, t_w, i, span=0.75, dur=0.30)
        return {"sh": 1 - u, "gl": 1 - u, "fl": u if 0 < u < 1 else 0, "r": 0.058}
    mood = "shock" if A(8) < T < A(10) else ("joy" if T >= A(10) else "happy")
    glow(ctx, TX, TY - 0.45 * TH, TH * 0.70, WHITE, 0.30)
    xtree(ctx, TX, TY, TH, T, mood, orn)
    snow(ctx, T, 0.35)

def sh_rewind(ctx, T, lt, k):                          # « Here's the story. »
    sh_tree(ctx, T, lt, k)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); rgba(ctx, (0.5, 0.5, 0.5), 0.85); ctx.paint(); ctx.restore()
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT); rgba(ctx, (0.85, 0.55, 0.20), 0.85); ctx.paint(); ctx.restore()
    for i in range(9):                                 # lignes de « rembobinage »
        yy = (i / 9 + lt * 1.6) % 1.0
        ctx.rectangle(0, H * yy, W, 10 * U); rgba(ctx, WHITE, 0.18); ctx.fill()
    cx_, cy_ = W * 0.46, H * 0.43
    sc_ = popk(T, T - lt, 0.30)
    if sc_ > 0:
        scaled(ctx, cx_, cy_, sc_)
        circle(ctx, cx_, cy_, W * 0.21, LINE, 0.95); circle(ctx, cx_, cy_, W * 0.195, (0.99, 0.95, 0.85), 1)
        for j in range(12):
            an = j * math.pi / 6
            ctx.new_path(); ctx.move_to(cx_ + math.cos(an) * W * 0.165, cy_ + math.sin(an) * W * 0.165); ctx.line_to(cx_ + math.cos(an) * W * 0.185, cy_ + math.sin(an) * W * 0.185)
            ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke()
        for (L, sp, lw) in ((0.13, -7.0, 18), (0.09, -1.2, 24)):
            an = -math.pi / 2 + sp * lt
            ctx.new_path(); ctx.move_to(cx_, cy_); ctx.line_to(cx_ + math.cos(an) * W * L, cy_ + math.sin(an) * W * L)
            ctx.set_line_width(lw * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
        circle(ctx, cx_, cy_, 18 * U, SRED, 1)
        ctx.new_path(); ctx.arc_negative(cx_, cy_, W * 0.26, -0.3, -2.6); ctx.set_line_width(26 * U); rgba(ctx, YEL, 0.95); ctx.stroke()
        an = -2.6; ax, ay = cx_ + math.cos(an) * W * 0.26, cy_ + math.sin(an) * W * 0.26
        ctx.new_path(); ctx.move_to(ax - 45 * U, ay - 15 * U); ctx.line_to(ax + 30 * U, ay - 40 * U); ctx.line_to(ax + 20 * U, ay + 45 * U); ctx.close_path(); rgba(ctx, YEL, 0.95); ctx.fill()
        ctx.restore()

SX, SY, SH_ = W * 0.46, H * 0.60, H * 0.27             # le sapin sur la scène
def stage_orn(T):
    def orn(i):
        if i == 7: return None
        kk = popk(T, A(28) + 0.07 * i, 0.26)
        return {"sh": 0, "gl": 0, "k": kk, "r": 0.075} if kk > 0 else None
    return orn
def sh_stage(ctx, T, lt, k, banner=True):                           # « It likely begins with medieval plays about Adam and Eve… »
    _TAG[0] = "Illustration"
    def mid():
        glow(ctx, SX, SY - 0.5 * SH_, SH_ * 0.6, YEL, 0.35)
        ctx.rectangle(SX - 0.16 * SH_, SY - 0.01 * SH_, 0.32 * SH_, 0.08 * SH_); rgba(ctx, WOOD_D, 1); ctx.fill()
        xtree(ctx, SX, SY, SH_, T, orn=stage_orn(T), face_on=False, star=False, pot=False, garland=False, tlights=False, sway=0.3)
        snake(ctx, SX + 0.04 * SH_, SY - 0.02 * SH_, 0.11 * SH_, T, pk(T, A(22), 0.3))
    stage(ctx, T, pk(T, A(14), 0.9), pk(T, A(21), 0.45) if banner else 0.0, mid)

def sh_eden(ctx, T, lt, k):                            # « …stood for the Garden of Eden. »
    garden_bg(ctx, T)
    gx, gy, gh = W * 0.46, H * 0.62, H * 0.37
    glow(ctx, gx, gy - 0.5 * gh, gh * 0.75, YEL, 0.55)
    xtree(ctx, gx, gy, gh, T, "happy", lambda i: {"sh": 0, "gl": 0, "r": 0.075} if i != 7 else None, face_on=False, star=False, pot=False, garland=False, tlights=False)
    snake(ctx, gx + 0.05 * gh, gy - 0.02 * gh, 0.10 * gh, T)
    sparkles(ctx, gx, gy - 0.55 * gh, W * 0.40, H * 0.10, T, 6, 0.9)
    _TAG[0] = "Illustration"

def sh_home(ctx, T, lt, k):                            # « Soon, German families brought these paradise trees home… »
    winter_bg(ctx, T, night=True)
    house(ctx, W * 0.56, H * 0.655, W * 0.60, T)
    u = ease(clamp(lt / 1.6))
    hop = abs(math.sin(lt * 7.5)) * H * 0.018 * (1 - u * 0.5)
    xtree(ctx, W * lerp(0.13, 0.22, u), H * 0.66 - hop, H * 0.20, T, "joy" if lt > 0.4 else "happy",
          lambda i: {"sh": 0, "gl": 0, "r": 0.075} if i != 7 else None, star=False, pot=False, garland=False, tlights=False, ph=0.7)

def sh_room(ctx, T, lt, k, items=True):                # « …paradise trees home, with apples, nuts and sweets. »
    room_bg(ctx, T)
    rx_, ry_, rh = W * 0.50, H * 0.60, H * 0.36
    ctx.rectangle(rx_ - 0.30 * rh, ry_ + 0.005 * H, 0.60 * rh, 0.035 * H); rgba(ctx, WOOD_D, 1); ctx.fill()
    def orn(i):
        if not items: return {"sh": 0, "gl": 0, "r": 0.065} if i in (0, 3, 4, 6) else None
        if i in (0, 3, 4, 6):  kind, t0 = "fruit", A(46)
        elif i in (1, 5):      kind, t0 = "nut", A(47)
        else:                  kind, t0 = "cookie", A(49)
        rr = 0.065 if kind == "fruit" else 0.085
        if i in (0, 3, 4, 6) and T < A(46): return {"sh": 0, "gl": 0, "r": 0.065}
        kk = popk(T, t0 + 0.06 * (i % 3), 0.26)
        return {"kind": kind, "sh": 0, "gl": 0, "k": kk, "r": rr} if kk > 0 else None
    xtree(ctx, rx_, ry_, rh, T, "joy" if T > A(49) + 0.2 else "happy", orn, star=False, pot=False, garland=False, tlights=False, ph=1.3)

def sh_1848(ctx, T, lt, k):                            # « Then, around eighteen forty-eight, »
    village_bg(ctx, T)
    val = 1848 - int(round(148 * (1 - ease(clamp(lt / 0.75)))))
    sc_ = popk(T, T - lt, 0.30)
    if sc_ > 0:
        scaled(ctx, W * 0.46, H * 0.42, sc_)
        glow(ctx, W * 0.46, H * 0.42, W * 0.45, YEL, 0.45)
        poster_text(ctx, str(val), W * 0.46, H * 0.42, 330 * U, GOLDB, W * 0.86)
        ctx.restore()

BLX, BLY, BLS = W * 0.23, H * 0.42, W * 0.11          # le souffleur de verre
def sh_blow(ctx, T, lt, k):                            # « …glassblowers in Lauscha, Germany, »
    workshop_bg(ctx, T, shelf=False)
    bx_, by_ = W * 0.70, H * 0.60
    burner(ctx, bx_, by_, W * 0.16, T)
    rb = W * lerp(0.03, 0.115, ease(clamp((T - A(54)) / 1.4)))
    te = (bx_ - rb * 0.95, H * 0.455)
    glassblower(ctx, BLX, BLY, BLS, T, 1.0, te)
    bench(ctx)
    hot_glass(ctx, te[0] + rb * 0.95, te[1] + 0.2 * rb, rb, T)

def sh_glass(ctx, T, lt, k):                           # « …started making them in glass. »
    workshop_bg(ctx, T)
    cx_, cy_, r_ = W * 0.46, H * 0.50, W * 0.19
    hot = 1 - ease(clamp((T - A(58) - 0.15) / 0.8))
    glow(ctx, cx_, cy_, r_ * 1.8, mix(WHITE, ORANGE, hot), 0.45)
    fruit(ctx, cx_, cy_, r_, T, 0.0, 1.0, "joy" if T > A(61) else ("happy" if hot < 0.4 else "sleep"), hang=H * 0.36, cap=1.0, hot=hot)
    sparkles(ctx, cx_, cy_, r_ * 1.5, r_ * 1.3, T, 6, pk(T, A(61), 0.3), 75)

NPX, NPY, NPW = W * 0.47, H * 0.455, W * 0.60
def sh_news(ctx, T, lt, k):                            # « And when a London newspaper showed Queen Victoria's tree, »
    pbg(ctx, T, "sky", 0.46, 0.45, rays=True)
    u = ease(clamp(lt / 0.55)) if T < A(69) else 1.0
    rot = (1 - u) * -3.4 - 0.04
    newspaper(ctx, NPX, NPY, NPW, T, pk(T, A(69) + 0.15, 0.35), rot, 0.15 + 0.85 * u)
    _TAG[0] = "Illustration"

def sh_spread(ctx, T, lt, k):                          # « …Britain and America followed. »
    winter_bg(ctx, T, y0=0.60, trees=False, c0=(0.30, 0.42, 0.90), c1=(0.70, 0.82, 1.0))
    uk_house(ctx, W * 0.22, H * 0.665, W * 0.32, T, pk(T, A(72) + 0.35, 0.4))
    us_house(ctx, W * 0.75, H * 0.665, W * 0.36, T, pk(T, A(74) + 0.35, 0.4))
    newspaper(ctx, W * 0.48, H * 0.38, W * 0.17, T, 1.0, 0.06 * math.sin(T * 2))
    arrow(ctx, W * 0.40, H * 0.42, W * 0.27, H * 0.47, YEL, 34, pk(T, A(72), 0.35))
    arrow(ctx, W * 0.56, H * 0.42, W * 0.68, H * 0.47, YEL, 34, pk(T, A(74), 0.35))
    draw_emoji(ctx, "gb", W * 0.17, H * 0.29, 120 * U * popk(T, A(72), 0.3) if T > A(72) else 0)
    draw_emoji(ctx, "us", W * 0.79, H * 0.29, 120 * U * popk(T, A(74), 0.3) if T > A(74) else 0)

LX, LY, LH = W * 0.46, H * 0.615, H * 0.335            # l'enseignement : le sapin mignon
def lesson_orn(T):
    def orn(i):
        u = wave(T, A(82), i, span=0.70, dur=0.30)
        return {"sh": 1 - u, "gl": 1 - u, "fl": u if 0 < u < 1 else 0, "r": 0.062}
    return orn
def sh_lesson(ctx, T, lt, k):                          # « Remember: before glass balls, Christmas trees wore real apples! »
    pbg(ctx, T, "lav", 0.46, 0.42, rays=True)
    hills(ctx, 0.62, (1.0, 0.96, 1.0), (0.86, 0.80, 0.98)); snow(ctx, T, 0.5)
    mood = "joy" if T > A(84) else ("shock" if T > A(82) else "happy")
    xtree(ctx, LX, LY, LH, T, mood, lesson_orn(T))
    if T > A(84):
        for i, fx in enumerate((0.09, 0.26, 0.67, 0.86)): emo_pop(ctx, "apple", W * fx, H * (0.625 + 0.02 * (i % 2)), 90 * U, T, A(84) + 0.1 * i)

def sh_send(ctx, T, lt, k):                            # « Send this to someone decorating right now! »
    pbg(ctx, T, "sun", 0.46, 0.45, rays=True)
    hills(ctx, 0.62); snow(ctx, T, 0.5)
    xtree(ctx, W * 0.36, H * 0.63, H * 0.29, T, "sly" if lt > 0.3 else "happy", lambda i: {"sh": 0, "gl": 0, "r": 0.062}, look=(0.6, 0), ph=0.4)
    px, py = W * 0.78, H * 0.50
    ps = popk(T, T - lt + 0.1)
    if ps > 0:
        scaled(ctx, px, py, ps); phone(ctx, px, py, W * 0.16); ctx.restore()
        for i in range(3):
            u = ((lt - 0.2) * 0.9 - i * 0.33) % 1.0
            if lt > 0.2 + i * 0.3: draw_emoji(ctx, "send", px + W * 0.12 * u, py - H * 0.20 * u, 110 * U * (0.6 + 0.4 * u), 1 - u * 0.7)

SHOTS = [
    (0.0, sh_open),
    (A(5), sh_tree),
    (A(9), _focus(sh_tree, (1.30, 1.40), (TX, TY - 0.42 * TH), (0.46, 0.46))),
    (A(11), sh_rewind),
    (A(14), sh_stage),
    (A(21), _zoomed(sh_stage, (1.04, 1.10), 0.46, 0.40)),
    (A(24), _focus(lambda ctx, T, lt, k: sh_stage(ctx, T, lt, k, False), (1.30, 1.38), (SX, SY - 0.45 * SH_), (0.46, 0.46))),
    (A(31), sh_eden),
    (A(34), _zoomed(sh_eden, (1.08, 1.14), 0.46, 0.45)),
    (A(37), sh_home),
    (A(42), lambda ctx, T, lt, k: sh_room(ctx, T, lt, k, False)),
    (A(45), _focus(sh_room, (1.30, 1.36), (W * 0.50, H * 0.60 - 0.40 * H * 0.36), (0.46, 0.46))),
    (A(47), _focus(sh_room, (1.40, 1.46), (W * 0.50, H * 0.60 - 0.30 * H * 0.36), (0.46, 0.53))),
    (A(50), sh_1848),
    (A(54), sh_blow),
    (A(56), _focus(sh_blow, (1.14, 1.20), (W * 0.50, H * 0.47), (0.48, 0.47))),
    (A(58), sh_glass),
    (A(61), _zoomed(sh_glass, (1.08, 1.14), 0.46, 0.50)),
    (A(63), sh_news),
    (A(69), _focus(sh_news, (1.35, 1.45), (NPX, NPY - 0.08 * NPW), (0.46, 0.47))),
    (A(72), sh_spread),
    (A(76), sh_lesson),
    (A(77), _focus(sh_lesson, (1.20, 1.28), (LX, LY - 0.45 * LH), (0.46, 0.46))),
    (A(80), _zoomed(sh_lesson, (1.04, 1.08), 0.46, 0.45)),
    (A(85), sh_send),
    (A(91) + 0.35, lambda ctx, T, lt, k: sh_open(ctx, T, lt, k, True)),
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
    ttl("FROM APPLES", Y1, 215, WHITE, -1, A(11))                      # dès l'image 1 (choix de Nazik)
    ttl("TO ORNAMENTS", Y2, 200, YEL, -1, A(11), "apple")
    ttl("HERE'S THE STORY", Y1, 175, WHITE, A(11), A(14), "rewind")
    ttl("MEDIEVAL PLAYS", Y1, 190, WHITE, A(14), A(24), "theater")
    ttl("A FIR TREE", Y1, 225, WHITE, A(24), A(31))
    ttl("HUNG WITH APPLES", Y2, 170, REDT, A(28), A(31), "apple")
    ttl("THE GARDEN", Y1, 225, WHITE, A(31), A(37))
    ttl("OF EDEN", Y2, 225, GREEN, A(34), A(37), "herb")
    ttl("GERMAN FAMILIES", Y1, 180, WHITE, A(37), A(42), "de")
    ttl("PARADISE TREES", Y1, 185, WHITE, A(42), A(45))
    ttl("AT HOME", Y2, 210, YEL, A(43), A(45), "house")
    ttl("WITH APPLES,", Y1, 200, REDT, A(45), A(50), "apple")
    ttl("NUTS & SWEETS", Y2, 190, YEL, A(47), A(50), "cookie")
    ttl("THEN, AROUND", Y1, 205, WHITE, A(50), A(54))
    ttl("GLASSBLOWERS", Y1, 200, WHITE, A(54), A(58))
    ttl("IN LAUSCHA", Y2, 205, (1.0, 0.65, 0.25), A(56), A(58), "de")
    ttl("MADE THEM", Y1, 225, WHITE, A(58), A(63))
    ttl("IN GLASS!", Y2, 230, (0.55, 0.90, 1.0), A(61), A(63), "sparkles")
    ttl("A LONDON", Y1, 225, WHITE, A(63), A(69))
    ttl("NEWSPAPER", Y2, 215, YEL, A(66), A(69), "news")
    ttl("QUEEN VICTORIA'S", Y1, 170, WHITE, A(69), A(72))
    ttl("TREE", Y2, 240, GOLDB, A(71), A(72), "crown")
    ttl("BRITAIN", Y1, 240, WHITE, A(72), A(76))
    ttl("& AMERICA", Y2, 225, (0.55, 0.85, 1.0), A(74), A(76))
    ttl("REMEMBER", Y1, 235, YEL, A(76), A(77), "bulb")
    ttl("BEFORE", Y1, 240, WHITE, A(77), A(80))
    ttl("GLASS BALLS", Y2, 215, (0.55, 0.90, 1.0), A(78), A(80), "sparkles")
    # l'enseignement, en grand, jusqu'à la fin
    ttl("TREES WORE", Y1, 225, WHITE, A(80), 1e9)
    ttl("REAL APPLES!", Y2, 215, REDT, A(83), 1e9, "apple")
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

SCN = ("hook", "play", "home", "glass", "spread", "lesson")
def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in SCN}
SHORT_SCENES = list(SCN)

def cover(ctx):
    """Affiche = l'image 1 : « FROM APPLES TO ORNAMENTS 🍎 » ; la pomme et la boule suspendues à la même branche.
    v2 (Nazik, 2026-12-19) : sans le bandeau du bas, personnages agrandis ; livrée en 9:16 seul (sans bandes floues)."""
    _cover(ctx, False)

def cover_yt(ctx):
    """Miniature YouTube du Short, verticale (Nazik, 2026-12-19 : la 16:9 ne tenait pas dans le cadre vertical du Short) :
    même affiche, mais tout l'essentiel (titre + personnages) resserré dans le carré central (22–78 % de la hauteur),
    pour rester entier même si YouTube recadre la vignette en 3:4, 4:5 ou carré."""
    _cover(ctx, True)

def _cover(ctx, safe):
    T = 2.0
    k = (lambda v2, sf: sf if safe else v2)
    tree_bg(ctx, T, (0.14, 0.60, 0.48), (0.01, 0.14, 0.15), 0.46, k(0.58, 0.60))
    if safe:   # haut et bas : décor seulement (peut être rogné sans rien perdre)
        branch(ctx, W * 1.08, H * 0.045, -W * 0.08, H * 0.085, T, 0.95)
        for (fx, fy, h_) in ((0.12, 0.84, 64), (0.86, 0.86, 70), (0.50, 0.90, 58), (0.30, 0.95, 50), (0.70, 0.94, 54)):
            draw_emoji(ctx, "sparkles", W * fx, H * fy, h_ * U)
    branch(ctx, -W * 0.08, H * k(0.43, 0.458), W * 1.08, H * k(0.40, 0.432), T, 1.15)
    R_, Y_ = W * k(0.198, 0.190), H * k(0.630, 0.640)
    for (x_, sh_) in ((W * 0.255, 0.0), (W * 0.750, 1.0)):
        glow(ctx, x_, Y_, R_ * 1.55, mix(YEL, WHITE, 0.3), 0.42)
        fruit(ctx, x_, Y_, R_, T, sh_, sh_, "happy", (0.5 if sh_ == 0 else -0.5, 0), hang=H * k(0.415, 0.445), ph=sh_ * 2)
    for (dx, dy, h_) in ((-0.20, -0.07, 82), (0.21, -0.05, 72), (-0.19, 0.10, 70), (0.20, 0.11, 80)):
        draw_emoji(ctx, "sparkles", W * (0.750 + dx), Y_ + H * dy * k(1.0, 0.92), h_ * U)
    dy_ = k(0.0, 0.010)
    ctx.new_path(); ctx.move_to(W * 0.405, H * (0.535 + dy_)); ctx.curve_to(W * 0.44, H * (0.485 + dy_), W * 0.53, H * (0.480 + dy_), W * 0.575, H * (0.515 + dy_))
    ctx.set_line_width(40 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(24 * U); rgba(ctx, YEL, 1); ctx.stroke()
    ax, ay = W * 0.600, H * (0.532 + dy_)
    ctx.new_path(); ctx.move_to(ax, ay); ctx.line_to(ax - 80 * U, ay - 10 * U); ctx.line_to(ax - 18 * U, ay - 76 * U); ctx.close_path()
    ctx.set_line_width(16 * U); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, YEL, 1); ctx.fill()
    if safe:
        g = cairo.LinearGradient(0, H * 0.20, 0, H * 0.42)
        g.add_color_stop_rgba(0, 0, 0.01, 0.02, 0); g.add_color_stop_rgba(0.35, 0, 0.01, 0.02, 0.50); g.add_color_stop_rgba(1, 0, 0.01, 0.02, 0)
        ctx.rectangle(0, H * 0.20, W, H * 0.22); ctx.set_source(g); ctx.fill()
    else:
        scrim(ctx, 0.36, 0.55)
    poster_text(ctx, "FROM APPLES", W * 0.5, H * k(0.205, 0.283), k(200, 190) * U, WHITE, W * 0.88)
    size = k(168, 160) * U; font(ctx, size); tw = min(ctx.text_extents("TO ORNAMENTS").width, W * 0.74)
    poster_text(ctx, "TO ORNAMENTS", W * 0.5 - 72 * U, H * k(0.290, 0.362), size, YEL, W * 0.74)
    draw_emoji(ctx, "apple", W * 0.5 - 72 * U + tw / 2 + 100 * U, H * k(0.290, 0.362), 140 * U)

def thumbnail(ctx):
    """Miniature YouTube 16:9 (1280x720) dessinée nativement, sans bandes floues (Nazik, 2026-12-19) :
    même message que l'affiche 9:16 : « FROM APPLES / TO ORNAMENTS 🍎 », pomme → boule sur la même branche."""
    T = 2.0
    tree_bg(ctx, T, (0.14, 0.60, 0.48), (0.01, 0.14, 0.15), 0.50, 0.62)
    branch(ctx, -W * 0.06, H * 0.47, W * 1.06, H * 0.43, T, 1.05)
    R_, Y_ = H * 0.235, H * 0.700
    for (x_, sh_) in ((W * 0.235, 0.0), (W * 0.765, 1.0)):
        glow(ctx, x_, Y_, R_ * 1.6, mix(YEL, WHITE, 0.3), 0.42)
        fruit(ctx, x_, Y_, R_, T, sh_, sh_, "happy", (0.5 if sh_ == 0 else -0.5, 0), hang=H * 0.45, ph=sh_ * 2)
    for (dx, dy, h_) in ((-0.165, -0.10, 70), (0.165, -0.08, 62), (-0.16, 0.17, 60), (0.165, 0.18, 70)):
        draw_emoji(ctx, "sparkles", W * (0.765 + dx), Y_ + H * dy, h_ * U)
    x0, x1, ya = W * 0.405, W * 0.575, H * 0.700
    ctx.new_path(); ctx.move_to(x0, ya); ctx.curve_to(x0 + W * 0.04, ya - H * 0.09, x1 - W * 0.06, ya - H * 0.09, x1 - W * 0.012, ya - H * 0.015)
    ctx.set_line_width(40 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(24 * U); rgba(ctx, YEL, 1); ctx.stroke()
    ax, ay = x1 + W * 0.012, ya + H * 0.010
    ctx.new_path(); ctx.move_to(ax, ay); ctx.line_to(ax - 82 * U, ay - 14 * U); ctx.line_to(ax - 22 * U, ay - 80 * U); ctx.close_path()
    ctx.set_line_width(16 * U); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, YEL, 1); ctx.fill()
    scrim(ctx, 0.46, 0.62)
    poster_text(ctx, "FROM APPLES", W * 0.5, H * 0.135, 150 * U, WHITE, W * 0.80)
    size = 132 * U; font(ctx, size); tw = min(ctx.text_extents("TO ORNAMENTS").width, W * 0.66)
    poster_text(ctx, "TO ORNAMENTS", W * 0.5 - 52 * U, H * 0.315, size, YEL, W * 0.66)
    draw_emoji(ctx, "apple", W * 0.5 - 52 * U + tw / 2 + 92 * U, H * 0.315, 112 * U)

# ---------------------------------------------------------------- bruitages (originaux : moteur + build/rw/sfx/*.wav de l'ép. 077)
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_s("shimmer", M0 - 0.05, 0.55)
_f("pop", M0 + 0.18, 0.55)
_s("ding", M1 - 0.05, 0.30)
for t_ in [t for t, _ in SHOTS[1:]]: _s("whoosh", t_ - 0.08, 0.26)
_s("shimmer", A(8), 0.45)
for j_ in range(4): _f("pop", A(8) + 0.18 * j_, 0.30)
_s("tick", A(11) + 0.05, 0.35); _s("tick", A(11) + 0.35, 0.35); _s("tick", A(11) + 0.65, 0.35)
_s("shimmer", A(21), 0.30)
for j_ in range(4): _f("pop", A(28) + 0.14 * j_, 0.35)
_s("shimmer", A(31), 0.40)
_f("pop", A(38), 0.40)
_f("pop", A(46), 0.45); _f("pop", A(47), 0.45); _f("pop", A(49), 0.45)
_f("stamp", A(50) + 0.75, 0.55)
_s("ding", A(56), 0.30)
_s("shimmer", A(58) + 0.3, 0.45)
_s("ding", A(61), 0.35)
_f("page", A(63), 0.60)
_s("shimmer", A(69) + 0.15, 0.40)
_f("pop", A(72), 0.40); _f("pop", A(74), 0.40)
_s("shimmer", A(82), 0.45)
for j_ in range(4): _f("pop", A(82) + 0.16 * j_, 0.30)
_s("ding", A(84), 0.40)
_s("shimmer", A(85) + 0.10, 0.35)
