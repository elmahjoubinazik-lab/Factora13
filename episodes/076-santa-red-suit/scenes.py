exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 076 (Short seul, 9:16, ≈ 31 s de voix) — « Coca-Cola Didn't Invent Santa's Red Suit 🎅 », en DESSINS MAISON (aucune image d'IA).
# Sujet de Noël demandé par Nazik (2026-12-19) ; accroche A et titre 1 validés : « Coca-Cola didn't invent Santa's red suit. Here's where he really comes from. »
# Faits (sources dans meta_en.json) : saint Nicolas, évêque de Myre (auj. Demre, Turquie) au IVe s., légende des cadeaux en secret (History.com) ;
# le Sinterklaas néerlandais devient Santa Claus à New York ; poème anonyme du Troy Sentinel, 23 déc. 1823 : traîneau et huit rennes (Clements Library) ;
# Père Noël dessiné en rouge des décennies avant 1931 (Thomas Nast, Harper's Weekly ; Wikipedia « Santa suit ») ; Coca-Cola dit elle-même qu'elle n'a pas
# créé le Père Noël et qu'il portait déjà du rouge ; ses publicités de 1931 (Haddon Sundblom) l'ont rendu célèbre (FAQ Coca-Cola).
# Aucun logo, aucune bouteille, aucune copie des tableaux de Sundblom ni des gravures de Nast : tous les dessins sont originaux.
# Voix Jessica (Runway eleven_v4) ; mots horodatés = build/words.json (faster-whisper + calage ; add_words.py).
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
# ================================================================ ép. 076 : le PÈRE NOËL et ses origines
SRED, SRED_D = (0.95, 0.13, 0.17), (0.60, 0.03, 0.09)
TAN, TAN_D = (0.84, 0.66, 0.44), (0.58, 0.40, 0.22)
SBLUE, SBLUE_D = (0.24, 0.50, 0.98), (0.08, 0.20, 0.62)
SGRN, SGRN_D = (0.20, 0.74, 0.40), (0.05, 0.40, 0.18)
FUR_D = (0.78, 0.84, 0.95)
BOOT = (0.13, 0.10, 0.12)
CREAM, CREAM_D = (1.0, 0.96, 0.86), (0.84, 0.76, 0.60)
NOSE = (1.0, 0.55, 0.55)
WOOD, WOOD_D = (0.72, 0.46, 0.24), (0.46, 0.26, 0.12)
PAPER, PAPER_D = (0.99, 0.94, 0.80), (0.86, 0.76, 0.56)
COATS = {"red": (SRED, SRED_D), "tan": (TAN, TAN_D), "blue": (SBLUE, SBLUE_D), "green": (SGRN, SGRN_D)}
_TAG = [False]

def puffs(ctx, pts, lw, a=1.0, col=WHITE, col_d=FUR_D):
    """Fourrure / barbe : union de cercles (x, y, r) avec un contour sombre commun et une ombre douce."""
    if a <= 0: return
    ctx.push_group()
    for (px, py, rr) in pts: dot(ctx, px, py, rr + lw, LINE, 1)
    for (px, py, rr) in pts: dot(ctx, px, py, rr, col_d, 1)
    for (px, py, rr) in pts: dot(ctx, px - 0.08 * rr, py - 0.12 * rr, rr * 0.84, col, 1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def old_face(ctx, s, T, mood="happy", look=(0, 0), ph=0.0, beard_len=1.0, lw=None):
    """Barbe blanche, yeux immenses, joues, moustache, nez rond, sourcils blancs (repère : centre de la tête, rayon s)."""
    lw = lw or 0.075 * s
    bpts = []
    for i in range(13):
        an = math.radians(-12 + i * 204 / 12)
        bpts.append((0.88 * s * math.cos(an), 0.30 * s + (0.95 + 0.35 * (beard_len - 1)) * s * math.sin(an), 0.31 * s))
    bpts += [(0, 0.78 * s, 0.56 * s), (-0.46 * s, 0.58 * s, 0.42 * s), (0.46 * s, 0.58 * s, 0.42 * s)]
    if beard_len > 1: bpts += [(0, (0.78 + 0.6 * (beard_len - 1)) * s, 0.45 * s)]
    puffs(ctx, bpts, lw)
    mode = {"joy": "joy", "shock": "shock"}.get(mood, "open")
    for sgn in (-1, 1):
        eye(ctx, sgn * 0.29 * s, -0.10 * s, 0.92 * s, mode, T + ph, look, 0.0, SKIN)
        ctx.new_path(); ell(ctx, sgn * 0.53 * s, 0.10 * s, 0.12 * s, 0.07 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.55); ctx.fill()
        ctx.new_path(); ell(ctx, sgn * 0.30 * s, -0.44 * s, 0.16 * s, 0.075 * s, -sgn * 0.12); ctx.set_line_width(0.6 * lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
    # bouche (sous la moustache)
    ctx.new_path()
    if mood in ("shock",):
        ell(ctx, 0, 0.47 * s, 0.09 * s, 0.11 * s)
    elif mood in ("joy", "shout", "laugh"):
        ctx.move_to(-0.17 * s, 0.36 * s); ctx.curve_to(-0.14 * s, 0.66 * s, 0.14 * s, 0.66 * s, 0.17 * s, 0.36 * s); ctx.close_path()
    else:
        ctx.move_to(-0.13 * s, 0.37 * s); ctx.curve_to(-0.10 * s, 0.56 * s, 0.10 * s, 0.56 * s, 0.13 * s, 0.37 * s); ctx.close_path()
    rgba(ctx, MOUTH_R, 1); ctx.fill_preserve(); ctx.set_line_width(0.6 * lw); rgba(ctx, LINE, 1); ctx.stroke()
    if mood in ("joy", "shout", "laugh", "happy"):
        ctx.new_path(); ell(ctx, 0, (0.52 if mood == "happy" else 0.56) * s, 0.07 * s, 0.035 * s); rgba(ctx, (1.0, 0.50, 0.60), 1); ctx.fill()
    for sgn in (-1, 1):   # moustache
        wig = 0.04 * math.sin(T * 6 + ph)
        ctx.new_path(); ell(ctx, sgn * 0.20 * s, 0.28 * s, 0.25 * s, 0.115 * s, sgn * (0.24 + wig)); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
    circle(ctx, 0, 0.14 * s, 0.13 * s + 0.5 * lw, LINE, 1)
    ctx.new_path(); ctx.arc(0, 0.14 * s, 0.13 * s, 0, 2 * math.pi); gfill(ctx, 0, 0.14 * s, 0.13 * s, NOSE, (0.86, 0.30, 0.34)); ctx.fill()

ARMS = {   # (épaule, coude, main) pour chaque côté, en multiples de s ; « wave » : la main droite s'agite
    "down": (((-0.78, 1.30), (-1.15, 1.62), (-1.22, 2.05)), ((0.78, 1.30), (1.15, 1.62), (1.22, 2.05))),
    "up": (((-0.78, 1.25), (-1.35, 0.95), (-1.45, 0.42)), ((0.78, 1.25), (1.35, 0.95), (1.45, 0.42))),
    "wave": (((-0.78, 1.30), (-1.15, 1.62), (-1.22, 2.05)), ((0.78, 1.25), (1.38, 1.05), (1.42, 0.45))),
    "hold": (((-0.78, 1.30), (-1.05, 1.85), (-0.45, 1.85)), ((0.78, 1.30), (1.05, 1.85), (0.45, 1.85))),
    "proud": (((-0.78, 1.30), (-1.40, 1.55), (-0.88, 1.98)), ((0.78, 1.30), (1.40, 1.55), (0.88, 1.98))),
    "point": (((-0.78, 1.30), (-1.15, 1.62), (-1.22, 2.05)), ((0.78, 1.28), (1.30, 1.25), (1.75, 1.00))),
}

def _arms(ctx, s, T, arms, C, lw, front=True, sleeve=None):
    sl = sleeve or C
    for side, (sh, el, hd) in enumerate(ARMS[arms]):
        hx, hy = hd[0] * s, hd[1] * s
        if arms == "wave" and side == 1: hx += 0.10 * s * math.sin(T * 9); hy += 0.05 * s * math.cos(T * 9)
        if arms == "up": hy += 0.06 * s * math.sin(T * 8 + side * 3)
        limb(ctx, [(sh[0] * s, sh[1] * s), (el[0] * s, el[1] * s), (hx, hy)], 0.40 * s, sl)
        cx_, cy_ = lerp(el[0] * s, hx, 0.70), lerp(el[1] * s, hy, 0.70)
        puffs(ctx, [(cx_, cy_, 0.17 * s)], 0.6 * lw)
        hand(ctx, hx, hy, 0.19 * s, WHITE)

def santa(ctx, x, y, s, T, coat="red", mood="happy", arms="down", look=(0, 0), tilt=0.0, ph=0.0, a=1.0, sx=1.0, legs=True):
    """Père Noël mignon aux grands yeux : (x, y) = centre de la tête, s = rayon de la tête ; du pompon aux bottes ≈ 4,9 s."""
    if a <= 0 or s <= 0: return
    C, CD = COATS[coat] if isinstance(coat, str) else coat
    lw = 0.075 * s
    ctx.push_group(); ctx.save()
    ctx.translate(x, y + 0.035 * s * math.sin(T * 4.2 + ph)); ctx.rotate(tilt); ctx.scale(sx, 1.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if legs:
        ctx.new_path(); ell(ctx, 0, 2.98 * s, 1.20 * s, 0.16 * s); rgba(ctx, (0, 0, 0), 0.20); ctx.fill()
        for sgn in (-1, 1):
            ctx.new_path(); rrect(ctx, sgn * 0.42 * s - 0.22 * s, 2.35 * s, 0.44 * s, 0.40 * s, 0.10 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, CD, 1); ctx.fill()
            def bp(sgn=sgn):
                ctx.new_path(); rrect(ctx, sgn * 0.48 * s - 0.33 * s, 2.64 * s, 0.66 * s, 0.32 * s, 0.15 * s)
            outlined(ctx, bp, 2 * lw, (0.32, 0.26, 0.30), BOOT, sgn * 0.42 * s, 2.72 * s, 0.4 * s)
    def bodyp():
        ctx.new_path(); ctx.move_to(-0.62 * s, 1.02 * s)
        ctx.curve_to(-1.28 * s, 1.35 * s, -1.22 * s, 2.55 * s, -0.96 * s, 2.64 * s)
        ctx.line_to(0.96 * s, 2.64 * s)
        ctx.curve_to(1.22 * s, 2.55 * s, 1.28 * s, 1.35 * s, 0.62 * s, 1.02 * s); ctx.close_path()
    outlined(ctx, bodyp, 2 * lw, C, CD, -0.35 * s, 1.55 * s, 1.5 * s)
    ctx.save(); bodyp(); ctx.clip()
    ctx.rectangle(-0.17 * s, 0.9 * s, 0.34 * s, 1.9 * s); rgba(ctx, WHITE, 1); ctx.fill()
    ctx.rectangle(-1.5 * s, 1.88 * s, 3.0 * s, 0.27 * s); rgba(ctx, BOOT, 1); ctx.fill()
    ctx.restore()
    puffs(ctx, [(-0.96 * s + i * 0.192 * s, 2.62 * s, 0.13 * s) for i in range(11)], 0.5 * lw)
    ctx.new_path(); rrect(ctx, -0.23 * s, 1.83 * s, 0.46 * s, 0.37 * s, 0.07 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.new_path(); rrect(ctx, -0.11 * s, 1.93 * s, 0.22 * s, 0.17 * s, 0.03 * s); rgba(ctx, BOOT, 1); ctx.fill()
    _arms(ctx, s, T, arms, C, lw)
    # tête
    circle(ctx, 0, 0, s + lw, LINE, 1)
    ctx.new_path(); ctx.arc(0, 0, s, 0, 2 * math.pi); gfill(ctx, 0, 0, s, SKIN, SKIN_D); ctx.fill()
    fl = 0.10 * math.sin(T * 3.0 + ph)
    tipx, tipy = (1.10 + fl) * s, (-1.15 + 0.5 * fl) * s
    def hatp():
        ctx.new_path(); ctx.move_to(-0.94 * s, -0.66 * s)
        ctx.curve_to(-0.86 * s, -1.80 * s, 0.30 * s, -2.10 * s, tipx, tipy)
        ctx.curve_to(0.58 * s, -1.42 * s, 0.72 * s, -1.02 * s, 0.94 * s, -0.66 * s); ctx.close_path()
    outlined(ctx, hatp, 2 * lw, C, CD, -0.3 * s, -1.35 * s, 1.3 * s)
    old_face(ctx, s, T, mood, look, ph, 1.0, lw)
    puffs(ctx, [(-0.96 * s + i * 0.24 * s, -0.70 * s + 0.03 * s * math.sin(i * 1.7), 0.17 * s) for i in range(9)], 0.6 * lw)
    puffs(ctx, [(tipx, tipy + 0.05 * s, 0.22 * s)], 0.6 * lw)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def bishop(ctx, x, y, s, T, cape=SRED, cape_d=SRED_D, mitre=CREAM, mitre_d=CREAM_D, robe=CREAM, robe_d=CREAM_D, mood="happy",
           arms="down", look=(0, 0), tilt=0.0, ph=0.0, a=1.0, sx=1.0, staff=True):
    """Saint Nicolas, évêque : mitre, longue barbe, robe, cape, crosse dorée (même repère que santa)."""
    if a <= 0 or s <= 0: return
    lw = 0.075 * s
    ctx.push_group(); ctx.save()
    ctx.translate(x, y + 0.03 * s * math.sin(T * 3.6 + ph)); ctx.rotate(tilt); ctx.scale(sx, 1.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ell(ctx, 0, 2.98 * s, 1.30 * s, 0.16 * s); rgba(ctx, (0, 0, 0), 0.20); ctx.fill()
    if staff:   # crosse
        sx_ = 1.42 * s
        for col, w_ in ((LINE, 0.20 * s), (GOLD, 0.11 * s)):
            ctx.new_path(); ctx.move_to(sx_, 2.90 * s); ctx.line_to(sx_, -1.05 * s); ctx.arc_negative(sx_ - 0.26 * s, -1.05 * s, 0.26 * s, 0.0, -math.pi * 1.25)
            ctx.set_line_width(w_); rgba(ctx, col, 1); ctx.stroke()
    def robep():
        ctx.new_path(); ctx.move_to(-0.60 * s, 1.00 * s); ctx.line_to(-1.12 * s, 2.86 * s); ctx.line_to(1.12 * s, 2.86 * s); ctx.line_to(0.60 * s, 1.00 * s); ctx.close_path()
    outlined(ctx, robep, 2 * lw, robe, robe_d, -0.3 * s, 1.6 * s, 1.6 * s)
    ctx.save(); robep(); ctx.clip(); ctx.rectangle(-1.5 * s, 2.62 * s, 3 * s, 0.14 * s); rgba(ctx, GOLD, 1); ctx.fill(); ctx.restore()
    for sgn in (-1, 1):   # cape
        def capep(sgn=sgn):
            ctx.new_path(); ctx.move_to(sgn * 0.30 * s, 0.98 * s); ctx.curve_to(sgn * 1.10 * s, 1.05 * s, sgn * 1.35 * s, 1.90 * s, sgn * 1.28 * s, 2.55 * s)
            ctx.line_to(sgn * 0.62 * s, 2.40 * s); ctx.curve_to(sgn * 0.50 * s, 1.80 * s, sgn * 0.42 * s, 1.30 * s, sgn * 0.30 * s, 0.98 * s); ctx.close_path()
        outlined(ctx, capep, 2 * lw, cape, cape_d, sgn * 0.8 * s, 1.5 * s, 1.2 * s)
        ctx.new_path(); ctx.move_to(sgn * 0.62 * s, 2.40 * s); ctx.curve_to(sgn * 0.50 * s, 1.80 * s, sgn * 0.42 * s, 1.30 * s, sgn * 0.30 * s, 0.98 * s)
        ctx.set_line_width(0.10 * s); rgba(ctx, GOLD, 1); ctx.stroke()
    _arms(ctx, s, T, arms, cape, lw, sleeve=cape)
    circle(ctx, 0, 0, s + lw, LINE, 1)
    ctx.new_path(); ctx.arc(0, 0, s, 0, 2 * math.pi); gfill(ctx, 0, 0, s, SKIN, SKIN_D); ctx.fill()
    def mitp():
        ctx.new_path(); ctx.move_to(-0.66 * s, -0.58 * s); ctx.line_to(-0.62 * s, -1.30 * s); ctx.curve_to(-0.45 * s, -1.75 * s, -0.15 * s, -1.98 * s, 0, -2.12 * s)
        ctx.curve_to(0.15 * s, -1.98 * s, 0.45 * s, -1.75 * s, 0.62 * s, -1.30 * s); ctx.line_to(0.66 * s, -0.58 * s); ctx.close_path()
    outlined(ctx, mitp, 2 * lw, mitre, mitre_d, -0.2 * s, -1.4 * s, 1.2 * s)
    ctx.save(); mitp(); ctx.clip()
    ctx.rectangle(-0.10 * s, -2.2 * s, 0.20 * s, 1.7 * s); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.rectangle(-0.8 * s, -0.80 * s, 1.6 * s, 0.24 * s); rgba(ctx, GOLD, 1); ctx.fill()
    ctx.restore()
    for (rx_, ry_, w_, h_) in ((-0.05, -1.62, 0.10, 0.44), (-0.17, -1.50, 0.34, 0.10)):   # petite croix dorée
        ctx.new_path(); ctx.rectangle(rx_ * s, ry_ * s, w_ * s, h_ * s); ctx.set_line_width(0.5 * lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, GOLD, 1); ctx.fill()
    old_face(ctx, s, T, mood, look, ph, 1.35, lw)
    if staff: hand(ctx, 1.42 * s, 1.55 * s, 0.19 * s, SKIN)
    ctx.restore(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def stamp(ctx, s, x, y, size, col, T, t0, rot=-0.18, emoji=None):
    """Tampon qui s'écrase (zoom arrière rapide + secousse), cadre arrondi et texte."""
    k = pk(T, t0, 0.16)
    if k <= 0: return
    sc_ = 1.0 + 1.6 * (1 - k) + 0.05 * math.sin(math.pi * clamp((T - t0 - 0.16) / 0.2))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc_, sc_)
    font(ctx, size); tw = ctx.text_extents(s).width; ew = 1.05 * size if emoji else 0
    w_, h_ = tw + ew + 0.9 * size, 1.45 * size
    ctx.new_path(); rrect(ctx, -w_ / 2, -h_ / 2, w_, h_, 0.25 * size); rgba(ctx, WHITE, 0.92 * k); ctx.fill_preserve()
    ctx.set_line_width(0.16 * size); rgba(ctx, col, k); ctx.stroke()
    text(ctx, s, -ew / 2, 0.02 * size, size, col, k)
    if emoji: draw_emoji(ctx, emoji, tw / 2 - ew / 2 + 0.75 * size, 0, 0.95 * size, k)
    ctx.restore()

SNOW = [(_rnd.Random(76 + i).random(), _rnd.Random(176 + i).random(), _rnd.Random(276 + i).uniform(0.5, 1.2)) for i in range(40)]
def snow(ctx, T, a=0.9, sp=0.06):
    for (fx, fy, r) in SNOW:
        y_ = (fy + T * sp * r) % 1.0
        dot(ctx, W * fx + 18 * U * math.sin(T * 1.5 + fx * 9), H * y_, 9 * U * r, WHITE, a * (0.5 + 0.5 * r))

def night_bg(ctx, T, c0=(0.16, 0.20, 0.52), c1=(0.03, 0.04, 0.16), moon_xy=(0.76, 0.20)):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c0); ctx.set_source(g); ctx.paint()
    stars(ctx, T); moon(ctx, W * moon_xy[0], H * moon_xy[1], W * 0.075)

# ---- les plans
SX, SY, SS = W * 0.46, H * 0.40, W * 0.19          # image 1 : le Père Noël en grand (≈ 0,84 H du pompon aux bottes)

def sh_open(ctx, T, lt, k):            # « Coca-Cola didn't invent Santa's red suit. »
    pbg(ctx, T, "sky", 0.46, 0.45, rays=True)
    snow(ctx, T, 0.8)
    glow(ctx, SX, SY + 1.6 * SS, W * 0.55, WHITE, 0.45)
    santa(ctx, SX, SY, SS, T, "red", "happy", "proud")
    sparkles(ctx, SX, SY + 1.7 * SS, W * 0.40, H * 0.13, T, 5, 0.9)

def sh_where(ctx, T, lt, k):           # « Here's where he really comes from. »
    pbg(ctx, T, "lav", 0.46, 0.50, rays=True)
    # ruban du temps qui se déroule, 4 étapes « ? »
    y0 = H * 0.30; x0, x1 = W * 0.08, W * 0.88; kk = pk(T, T - lt, 0.7)
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(lerp(x0, x1, kk), y0); ctx.set_line_width(46 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, LINE, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(lerp(x0, x1, kk), y0); ctx.set_line_width(30 * U); rgba(ctx, GOLD, 1); ctx.stroke()
    for i in range(4):
        qx = lerp(W * 0.17, W * 0.79, i / 3)
        qslot(ctx, qx, y0, W * 0.085, T + i, popk(T, T - lt + 0.25 + 0.14 * i))
    santa(ctx, W * 0.44, H * 0.50, W * 0.15, T, "red", "shock", "point", look=(0.6, -0.7))
    draw_emoji(ctx, "think", W * 0.80, H * 0.44, 170 * U * popk(T, T - lt + 0.6))

BX, BY, BS = W * 0.44, H * 0.43, W * 0.150
def sh_bishop(ctx, T, lt, k):          # « First, Saint Nicholas… »
    pbg(ctx, T, "sun", 0.46, 0.46, rays=True)
    glow(ctx, BX, BY - 0.4 * BS, W * 0.45, WHITE, 0.55)
    bishop(ctx, BX, BY, BS, T, look=(0.2, 0.1))
    sparkles(ctx, BX, BY + 0.5 * BS, W * 0.40, H * 0.20, T, 5, 0.8)

def _lonlat(lon, lat, mx, my, mw, mh): return mx + (lon - 25.0) / 21.0 * mw, my + (43.0 - lat) / 8.0 * mh
TURKEY = [(26.0, 40.0), (26.6, 40.9), (27.6, 41.3), (29.0, 41.2), (31.0, 41.1), (33.0, 42.0), (35.0, 42.0), (36.5, 41.3), (38.0, 40.9), (40.0, 41.0),
          (41.5, 41.5), (43.0, 41.1), (44.8, 39.7), (44.3, 37.2), (42.5, 37.1), (40.0, 36.9), (38.0, 36.8), (36.2, 36.0), (35.5, 36.6), (34.0, 36.2),
          (32.5, 36.1), (30.5, 36.2), (29.5, 36.4), (28.2, 36.7), (27.3, 37.3), (26.5, 38.4), (26.2, 39.4)]
def sh_map(ctx, T, lt, k):             # « …a bishop in today's Turkey. »
    pbg(ctx, T, "cyan", 0.46, 0.45)
    mx, my, mw, mh = W * 0.05, H * 0.31, W * 0.86, H * 0.30
    ctx.new_path(); rrect(ctx, mx - 22 * U, my - 22 * U, mw + 44 * U, mh + 44 * U, 30 * U); ctx.set_line_width(18 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, PAPER_D, 1); ctx.fill()
    ctx.new_path(); rrect(ctx, mx, my, mw, mh, 18 * U); rgba(ctx, (0.45, 0.78, 1.0), 1); ctx.fill()
    for i in range(6):
        yy = my + (i + 0.5) * mh / 6
        ctx.new_path(); ctx.move_to(mx + 30 * U, yy)
        for j in range(12): ctx.rel_curve_to(20 * U, -12 * U, 40 * U, 12 * U, 60 * U, 0)
        ctx.set_line_width(5 * U); rgba(ctx, WHITE, 0.35); ctx.stroke()
    ctx.new_path()
    for j, (lo, la) in enumerate(TURKEY):
        px, py = _lonlat(lo, la, mx, my, mw, mh); (ctx.move_to if j == 0 else ctx.line_to)(px, py)
    ctx.close_path(); ctx.set_line_width(12 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, my, 0, my + mh); g.add_color_stop_rgb(0, 0.62, 0.90, 0.45); g.add_color_stop_rgb(1, 0.95, 0.80, 0.42); ctx.set_source(g); ctx.fill()
    px, py = _lonlat(29.98, 36.26, mx, my, mw, mh)
    kd = pk(T, A(21) - 0.25, 0.25); bounce = 40 * U * abs(math.sin(math.pi * clamp((T - A(21)) / 0.35))) if T > A(21) else 0
    if kd > 0:
        circle(ctx, px, py, 26 * U * (1 + 0.3 * math.sin(T * 6)), RED, 0.35)
        draw_emoji(ctx, "pin", px, py - 70 * U - (1 - kd) * 300 * U - bounce, 150 * U, kd)
        pill(ctx, "MYRA", px + 150 * U, py + 80 * U, WHITE, 50, pk(T, A(21) + 0.1))
    _TAG[0] = "Simplified map"

def coin(ctx, x, y, r, T, ph=0.0):
    sq = abs(math.cos(T * 5 + ph))
    ctx.new_path(); ell(ctx, x, y, r * (0.25 + 0.75 * sq), r); ctx.set_line_width(0.22 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); gfill(ctx, x, y, r, GOLD, (0.80, 0.50, 0.04)); ctx.fill()

def gold_bag(ctx, x, y, r, T, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    def p():
        ctx.new_path(); ctx.move_to(-0.30 * r, -0.70 * r); ctx.curve_to(-1.10 * r, -0.30 * r, -1.0 * r, 0.85 * r, 0, 0.85 * r)
        ctx.curve_to(1.0 * r, 0.85 * r, 1.10 * r, -0.30 * r, 0.30 * r, -0.70 * r); ctx.close_path()
    outlined(ctx, p, 0.16 * r, (0.86, 0.66, 0.40), (0.58, 0.38, 0.18), -0.2 * r, 0, r)
    ctx.new_path(); ell(ctx, 0, -0.86 * r, 0.36 * r, 0.20 * r); ctx.set_line_width(0.12 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.86, 0.66, 0.40), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(-0.36 * r, -0.70 * r); ctx.line_to(0.36 * r, -0.70 * r); ctx.set_line_width(0.14 * r); rgba(ctx, RED, 1); ctx.stroke()
    coin(ctx, -0.15 * r, -0.98 * r, 0.22 * r, T); coin(ctx, 0.18 * r, -1.02 * r, 0.20 * r, T, 1.3)
    ctx.restore()

WINX, WINY = W * 0.64, H * 0.47
def sh_night(ctx, T, lt, k):           # « Legend says he gave gifts in secret. »
    night_bg(ctx, T, moon_xy=(0.20, 0.17))
    snow(ctx, T, 0.6)
    ctx.rectangle(W * 0.36, H * 0.30, W * 0.64, H * 0.55); rgba(ctx, (0.62, 0.30, 0.26), 1); ctx.fill()      # mur de la maison
    for j in range(14):
        for i in range(8):
            ox = (i + (0.5 if j % 2 else 0)) * W * 0.09
            ctx.new_path(); ctx.rectangle(W * 0.36 + ox, H * 0.30 + j * H * 0.039, W * 0.085, H * 0.034); rgba(ctx, (0.70, 0.36, 0.30), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(W * 0.30, H * 0.31); ctx.line_to(W * 0.68, H * 0.17); ctx.line_to(W * 1.06, H * 0.31); ctx.close_path()
    ctx.set_line_width(16 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.30, 0.20, 0.40), 1); ctx.fill()
    glow(ctx, WINX, WINY, W * 0.30, (1.0, 0.85, 0.45), 0.55)
    ctx.new_path(); rrect(ctx, WINX - W * 0.13, WINY - H * 0.07, W * 0.26, H * 0.14, 14 * U); ctx.set_line_width(22 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (1.0, 0.86, 0.48), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(WINX, WINY - H * 0.07); ctx.line_to(WINX, WINY + H * 0.07); ctx.move_to(WINX - W * 0.13, WINY); ctx.line_to(WINX + W * 0.13, WINY); ctx.set_line_width(14 * U); rgba(ctx, WOOD_D, 1); ctx.stroke()
    ctx.rectangle(0, H * 0.84, W, H * 0.16); rgba(ctx, (0.92, 0.96, 1.0), 1); ctx.fill()
    tk = clamp((T - (A(24) - 0.05)) / 0.55)            # le sac vole jusqu'à la fenêtre
    bx0, by0 = W * 0.30, H * 0.56
    if tk < 1:
        bxx, byy = lerp(bx0, WINX, tk), lerp(by0, WINY, tk) - H * 0.10 * math.sin(math.pi * tk)
        gold_bag(ctx, bxx, byy, W * 0.06, T, -0.5 + 1.2 * tk)
    else:
        gold_bag(ctx, WINX, WINY + H * 0.02, W * 0.06, T, 0.0)
        for i in range(7):
            an = -math.pi / 2 + (i - 3) * 0.42; rr = W * 0.16 * clamp((T - A(24) - 0.5) / 0.4)
            coin(ctx, WINX + math.cos(an) * rr, WINY + math.sin(an) * rr * 0.8, W * 0.022, T, i)
    bishop(ctx, W * 0.20, H * 0.60, W * 0.085, T, mood="happy", arms="point", look=(0.8, -0.3), tilt=0.12, staff=False)
    draw_emoji(ctx, "shush", W * 0.12, H * 0.44, 150 * U * popk(T, A(26)))

DX, DY, DS = W * 0.36, H * 0.44, W * 0.135
def windmill(ctx, x, y, s, T):
    ctx.new_path(); ctx.move_to(x - 0.55 * s, y + 2.6 * s); ctx.line_to(x - 0.32 * s, y); ctx.line_to(x + 0.32 * s, y); ctx.line_to(x + 0.55 * s, y + 2.6 * s); ctx.close_path()
    ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.58, 0.40, 0.30), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(x - 0.42 * s, y + 0.05 * s); ctx.line_to(x, y - 0.40 * s); ctx.line_to(x + 0.42 * s, y + 0.05 * s); ctx.close_path(); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.30, 0.20, 0.25), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, x - 0.14 * s, y + 2.15 * s, 0.28 * s, 0.45 * s, 0.12 * s); rgba(ctx, LINE, 1); ctx.fill()
    for i in range(4):
        an = T * 1.6 + i * math.pi / 2
        ctx.save(); ctx.translate(x, y + 0.15 * s); ctx.rotate(an)
        ctx.new_path(); ctx.rectangle(0.10 * s, -0.12 * s, 1.35 * s, 0.24 * s); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.98, 0.95, 0.88), 1); ctx.fill()
        ctx.restore()
    circle(ctx, x, y + 0.15 * s, 0.10 * s, LINE, 1)

def tulips(ctx, y, T):
    for i in range(11):
        x = W * (0.03 + i * 0.096); col = (RED, (1.0, 0.80, 0.10), PINK)[i % 3]; yy = y + 12 * U * math.sin(i * 1.3)
        ctx.new_path(); ctx.move_to(x, yy + 140 * U); ctx.line_to(x + 6 * U * math.sin(T * 2 + i), yy); ctx.set_line_width(12 * U); rgba(ctx, (0.15, 0.55, 0.25), 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(x - 34 * U, yy - 40 * U); ctx.line_to(x - 34 * U, yy + 10 * U); ctx.curve_to(x - 30 * U, yy + 40 * U, x + 30 * U, yy + 40 * U, x + 34 * U, yy + 10 * U)
        ctx.line_to(x + 34 * U, yy - 40 * U); ctx.line_to(x + 12 * U, yy - 18 * U); ctx.line_to(x, yy - 44 * U); ctx.line_to(x - 12 * U, yy - 18 * U); ctx.close_path()
        ctx.set_line_width(9 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, col, 1); ctx.fill()

def dutch_bg(ctx, T):
    pbg(ctx, T, "sky", 0.50, 0.40)
    windmill(ctx, W * 0.80, H * 0.34, W * 0.13, T)
    ctx.rectangle(0, H * 0.70, W, H * 0.30); rgba(ctx, (0.40, 0.82, 0.40), 1); ctx.fill()
    tulips(ctx, H * 0.72, T)

def sinterklaas(ctx, x, y, s, T, **kw):
    bishop(ctx, x, y, s, T, cape=SRED, cape_d=SRED_D, mitre=SRED, mitre_d=SRED_D, robe=WHITE, robe_d=FUR_D, **kw)

def sh_dutch(ctx, T, lt, k):           # « …his Dutch name, Sinterklaas… »
    dutch_bg(ctx, T)
    sinterklaas(ctx, DX, DY, DS, T, arms="wave", mood="joy")

def sh_morph(ctx, T, lt, k):           # « …became Santa Claus. » : à New York, la figure tourne et devient le Père Noël
    ny_bg(ctx, T)
    t0 = A(35) + 0.10; kk = clamp((T - t0) / 0.50)
    if kk < 0.5: sinterklaas(ctx, NX, NYY, NS, T, arms="wave", mood="joy", sx=max(0.02, 1 - 2 * kk))
    else: santa(ctx, NX, NYY + 0.05 * NS, NS * 1.04, T, "red", "joy", "wave", sx=max(0.02, 2 * kk - 1))
    if 0.25 < kk < 1:
        pp = (kk - 0.25) / 0.75
        puffs(ctx, [(NX + math.cos(i * 1.05) * NS * (0.9 + 1.6 * pp), NYY + 1.0 * NS + math.sin(i * 1.05) * NS * (0.9 + 1.2 * pp), NS * 0.45 * (1 - pp)) for i in range(6)], 6 * U, a=1 - pp)
    if kk >= 1: sparkles(ctx, NX, NYY + 0.9 * NS, W * 0.32, H * 0.16, T, 5, 0.9)

def skyline(ctx, T, y0):
    rng = _rnd.Random(7)
    x = -W * 0.02
    while x < W:
        bw = W * rng.uniform(0.09, 0.15); bh = H * rng.uniform(0.10, 0.30)
        ctx.new_path(); ctx.rectangle(x, y0 - bh, bw, bh + H * 0.4); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.18, 0.20, 0.42), 1); ctx.fill()
        for j in range(int(bh / (H * 0.03))):
            for i in range(int(bw / (W * 0.04))):
                if rng.random() < 0.55:
                    on = 0.65 + 0.35 * math.sin(T * 2 + i * 1.7 + j)
                    ctx.rectangle(x + W * 0.012 + i * W * 0.04, y0 - bh + H * 0.012 + j * H * 0.03, W * 0.022, H * 0.016); rgba(ctx, (1.0, 0.86, 0.40), on); ctx.fill()
        x += bw + W * 0.008

NX, NYY, NS = W * 0.46, H * 0.47, W * 0.125
def ny_bg(ctx, T):
    night_bg(ctx, T, (0.50, 0.30, 0.70), (0.06, 0.06, 0.22), (0.80, 0.13))
    skyline(ctx, T, H * 0.62)
    ctx.rectangle(0, H * 0.78, W, H * 0.22); rgba(ctx, (0.92, 0.96, 1.0), 1); ctx.fill()
    snow(ctx, T, 0.8)

def sh_ny(ctx, T, lt, k):              # « Later, in New York… » : Sinterklaas arrive à New York
    ny_bg(ctx, T)
    sinterklaas(ctx, NX, NYY, NS, T, arms="wave", mood="joy")

def newspaper(ctx, x, y, w, h, T, rot=-0.05):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); rrect(ctx, -w / 2 + 16 * U, -h / 2 + 22 * U, w, h, 12 * U); rgba(ctx, (0, 0, 0), 0.30); ctx.fill()
    ctx.new_path(); rrect(ctx, -w / 2, -h / 2, w, h, 12 * U); ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2); g.add_color_stop_rgb(0, *PAPER); g.add_color_stop_rgb(1, *mix(PAPER, PAPER_D, 0.6)); ctx.set_source(g); ctx.fill()
    text(ctx, "TROY SENTINEL", 0, -h / 2 + 0.085 * h, 0.060 * h, LINE, 1)
    ctx.new_path(); ctx.move_to(-w / 2 + 0.06 * w, -h / 2 + 0.15 * h); ctx.line_to(w / 2 - 0.06 * w, -h / 2 + 0.15 * h); ctx.set_line_width(6 * U); rgba(ctx, LINE, 1); ctx.stroke()
    text(ctx, "A VISIT FROM ST. NICHOLAS", 0, -h / 2 + 0.215 * h, 0.040 * h, LINE, 1)
    rng = _rnd.Random(3)
    for col_ in range(2):
        for i in range(11):
            lx = -w / 2 + 0.08 * w + col_ * 0.46 * w; ly = -h / 2 + 0.30 * h + i * 0.058 * h
            ctx.new_path(); rrect(ctx, lx, ly, (0.30 + 0.08 * rng.random()) * w, 0.022 * h, 0.01 * h); rgba(ctx, (0.45, 0.38, 0.30), 0.75); ctx.fill()
    ctx.restore()

