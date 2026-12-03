exec(open("engine/photo.py", encoding="utf-8").read())   # poster_text, scrim (aucune image extérieure n'est chargée)
# Épisode 060 (Short seul, 9:16, ≈ 32 s) — « Chocolate Is Toxic to Dogs ». Demande de Nazik (2026-12-03) : « Un short pour ce
# soir ? ». Même recette que l'ép. 059 (1 200 vues en 10 h, 86 % ont continué de regarder) : dessins maison, chiot hyper mignon
# aux grands yeux, un plan nouveau ≤ ~2 s, gros titres colorés, un enseignement concret à la fin.
# Demande vérifiée (API YouTube search, 2026-12-03) : Shorts anglais « chocolate dogs » à 37,1 M, 29,4 M, 18,0 M, 17,1 M de vues.
# Faits (Merck Veterinary Manual, « Chocolate Toxicosis in Animals ») : la théobromine (+ un peu de caféine) cause la toxicité ;
# signes légers dès ~20 mg/kg, cardiaques à 40–50 mg/kg, convulsions dès ~60 mg/kg ; demi-vie de la théobromine chez le chien
# ≈ 17,5 h (caféine 4,5 h) ; vomissements, rythme cardiaque rapide, convulsions ; plus le chocolat est noir, plus il en contient
# (blanc ≈ négligeable < lait < noir < chocolat de cuisine/cacao). Calcul : un chocolat noir 65 % ≈ 286 mg de méthylxanthines
# par once → moins d'une once suffit pour des signes légers chez un chien de moins de ~30 lb (ex. 0,63 oz pour 20 lb).
# Molécules : théobromine = 3,7-diméthylxanthine ; caféine = 1,3,7-triméthylxanthine (un groupe méthyle de plus) — schéma simplifié.
# Voix : Jessica via Runway (eleven_v4) ; mots horodatés par whisper.cpp (build/words.json). Musique originale Runway.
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
FUR, FUR_D, EAR, CREAM, LINE = (0.99, 0.73, 0.40), (0.86, 0.52, 0.22), (0.62, 0.34, 0.15), (1.0, 0.95, 0.86), (0.30, 0.16, 0.07)
BLUEL, GRN, REDL = (0.35, 0.70, 1.0), (0.40, 0.92, 0.38), (1.0, 0.30, 0.30)
CH_D, CH_M, CH_W, CH_B = (0.33, 0.16, 0.07), (0.56, 0.33, 0.16), (0.98, 0.91, 0.76), (0.20, 0.09, 0.04)
WRAP = (0.48, 0.16, 0.78)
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

# ---------------------------------------------------------------- décor : salon de Noël
import random as _rnd
_r = _rnd.Random(60)
SNOW = [(_r.random(), _r.uniform(0.05, 0.12), _r.uniform(0.5, 1.3), _r.random()) for _ in range(40)]
ORN = [(_r.uniform(-0.8, 0.8), _r.uniform(0.12, 0.95), _r.choice([RED, GOLD, BLUEL, PINK, (1, 1, 1)])) for _ in range(16)]
LIGHTS = [(_r.uniform(-0.85, 0.85), _r.uniform(0.08, 0.97), _r.random() * 6.28, _r.choice([YEL, PINK, CYAN, (1, 1, 1)])) for _ in range(26)]

def window(ctx, T, x0, y0, ww, wh):
    ctx.save(); rrect(ctx, x0, y0, ww, wh, 14 * U); ctx.clip()
    vgrad(ctx, (0.04, 0.07, 0.24), (0.16, 0.22, 0.50), y0, y0 + wh)
    circle(ctx, x0 + ww * 0.75, y0 + wh * 0.25, ww * 0.09, (1.0, 0.97, 0.85), 1); glow(ctx, x0 + ww * 0.75, y0 + wh * 0.25, ww * 0.25, (1, 1, 0.8), 0.35)
    for (fx, sp, s, ph) in SNOW:
        y = y0 + ((ph + T * sp) % 1) * wh; x = x0 + fx * ww + 8 * U * math.sin(T * 2 + ph * 9)
        circle(ctx, x, y, 5 * U * s, WHITE, 0.9)
    ctx.restore()
    rrect(ctx, x0, y0, ww, wh, 14 * U); ctx.set_line_width(22 * U); rgba(ctx, (0.97, 0.95, 0.92), 1); ctx.stroke()
    ctx.rectangle(x0 + ww / 2 - 7 * U, y0, 14 * U, wh); ctx.rectangle(x0, y0 + wh / 2 - 7 * U, ww, 14 * U); rgba(ctx, (0.97, 0.95, 0.92), 1); ctx.fill()
    rrect(ctx, x0 - 26 * U, y0 + wh, ww + 52 * U, 26 * U, 8 * U); rgba(ctx, (0.97, 0.95, 0.92), 1); ctx.fill()

def xmas_tree(ctx, T, cx, by, h, w):
    rrect(ctx, cx - w * 0.07, by - h * 0.10, w * 0.14, h * 0.12, 6 * U); ctx.set_source_rgb(0.45, 0.25, 0.10); ctx.fill()
    for i, (y1, y2, ww) in enumerate(((0.05, 0.42, 0.55), (0.30, 0.70, 0.78), (0.55, 0.95, 1.0))):
        ctx.new_path(); ctx.move_to(cx, by - h * (1 - y1)); ctx.line_to(cx + w * ww / 2, by - h * (1 - y2)); ctx.line_to(cx - w * ww / 2, by - h * (1 - y2)); ctx.close_path()
        g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0); g.add_color_stop_rgb(0, 0.05, 0.40, 0.18); g.add_color_stop_rgb(0.5, 0.12, 0.66, 0.30); g.add_color_stop_rgb(1, 0.04, 0.32, 0.15)
        ctx.set_source(g); ctx.fill()
    for (fx, fy, c) in ORN:
        x = cx + fx * w * 0.45 * fy; y = by - h * (1 - fy) + h * 0.06
        circle(ctx, x, y, w * 0.035, c, 1); circle(ctx, x - w * 0.010, y - w * 0.012, w * 0.010, WHITE, 0.8)
    for (fx, fy, ph, c) in LIGHTS:
        a = 0.55 + 0.45 * math.sin(T * 4 + ph)
        x = cx + fx * w * 0.47 * fy; y = by - h * (1 - fy) + h * 0.04
        glow(ctx, x, y, w * 0.05, c, 0.45 * a); circle(ctx, x, y, w * 0.012, c, a)
    sx, sy = cx, by - h * 0.98
    glow(ctx, sx, sy, w * 0.25, GOLD, 0.55 + 0.15 * math.sin(T * 3))
    ctx.new_path()
    for k in range(10):
        rr = w * (0.085 if k % 2 == 0 else 0.035); an = -math.pi / 2 + k * math.pi / 5
        ctx.line_to(sx + rr * math.cos(an), sy + rr * math.sin(an))
    ctx.close_path(); rgba(ctx, GOLD, 1); ctx.fill()

def gift(ctx, x, y, w, h, col, rib):
    rrect(ctx, x - w / 2, y - h, w, h, 8 * U); rgba(ctx, col, 1); ctx.fill()
    ctx.rectangle(x - w * 0.08, y - h, w * 0.16, h); rgba(ctx, rib, 1); ctx.fill()
    ctx.rectangle(x - w / 2, y - h * 0.62, w, h * 0.14); ctx.fill()
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, x + sgn * w * 0.14, y - h - h * 0.08, w * 0.15, h * 0.10, sgn * 0.5); rgba(ctx, rib, 1); ctx.fill()

def room(ctx, T, hz=0.56, tree=True, win=True, tint=None):
    """Salon de Noël : mur bleu-violet, fenêtre sous la neige, sapin illuminé, parquet, tapis rouge."""
    vgrad(ctx, (0.26, 0.26, 0.74), (0.44, 0.22, 0.68), 0, H * hz + 2)
    for i in range(15):
        ctx.rectangle(W * i / 14 - W * 0.012, 0, W * 0.024, H * hz); rgba(ctx, WHITE, 0.035); ctx.fill()
    if win: window(ctx, T, W * 0.05, H * 0.235, W * 0.36, H * 0.215)
    vgrad(ctx, (0.84, 0.52, 0.26), (0.56, 0.30, 0.13), H * hz, H)
    for i in range(9):
        y = H * hz + (H * (1 - hz)) * (i / 9) ** 1.35
        ctx.rectangle(0, y, W, 4 * U); rgba(ctx, (0.40, 0.20, 0.08), 0.35); ctx.fill()
    ctx.rectangle(0, H * hz - 6 * U, W, 22 * U); rgba(ctx, (0.97, 0.94, 0.90), 1); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.44, H * (hz + 0.165), W * 0.50, H * 0.090)
    g = cairo.RadialGradient(W * 0.44, H * (hz + 0.165), 10, W * 0.44, H * (hz + 0.165), W * 0.5)
    g.add_color_stop_rgb(0, 0.98, 0.20, 0.28); g.add_color_stop_rgb(1, 0.72, 0.06, 0.16); ctx.set_source(g); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.44, H * (hz + 0.165), W * 0.43, H * 0.072); ctx.set_dash([22 * U, 14 * U]); ctx.set_line_width(8 * U); rgba(ctx, GOLD, 0.9); ctx.stroke(); ctx.set_dash([])
    if tree:
        xmas_tree(ctx, T, W * 0.885, H * (hz + 0.025), H * 0.40, W * 0.42)
        gift(ctx, W * 0.74, H * (hz + 0.040), W * 0.11, W * 0.09, BLUE, WHITE)
        gift(ctx, W * 0.98, H * (hz + 0.045), W * 0.13, W * 0.10, RED, GOLD)
    if tint: ctx.rectangle(0, 0, W, H); rgba(ctx, tint[0], tint[1]); ctx.fill()

def kitchen(ctx, T, hz=0.60):
    """Mur turquoise + étagère haute (pour « hors de portée »)."""
    vgrad(ctx, (0.10, 0.62, 0.70), (0.06, 0.38, 0.55), 0, H * hz + 2)
    for i in range(10):
        for j in range(16):
            ctx.rectangle(W * (i / 9.0) - W * 0.05 + (W * 0.05 if j % 2 else 0), H * j * 0.04, W * 0.105, H * 0.038); rgba(ctx, WHITE, 0.05); ctx.fill()
    vgrad(ctx, (0.84, 0.52, 0.26), (0.56, 0.30, 0.13), H * hz, H)
    for i in range(8):
        y = H * hz + (H * (1 - hz)) * (i / 8) ** 1.35
        ctx.rectangle(0, y, W, 4 * U); rgba(ctx, (0.40, 0.20, 0.08), 0.35); ctx.fill()
    ctx.rectangle(0, H * hz - 6 * U, W, 22 * U); rgba(ctx, (0.97, 0.94, 0.90), 1); ctx.fill()

SHY = 0.385
def shelf(ctx, T, cal=True):
    y = H * SHY
    for x in (0.16, 0.74):
        ctx.new_path(); ctx.move_to(W * x, y); ctx.line_to(W * x, y + H * 0.05); ctx.line_to(W * x + W * 0.05, y); ctx.close_path(); rgba(ctx, (0.35, 0.18, 0.06), 1); ctx.fill()
    ctx.new_path(); ell(ctx, W * 0.45, y + H * 0.030, W * 0.42, H * 0.012); rgba(ctx, (0, 0, 0), 0.20); ctx.fill()
    choc_bar(ctx, W * 0.25, y - W * 0.082, W * 0.30, -0.0, CH_D, 0.42)
    if cal: advent(ctx, W * 0.60, y - H * 0.083, W * 0.30, H * 0.155, T, small=True)
    rrect(ctx, W * 0.05, y, W * 0.80, H * 0.020, 8 * U)
    g = cairo.LinearGradient(0, y, 0, y + H * 0.02); g.add_color_stop_rgb(0, 0.80, 0.50, 0.24); g.add_color_stop_rgb(1, 0.50, 0.27, 0.10); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- objets
def choc_bar(ctx, x, y, w, rot=0.0, col=CH_D, wrap=0.40, label="DARK", sq=(4, 2)):
    """Tablette de chocolat (carrés en relief), emballage violet à feuille dorée sur la droite."""
    h = w * 0.50 * sq[1] / 2
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.new_path(); ell(ctx, w * 0.03, h * 0.56, w * 0.55, h * 0.16); rgba(ctx, (0, 0, 0), 0.28); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, w * 0.03); rgba(ctx, mix(col, (0, 0, 0), 0.30), 1); ctx.fill()
    cols, rows = sq; m = w * 0.022; cw = (w - 2 * m) / cols; chh = (h - 2 * m) / rows
    for i in range(cols):
        for j in range(rows):
            sx, sy = -w / 2 + m + i * cw, -h / 2 + m + j * chh
            rrect(ctx, sx + cw * 0.05, sy + chh * 0.06, cw * 0.90, chh * 0.88, cw * 0.06)
            g = cairo.LinearGradient(sx, sy, sx + cw, sy + chh); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.30)); g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.35))
            ctx.set_source(g); ctx.fill()
            rrect(ctx, sx + cw * 0.20, sy + chh * 0.22, cw * 0.60, chh * 0.56, cw * 0.05); rgba(ctx, col, 1); ctx.fill()
            ctx.new_path(); ctx.move_to(sx + cw * 0.22, sy + chh * 0.70); ctx.line_to(sx + cw * 0.22, sy + chh * 0.24); ctx.line_to(sx + cw * 0.78, sy + chh * 0.24)
            ctx.set_line_width(cw * 0.04); rgba(ctx, mix(col, WHITE, 0.45), 0.7); ctx.stroke()
    if wrap > 0:
        wx = w / 2 - w * wrap
        ctx.new_path(); ctx.move_to(wx - w * 0.05, -h / 2 - h * 0.04)
        n = 7
        for k in range(n + 1):
            ctx.line_to(wx - w * 0.05 + (w * 0.025 if k % 2 else 0), -h / 2 - h * 0.04 + (h * 1.08) * k / n)
        ctx.line_to(w / 2 + w * 0.01, h / 2 + h * 0.04); ctx.line_to(w / 2 + w * 0.01, -h / 2 - h * 0.04); ctx.close_path()
        g = cairo.LinearGradient(wx - w * 0.05, 0, wx + w * 0.03, 0); g.add_color_stop_rgb(0, 0.95, 0.80, 0.35); g.add_color_stop_rgb(0.5, 1.0, 0.95, 0.70); g.add_color_stop_rgb(1, 0.80, 0.60, 0.20)
        ctx.set_source(g); ctx.fill()
        rrect(ctx, wx, -h / 2 - h * 0.05, w / 2 - wx + w * 0.012, h * 1.10, w * 0.02)
        g = cairo.LinearGradient(0, -h / 2, 0, h / 2); g.add_color_stop_rgb(0, *mix(WRAP, WHITE, 0.25)); g.add_color_stop_rgb(1, *mix(WRAP, (0, 0, 0), 0.25))
        ctx.set_source(g); ctx.fill()
        ctx.rectangle(wx, -h * 0.10, w / 2 - wx + w * 0.012, h * 0.04); rgba(ctx, GOLD, 0.9); ctx.fill()
        if label:
            text(ctx, label, (wx + w / 2) / 2, -h * 0.26, h * 0.24, GOLD)
            text(ctx, "70%", (wx + w / 2) / 2, h * 0.20, h * 0.20, WHITE)
    ctx.restore()

def choc_square(ctx, x, y, s, col=CH_D, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rrect(ctx, -s / 2, -s / 2, s, s, s * 0.12)
    g = cairo.LinearGradient(-s / 2, -s / 2, s / 2, s / 2); g.add_color_stop_rgb(0, *mix(col, WHITE, 0.30)); g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.35))
    ctx.set_source(g); ctx.fill()
    rrect(ctx, -s * 0.30, -s * 0.30, s * 0.60, s * 0.60, s * 0.06); rgba(ctx, col, 1); ctx.fill()
    ctx.restore()