def sh_poem(ctx, T, lt, k):            # « An 1823 poem… »
    pbg(ctx, T, "peach", 0.46, 0.45, rays=True)
    sc_ = popk(T, T - lt, 0.30)
    scaled(ctx, W * 0.46, H * 0.48, sc_)
    newspaper(ctx, W * 0.46, H * 0.50, W * 0.80, H * 0.33, T, -0.05 + 0.02 * math.sin(T * 2))
    ctx.restore()
    yr = int(round(lerp(1700, 1823, ease(clamp((T - A(40)) / 0.45))))) if T > A(40) else 1700
    if T > A(40) - 0.1: poster_text(ctx, str(yr), W * 0.46, H * 0.600, 250 * U, YEL, W * 0.8)
    draw_emoji(ctx, "scroll", W * 0.83, H * 0.33, 170 * U * popk(T, A(42)))
    _TAG[0] = "Illustration"

def reindeer(ctx, x, y, s, T, ph=0.0, a=1.0):
    """Petit renne mignon vu de profil (tête à droite) qui galope dans le ciel ; s = longueur du demi-corps."""
    if a <= 0 or s <= 0: return
    lw = 0.12 * s; R, RD = (0.70, 0.46, 0.26), (0.46, 0.28, 0.14)
    ctx.push_group()
    gal = math.sin(T * 11 + ph)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (lx, sgn) in enumerate(((-0.55, 1), (-0.35, -1), (0.45, 1), (0.65, -1))):
        an = 0.55 * gal * sgn
        ctx.new_path(); ctx.move_to(x + lx * s, y + 0.25 * s); ctx.line_to(x + lx * s + math.sin(an) * 0.75 * s, y + 0.25 * s + math.cos(an) * 0.75 * s)
        ctx.set_line_width(0.20 * s + lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.20 * s); rgba(ctx, RD if i % 2 else R, 1); ctx.stroke()
    def bp(): ctx.new_path(); ell(ctx, x, y, 1.0 * s, 0.50 * s, -0.08)
    outlined(ctx, bp, 2 * lw, R, RD, x - 0.3 * s, y - 0.2 * s, s)
    puffs(ctx, [(x - 0.95 * s, y - 0.25 * s, 0.18 * s)], 0.5 * lw)
    nx, ny = x + 0.85 * s, y - 0.55 * s
    ctx.new_path(); ctx.move_to(x + 0.55 * s, y - 0.1 * s); ctx.line_to(nx, ny); ctx.set_line_width(0.45 * s + lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.45 * s); rgba(ctx, R, 1); ctx.stroke()
    hx, hy = x + 1.05 * s, y - 0.80 * s
    for sgn in (-1, 1):   # bois
        bx = hx + sgn * 0.18 * s
        ctx.new_path(); ctx.move_to(bx, hy - 0.30 * s); ctx.line_to(bx + sgn * 0.20 * s, hy - 0.85 * s); ctx.move_to(bx + sgn * 0.10 * s, hy - 0.58 * s); ctx.line_to(bx + sgn * 0.38 * s, hy - 0.66 * s)
        ctx.move_to(bx + sgn * 0.16 * s, hy - 0.76 * s); ctx.line_to(bx - sgn * 0.04 * s, hy - 1.02 * s)
        ctx.set_line_width(0.10 * s + lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.10 * s); rgba(ctx, (0.96, 0.86, 0.66), 1); ctx.stroke()
    def hp(): ctx.new_path(); ell(ctx, hx, hy, 0.42 * s, 0.38 * s)
    outlined(ctx, hp, 2 * lw, R, RD, hx - 0.1 * s, hy - 0.1 * s, 0.5 * s)
    ctx.new_path(); ell(ctx, hx + 0.36 * s, hy + 0.10 * s, 0.22 * s, 0.17 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.92, 0.76, 0.58), 1); ctx.fill()
    circle(ctx, hx + 0.52 * s, hy + 0.04 * s, 0.08 * s, LINE, 1)
    eye(ctx, hx + 0.06 * s, hy - 0.06 * s, 0.70 * s, "open", T + ph, (0.6, 0), 0.0, R)
    ctx.new_path(); ell(ctx, hx - 0.12 * s, hy + 0.14 * s, 0.09 * s, 0.05 * s); rgba(ctx, (1.0, 0.40, 0.50), 0.6); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def sleigh(ctx, x, y, s, T):
    """Traîneau rouge et or avec le Père Noël (s = rayon de sa tête)."""
    santa(ctx, x, y - 0.2 * s, s, T, "red", "joy", "wave", legs=False)
    def p():
        ctx.new_path(); ctx.move_to(x - 1.7 * s, y + 0.7 * s); ctx.curve_to(x - 2.3 * s, y - 0.6 * s, x - 1.6 * s, y - 0.4 * s, x - 1.4 * s, y + 0.5 * s)
        ctx.line_to(x + 1.6 * s, y + 0.9 * s); ctx.curve_to(x + 1.9 * s, y + 1.6 * s, x + 1.4 * s, y + 2.1 * s, x + 0.6 * s, y + 2.1 * s); ctx.line_to(x - 1.3 * s, y + 2.1 * s); ctx.close_path()
    outlined(ctx, p, 0.16 * s, SRED, SRED_D, x - 0.6 * s, y + 0.8 * s, 2.2 * s)
    ctx.new_path(); ctx.move_to(x - 1.6 * s, y + 1.35 * s); ctx.line_to(x + 1.4 * s, y + 1.35 * s); ctx.set_line_width(0.12 * s); rgba(ctx, GOLD, 1); ctx.stroke()
    ctx.new_path(); ctx.move_to(x - 1.9 * s, y + 2.45 * s); ctx.line_to(x + 1.5 * s, y + 2.45 * s); ctx.curve_to(x + 2.3 * s, y + 2.45 * s, x + 2.4 * s, y + 1.9 * s, x + 2.0 * s, y + 1.75 * s)
    ctx.set_line_width(0.30 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.16 * s); rgba(ctx, GOLD, 1); ctx.stroke()
    for xx in (-1.0, 0.6):
        ctx.new_path(); ctx.move_to(x + xx * s, y + 2.1 * s); ctx.line_to(x + xx * s, y + 2.45 * s); ctx.set_line_width(0.14 * s); rgba(ctx, GOLD, 1); ctx.stroke()