def advent(ctx, cx, cy, w, h, T, small=False, open_t=None):
    """Calendrier de l'Avent : boîte rouge, 24 portes numérotées ; quelques portes ouvertes montrent un chocolat."""
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, w * 0.04)
    g = cairo.LinearGradient(0, cy - h / 2, 0, cy + h / 2); g.add_color_stop_rgb(0, 0.92, 0.14, 0.20); g.add_color_stop_rgb(1, 0.62, 0.04, 0.10)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(w * 0.018); rgba(ctx, GOLD, 1); ctx.stroke()
    hb = h * 0.16
    rrect(ctx, cx - w / 2 + w * 0.03, cy - h / 2 + h * 0.025, w * 0.94, hb, w * 0.03); rgba(ctx, (0.06, 0.50, 0.22), 1); ctx.fill()
    text(ctx, "ADVENT", cx, cy - h / 2 + h * 0.025 + hb / 2, hb * 0.62, GOLD)
    nums = [7, 15, 2, 21, 11, 4, 18, 9, 24, 13, 1, 16, 6, 20, 10, 3, 22, 14, 8, 17, 5, 23, 12, 19]
    cols, rows = 4, 6
    gx0, gy0 = cx - w / 2 + w * 0.06, cy - h / 2 + h * 0.215
    cw, chh = w * 0.88 / cols, h * 0.74 / rows
    opened = {2: 0.0, 9: 0.25, 17: 0.5}
    for idx in range(24):
        i, j = idx % cols, idx // cols
        x, y = gx0 + i * cw + cw * 0.06, gy0 + j * chh + chh * 0.07
        dw, dh = cw * 0.88, chh * 0.84
        rrect(ctx, x, y, dw, dh, dw * 0.08); rgba(ctx, (0.30, 0.02, 0.05), 1); ctx.fill()
        ko = 0.0
        if idx in opened:
            ko = 1.0 if open_t is None else pk(T, open_t + opened[idx], 0.35)
            if ko > 0: choc_square(ctx, x + dw / 2, y + dh / 2, min(dw, dh) * 0.62, CH_D)
        fw = dw * (1 - 0.82 * ko)
        rrect(ctx, x, y, fw, dh, dw * 0.08)
        rgba(ctx, mix((0.98, 0.86, 0.55), (0.80, 0.60, 0.30), ko), 1); ctx.fill_preserve(); ctx.set_line_width(max(2 * U, dw * 0.03)); rgba(ctx, (0.55, 0.30, 0.05), 1); ctx.stroke()
        if ko < 0.6: text(ctx, str(nums[idx]), x + fw / 2, y + dh / 2, dh * 0.50 * (1 - ko), (0.70, 0.06, 0.12))
    if not small:
        for k in range(6):
            an = T * 0.8 + k * 1.05
            draw_emoji(ctx, "sparkles", cx + math.cos(an) * w * 0.62, cy + math.sin(an) * h * 0.58, 60 * U, 0.85)

# ---------------------------------------------------------------- le chiot (même personnage que l'ép. 059)
def _blink(T, ph=0.0):
    u = (T + ph) % 3.3
    return math.sin(math.pi * u / 0.18) if u < 0.18 else 0.0

def puppy(ctx, x, y, s, T, tilt=0.0, look=(0.0, 0.0), mood="confused", body=True, wag=None, crumbs=False):
    """Chiot assis, vu de face : (x, y) = centre de la tête, s = demi-largeur de la tête.
    mood : confused | happy | sad (inquiet, coupable) | sick (sourcils tristes, joues vertes, goutte de sueur)."""
    happy = mood == "happy"; sad = mood in ("sad", "sick"); sick = mood == "sick"
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    lw = 0.030 * s
    if body:
        wg = (0.55 * math.sin(T * 14) if happy else (0.05 * math.sin(T * 2) if sad else 0.18 * math.sin(T * 3))) if wag is None else wag
        tx, ty = x + 0.62 * s, y + 1.55 * s
        ctx.save(); ctx.translate(tx, ty); ctx.rotate(-0.5 + wg + (0.9 if sad else 0))
        ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(0.25 * s, -0.10 * s, 0.45 * s, -0.40 * s, 0.42 * s, -0.70 * s)
        ctx.set_line_width(0.22 * s); rgba(ctx, LINE, 1); ctx.stroke_preserve(); ctx.set_line_width(0.16 * s); rgba(ctx, FUR, 1); ctx.stroke()
        circle(ctx, 0.42 * s, -0.70 * s, 0.08 * s, CREAM, 1)
        ctx.restore()
        for sgn in (-1, 1):
            ctx.new_path(); ell(ctx, x + sgn * 0.60 * s, y + 1.62 * s, 0.36 * s, 0.27 * s, sgn * 0.2)
            ctx.set_source_rgb(*FUR_D); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ctx.move_to(x - 0.55 * s, y + 0.55 * s)
        ctx.curve_to(x - 0.95 * s, y + 1.10 * s, x - 0.85 * s, y + 1.80 * s, x - 0.35 * s, y + 1.85 * s)
        ctx.line_to(x + 0.35 * s, y + 1.85 * s)
        ctx.curve_to(x + 0.85 * s, y + 1.80 * s, x + 0.95 * s, y + 1.10 * s, x + 0.55 * s, y + 0.55 * s); ctx.close_path()
        g = cairo.LinearGradient(x - s, 0, x + s, 0); g.add_color_stop_rgb(0, *FUR_D); g.add_color_stop_rgb(0.5, *FUR); g.add_color_stop_rgb(1, *FUR_D)
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
        ctx.new_path(); ell(ctx, x, y + 1.05 * s, 0.36 * s, 0.48 * s); rgba(ctx, CREAM, 1); ctx.fill()
        for sgn in (-1, 1):
            px = x + sgn * 0.27 * s
            rrect(ctx, px - 0.15 * s, y + 1.05 * s, 0.30 * s, 0.75 * s, 0.15 * s); ctx.set_source_rgb(*FUR); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
            ctx.new_path(); ell(ctx, px, y + 1.80 * s, 0.20 * s, 0.12 * s); rgba(ctx, CREAM, 1); ctx.fill_preserve(); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
            for d in (-0.06, 0.06):
                ctx.new_path(); ctx.move_to(px + d * s, y + 1.74 * s); ctx.line_to(px + d * s, y + 1.82 * s); ctx.set_line_width(lw * 0.8); ctx.stroke()
    ctx.save(); ctx.translate(x, y + 0.55 * s); ctx.rotate(tilt); ctx.translate(-x, -(y + 0.55 * s))
    flop = 0.06 * math.sin(T * 4.2)
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(x + sgn * 0.72 * s, y - 0.52 * s); ctx.rotate(sgn * (0.18 + flop + (0.12 if happy else 0) - (0.10 if sad else 0)))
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
    ctx.new_path(); ctx.move_to(x - 0.10 * s, y - 0.80 * s); ctx.curve_to(x - 0.05 * s, y - 0.40 * s, x - 0.24 * s, y - 0.10 * s, x - 0.30 * s, y + 0.15 * s)
    ctx.line_to(x + 0.30 * s, y + 0.15 * s); ctx.curve_to(x + 0.24 * s, y - 0.10 * s, x + 0.05 * s, y - 0.40 * s, x + 0.10 * s, y - 0.80 * s); ctx.close_path()
    rgba(ctx, CREAM, 1); ctx.fill()
    ctx.new_path(); ell(ctx, x, y + 0.36 * s, 0.46 * s, 0.32 * s); rgba(ctx, CREAM, 1); ctx.fill()
    if sick:   # teint verdâtre sur le museau
        ctx.new_path(); ell(ctx, x, y + 0.30 * s, 0.80 * s, 0.45 * s); rgba(ctx, (0.45, 0.85, 0.30), 0.22); ctx.fill()
    for sgn in (-1, 1):
        ctx.new_path(); ell(ctx, x + sgn * 0.62 * s, y + 0.30 * s, 0.14 * s, 0.08 * s)
        rgba(ctx, (0.40, 0.80, 0.25) if sick else (1.0, 0.45, 0.50), 0.60 if sick else 0.45); ctx.fill()
    lx, ly = look; bl = _blink(T, 1.5)     # pas de clignement sur l image 1
    for sgn in (-1, 1):
        ex, ey = x + sgn * 0.40 * s, y - 0.04 * s
        rx, ry = 0.235 * s, 0.275 * s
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
        if sad:   # larme brillante au bord de l'œil (yeux « suppliants »)
            circle(ctx, ex + sgn * 0.02 * s, ey + 0.20 * s, 0.05 * s, (0.75, 0.90, 1.0), 0.85)
        if bl > 0:
            ctx.save(); ctx.new_path(); ell(ctx, ex, ey, rx * 1.12, ry * 1.10); ctx.clip()
            ctx.rectangle(ex - rx * 1.2, ey - ry * 1.2, rx * 2.4, ry * 2.4 * bl); ctx.set_source_rgb(*FUR); ctx.fill()
            ctx.restore()
        if happy: a0, dy_ = 0.0, -0.40
        elif sad: a0, dy_ = -0.30, -0.42
        else: a0, dy_ = (0.35 if sgn < 0 else -0.10), (-0.44 if sgn < 0 else -0.36)
        ctx.save(); ctx.translate(ex, y + dy_ * s); ctx.rotate(-sgn * a0)
        ctx.new_path(); ctx.move_to(-0.11 * s, 0.02 * s); ctx.curve_to(-0.04 * s, -0.04 * s, 0.04 * s, -0.04 * s, 0.11 * s, 0.02 * s)
        ctx.set_line_width(0.045 * s); rgba(ctx, EAR, 1); ctx.stroke(); ctx.restore()
    nx, ny = x, y + 0.22 * s
    ctx.new_path(); ctx.move_to(nx - 0.14 * s, ny - 0.06 * s); ctx.curve_to(nx - 0.14 * s, ny - 0.12 * s, nx + 0.14 * s, ny - 0.12 * s, nx + 0.14 * s, ny - 0.06 * s)
    ctx.curve_to(nx + 0.13 * s, ny + 0.03 * s, nx + 0.04 * s, ny + 0.09 * s, nx, ny + 0.09 * s)
    ctx.curve_to(nx - 0.04 * s, ny + 0.09 * s, nx - 0.13 * s, ny + 0.03 * s, nx - 0.14 * s, ny - 0.06 * s); ctx.close_path()
    rgba(ctx, (0.12, 0.07, 0.06), 1); ctx.fill()
    ctx.new_path(); ell(ctx, nx - 0.05 * s, ny - 0.06 * s, 0.045 * s, 0.022 * s); rgba(ctx, WHITE, 0.7); ctx.fill()
    my = ny + 0.09 * s
    ctx.new_path(); ctx.move_to(nx, my); ctx.line_to(nx, my + 0.06 * s); ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    if happy:
        ctx.new_path(); ctx.move_to(nx - 0.20 * s, my + 0.04 * s); ctx.curve_to(nx - 0.15 * s, my + 0.30 * s, nx + 0.15 * s, my + 0.30 * s, nx + 0.20 * s, my + 0.04 * s)
        ctx.close_path(); rgba(ctx, (0.35, 0.08, 0.10), 1); ctx.fill()
        ctx.new_path(); ell(ctx, nx + 0.01 * s, my + 0.24 * s, 0.10 * s, 0.11 * s); rgba(ctx, (1.0, 0.45, 0.55), 1); ctx.fill()
        ctx.new_path(); ctx.move_to(nx + 0.01 * s, my + 0.16 * s); ctx.line_to(nx + 0.01 * s, my + 0.28 * s); ctx.set_line_width(lw * 0.7); rgba(ctx, (0.85, 0.25, 0.35), 1); ctx.stroke()
    elif sad:   # petite moue triste
        ctx.new_path(); ctx.move_to(nx - 0.16 * s, my + 0.17 * s); ctx.curve_to(nx - 0.08 * s, my + 0.07 * s, nx + 0.08 * s, my + 0.07 * s, nx + 0.16 * s, my + 0.17 * s)
        ctx.set_line_width(lw * 1.2); rgba(ctx, LINE, 1); ctx.stroke()
    else:
        for sgn in (-1, 1):
            ctx.new_path(); ctx.move_to(nx, my + 0.06 * s); ctx.curve_to(nx + sgn * 0.04 * s, my + 0.12 * s, nx + sgn * 0.12 * s, my + 0.12 * s, nx + sgn * 0.15 * s, my + 0.05 * s)
            ctx.set_line_width(lw); rgba(ctx, LINE, 1); ctx.stroke()
    if crumbs:
        for (dx, dy, r) in ((-0.30, 0.42, 0.040), (0.24, 0.46, 0.035), (-0.12, 0.55, 0.030), (0.36, 0.34, 0.028), (0.06, 0.60, 0.026)):
            circle(ctx, x + dx * s, y + dy * s, r * s, CH_D, 1)
    if sick:   # goutte de sueur
        dx_, dy_ = x + 0.80 * s, y - 0.62 * s
        ctx.new_path(); ctx.move_to(dx_, dy_ - 0.14 * s); ctx.curve_to(dx_ + 0.10 * s, dy_, dx_ + 0.08 * s, dy_ + 0.10 * s, dx_, dy_ + 0.10 * s)
        ctx.curve_to(dx_ - 0.08 * s, dy_ + 0.10 * s, dx_ - 0.10 * s, dy_, dx_, dy_ - 0.14 * s); rgba(ctx, (0.55, 0.85, 1.0), 0.95); ctx.fill()
    for i, dx in enumerate((-0.08, 0.0, 0.08)):
        ctx.new_path(); ctx.move_to(x + dx * s, y - 0.80 * s); ctx.curve_to(x + (dx - 0.02) * s, y - 0.95 * s, x + (dx + 0.08) * s, y - 0.98 * s, x + (dx + 0.06) * s, y - 0.88 * s)
        ctx.set_line_width(lw * 1.1); rgba(ctx, FUR_D, 1); ctx.stroke()
    ctx.restore()