def sh_sleigh(ctx, T, lt, k):          # « …gave him eight reindeer. »
    night_bg(ctx, T, moon_xy=(0.78, 0.30))
    snow(ctx, T, 0.5)
    dx = -W * 0.03 + W * 0.05 * lt; dy = -H * 0.02 * lt
    ctx.save(); ctx.translate(dx, dy)
    sx_, sy_, ss_ = W * 0.14, H * 0.60, W * 0.072
    rs = W * 0.066
    for i in range(8):     # 4 paires
        col, row = i // 2, i % 2
        rx_ = W * 0.38 + col * W * 0.150; ry_ = H * 0.53 - col * H * 0.035 + row * H * 0.075
        ap = popk(T, A(45) - 0.15 + 0.09 * i, 0.22)
        ctx.new_path(); ctx.move_to(sx_ + 2.0 * ss_, sy_ + 1.0 * ss_); ctx.line_to(rx_, ry_); ctx.set_line_width(5 * U); rgba(ctx, GOLD, 0.8 * clamp(ap)); ctx.stroke()
        if ap > 0:
            scaled(ctx, rx_, ry_, ap); reindeer(ctx, rx_, ry_, rs, T, i * 0.7); ctx.restore()
    sleigh(ctx, sx_, sy_, ss_, T)
    ctx.restore()
    n = sum(1 for i in range(8) if T >= A(45) - 0.15 + 0.09 * i)
    if n: poster_text(ctx, f"×{n}", W * 0.46, H * 0.36, 230 * U, YEL, W * 0.6)