def sniff(ctx, x, y, T, a=1.0, sgn=-1):
    """Petits arcs « snif snif » devant la truffe."""
    for i in range(3):
        ph = (T * 2.2 + i / 3) % 1
        r = (30 + 70 * ph) * U
        ctx.new_path(); ctx.arc(x + sgn * 20 * U, y, r, math.pi * (0.75 if sgn < 0 else -0.25), math.pi * (1.25 if sgn < 0 else 0.25))
        ctx.set_line_width(8 * U); rgba(ctx, WHITE, a * (1 - ph)); ctx.stroke()

def hearts(ctx, T, t0, n=8):
    if T < t0: return
    for i in range(n):
        ph = (T - t0) * 0.6 + i / n; ph -= math.floor(ph)
        side = (i * 0.618) % 1; x = W * (0.05 + 0.13 * side if i % 2 else 0.78 + 0.12 * side); y = H * (0.66 - 0.36 * ph)
        draw_emoji(ctx, "heart" if i % 3 else "sparkles", x + 18 * U * math.sin(T * 3 + i), y, (60 + 20 * (i % 3)) * U, min(1, ph * 4) * (1 - ph))

# ---------------------------------------------------------------- molécules (schéma simplifié)
def molecule(ctx, cx, cy, r, T, k=1.0, caffeine=False, hl=0.0):
    """Théobromine (3,7-diméthylxanthine) ; caffeine=True ajoute le méthyle sur N1 (1,3,7-triméthylxanthine)."""
    P = {}
    for n, a in (("C6", -90), ("C5", -30), ("C4", 30), ("N3", 90), ("C2", 150), ("N1", 210)):
        P[n] = (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    pc = (cx + 0.866 * r + 0.688 * r, cy); R5 = 0.851 * r
    for n, a in (("N7", -72), ("C8", 0), ("N9", 72)):
        P[n] = (pc[0] + R5 * math.cos(math.radians(a)), pc[1] + R5 * math.sin(math.radians(a)))
    def out(at, ctr, L=0.82):
        dx, dy = P[at][0] - ctr[0], P[at][1] - ctr[1]; d = math.hypot(dx, dy)
        return (P[at][0] + dx / d * r * L, P[at][1] + dy / d * r * L)
    hc = (cx, cy)
    subs = [("O6", "C6", out("C6", hc), "O", True), ("O2", "C2", out("C2", hc), "O", True),
            ("M3", "N3", out("N3", hc), "M", False), ("M7", "N7", out("N7", pc), "M", False)]
    subs.append(("M1", "N1", out("N1", hc), "M", False) if caffeine else ("H1", "N1", out("N1", hc, 0.62), "H", False))
    bonds = [("C6", "C5"), ("C5", "C4"), ("C4", "N3"), ("N3", "C2"), ("C2", "N1"), ("N1", "C6"), ("C5", "N7"), ("N7", "C8"), ("C8", "N9"), ("N9", "C4")]
    kr, ks = clamp(k / 0.55), clamp((k - 0.45) / 0.55)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def bond(p, q, kk, dbl=False):
        if kk <= 0: return
        qx, qy = lerp(p[0], q[0], ease(kk)), lerp(p[1], q[1], ease(kk))
        if dbl:
            dx, dy = q[0] - p[0], q[1] - p[1]; d = math.hypot(dx, dy); ox, oy = -dy / d * r * 0.07, dx / d * r * 0.07
            for sg in (-1, 1):
                ctx.new_path(); ctx.move_to(p[0] + sg * ox, p[1] + sg * oy); ctx.line_to(qx + sg * ox, qy + sg * oy); ctx.set_line_width(r * 0.06); rgba(ctx, (0.88, 0.90, 1.0), 1); ctx.stroke()
        else:
            ctx.new_path(); ctx.move_to(*p); ctx.line_to(qx, qy); ctx.set_line_width(r * 0.075); rgba(ctx, (0.88, 0.90, 1.0), 1); ctx.stroke()
    for i, (a_, b_) in enumerate(bonds): bond(P[a_], P[b_], clamp(kr * 1.6 - i * 0.06))
    for (nm, at, pos, kind, dbl) in subs: bond(P[at], pos, ks, dbl)
    def atom(pos, kind, kk):
        if kk <= 0: return
        rr = {"C": 0.16, "N": 0.18, "O": 0.19, "M": 0.24, "H": 0.12}[kind] * r * (0.5 + 0.5 * ease(kk))
        col = {"C": (0.55, 0.60, 0.72), "N": BLUE, "O": RED, "M": (0.20, 0.75, 0.40), "H": (0.92, 0.94, 1.0)}[kind]
        glow(ctx, pos[0], pos[1], rr * 2.0, col, 0.35 * kk)
        g = cairo.RadialGradient(pos[0] - rr * 0.35, pos[1] - rr * 0.35, rr * 0.1, pos[0], pos[1], rr)
        g.add_color_stop_rgb(0, *mix(col, WHITE, 0.55)); g.add_color_stop_rgb(1, *col)
        ctx.new_path(); ctx.arc(pos[0], pos[1], rr, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        lab = {"C": "C", "N": "N", "O": "O", "M": "CH₃", "H": "H"}[kind]
        text(ctx, lab, pos[0], pos[1], rr * (0.62 if kind == "M" else 0.95), DARK if kind in ("H", "C") else WHITE, kk)
    for n in P: atom(P[n], n[0], clamp(kr * 1.4))
    for (nm, at, pos, kind, dbl) in subs: atom(pos, kind, ks)
    if caffeine and hl > 0:
        pos = out("N1", hc)
        ctx.new_path(); ctx.arc(pos[0], pos[1], r * 0.42 * (1.3 - 0.3 * ease(hl)), 0, 2 * math.pi); ctx.set_dash([22 * U, 14 * U]); ctx.set_line_width(9 * U); rgba(ctx, GOLD, hl); ctx.stroke(); ctx.set_dash([])

# ---------------------------------------------------------------- jauges, horloge, cœur
def tube(ctx, x, yt, yb, w, level, T, col=PURPLE, danger=None, hot=0.0):
    """Éprouvette « théobromine dans le corps » : niveau 0..1, ligne de danger éventuelle."""
    if hot > 0: glow(ctx, x, (yt + yb) / 2, w * 1.4, RED, 0.45 * hot)
    rrect(ctx, x - w / 2, yt, w, yb - yt, w * 0.22); rgba(ctx, WHITE, 0.14); ctx.fill()
    ctx.save(); rrect(ctx, x - w / 2 + 10 * U, yt + 10 * U, w - 20 * U, yb - yt - 20 * U, w * 0.19); ctx.clip()
    ly = yb - 10 * U - (yb - yt - 20 * U) * clamp(level)
    ctx.new_path(); ctx.move_to(x - w, yb)
    for i in range(21):
        xx = x - w / 2 + w * i / 20; ctx.line_to(xx, ly + 10 * U * math.sin(T * 5 + i * 0.7))
    ctx.line_to(x + w, yb); ctx.close_path()
    c2 = mix(col, RED, 0.6 * hot)
    g = cairo.LinearGradient(0, ly, 0, yb); g.add_color_stop_rgb(0, *mix(c2, WHITE, 0.35)); g.add_color_stop_rgb(1, *mix(c2, (0, 0, 0), 0.25))
    ctx.set_source(g); ctx.fill()
    for i in range(7):
        ph = (T * 0.5 + i / 7) % 1; by = yb - (yb - ly) * ph
        if by > ly: circle(ctx, x - w * 0.3 + w * 0.6 * ((i * 0.37) % 1), by, (6 + 4 * (i % 3)) * U, WHITE, 0.35)
    ctx.restore()
    for i in range(1, 10):
        yy = yb - (yb - yt) * i / 10; ctx.rectangle(x - w / 2 + 14 * U, yy, w * (0.22 if i % 5 else 0.36), 5 * U); rgba(ctx, WHITE, 0.55); ctx.fill()
    rrect(ctx, x - w / 2, yt, w, yb - yt, w * 0.22); ctx.set_line_width(10 * U); rgba(ctx, WHITE, 0.95); ctx.stroke()
    ctx.rectangle(x - w * 0.36, yt + 30 * U, 16 * U, (yb - yt) * 0.6); rgba(ctx, WHITE, 0.25); ctx.fill()
    if danger is not None:
        dy = yb - 10 * U - (yb - yt - 20 * U) * danger
        ctx.new_path(); ctx.move_to(x - w * 0.75, dy); ctx.line_to(x + w * 0.75, dy); ctx.set_dash([26 * U, 16 * U]); ctx.set_line_width(10 * U); rgba(ctx, RED, 1); ctx.stroke(); ctx.set_dash([])

def clock(ctx, cx, cy, R, hours, T):
    glow(ctx, cx, cy, R * 1.5, GOLD, 0.35)
    g = cairo.RadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.85, 0.88, 0.96)
    ctx.new_path(); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(R * 0.09); rgba(ctx, GOLD, 1); ctx.stroke()
    for i in range(60):
        an = i * 2 * math.pi / 60; big = i % 5 == 0
        r0 = R * (0.80 if big else 0.86)
        ctx.new_path(); ctx.move_to(cx + math.cos(an) * r0, cy + math.sin(an) * r0); ctx.line_to(cx + math.cos(an) * R * 0.92, cy + math.sin(an) * R * 0.92)
        ctx.set_line_width(R * (0.035 if big else 0.012)); rgba(ctx, DARK, 0.85); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (L, wd, ang, col) in ((0.50, 0.075, hours / 12 * 2 * math.pi, DARK), (0.74, 0.045, hours * 2 * math.pi, RED)):
        a = ang - math.pi / 2
        ctx.new_path(); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(a) * R * L, cy + math.sin(a) * R * L); ctx.set_line_width(R * wd); rgba(ctx, col, 1); ctx.stroke()
    circle(ctx, cx, cy, R * 0.07, GOLD, 1)