def easel(ctx, x, y, w, h, T, coat):
    for (x0, x1) in ((-0.40, -0.55), (0.40, 0.55), (0.0, 0.0)):
        ctx.new_path(); ctx.move_to(x + x0 * w, y - 0.55 * h); ctx.line_to(x + x1 * w, y + 0.85 * h); ctx.set_line_width(34 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(22 * U); rgba(ctx, WOOD, 1); ctx.stroke()
    ctx.new_path(); rrect(ctx, x - 0.62 * w, y + 0.47 * h, 1.24 * w, 0.05 * h, 8 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WOOD, 1); ctx.fill()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 10 * U); ctx.set_line_width(20 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.99, 0.98, 0.94), 1); ctx.fill()
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 10 * U); ctx.clip()
    pbg_ = cairo.RadialGradient(x, y, 10, x, y, h); pbg_.add_color_stop_rgb(0, 0.98, 0.96, 0.88); pbg_.add_color_stop_rgb(1, 0.86, 0.90, 0.98); ctx.set_source(pbg_); ctx.paint()
    santa(ctx, x, y - 0.12 * h, 0.15 * h, T, coat, "happy", "down")
    ctx.restore()

def sh_easel(ctx, T, lt, k):           # « And artists drew him in red… »
    pbg(ctx, T, "mint", 0.46, 0.45, rays=True)
    seq = [(A(47), "tan"), (A(50) + 0.05, "blue"), (A(51) + 0.10, "green"), (A(53), "red")]
    coat = [c for t_, c in seq if T >= t_][-1] if T >= seq[0][0] else "tan"
    ex, ey, ew, eh = W * 0.46, H * 0.47, W * 0.62, H * 0.33
    z = lerp(1.0, 1.10, ease(k))
    ctx.save(); zoom(ctx, ex, ey, z)
    easel(ctx, ex, ey, ew, eh, T, coat)
    # le pinceau balaie le manteau
    u = (T * 3.2) % 1.0
    bx, by = ex + W * 0.10 * math.sin(T * 7), ey + H * 0.05 + H * 0.03 * math.cos(T * 7)
    ctx.save(); ctx.translate(bx, by); ctx.rotate(-0.75)
    ctx.new_path(); rrect(ctx, -14 * U, 0, 28 * U, 330 * U, 12 * U); ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.30, 0.60, 1.0), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, -20 * U, -20 * U, 40 * U, 40 * U, 6 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.80, 0.80, 0.86), 1); ctx.fill()
    ctx.new_path(); ctx.move_to(-22 * U, -18 * U); ctx.curve_to(-26 * U, -80 * U, 0, -110 * U, 0, -120 * U); ctx.curve_to(0, -110 * U, 26 * U, -80 * U, 22 * U, -18 * U); ctx.close_path()
    ctx.set_line_width(10 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, COATS[coat][0], 1); ctx.fill()
    ctx.restore()
    ctx.restore()
    if T >= A(53): sparkles(ctx, ex, ey, W * 0.38, H * 0.18, T, 6, 0.9)

def frame_pic(ctx, x, y, w, h, T, mood, arms, ph):
    ctx.new_path(); rrect(ctx, x - w / 2 - 26 * U, y - h / 2 - 26 * U, w + 52 * U, h + 52 * U, 14 * U); ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); gfill(ctx, x, y, w, GOLD, (0.75, 0.48, 0.05)); ctx.fill()
    ctx.save(); ctx.new_path(); ctx.rectangle(x - w / 2, y - h / 2, w, h); ctx.clip()
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgb(0, *PAPER); g.add_color_stop_rgb(1, *PAPER_D); ctx.set_source(g); ctx.paint()
    santa(ctx, x, y - 0.12 * h, 0.17 * h, T, "red", mood, arms, ph=ph)
    ctx.restore()

def sh_gallery(ctx, T, lt, k):         # « …decades before Coke. »
    pbg(ctx, T, "lav", 0.46, 0.45)
    ctx.rectangle(0, H * 0.25, W, H * 0.52); rgba(ctx, (0.96, 0.92, 1.0), 0.35); ctx.fill()
    for i, (fx, fy, mood, arms) in enumerate(((0.20, 0.43, "joy", "wave"), (0.50, 0.36, "happy", "proud"), (0.80, 0.43, "joy", "up"))):
        sc_ = popk(T, T - lt + 0.10 * i, 0.26)
        if sc_ > 0:
            scaled(ctx, W * fx, H * fy, sc_); frame_pic(ctx, W * fx, H * fy, W * 0.23, H * 0.17, T, mood, arms, i); ctx.restore()
    ka = pk(T, T - lt + 0.25, 0.8)
    arrow(ctx, W * 0.10, H * 0.575, W * 0.84, H * 0.575, GOLD, 34, ka)
    pill(ctx, "1800s", W * 0.18, H * 0.632, WHITE, 54, pk(T, T - lt + 0.2))
    pill(ctx, "1931", W * 0.76, H * 0.632, YEL, 54, pk(T, T - lt + 0.8))
    _TAG[0] = "Original illustrations"