def heart_path(ctx, x, y, s):
    ctx.new_path(); ctx.move_to(x, y + s * 0.95)
    ctx.curve_to(x - s * 1.25, y + s * 0.10, x - s * 0.95, y - s * 0.95, x, y - s * 0.38)
    ctx.curve_to(x + s * 0.95, y - s * 0.95, x + s * 1.25, y + s * 0.10, x, y + s * 0.95); ctx.close_path()

def ecg(ctx, y0, T, amp, speed=2.6, a=1.0):
    def f(u):
        ph = u % 1.0
        if 0.40 < ph < 0.44: return -(ph - 0.40) / 0.04 * 0.25
        if 0.44 <= ph < 0.48: return -0.25 + (ph - 0.44) / 0.04 * 1.25
        if 0.48 <= ph < 0.53: return 1.0 - (ph - 0.48) / 0.05 * 1.6
        if 0.53 <= ph < 0.57: return -0.6 + (ph - 0.53) / 0.04 * 0.6
        if 0.70 < ph < 0.82: return -0.18 * math.sin((ph - 0.70) / 0.12 * math.pi)
        return 0.0
    ctx.new_path()
    for i in range(241):
        x = W * i / 240; ctx.line_to(x, y0 - amp * f(x / W * 3.2 - T * speed))
    for (lw, al) in ((34, 0.18), (18, 0.35), (8, 1.0)):
        ctx.set_line_width(lw * U); rgba(ctx, (1.0, 0.95, 0.95), al * a); ctx.stroke_preserve()
    ctx.new_path()

# ---------------------------------------------------------------- plans
_TAG = [False]
def _zoomed(fn, z, fx, fy):
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        ctx.save(); ctx.translate(W * fx, H * fy); ctx.scale(zz, zz); ctx.translate(-W * fx, -H * fy)
        fn(ctx, T, lt, k); ctx.restore()
    return d

HX, HY, HS = 0.635, 0.425, 0.265           # chiot de l'image 1
BARX, BARY, BARW = 0.250, 0.655, 0.40     # tablette de l'image 1
def hero(ctx, T, mood="confused", bar=True, bone=False):
    room(ctx, T)
    happy = mood == "happy"
    tilt = (-0.16 + 0.04 * math.sin(T * 1.7)) if not happy else 0.05 * math.sin(T * 6)
    look = (-0.85, 0.80) if not happy else (-0.2, 0.2)
    bob = 6 * U * math.sin(T * 9) if happy else 10 * U * math.sin(T * 5.5)
    puppy(ctx, W * HX, H * HY + bob, W * HS, T, tilt, look, mood)
    if bar:
        choc_bar(ctx, W * BARX, H * BARY, W * BARW, -0.14, CH_D, 0.40)
        sniff(ctx, W * 0.44, H * 0.540, T, 1.0)
    if bone:
        ctx.save(); ctx.translate(W * 0.25, H * 0.665); ctx.rotate(-0.3 + 0.1 * math.sin(T * 3)); draw_emoji(ctx, "bone", 0, 0, 230 * U); ctx.restore()

def sh_hero(ctx, T, lt, k): hero(ctx, T)
def sh_barclose(ctx, T, lt, k):
    room(ctx, T, 0.30, tree=False, win=False)
    choc_bar(ctx, W * 0.46, H * 0.56, W * 0.86, -0.10, CH_D, 0.36)
    puppy(ctx, W * 0.82, H * 0.30, W * 0.30, T, -0.35, (-0.9, 0.9), "confused", body=False)
    sniff(ctx, W * 0.62, H * 0.38, T, 1.0)
    kk = pk(T, WT("ounce") + 0.6, 0.3)
    if kk > 0:   # pastille « < 1 oz » sur la tablette
        ctx.save(); sc_ = 0.6 + 0.4 * ease(kk) + 0.15 * math.sin(math.pi * kk)
        ctx.translate(W * 0.30, H * 0.43); ctx.scale(sc_, sc_)
        circle(ctx, 0, 0, 125 * U, GOLD, 1); text(ctx, "<1 oz", 0, -18 * U, 66 * U, DARK); text(ctx, "(28 g)", 0, 50 * U, 40 * U, DARK)
        ctx.restore()
def sh_sick(ctx, T, lt, k):
    room(ctx, T, tint=((0.3, 0.6, 0.1), 0.10))
    sway = 0.10 * math.sin(T * 2.4)
    puppy(ctx, W * 0.50, H * 0.42, W * 0.30, T, sway, (0.0, 0.3), "sick")
    ctx.save(); ctx.translate(W * 0.17, H * 0.70); ctx.rotate(0.4); choc_bar(ctx, 0, 0, W * 0.24, 0, CH_D, 0.0, sq=(2, 2)); ctx.restore()
    draw_emoji(ctx, "sick", W * 0.84, H * 0.29 + 10 * U * math.sin(T * 3), 190 * U, pk(T, T - lt + 0.15, 0.25))
def sh_inside(ctx, T, lt, k):
    vgrad(ctx, (0.85, 0.42, 0.12), (0.30, 0.08, 0.04))
    glow(ctx, W * 0.46, H * 0.50, W * 0.7, YEL, 0.40)
    sp = 0.04 * W * ease(clamp((lt - 0.2) / 0.5))      # la tablette se casse en deux
    ctx.save(); ctx.translate(-sp, 0); choc_bar(ctx, W * 0.44, H * 0.52, W * 0.90, -0.06, CH_D, 0.0); ctx.restore()
    ctx.save(); ctx.rectangle(W * 0.46, 0, W, H); ctx.clip(); ctx.translate(sp, 0); choc_bar(ctx, W * 0.44, H * 0.52, W * 0.90, -0.06, CH_D, 0.0); ctx.restore()
    for i in range(14):   # « molécules » qui s'échappent de la cassure
        ph = (lt * 0.7 + i / 14) % 1
        x = W * 0.46 + (i % 5 - 2) * 40 * U + 60 * U * math.sin(i * 2.1 + lt * 2)
        y = H * 0.50 - H * 0.32 * ph
        a = clamp((lt - 0.3) * 3) * (1 - ph)
        glow(ctx, x, y, 80 * U, PURPLE, 0.6 * a); circle(ctx, x, y, 26 * U, (0.85, 0.65, 1.0), a); circle(ctx, x + 34 * U, y - 16 * U, 16 * U, BLUEL, a); circle(ctx, x - 30 * U, y + 14 * U, 14 * U, RED, a)
def sh_mol(ctx, T, lt, k):
    vgrad(ctx, (0.16, 0.05, 0.30), (0.02, 0.02, 0.10))
    glow(ctx, W * 0.46, H * 0.47, W * 0.6, PURPLE, 0.35)
    ctx.save(); ctx.translate(W * 0.46, H * 0.45); ctx.rotate(0.05 * math.sin(T * 1.3)); ctx.translate(-W * 0.46, -H * 0.45)
    molecule(ctx, W * 0.37, H * 0.45, W * 0.18, T, clamp(lt / 0.75))
    ctx.restore()
    draw_emoji(ctx, "choco", W * 0.84, H * 0.60, 130 * U, pk(T, T - lt + 0.3))
    _TAG[0] = "Simplified diagram"
def sh_cousin(ctx, T, lt, k):
    vgrad(ctx, (0.05, 0.20, 0.34), (0.02, 0.04, 0.12))
    for (cx, caf, emj, lab, col) in ((0.24, False, "choco", "THEOBROMINE", (0.85, 0.65, 1.0)), (0.70, True, "coffee", "CAFFEINE", GOLD)):
        glow(ctx, W * cx, H * 0.47, W * 0.30, col, 0.25)
        molecule(ctx, W * (cx - 0.069), H * 0.47, W * 0.090, T, 1.0, caf, pk(T, T - lt + 0.55, 0.3))
        draw_emoji(ctx, emj, W * cx, H * 0.330, 120 * U)
        pill(ctx, lab, W * cx, H * 0.615, col, 38)
    text(ctx, "≈", W * 0.428, H * 0.47, 130 * U, WHITE)
    _TAG[0] = "Simplified diagram"
def sh_you(ctx, T, lt, k):
    vgrad(ctx, (0.10, 0.45, 0.80), (0.04, 0.12, 0.40))
    lv = lerp(0.85, 0.10, ease(clamp((lt - 0.30) / 0.9)))
    tube(ctx, W * 0.46, H * 0.29, H * 0.66, W * 0.30, lv, T)
    pill(ctx, "THEOBROMINE IN YOU", W * 0.46, H * 0.255, WHITE, 38)
    for i in range(4):
        an = T * 2 + i * 1.57
        draw_emoji(ctx, "zap", W * 0.46 + math.cos(an) * W * 0.30, H * 0.47 + math.sin(an) * H * 0.12, 90 * U, clamp((lt - 0.4) * 3))
    _TAG[0] = "Simplified illustration"
def _dogtube(ctx, T, lv, danger=None, hot=0.0, pup_mood="confused", lab=True):
    vgrad(ctx, (0.55, 0.25, 0.78), (0.14, 0.05, 0.35))
    puppy(ctx, W * 0.24, H * 0.47, W * 0.17, T, 0.15 * math.sin(T * 1.5), (0.8, -0.2), pup_mood)
    tube(ctx, W * 0.64, H * 0.29, H * 0.66, W * 0.28, lv, T, danger=danger, hot=hot)
    if lab: pill(ctx, "THEOBROMINE IN DOG", W * 0.54, H * 0.255, YEL, 38)
    _TAG[0] = "Simplified illustration"
def sh_dogtube(ctx, T, lt, k):
    _dogtube(ctx, T, 0.85 - 0.02 * ease(clamp(lt)))
    draw_emoji(ctx, "hourglass", W * 0.86, H * 0.36, 120 * U, pk(T, T - lt + 0.3) * (0.8 + 0.2 * math.sin(T * 6)))
def sh_clock(ctx, T, lt, k):
    vgrad(ctx, (0.06, 0.14, 0.48), (0.02, 0.03, 0.14))
    hrs = 17 * ease(clamp(lt / 1.0))
    clock(ctx, W * 0.46, H * 0.465, W * 0.34, hrs, T)
    bx, by = W * 0.46 + W * 0.34 * 0.78, H * 0.465 - W * 0.34 * 0.78
    circle(ctx, bx, by, 120 * U, (0, 0, 0), 0.30); circle(ctx, bx, by, 112 * U, GOLD, 1)
    text(ctx, f"{int(round(hrs))} h", bx, by, 84 * U, DARK)
def sh_half(ctx, T, lt, k):
    lv = lerp(0.85, 0.425, ease(clamp((lt - 0.1) / 0.6)))
    _dogtube(ctx, T, lv)
    kk = pk(T, T - lt + 0.6, 0.3)
    if kk > 0:
        yy = H * 0.66 - 10 * U - (H * 0.37 - 20 * U) * 0.425
        ctx.new_path(); ctx.move_to(W * 0.46, yy); ctx.line_to(W * 0.84, yy); ctx.set_dash([24 * U, 14 * U]); ctx.set_line_width(9 * U); rgba(ctx, GOLD, kk); ctx.stroke(); ctx.set_dash([])
        ctx.save(); sc_ = 0.6 + 0.4 * ease(kk) + 0.15 * math.sin(math.pi * kk); ctx.translate(W * 0.86, yy); ctx.scale(sc_, sc_)
        circle(ctx, 0, 0, 95 * U, GOLD, 1); text(ctx, "½", 0, 0, 120 * U, DARK); ctx.restore()
def sh_builds(ctx, T, lt, k):
    drops = [0.15, 0.55, 0.95]
    lv = 0.42 + sum(0.18 * ease(clamp((lt - d - 0.35) / 0.25)) for d in drops)
    hot = clamp((lv - 0.75) / 0.08)
    _dogtube(ctx, T, lv, danger=0.75, hot=hot, pup_mood="sad" if hot > 0.5 else "confused", lab=False)
    for d in drops:   # carrés de chocolat qui tombent dans l'éprouvette
        u = (lt - d) / 0.40
        if 0 <= u <= 1: choc_square(ctx, W * 0.64, H * (0.22 + 0.22 * u * u), W * 0.09, CH_D, u * 3)
    pill(ctx, "DANGER", W * 0.86, H * 0.66 - 10 * U - (H * 0.37 - 20 * U) * 0.75 - 50 * U, RED, 34, 1.0, WHITE)
    if hot > 0: draw_emoji(ctx, "warn", W * 0.88, H * 0.52, 110 * U * (1 + 0.1 * math.sin(T * 12)), hot)