def sh_1931(ctx, T, lt, k):            # « Coca-Cola's 1931 ads… »
    pbg(ctx, T, "pink", 0.46, 0.45, rays=True)
    sc_ = popk(T, T - lt, 0.30)
    scaled(ctx, W * 0.46, H * 0.42, sc_)
    x, y, w, h = W * 0.46, H * 0.42, W * 0.56, H * 0.30
    ctx.new_path(); rrect(ctx, x - w / 2 + 18 * U, y - h / 2 + 24 * U, w, h, 16 * U); rgba(ctx, (0, 0, 0), 0.3); ctx.fill()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 16 * U); ctx.set_line_width(16 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, PAPER, 1); ctx.fill()
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2 + 30 * U, y - h / 2 + 30 * U, w - 60 * U, h * 0.80, 10 * U); ctx.clip()
    g = cairo.RadialGradient(x, y - 0.1 * h, 10, x, y, h); g.add_color_stop_rgb(0, 1.0, 0.92, 0.70); g.add_color_stop_rgb(1, 0.95, 0.55, 0.30); ctx.set_source(g); ctx.paint()
    santa(ctx, x, y - 0.13 * h, 0.15 * h, T, "red", "joy", "wave")
    ctx.restore()
    text(ctx, "AD", x, y + h / 2 - 0.08 * h, 0.07 * h, LINE, 1)
    ctx.restore()
    yr = int(round(lerp(1823, 1931, ease(clamp((T - A(59)) / 0.40))))) if T > A(59) else 1823
    if T > A(58) + 0.2: poster_text(ctx, str(yr), W * 0.46, H * 0.630, 250 * U, YEL, W * 0.8)
    draw_emoji(ctx, "news", W * 0.82, H * 0.30, 160 * U * popk(T, T - lt + 0.3))