def sh_vomit(ctx, T, lt, k):
    room(ctx, T, tint=((0.3, 0.6, 0.1), 0.14))
    puppy(ctx, W * 0.48, H * 0.40, W * 0.33, T, 0.12 * math.sin(T * 3.0), (0.0, 0.4), "sick")
    for i in range(3):   # ondes de nausée
        ph = (T * 1.5 + i / 3) % 1
        ctx.new_path(); ctx.arc(W * 0.48, H * 0.47, W * (0.40 + 0.12 * ph), math.pi * 1.10, math.pi * 1.90); ctx.set_line_width(10 * U); rgba(ctx, (0.55, 0.95, 0.35), 0.6 * (1 - ph)); ctx.stroke()
def sh_heart(ctx, T, lt, k):
    vgrad(ctx, (0.85, 0.10, 0.35), (0.30, 0.02, 0.15))
    beat = math.exp(-((T * 3.2) % 1) * 6)       # ≈ 190 battements par minute
    s = W * 0.27 * (1 + 0.14 * beat)
    glow(ctx, W * 0.46, H * 0.42, s * 2.2, (1.0, 0.3, 0.5), 0.45 + 0.3 * beat)
    heart_path(ctx, W * 0.46, H * 0.42, s)
    g = cairo.RadialGradient(W * 0.40, H * 0.36, s * 0.1, W * 0.46, H * 0.42, s * 1.3); g.add_color_stop_rgb(0, 1.0, 0.55, 0.60); g.add_color_stop_rgb(1, 0.80, 0.02, 0.12)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(12 * U); rgba(ctx, WHITE, 0.9); ctx.stroke()
    ctx.new_path(); ell(ctx, W * 0.40, H * 0.36, s * 0.22, s * 0.12, -0.6); rgba(ctx, WHITE, 0.6); ctx.fill()
    ecg(ctx, H * 0.635, T, H * 0.06, 3.4)
def sh_seizure(ctx, T, lt, k):
    room(ctx, T, tint=((0.9, 0.05, 0.1), 0.18 + 0.10 * math.sin(T * 12)))
    jx, jy = 14 * U * math.sin(T * 47), 10 * U * math.sin(T * 61)
    puppy(ctx, W * 0.48 + jx, H * 0.41 + jy, W * 0.31, T, 0.10 * math.sin(T * 37), (0.6 * math.sin(T * 23), 0), "sick")
    for i in range(5):
        an = i * 1.256 + 0.3; fl = 1.0 if math.sin(T * 9 + i * 2) > 0 else 0.25
        draw_emoji(ctx, "zap", W * 0.48 + math.cos(an) * W * 0.40, H * 0.40 + math.sin(an) * H * 0.17, 100 * U, fl)
    draw_emoji(ctx, "dizzy", W * 0.48 + jx, H * 0.27, 120 * U)
LINEUP = (("WHITE", CH_W, 0.05), ("MILK", CH_M, 0.30), ("DARK", CH_D, 0.65), ("BAKING", CH_B, 1.0))
def lineup(ctx, T, lt, warn=True):
    vgrad(ctx, (0.32, 0.12, 0.42), (0.06, 0.02, 0.12))
    for i, (lab, col, dz) in enumerate(LINEUP):
        x = W * (0.12 + 0.23 * i)
        kk = pk(T, T - lt + 0.10 + 0.18 * i, 0.3)
        if kk <= 0: continue
        ctx.save(); ctx.translate(x, H * 0.33); sc_ = 0.6 + 0.4 * ease(kk); ctx.scale(sc_, sc_)
        choc_bar(ctx, 0, 0, W * 0.21, -math.pi / 2, col, 0.0, sq=(4, 2))
        ctx.restore()
        pill(ctx, lab, x, H * 0.435, WHITE, 34, kk)
        yb, yt = H * 0.655, H * 0.475; bw = W * 0.10
        rrect(ctx, x - bw / 2, yt, bw, yb - yt, bw * 0.3); rgba(ctx, WHITE, 0.15 * kk); ctx.fill()
        f = dz * ease(clamp((lt - 0.45 - 0.18 * i) / 0.5))
        if f > 0:
            dc = mix(mix(GRN, YEL, clamp(dz * 2)), RED, clamp(dz * 2 - 1))
            glow(ctx, x, yb - (yb - yt) * f, bw * 1.2, dc, 0.45 * f)
            rrect(ctx, x - bw / 2, yb - (yb - yt) * f, bw, (yb - yt) * f, bw * 0.3); rgba(ctx, dc, 1); ctx.fill()
        rrect(ctx, x - bw / 2, yt, bw, yb - yt, bw * 0.3); ctx.set_line_width(6 * U); rgba(ctx, WHITE, 0.7 * kk); ctx.stroke()
    if warn and lt > 1.1: draw_emoji(ctx, "warn", W * 0.81, H * 0.24, 110 * U * (1 + 0.1 * math.sin(T * 10)), clamp((lt - 1.1) * 4))
def sh_lineup(ctx, T, lt, k): lineup(ctx, T, lt)
def sh_lineup2(ctx, T, lt, k): lineup(ctx, T, lt + 3.0, warn=False)
def sh_shelf(ctx, T, lt, k):
    kitchen(ctx, T); shelf(ctx, T, cal=False)
    puppy(ctx, W * 0.40, H * 0.545, W * 0.17, T, 0.20 * math.sin(T * 2.0), (0.2, -1.0), "confused")
    for i in range(3):   # flèches qui montent vers l'étagère
        ph = (T * 1.2 + i / 3) % 1
        draw_emoji(ctx, "up", W * 0.80, H * (0.53 - 0.10 * ph), 90 * U, (1 - ph) * clamp(lt * 4))
def sh_advent(ctx, T, lt, k):
    vgrad(ctx, (0.08, 0.45, 0.22), (0.02, 0.15, 0.08))
    glow(ctx, W * 0.46, H * 0.45, W * 0.6, GOLD, 0.30)
    advent(ctx, W * 0.46, H * 0.455, W * 0.74, H * 0.38, T, open_t=T - lt + 0.2)
def sh_reach(ctx, T, lt, k):
    kitchen(ctx, T); shelf(ctx, T, cal=True)
    puppy(ctx, W * 0.42, H * 0.545, W * 0.17, T, 0.05 * math.sin(T * 6), (0, 0), "happy")
    ctx.save(); ctx.translate(W * 0.20, H * 0.705); ctx.rotate(-0.3); draw_emoji(ctx, "bone", 0, 0, 150 * U); ctx.restore()
    draw_emoji(ctx, "check", W * 0.84, H * 0.30, 120 * U, pk(T, T - lt + 0.2))
def sh_ate(ctx, T, lt, k):
    room(ctx, T)
    puppy(ctx, W * 0.52, H * 0.41, W * 0.30, T, -0.08, (-0.3, 0.6), "sad", crumbs=True)
    for (x, y, r) in ((0.16, 0.73, 0.4), (0.30, 0.76, -0.6)):   # emballage déchiré + miettes au sol
        ctx.save(); ctx.translate(W * x, H * y); ctx.rotate(r); choc_bar(ctx, 0, 0, W * 0.16, 0, CH_D, 0.0, sq=(1, 1)); ctx.restore()
    ctx.save(); ctx.translate(W * 0.20, H * 0.665); ctx.rotate(0.25)
    rrect(ctx, -W * 0.09, -W * 0.05, W * 0.18, W * 0.10, 10 * U); rgba(ctx, WRAP, 1); ctx.fill()
    ctx.rectangle(-W * 0.09, -W * 0.01, W * 0.18, W * 0.02); rgba(ctx, GOLD, 1); ctx.fill(); ctx.restore()
def sh_final(ctx, T, lt, k):
    hero(ctx, T, "happy", bar=False, bone=True)
    hearts(ctx, T, T - lt + 0.1)