FLASH = [(0.15, 0.40, 0.0), (0.82, 0.36, 0.23), (0.12, 0.62, 0.41), (0.85, 0.60, 0.57), (0.30, 0.30, 0.76), (0.70, 0.27, 0.95), (0.20, 0.50, 1.15), (0.78, 0.48, 1.33)]
def sh_famous(ctx, T, lt, k):          # « …just made him famous. »
    night_bg(ctx, T, (0.42, 0.14, 0.50), (0.08, 0.03, 0.16), (2.0, 2.0))
    for i in range(5):   # projecteurs
        an = -math.pi / 2 + (i - 2) * 0.32 + 0.15 * math.sin(T * 1.5 + i)
        ctx.new_path(); ctx.move_to(W * (0.10 + 0.20 * i), H * 1.02); ctx.line_to(W * 0.46 + math.cos(an - 0.08) * H * 0.2, H * 0.40 + math.sin(an - 0.08) * H * 0.2)
        ctx.line_to(W * 0.46 + math.cos(an + 0.08) * H * 0.2, H * 0.40 + math.sin(an + 0.08) * H * 0.2); ctx.close_path(); rgba(ctx, (1.0, 0.95, 0.70), 0.12); ctx.fill()
    glow(ctx, W * 0.46, H * 0.48, W * 0.55, (1.0, 0.85, 0.40), 0.55)
    ctx.new_path(); ell(ctx, W * 0.46, H * 0.80, W * 0.48, H * 0.05); ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.85, 0.20, 0.30), 1); ctx.fill()
    santa(ctx, W * 0.46, H * 0.43, W * 0.13, T, "red", "joy", "up")
    for (fx, fy, t_) in FLASH:
        u = (lt - t_ * 0.9) % 1.4
        if 0 <= u < 0.22:
            a_ = 1 - u / 0.22
            glow(ctx, W * fx, H * fy, W * 0.16, WHITE, 0.9 * a_)
            star_path(ctx, W * fx, H * fy, W * 0.07 * (0.6 + a_ * 0.6), n=4, inner=0.25); rgba(ctx, WHITE, a_); ctx.fill()
    for i in range(6):
        an = T * 0.9 + i * 1.05
        draw_emoji(ctx, "star", W * 0.46 + math.cos(an) * W * 0.36, H * 0.48 + math.sin(an) * H * 0.16, 90 * U, 0.85)

def sh_faq(ctx, T, lt, k):             # « Even Coca-Cola says so! »
    pbg(ctx, T, "mint", 0.46, 0.45, rays=True)
    x, y, w, h = W * 0.46, H * 0.47, W * 0.82, H * 0.30
    sc_ = popk(T, T - lt, 0.28)
    scaled(ctx, x, y, sc_)
    ctx.new_path(); rrect(ctx, x - w / 2 + 18 * U, y - h / 2 + 24 * U, w, h, 26 * U); rgba(ctx, (0, 0, 0), 0.3); ctx.fill()
    ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 26 * U); ctx.set_line_width(16 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, WHITE, 1); ctx.fill()
    ctx.save(); ctx.new_path(); rrect(ctx, x - w / 2, y - h / 2, w, h, 26 * U); ctx.clip()
    ctx.rectangle(x - w / 2, y - h / 2, w, 0.22 * h); rgba(ctx, (0.25, 0.27, 0.36), 1); ctx.fill(); ctx.restore()
    text(ctx, "OFFICIAL FAQ", x, y - h / 2 + 0.11 * h, 0.10 * h, WHITE, 1)
    text(ctx, "DID COCA-COLA", x, y - 0.12 * h, 0.115 * h, LINE, 1)
    text(ctx, "CREATE SANTA?", x, y + 0.03 * h, 0.115 * h, LINE, 1)
    for i in range(2):
        ctx.new_path(); rrect(ctx, x - 0.36 * w, y + (0.20 + 0.10 * i) * h, (0.72 - 0.25 * i) * w, 0.045 * h, 0.02 * h); rgba(ctx, (0.75, 0.78, 0.86), 1); ctx.fill()
    ctx.restore()
    stamp(ctx, "NO", W * 0.70, H * 0.60, 150 * U, (0.10, 0.62, 0.30), T, A(69), -0.15, "check")
    _TAG[0] = "Based on Coca-Cola's own FAQ"

def paint_bucket(ctx, x, y, r, T):
    def p():
        ctx.new_path(); ctx.move_to(x - 0.8 * r, y - 0.7 * r); ctx.line_to(x - 0.62 * r, y + 0.9 * r); ctx.line_to(x + 0.62 * r, y + 0.9 * r); ctx.line_to(x + 0.8 * r, y - 0.7 * r); ctx.close_path()
    outlined(ctx, p, 0.16 * r, (0.86, 0.88, 0.94), (0.56, 0.60, 0.70), x - 0.2 * r, y, r)
    ctx.new_path(); ell(ctx, x, y - 0.7 * r, 0.80 * r, 0.22 * r); ctx.set_line_width(0.12 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, SRED, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(x + 0.3 * r, y - 0.6 * r); ctx.curve_to(x + 0.85 * r, y - 0.5 * r, x + 0.75 * r, y + 0.1 * r, x + 0.70 * r, y + 0.25 * r); ctx.set_line_width(0.22 * r); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.12 * r); rgba(ctx, SRED, 1); ctx.stroke()

def sh_lesson(ctx, T, lt, k):          # « Coke made Santa famous, not red! »
    pbg(ctx, T, "sun", 0.46, 0.45, rays=True)
    snow(ctx, T, 0.5)
    santa(ctx, W * 0.46, H * 0.43, W * 0.125, T, "red", "joy", "proud")
    sa = popk(T, A(75) - 0.05)
    if sa > 0:
        scaled(ctx, W * 0.17, H * 0.47, sa); star_path(ctx, W * 0.17, H * 0.47, W * 0.13, inner=0.48, rot=-math.pi / 2 + 0.2 * math.sin(T * 2))
        ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); gfill(ctx, W * 0.17, H * 0.47, W * 0.13, YEL, ORANGE); ctx.fill()
        draw_emoji(ctx, "check", W * 0.17, H * 0.47, 120 * U); ctx.restore()
    sb = popk(T, A(77) - 0.05)
    if sb > 0:
        scaled(ctx, W * 0.78, H * 0.55, sb); paint_bucket(ctx, W * 0.78, H * 0.55, W * 0.10, T); ctx.restore()
        big_x(ctx, W * 0.78, H * 0.55, W * 0.11, pk(T, A(77) + 0.05, 0.30))

def sh_send(ctx, T, lt, k):            # « Send this to someone who still blames Coca-Cola! »
    pbg(ctx, T, "pink", 0.46, 0.45, rays=True)
    snow(ctx, T, 0.5)
    x, y, s = W * 0.46, H * 0.44, W * 0.13
    santa(ctx, x, y, s, T, "red", "joy", "hold")
    px, py = x, y + 1.62 * s     # téléphone dans les mains
    ctx.new_path(); rrect(ctx, px - 0.30 * s, py - 0.55 * s, 0.60 * s, 1.0 * s, 0.10 * s); ctx.set_line_width(14 * U); rgba(ctx, LINE, 1); ctx.stroke_preserve(); rgba(ctx, (0.20, 0.24, 0.36), 1); ctx.fill()
    ctx.new_path(); rrect(ctx, px - 0.24 * s, py - 0.47 * s, 0.48 * s, 0.82 * s, 0.06 * s); rgba(ctx, (0.55, 0.85, 1.0), 1); ctx.fill()
    for i in range(3):
        u = ((lt - 0.2) * 0.9 - i * 0.33) % 1.0
        if lt > 0.2 + i * 0.3:
            draw_emoji(ctx, "send", px + W * 0.36 * u, py - H * 0.30 * u, 120 * U * (0.6 + 0.4 * u), 1 - u * 0.7)
    for i in range(4): emo_pop(ctx, "heart", W * (0.15 + 0.22 * i), H * (0.33 + 0.04 * (i % 2)), 90 * U, T, T - lt + 0.2 + 0.12 * i)

SHOTS = [
    (0.0, sh_open),
    (A(3), _focus(sh_open, (1.30, 1.40), (SX, SY + 1.75 * SS), (0.46, 0.52))),
    (A(6), sh_where),
    (A(12), sh_bishop),
    (A(18), _zoomed(sh_bishop, (1.10, 1.17), 0.45, 0.40)),
    (A(20), sh_map),
    (A(22), sh_night),
    (A(25), _focus(sh_night, (1.30, 1.42), (WINX - 0.05 * W, WINY), (0.50, 0.48))),
    (A(27), sh_ny),
    (A(31), sh_dutch),
    (A(35), sh_morph),
    (A(38), sh_poem),
    (A(43), sh_sleigh),
    (A(47), sh_easel),
    (A(54), sh_gallery),
    (A(57), sh_1931),
    (A(62), sh_famous),
    (A(66), sh_faq),
    (A(71), sh_lesson),
    (A(76), _zoomed(sh_lesson, (1.06, 1.10), 0.50, 0.50)),
    (A(78), sh_send),
    (A(85) + 0.35, sh_open),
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
    ttl("COCA-COLA?", Y1, 230, WHITE, -1, A(6))                    # image 1 : 1 mot + le tampon « MYTH » (2 mots)
    if T < A(6) - 0.12: stamp(ctx, "MYTH", W * 0.46, Y2 - 0.002 * H, 112 * U, RED, T, 0.50, -0.10, "nope")
    ttl("WHERE IS HE", Y1, 200, WHITE, A(6), A(12))
    ttl("REALLY FROM?", Y2, 200, YEL, A(8), A(12), "think")
    ttl("SAINT NICHOLAS", Y1, 180, YEL, A(12), A(20))
    ttl("300s AD", Y2, 220, WHITE, A(15) + 0.30, A(18), "hourglass")
    ttl("A BISHOP", Y2, 220, WHITE, A(18), A(20))
    ttl("TODAY'S", Y1, 230, WHITE, A(20), A(22))
    ttl("TURKEY", Y2, 230, RED, A(20) + 0.15, A(22), "pin")
    ttl("LEGEND:", Y1, 225, WHITE, A(22), A(27))
    ttl("SECRET GIFTS", Y2, 200, YEL, A(25), A(27), "gift")
    ttl("NEW YORK", Y1, 230, WHITE, A(27), A(31), "liberty")
    ttl("SINTERKLAAS", Y1, 200, (1.0, 0.62, 0.15), A(31), A(38))
    ttl("SANTA CLAUS", Y2, 205, RED, A(36), A(38), "santa")
    ttl("1823 POEM", Y1, 225, WHITE, A(38), A(47), "scroll")
    ttl("8 REINDEER", Y2, 210, YEL, A(45), A(47), "deer")
    ttl("ARTISTS", Y1, 235, WHITE, A(47), A(54), "palette")
    ttl("DREW HIM RED", Y2, 205, RED, A(50), A(54))
    ttl("DECADES", Y1, 235, WHITE, A(54), A(57))
    ttl("BEFORE COKE", Y2, 210, YEL, A(55), A(57), "hourglass")
    ttl("COCA-COLA ADS", Y1, 190, WHITE, A(57), A(62))
    ttl("MADE HIM", Y1, 230, WHITE, A(62), A(66))
    ttl("FAMOUS", Y2, 240, YEL, A(65), A(66), "star")
    ttl("EVEN COCA-COLA", Y1, 180, WHITE, A(66), A(71))
    ttl("SAYS SO", Y2, 230, GREEN, A(69), A(71), "check")
    # l'enseignement, en grand, jusqu'à la fin
    ttl("FAMOUS", Y1, 235, YEL, A(72), 1e9, "check")
    ttl("NOT RED", Y2, 235, RED, A(76), 1e9, "nope")
    kp = pk(T, A(78) + 0.10, 0.25) * e
    if kp > 0:
        sc_ = 0.6 + 0.4 * ease(clamp((T - A(78) - 0.1) / 0.25)) + 0.10 * math.sin(math.pi * clamp((T - A(78) - 0.1) / 0.35))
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

SCN = ("hook", "bishop", "dutch", "poem", "red", "coke", "lesson")
def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in SCN}
SHORT_SCENES = list(SCN)

def cover(ctx):
    """Affiche = titre : « COCA-COLA DIDN'T INVENT HIS RED SUIT 🎅 » ; le Père Noël en grand et le tampon « MYTH »."""
    T = 2.0
    pbg(ctx, T, "sky", 0.50, 0.62, rays=True)
    snow(ctx, T, 0.7)
    glow(ctx, W * 0.48, H * 0.60, W * 0.62, WHITE, 0.50)
    santa(ctx, W * 0.48, H * 0.535, W * 0.140, T, "red", "happy", "proud")
    sparkles(ctx, W * 0.48, H * 0.62, W * 0.44, H * 0.14, T, 5, 0.9)
    stamp(ctx, "MYTH", W * 0.66, H * 0.700, 115 * U, RED, 10.0, 0.0, -0.20, "nope")
    scrim(ctx, 0.42, 0.60)
    poster_text(ctx, "COCA-COLA", W * 0.5, H * 0.185, 220 * U, WHITE, W * 0.90)
    poster_text(ctx, "DIDN'T INVENT", W * 0.5, H * 0.262, 170 * U, YEL, W * 0.90)
    size = 175 * U; font(ctx, size); tw = ctx.text_extents("HIS RED SUIT").width
    poster_text(ctx, "HIS RED SUIT", W * 0.5 - 70 * U, H * 0.338, size, RED, W * 0.78)
    draw_emoji(ctx, "santa", W * 0.5 - 70 * U + min(tw, W * 0.78) / 2 + 95 * U, H * 0.340, 150 * U)
    sz_ = 60 * U; lab = "SO WHO DID?"; font(ctx, sz_); tw_ = ctx.text_extents(lab).width; ew_ = 1.55 * sz_
    w_ = tw_ + ew_ + 70 * U; h_ = 1.75 * sz_; x_, y_ = W * 0.5, H * 0.835
    rrect(ctx, x_ - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0, 0, 0), 0.35); ctx.set_line_width(10 * U); ctx.stroke_preserve(); rgba(ctx, WHITE, 0.97); ctx.fill()
    text(ctx, lab, x_ - ew_ / 2, y_, sz_, DARK, 1.0)
    draw_emoji(ctx, "eyes", x_ + tw_ / 2 - ew_ / 2 + 1.05 * sz_, y_, 1.05 * sz_)

# ---------------------------------------------------------------- bruitages (originaux, générés : build/rw/sfx/*.wav)
SFX_EXTRA = []
MUSIC_DUCK = []
def _f(name, t_, vol): SFX_EXTRA.append({"type": "file", "file": f"rw/sfx/{name}.wav", "t": max(0.0, t_), "vol": vol})
def _s(kind, t_, vol=1.0, **kw): SFX_EXTRA.append({"type": kind, "t": max(0.0, t_), "vol": vol, **kw})
_f("stamp", 0.50, 0.65)
for i_ in (3, 6, 12, 18, 20, 22, 25, 27, 31, 35, 38, 43, 47, 54, 57, 62, 66, 71, 76, 78): _s("whoosh", A(i_) - 0.08, 0.28)
for j_ in range(4): _s("tick", A(6) + 0.25 + 0.14 * j_, 0.40)
_s("ding", A(15), 0.40)
_s("shimmer", A(17), 0.30)
_s("hit", A(21), 0.35)
_f("coins", A(24) + 0.45, 0.60)
_s("shimmer", A(26), 0.40)
_s("shimmer", A(35) + 0.30, 0.50)
_s("ding", A(36), 0.40)
_f("page", A(38), 0.60)
_s("tick", A(40) + 0.40, 0.40)
_f("sleigh", A(43), 0.55)
for j_ in range(8): _s("tick", A(45) - 0.15 + 0.09 * j_, 0.30)
_f("brush", A(50), 0.55); _f("brush", A(53) - 0.05, 0.60)
_s("ding", A(53) + 0.10, 0.35)
_s("tick", A(59) + 0.40, 0.40)
_f("famous", A(65) - 0.10, 0.55)
_f("stamp", A(69), 0.65)
_s("ding", A(75), 0.40)
_s("hit", A(77), 0.35)
_s("shimmer", A(78) + 0.10, 0.35)
_f("stamp", A(85) + 0.35 + 0.50, 0.45)