SHOTS = [
    (0.0,                       _zoomed(sh_hero, (1.0, 1.04), 0.5, 0.5)),         # image 1 : le chiot renifle une tablette
    (WT("dark") - 0.05,         _zoomed(sh_barclose, (1.0, 1.06), 0.4, 0.55)),    # gros plan : moins d'une once
    (WT("can") - 0.05,          _zoomed(sh_sick, (1.0, 1.05), 0.5, 0.45)),        # chiot malade
    (WT("chocolate", 1) - 0.02, _zoomed(sh_inside, (1.0, 1.08), 0.46, 0.5)),      # dans le chocolat…
    (WT("theobromine") - 0.05,  _zoomed(sh_mol, (1.0, 1.06), 0.46, 0.47)),        # la théobromine
    (WT("cousin") - 0.12,       _zoomed(sh_cousin, (1.0, 1.04), 0.46, 0.47)),     # cousine de la caféine
    (WT("you") - 0.05,          sh_you),                                          # nous : éliminée vite
    (WT("a", 1) - 0.05,         sh_dogtube),                                      # le chien : lentement
    (WT("17") - 0.08,           _zoomed(sh_clock, (1.0, 1.05), 0.46, 0.47)),      # 17 heures
    (WT("get") - 0.05,          sh_half),                                         # … pour la moitié
    (WT("so", 0) - 0.05,        sh_builds),                                       # ça s'accumule
    (WT("vomiting") - 0.05,     _zoomed(sh_vomit, (1.0, 1.06), 0.48, 0.45)),      # vomissements
    (WT("erasing") - 0.05,      sh_heart),                                        # cœur qui s'emballe (« a racing » → whisper « erasing »)
    (WT("even", 0) - 0.05,      sh_seizure),                                      # convulsions
    (WT("and") - 0.05,          sh_lineup),                                       # blanc < lait < noir < cuisine
    (WT("more") - 0.25,         _zoomed(sh_lineup2, (1.30, 1.38), 0.80, 0.40)),   # gros plan noir / cuisine
    (WT("so", 1) - 0.05,        sh_shelf),                                        # en hauteur
    (WT("even", 1) - 0.05,      _zoomed(sh_advent, (1.0, 1.06), 0.46, 0.45)),     # calendriers de l'Avent
    (WT("out") - 0.05,          sh_reach),                                        # hors de portée
    (WT("if") - 0.05,           _zoomed(sh_ate, (1.0, 1.06), 0.5, 0.45)),         # il en a mangé ?
    (WT("call") - 0.05,         _zoomed(sh_final, (1.06, 1.0), 0.5, 0.45)),       # retour à l'image 1, chiot heureux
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
    title(ctx, "STOP!", Y1, 200, REDL, show(-1, WT("dark") - 0.05), "choco")
    title(ctx, "UNDER 1 OZ", Y1, 175, GOLD, show(WT("dark") - 0.05, WT("can") - 0.05), "scream")
    title(ctx, "SICK PUPPY", Y1, 170, GRN, show(WT("can") - 0.05, WT("chocolate", 1) - 0.02), "sick")
    title(ctx, "WHAT'S INSIDE?", Y1, 150, WHITE, show(WT("chocolate", 1) - 0.02, WT("theobromine") - 0.05))
    title(ctx, "THEOBROMINE", Y1, 150, GOLD, show(WT("theobromine") - 0.05, WT("cousin") - 0.12))
    title(ctx, "CAFFEINE'S COUSIN", Y1, 140, CYAN, show(WT("cousin") - 0.12, WT("you") - 0.05), "coffee")
    title(ctx, "YOU: FAST", Y1, 180, WHITE, show(WT("you") - 0.05, WT("a", 1) - 0.05), "zap")
    title(ctx, "YOUR DOG", Y1, 180, YEL, show(WT("a", 1) - 0.05, WT("17") - 0.08), "dog")
    title(ctx, "17 HOURS", Y1, 195, GOLD, show(WT("17") - 0.08, WT("so", 0) - 0.05), "hourglass")
    title(ctx, "JUST FOR HALF", Y2, 135, WHITE, show(WT("just") - 0.05, WT("so", 0) - 0.05))
    title(ctx, "IT BUILDS UP", Y1, 165, CORAL, show(WT("so", 0) - 0.05, WT("vomiting") - 0.05), "up")
    title(ctx, "VOMITING", Y1, 180, GRN, show(WT("vomiting") - 0.05, WT("erasing") - 0.05), "sick")
    title(ctx, "RACING HEART", Y1, 160, WHITE, show(WT("erasing") - 0.05, WT("even", 0) - 0.05), "heartbeat")
    title(ctx, "EVEN SEIZURES", Y1, 155, YEL, show(WT("even", 0) - 0.05, WT("and") - 0.05), "zap")
    title(ctx, "DARKER", Y1, 185, WHITE, show(WT("darker") - 0.15, WT("so", 1) - 0.05), "choco")
    title(ctx, "= MORE DANGER", Y2, 140, REDL, show(WT("more") - 0.10, WT("so", 1) - 0.05), "warn")
    title(ctx, "KEEP IT UP HIGH", Y1, 150, GOLD, show(WT("so", 1) - 0.05, WT("even", 1) - 0.05), "up")
    title(ctx, "EVEN ADVENT", Y1, 160, WHITE, show(WT("even", 1) - 0.05, WT("out") - 0.05))
    title(ctx, "CALENDARS", Y2, 150, GOLD, show(WT("advent") + 0.05, WT("out") - 0.05), "tree")
    title(ctx, "OUT OF REACH", Y1, 165, GRN, show(WT("out") - 0.05, WT("if") - 0.05), "check")
    title(ctx, "ATE SOME?", Y1, 185, REDL, show(WT("if") - 0.05, WT("call") - 0.05), "scream")
    # la leçon, en grand, jusqu'à l'écran de fin
    title(ctx, "NO CHOCOLATE", H * 0.100, 165, WHITE, pk(T, WT("call") - 0.05) * e, "cross")
    title(ctx, "CALL THE VET", H * 0.178, 160, GRN, pk(T, WT("call") + 0.25) * e, "phone")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = False
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    if _TAG[0]: tag(ctx, _TAG[0])
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "why", "slow", "builds", "dark", "lesson")}
SHORT_SCENES = ["hook", "why", "slow", "builds", "dark", "lesson"]

def cover(ctx):
    """Affiche : « CHOCOLATE / TOXIC TO DOGS ⚠️ », le chiot qui renifle une grosse tablette, bandeau « HOW MUCH IS TOO MUCH? ».
    Tout l'essentiel entre 14 % et 86 % de H."""
    T = 0.6
    room(ctx, T)
    puppy(ctx, W * 0.64, H * 0.455, W * 0.255, T, -0.16, (-0.85, 0.80), "confused")
    choc_bar(ctx, W * 0.265, H * 0.675, W * 0.44, -0.14, CH_D, 0.40)
    sniff(ctx, W * 0.45, H * 0.565, 0.15, 1.0)
    B = os.environ.get("COVER_VARIANT") == "B"     # variante B (avis externe du 2026-12-03 : moins de texte, plus de mystère)
    draw_emoji(ctx, "question" if B else "warn", W * 0.15, H * 0.53, 170 * U)
    scrim(ctx, 0.40, 0.65)
    def fit(txt, size, emoji=None, maxw=W * 0.90):
        font(ctx, size * U); tw = ctx.text_extents(txt).width; ew = 0
        if emoji: ew = emo(emoji).get_width() * size * U * 0.92 / emo(emoji).get_height() + 75 * U
        f = min(1.0, maxw / (tw + ew)); return size * f, tw * f, ew * f
    if B:
        sz, tw, _ = fit("HOW MUCH", 230)
        poster_text(ctx, "HOW MUCH", W * 0.5, H * 0.195, sz * U, WHITE)
        sz, tw, ew = fit("IS TOO MUCH?", 185, "choco")
        x0 = W * 0.5 - (tw + ew) / 2
        poster_text(ctx, "IS TOO MUCH?", x0 + tw / 2, H * 0.288, sz * U, (1.0, 0.80, 0.50))
        draw_emoji(ctx, "choco", x0 + tw + ew - (ew - 75 * U * sz / 185) / 2, H * 0.285, sz * U * 0.92)
        return
    sz, tw, _ = fit("CHOCOLATE", 200)
    poster_text(ctx, "CHOCOLATE", W * 0.5, H * 0.190, sz * U, (1.0, 0.80, 0.50))
    sz, tw, ew = fit("TOXIC TO DOGS", 170, "warn")
    x0 = W * 0.5 - (tw + ew) / 2
    poster_text(ctx, "TOXIC TO DOGS", x0 + tw / 2, H * 0.280, sz * U, REDL)
    draw_emoji(ctx, "warn", x0 + tw + ew - (ew - 75 * U * sz / 170) / 2, H * 0.277, sz * U * 0.92)
    txt = "HOW MUCH IS TOO MUCH?"; fs = 72 * U; font(ctx, fs)
    if ctx.text_extents(txt).width > W * 0.80: fs *= W * 0.80 / ctx.text_extents(txt).width; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 80 * U; h_ = fs * 1.9; y_ = H * 0.805
    glow(ctx, W * 0.5, y_, w_ * 0.6, GOLD, 0.35)
    rrect(ctx, W * 0.5 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, GOLD, 0.97); ctx.fill()
    text(ctx, txt, W * 0.5, y_, fs, DARK)
