"""Factora - moteur de rendu vidéo (illustrations vectorielles + sous-titres).
Usage: python3 engine/render.py long|short EPISODE_DIR [t1,t2,...]   (t = captures d'écran de contrôle)
L'épisode fournit scenes.py (fonctions de dessin + dict SCENES + SHORT_SCENES) et build/voice.wav + build/timeline.json (via tts.py).
"""
import sys, json, math, random, subprocess
import cairo
import numpy as np
import soundfile as sf

import os
MODE, EP = sys.argv[1], sys.argv[2].rstrip('/')
WD = EP + '/build'
os.makedirs(WD, exist_ok=True)
FPS = 30
W, H = {"long": (1920, 1080), "short": (1440, 2560), "thumb": (1280, 720)}[MODE]
U = min(W, H) / 1080.0          # unité d'échelle
CX, CY = W / 2, H / 2
VERT = H > W

# ---------- palette ----------
NAVY = (0.035, 0.05, 0.12)
NAVY2 = (0.08, 0.11, 0.24)
GOLD = (1.0, 0.78, 0.18)
MOON = (0.95, 0.93, 0.85)
SEA = (0.13, 0.45, 0.78)
SEA_D = (0.05, 0.22, 0.45)
EARTH_G = (0.25, 0.62, 0.38)
WHITE = (1, 1, 1)
CORAL = (1.0, 0.36, 0.38)
CYAN = (0.20, 0.85, 1.0)
GREEN = (0.30, 0.95, 0.55)
PINK = (1.0, 0.42, 0.75)
PURPLE = (0.66, 0.45, 1.0)

random.seed(7)
STARS = [(random.random(), random.random(), random.uniform(0.6, 2.4), random.random() * 6.28) for _ in range(260)]

# ---------- helpers ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def prog(t, a, b): return ease((t - a) / (b - a)) if b > a else 1.0
def mix(c1, c2, k): return tuple(c1[i] + (c2[i] - c1[i]) * k for i in range(3))

def rgba(ctx, c, a=1.0): ctx.set_source_rgba(c[0], c[1], c[2], a)

def vgrad(ctx, top, bot, y0=0, y1=None):
    g = cairo.LinearGradient(0, y0, 0, y1 if y1 is not None else H)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g); ctx.rectangle(0, y0, W, (y1 or H) - y0); ctx.fill()

def circle(ctx, x, y, r, c, a=1.0):
    ctx.arc(x, y, r, 0, 2 * math.pi); rgba(ctx, c, a); ctx.fill()

def glow(ctx, x, y, r, c, a=0.5):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def font(ctx, size, bold=True):
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def text(ctx, s, x, y, size, c=WHITE, a=1.0, bold=True, align="c"):
    font(ctx, size, bold)
    e = ctx.text_extents(s)
    dx = {"c": -e.width / 2 - e.x_bearing, "l": -e.x_bearing, "r": -e.width - e.x_bearing}[align]
    ctx.move_to(x + dx, y + size * 0.35); rgba(ctx, c, a); ctx.show_text(s)
    return e.width

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def stars(ctx, t, a=1.0):
    for sx, sy, sr, ph in STARS:
        tw = 0.55 + 0.45 * math.sin(t * 1.7 + ph)
        circle(ctx, sx * W, sy * H, sr * U, WHITE, a * tw)

def moon(ctx, x, y, r, a=1.0):
    glow(ctx, x, y, r * 3.2, MOON, 0.28 * a)
    circle(ctx, x, y, r, MOON, a)
    for (dx, dy, rr) in [(-0.3, -0.2, 0.18), (0.25, 0.1, 0.12), (-0.05, 0.35, 0.1), (0.35, -0.3, 0.07)]:
        circle(ctx, x + dx * r, y + dy * r, rr * r, (0.82, 0.80, 0.72), a)

def earth(ctx, x, y, r, a=1.0):
    glow(ctx, x, y, r * 1.35, (0.4, 0.7, 1.0), 0.35 * a)
    circle(ctx, x, y, r, SEA, a)
    ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
    for (dx, dy, rx, ry) in [(-0.35, -0.3, 0.38, 0.25), (0.3, 0.25, 0.3, 0.4), (-0.2, 0.5, 0.22, 0.15), (0.45, -0.45, 0.2, 0.15)]:
        ctx.save(); ctx.translate(x + dx * r, y + dy * r); ctx.scale(rx * r, ry * r)
        ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); rgba(ctx, EARTH_G, a); ctx.fill()
    ctx.restore()

def sun(ctx, x, y, r, t, a=1.0):
    glow(ctx, x, y, r * 3, GOLD, 0.45 * a)
    for i in range(16):
        ang = i / 16 * 2 * math.pi + t * 0.2
        ctx.move_to(x + math.cos(ang) * r * 1.15, y + math.sin(ang) * r * 1.15)
        ctx.line_to(x + math.cos(ang) * r * 1.45, y + math.sin(ang) * r * 1.45)
    rgba(ctx, GOLD, a); ctx.set_line_width(6 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    circle(ctx, x, y, r, (1.0, 0.86, 0.45), a)

def chip(ctx, label, t, a=1.0):
    k = prog(t, 0.2, 0.8) * a
    font(ctx, 30 * U); w = ctx.text_extents(label).width + 50 * U
    x, y = (60 * U, 60 * U) if not VERT else (CX - w / 2, 150 * U)
    rrect(ctx, x, y, w, 60 * U, 30 * U); rgba(ctx, GOLD, 0.95 * k); ctx.fill()
    text(ctx, label, x + w / 2, y + 30 * U, 30 * U, NAVY, k)

_OWL = []
def mascot(ctx, cx, cy, size, a=1.0, t=0.0):
    """Mascotte Factora (chouette constellation, logo de la chaîne depuis le 2026-11-10) : engine/assets/owl.png."""
    if a <= 0 or size < 2: return   # taille quasi nulle (1re image de l'écran de fin) : cairo échoue (« out of memory »), ép. 086
    if not _OWL:
        try: _OWL.append(cairo.ImageSurface.create_from_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "owl.png")))
        except Exception: _OWL.append(None)
    img = _OWL[0]
    if img is None: return
    glow(ctx, cx, cy, size * 0.95, PURPLE, 0.40 * a)
    glow(ctx, cx, cy - size * 0.05, size * 0.45, GREEN, 0.18 * a * (0.6 + 0.4 * math.sin(t * 4)))
    k = size / max(img.get_width(), img.get_height())
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    ctx.set_source_surface(img, -img.get_width() / 2, -img.get_height() / 2); ctx.paint_with_alpha(a)
    ctx.restore()

_EMO = {}
def _emoji(name):
    if name not in _EMO:
        try: _EMO[name] = cairo.ImageSurface.create_from_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", name))
        except Exception: _EMO[name] = None
    return _EMO[name]

def _arrow(ctx, x0, y0, x1, y1, bend, w, col, a):
    """Flèche épaisse et courbe (contour sombre) de (x0, y0) vers (x1, y1)."""
    if a <= 0: return
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; dx, dy = x1 - x0, y1 - y0
    cx_, cy_ = mx - dy * bend, my + dx * bend
    ang = math.atan2(y1 - cy_, x1 - cx_); hl = w * 2.6
    bx, by = x1 - math.cos(ang) * hl * 0.8, y1 - math.sin(ang) * hl * 0.8
    for lw, c, al in ((w + 10 * U, (0.02, 0.02, 0.06), 0.85 * a), (w, col, a)):
        ctx.new_path(); ctx.move_to(x0, y0); ctx.curve_to(cx_, cy_, cx_, cy_, bx, by)
        ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, c, al); ctx.stroke()
        ex = (lw - w) / 2
        ctx.new_path(); ctx.move_to(x1 + math.cos(ang) * ex, y1 + math.sin(ang) * ex)
        for s_ in (1, -1):
            ctx.line_to(x1 - math.cos(ang) * (hl + ex) + math.cos(ang + s_ * math.pi / 2) * (hl * 0.62 + ex),
                        y1 - math.sin(ang) * (hl + ex) + math.sin(ang + s_ * math.pi / 2) * (hl * 0.62 + ex))
        ctx.close_path(); rgba(ctx, c, al); ctx.fill()

def end_card(ctx, t, d):
    """Écran de fin systématique des Shorts (demande de Nazik, 2026-11-30) : la chouette Factora + FACTORA + signature,
    « 👍 LIKE » avec une flèche vers le bouton J'aime (rail de droite de l'interface Shorts/TikTok) et « SUBSCRIBE 🔔 »
    avec une flèche vers le bouton S'abonner (en bas à gauche). Par-dessus la dernière image, assombrie (jamais d'écran noir)."""
    k0 = clamp(t / 0.35)
    rgba(ctx, (0.01, 0.01, 0.05), 0.58 * k0); ctx.paint()
    mk = clamp(t / 0.45); msc = ease(mk) * (1 + 0.22 * math.sin(mk * math.pi) * (1 - mk))
    mascot(ctx, CX, H * 0.255 + 10 * U * math.sin(t * 3), 360 * U * msc, min(1.0, mk * 2), t)
    kt = prog(t, 0.15, 0.45)
    if kt > 0:
        text(ctx, "FACTORA", CX + 4 * U, H * 0.392 + 5 * U, 92 * U, (0, 0, 0), 0.5 * kt)
        text(ctx, "FACTORA", CX, H * 0.392, 92 * U, GOLD, kt)
        text(ctx, "Think fast. Learn something amazing.", CX, H * 0.432, 36 * U, WHITE, 0.9 * kt)
    def block(label, emoji, x, y, col, fg, k, emoji_left=True):
        if k <= 0: return
        sc_ = 0.6 + 0.4 * ease(k) + 0.1 * math.sin(math.pi * clamp(k))
        ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
        font(ctx, 64 * U); tw_ = ctx.text_extents(label).width; em = _emoji(emoji); es = 92 * U
        w_ = tw_ + es + 110 * U; h_ = 118 * U
        glow(ctx, 0, 0, w_ * 0.7, col, 0.4 * k)
        rrect(ctx, -w_ / 2, -h_ / 2, w_, h_, h_ / 2); rgba(ctx, col, 0.98 * k); ctx.fill()
        ex = -w_ / 2 + 40 * U if emoji_left else w_ / 2 - 40 * U - es
        tx = ex + es + 20 * U + tw_ / 2 if emoji_left else -w_ / 2 + 40 * U + tw_ / 2
        text(ctx, label, tx, 0, 64 * U, fg, k)
        if em is not None:
            kk = es / max(em.get_width(), em.get_height())
            ctx.save(); ctx.translate(ex, -es / 2 + (es - em.get_height() * kk) / 2); ctx.scale(kk, kk)
            ctx.set_source_surface(em, 0, 0); ctx.paint_with_alpha(k); ctx.restore()
        ctx.restore()
    kl = prog(t, 0.35, 0.7); ks = prog(t, 0.7, 1.05)
    bob = 14 * U * math.sin(t * 8)
    # LIKE → bouton J'aime (à droite)
    block("LIKE", "emoji_like.png", W * 0.50, H * 0.545, WHITE, (0.03, 0.03, 0.08), kl)
    _arrow(ctx, W * 0.70, H * 0.545, W * 0.885 + bob, H * 0.585, -0.25, 22 * U, WHITE, kl)
    # SUBSCRIBE → bouton S'abonner (en bas à gauche)
    block("SUBSCRIBE", "emoji_bell.png", W * 0.50, H * 0.665, (0.92, 0.12, 0.12), WHITE, ks, emoji_left=False)
    _arrow(ctx, W * 0.36, H * 0.715, W * 0.27 - bob * 0.5, H * 0.855 + bob, 0.25, 22 * U, (0.92, 0.12, 0.12), ks)

def cta(ctx, t, d, line1="WANT MORE?", line2="MORE THINGS YOU NEVER NOTICED", y=None):
    """Appel à l'abonnement final (commun à toutes les vidéos) : bouton qui claque à l'écran avec rebond,
    curseur qui clique, bouton qui passe à SUBSCRIBED, cloche qui sonne, explosion de confettis.
    Placé au-dessus de la zone des sous-titres."""
    y = y if y is not None else (H * 0.42 if VERT else H * 0.5)
    S = (1.4 if VERT else 1.05) * U
    k_in = clamp((t - 0.15) / 0.35)
    sc = ease(k_in) * (1 + 0.3 * math.sin(k_in * math.pi) * (1 - k_in))       # arrivée avec rebond
    tc = d * 0.45                                                                # instant du clic
    clicked = t >= tc
    bw, bh = 560 * S, 130 * S
    # mascotte au-dessus du titre (demande de Nazik, 2026-11-10) : arrive avec un rebond, flotte, petit saut au clic
    mk = clamp(t / 0.45)
    msc = ease(mk) * (1 + 0.25 * math.sin(mk * math.pi) * (1 - mk))
    hop = -28 * S * math.exp(-((t - tc - 0.15) * 7) ** 2)
    msize = (210 if VERT else 170) * S
    mascot(ctx, CX, y - 230 * S - (175 if VERT else 150) * S + 8 * S * math.sin(t * 3) + hop, msize * msc, min(1.0, mk * 2), t)
    # titre
    tk = prog(t, 0.0, 0.3)
    font(ctx, 100 * S); tw = ctx.text_extents(line1).width
    ts = 100 * S * min(1.0, W * 0.9 / max(1, tw))
    text(ctx, line1, CX + 5 * S, y - 230 * S + 7 * S, ts, (0, 0, 0), 0.5 * tk)
    text(ctx, line1, CX, y - 230 * S, ts, GOLD, tk)
    # confettis au clic (derrière le bouton)
    if clicked:
        e = t - tc
        rnd = random.Random(11)
        for i in range(110):
            ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(500, 1500) * U
            px = CX + math.cos(ang) * sp * e; py = y + math.sin(ang) * sp * e * 0.8 + 900 * U * e * e
            c = [GOLD, CYAN, CORAL, GREEN, PINK, PURPLE][i % 6]
            a = clamp(1 - e / 1.8)
            if a > 0:
                ctx.save(); ctx.translate(px, py); ctx.rotate(e * 9 + i)
                ctx.rectangle(-12 * S, -6 * S, 24 * S, 12 * S); rgba(ctx, c, a); ctx.fill(); ctx.restore()
    if sc > 0:
        pulse = 1 + (0.05 * math.sin(t * 9) if not clicked else 0)
        press = 1 - 0.12 * math.exp(-((t - tc) * 14) ** 2)
        ctx.save(); ctx.translate(CX, y); ctx.scale(sc * pulse * press, sc * pulse * press)
        col = CORAL if not clicked else (0.30, 0.34, 0.46)
        glow(ctx, 0, 0, bw * 0.95, col if not clicked else GREEN, 0.5 if not clicked else 0.3)
        rrect(ctx, -bw / 2 + 8 * S, -bh / 2 + 12 * S, bw, bh, bh / 2); rgba(ctx, (0, 0, 0), 0.45); ctx.fill()
        rrect(ctx, -bw / 2, -bh / 2, bw, bh, bh / 2)
        g = cairo.LinearGradient(0, -bh / 2, 0, bh / 2)
        g.add_color_stop_rgb(0, *mix(col, WHITE, 0.25)); g.add_color_stop_rgb(1, *col); ctx.set_source(g); ctx.fill()
        if not clicked:
            text(ctx, "SUBSCRIBE", 0, 0, 66 * S, WHITE)
        else:
            text(ctx, "SUBSCRIBED", 35 * S, 0, 58 * S, WHITE)
            ctx.set_line_width(10 * S); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, GREEN)
            cx0 = -bw / 2 + 75 * S
            ctx.move_to(cx0 - 24 * S, 0); ctx.line_to(cx0 - 6 * S, 20 * S); ctx.line_to(cx0 + 28 * S, -22 * S); ctx.stroke()
        ctx.restore()
        # cloche en badge, au-dessus du coin droit du bouton ; elle sonne après le clic
        bx, by = CX + bw / 2 * sc - 30 * S, y - bh / 2 * sc - 30 * S
        sw = 0.55 * math.sin((t - tc) * 22) * math.exp(-(t - tc) * 2.2) if clicked else 0.1 * math.sin(t * 5)
        ctx.save(); ctx.translate(bx, by); ctx.rotate(sw); ctx.scale(S * sc * 0.9, S * sc * 0.9)
        glow(ctx, 0, 20, 110, GOLD, 0.5 if clicked else 0.2)
        circle(ctx, 0, 20, 62, NAVY, 0.9)
        ctx.move_to(-38, 50); ctx.curve_to(-38, -12, -30, -8, 0, -10)
        ctx.curve_to(30, -8, 38, -12, 38, 50); ctx.line_to(47, 60); ctx.line_to(-47, 60); ctx.close_path()
        rgba(ctx, GOLD); ctx.fill(); circle(ctx, 0, 70, 11, GOLD); circle(ctx, 0, -15, 8, GOLD)
        if clicked:
            ctx.set_line_width(6); rgba(ctx, GOLD, clamp(1 - (t - tc) / 1.5)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for sgn in (-1, 1):
                for r in (70, 92):
                    ctx.new_path(); ctx.arc(0, 20, r, -math.pi / 2 + sgn * 0.5 - 0.3, -math.pi / 2 + sgn * 0.5 + 0.3); ctx.stroke()
        ctx.restore()
    # curseur qui arrive et clique
    if tc - 0.7 < t < tc + 0.6:
        k = ease(clamp((t - (tc - 0.7)) / 0.6))
        hx = CX + 110 * S + (1 - k) * 300 * S; hy = y + 20 * S + (1 - k) * 320 * S
        hs = 1.5 * S * (0.85 if abs(t - tc) < 0.08 else 1.0)
        ctx.save(); ctx.translate(hx, hy); ctx.scale(hs, hs)
        ctx.move_to(0, 0); ctx.line_to(0, 62); ctx.line_to(15, 48); ctx.line_to(27, 72); ctx.line_to(37, 67); ctx.line_to(25, 44); ctx.line_to(45, 44); ctx.close_path()
        rgba(ctx, WHITE); ctx.fill_preserve(); ctx.set_line_width(4); rgba(ctx, NAVY); ctx.stroke(); ctx.restore()
    # 2e ligne sous le bouton (reste au-dessus des sous-titres)
    lk = prog(t, d * 0.55, d * 0.7)
    if lk:
        font(ctx, 52 * S); lw = ctx.text_extents(line2).width
        ls = 52 * S * min(1.0, W * 0.88 / max(1, lw))
        text(ctx, line2, CX, y + 175 * S, ls, WHITE, lk)
        # signature de la marque (décision de Nazik, 2026-11-09)
        _sg = "THINK FAST. LEARN SOMETHING AMAZING."; font(ctx, 34 * S); _ss = 34 * S * min(1.0, W * 0.88 / max(1.0, ctx.text_extents(_sg).width))   # jamais coupée sur les bords
        text(ctx, _sg, CX, y + 265 * S, _ss, GOLD, 0.85 * lk)

def neon_path(ctx, draw, col, width, a=1.0, col2=None):
    """Trace « néon » : halo large et doux, puis trait coloré, puis cœur blanc. draw(ctx) construit le chemin."""
    if a <= 0: return
    c2 = col2 or col
    for w, al, c in ((width * 5.0, 0.10, c2), (width * 2.6, 0.22, col), (width * 1.4, 0.55, col), (width * 0.55, 0.95, mix(col, WHITE, 0.65))):
        ctx.new_path(); draw(ctx)
        ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        rgba(ctx, c, al * a); ctx.stroke()

def neon_text(ctx, s, x, y, size, col, a=1.0, col2=None, fill=0.0):
    """Texte néon (contour lumineux) centré en (x, y) ; fill > 0 ajoute un remplissage doux."""
    if a <= 0: return
    font(ctx, size); e = ctx.text_extents(s)
    ox, oy = x - e.width / 2 - e.x_bearing, y + size * 0.35
    def d(c):
        c.move_to(ox, oy); c.text_path(s)
    if fill > 0:
        ctx.new_path(); d(ctx); rgba(ctx, col, fill * a); ctx.fill()
    neon_path(ctx, d, col, max(2.0, size * 0.045), a, col2)

def neon_bg(ctx, t, c1=(0.10, 0.04, 0.22), c2=(0.01, 0.02, 0.08), tint=PURPLE):
    """Fond sobre : dégradé sombre + grand halo coloré lent + quelques particules."""
    vgrad(ctx, c1, c2)
    glow(ctx, W * (0.5 + 0.15 * math.sin(t * 0.3)), H * 0.42, 0.85 * max(W, H), tint, 0.18)
    rnd = random.Random(8)
    for i in range(26):
        x = rnd.random() * W; y = (rnd.random() * H - t * rnd.uniform(10, 40) * U) % H
        circle(ctx, x, y, rnd.uniform(3, 8) * U, rnd.choice([PINK, CYAN, PURPLE]), 0.25 + 0.15 * math.sin(t * 2 + i))

def houses(ctx, ybase, c, a=1.0):
    rgba(ctx, c, a)
    x = -20
    random.seed(3)
    while x < W + 40:
        w = random.uniform(90, 170) * U; h = random.uniform(80, 170) * U
        ctx.rectangle(x, ybase - h, w, h + H)
        ctx.move_to(x - 8 * U, ybase - h); ctx.line_to(x + w / 2, ybase - h - 55 * U); ctx.line_to(x + w + 8 * U, ybase - h)
        ctx.close_path(); ctx.fill()
        x += w + random.uniform(10, 40) * U

def thumb_text(c, line1, line2, badge=None):
    """Texte standard des miniatures Factora (à gauche, 2 lignes + bandeau rouge)."""
    def t(txt, x, y, sz, col):
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz)
        c.move_to(x + 4, y + 4); c.set_source_rgba(0, 0, 0, .7); c.show_text(txt)
        c.move_to(x, y); c.set_source_rgb(*col); c.show_text(txt)
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(88)
    wmax = max(c.text_extents(line1).width, c.text_extents(line2).width)
    sz = 88 * min(1.0, 720 / wmax)          # le texte ne dépasse jamais 720 px (moitié gauche de la miniature)
    t(line1, 50, 250, sz, (1, 1, 1)); t(line2, 50, 250 + sz * 1.2, sz, (1, .8, .33))
    if badge:
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(48); w = c.text_extents(badge).width
        c.set_source_rgb(.85, .12, .12); c.rectangle(50, 415, w + 50, 80); c.fill(); t(badge, 75, 472, 48, (1, 1, 1))

# ---------- langue (config.json → langue) ----------
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = json.load(open(ROOT + "/config.json", encoding="utf-8")).get("langue", "fr")
TR = {}
def T(txt):
    """Texte à l'écran : la clé est la version française ; traduction dans TR[LANG] (défini dans scenes.py)."""
    return TR.get(LANG, {}).get(txt, txt)

# ---------- réutiliser les scènes d'un autre épisode (récap hebdomadaire) ----------
def episode_scenes(path):
    """Charge le scenes.py d'un épisode déjà publié dans un espace de noms séparé et renvoie son dict SCENES.
    Usage dans le scenes.py du récap : A = episode_scenes("episodes/005-airplane"); SCENES = {"e005_wing": A["wing"], ...}"""
    path = path.rstrip("/")
    if not os.path.isabs(path): path = os.path.join(ROOT, path)
    ns = dict(globals()); ns["EP"] = path; ns["TR"] = {}
    exec(open(path + "/scenes.py", encoding="utf-8").read(), ns)
    tr = ns.get("TR", {})
    if tr:   # textes à l'écran traduits propres à cet épisode
        def _T(txt, _tr=tr): return _tr.get(LANG, {}).get(txt, txt)
        ns["T"] = _T
    return ns["SCENES"]

# ---------- scènes de l'épisode ----------
exec(open(EP + '/scenes.py', encoding='utf-8').read())

if MODE == "thumb":   # miniature 1280x720 dessinée par thumbnail(ctx) de l'épisode
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    thumbnail(cairo.Context(surf))
    surf.write_to_png(WD + "/miniature.png")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "clean_meta.py"), WD + "/miniature.png"], check=True)
    print("OK", WD + "/miniature.png"); sys.exit(0)

# ---------- sous-titres (style « Shorts » : gros texte contouré, mot prononcé surligné en or) ----------
# Réglages des sous-titres par épisode (meta, ép. 043 : laisser libres le bas et le bord droit de l'interface Shorts) :
# « cap_y » (centre vertical, fraction de H), « cap_cx » (centre horizontal, fraction de W), « cap_maxw » (largeur max,
# fraction de W), « cap_size » (taille en U), « cap_words » / « cap_chars » (taille des groupes quand la voix fournit
# l'horodatage de chaque mot : le mot surligné suit alors exactement la voix).
try:
    _cm = json.load(open(EP + f"/meta_{LANG}.json", encoding="utf-8")) if os.path.exists(EP + f"/meta_{LANG}.json") else {}
except Exception:
    _cm = {}
CAP_Y = float(_cm.get("cap_y", 0.73 if VERT else 0.86)); CAP_CX = float(_cm.get("cap_cx", 0.5)); CAP_MAXW = float(_cm.get("cap_maxw", 0.88))
CAP_SIZE = float(_cm.get("cap_size", 76 if VERT else 58)); CAP_WORDS = int(_cm.get("cap_words", 4 if VERT else 6)); CAP_CHARS = int(_cm.get("cap_chars", 99))

# « cap_style » : "outline" (défaut, gros contour sombre) ou "soft" (montée en gamme 2026-12-20 : halo sombre diffus, contour fin,
# police un cran plus légère ; « cap_font » pour la changer) ; « cap_hi » = couleur du mot prononcé [r, g, b] (défaut GOLD).
CAP_STYLE = _cm.get("cap_style", "outline"); CAP_FONT = _cm.get("cap_font", "Inter ExtraBold")
CAP_HI = tuple(_cm["cap_hi"]) if "cap_hi" in _cm else None
CAP_REPL = _cm.get("cap_replace", {})   # ex. {"Saint": "St."} : la voix lit « Saint », le sous-titre écrit « St. » (ép. 044c)
def chunks_words(sent):
    """Groupes de mots calés sur l'horodatage réel de chaque mot → [(début, fin, texte, [(début_mot, fin_mot)…])]."""
    ws, groups, cur = [[CAP_REPL.get(w[0], w[0]), w[1], w[2]] for w in sent["words"]], [], []
    for w in ws:
        if cur and (len(cur) >= CAP_WORDS or len(" ".join(x[0] for x in cur + [w])) > CAP_CHARS): groups.append(cur); cur = []
        cur.append(w)
        if w[0][-1] in ".?!,;:": groups.append(cur); cur = []
    if cur: groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        end = groups[i + 1][0][1] if i + 1 < len(groups) else g[-1][2] + 0.35
        out.append((g[0][1], end, " ".join(x[0] for x in g), [(x[1], x[2]) for x in g]))
    return out

def chunks(sent):
    if sent.get("words"): return chunks_words(sent)
    words = sent["text"].split()
    n = 4 if VERT else 6
    groups = [words[i:i + n] for i in range(0, len(words), n)]
    if len(groups) > 1 and len(groups[-1]) <= 1: last = groups.pop(); groups[-1] += last
    total = sum(len(" ".join(g)) for g in groups); t = sent["start"]; out = []
    for g in groups:
        s = " ".join(g); dur = (sent["end"] - sent["start"]) * len(s) / total
        out.append((t, t + dur, s)); t += dur
    return out

def cap_font(ctx, size):
    ctx.select_font_face(CAP_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)

def draw_caption(ctx, s, k=1.0, act=None):
    """s = texte du groupe, k = avancement (0..1) dans le groupe → mot actif surligné (act = indice du mot prononcé,
    quand l'horodatage par mot est connu). Jamais plus de 2 lignes : la taille baisse si nécessaire."""
    size = CAP_SIZE * U
    words = s.split()
    if act is None:   # mot actif : proportionnel à la longueur des mots
        lens = [len(w) + 1 for w in words]; acc, act = 0, len(words) - 1
        for i, L in enumerate(lens):
            acc += L
            if k * sum(lens) < acc: act = i; break
    maxw = W * CAP_MAXW
    while True:
        cap_font(ctx, size)
        lines, cur = [], []
        for i, w in enumerate(words):
            test = " ".join(words[j] for j in cur + [i])
            if cur and ctx.text_extents(test).width > maxw: lines.append(cur); cur = [i]
            else: cur.append(i)
        lines.append(cur)
        if len(lines) <= 2 and all(ctx.text_extents(" ".join(words[j] for j in l)).width <= maxw for l in lines) or size < 40 * U: break
        size *= 0.93
    lh = size * 1.2
    y0 = H * CAP_Y - lh * (len(lines) - 1) / 2
    sp = ctx.text_extents("a a").x_advance - 2 * ctx.text_extents("a").x_advance
    for li, idxs in enumerate(lines):
        wid = [ctx.text_extents(words[i]).x_advance for i in idxs]
        x = W * CAP_CX - (sum(wid) + sp * (len(idxs) - 1)) / 2
        y = y0 + li * lh + size * 0.35
        for i, wd in zip(idxs, wid):
            on = (i == act)
            z = 1.0
            ctx.save(); ctx.translate(x + wd / 2, y - size * 0.35); ctx.scale(z, z); ctx.translate(-(x + wd / 2), -(y - size * 0.35))
            if CAP_STYLE == "soft":
                # halo sombre diffus (plusieurs passes larges et transparentes) + contour fin : lisible sans gros trait noir
                for lw_, al_ in ((0.42, 0.07), (0.30, 0.10), (0.20, 0.14), (0.11, 0.22)):
                    ctx.move_to(x, y + 3 * U); ctx.text_path(words[i])
                    ctx.set_source_rgba(0.0, 0.01, 0.05, al_); ctx.set_line_width(size * lw_); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
                ctx.move_to(x, y); ctx.text_path(words[i])
                ctx.set_source_rgba(0.02, 0.03, 0.10, 0.55); ctx.set_line_width(size * 0.045); ctx.stroke_preserve()
            else:
                # ombre portée douce
                ctx.move_to(x + 4 * U, y + 6 * U); ctx.text_path(words[i]); ctx.set_source_rgba(0, 0, 0, 0.45); ctx.fill()
                # contour épais
                ctx.move_to(x, y); ctx.text_path(words[i])
                ctx.set_source_rgba(0.01, 0.02, 0.06, 1); ctx.set_line_width(size * 0.16); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
            rgba(ctx, (CAP_HI or GOLD) if on else WHITE); ctx.fill()
            ctx.restore()
            x += wd + sp

# ---------- montage ----------
timeline = json.load(open(WD + "/timeline.json"))
if MODE == "short":
    segs = [s for s in timeline if s["scene"] in SHORT_SCENES]
else:
    segs = timeline
voice, SR = sf.read(WD + "/voice.wav", dtype="float32")
pieces, plan, t0 = [], [], 0.0
for i, s in enumerate(segs):
    a, b = (0.0 if i == 0 else s["start"]), s["end"]
    pieces.append(voice[int(a * SR):int(b * SR)])
    off = t0 - a
    caps = [(c[0] + off, c[1] + off, c[2], [(u + off, v + off) for u, v in c[3]] if len(c) > 3 else None)
            for sent in s["sents"] for c in chunks(sent)]
    caps = [(c[0], min(c[1], caps[j + 1][0]) if j + 1 < len(caps) else c[1], c[2], c[3]) for j, c in enumerate(caps)]   # jamais 2 sous-titres à la fois
    if _cm.get("captions") is False: caps = []   # meta « captions » = false : pas de sous-titres (quiz : la question est déjà écrite en grand, ép. 049)
    plan.append(dict(scene=s["scene"], start=t0, end=t0 + (b - a), caps=caps))
    t0 += b - a
# vidéo longue : la conclusion dure au moins 20 s (durée minimale de l'écran de fin YouTube)
if MODE == "long" and plan[-1]["end"] - plan[-1]["start"] < 20:
    extra = 20 - (plan[-1]["end"] - plan[-1]["start"])
    pieces.append(np.zeros(int(extra * SR), np.float32)); plan[-1]["end"] += extra; t0 += extra
ENDCARD_T0 = None
if MODE == "short" and _cm.get("end_card", True):   # écran de fin systématique (Nazik, 2026-11-30)
    ENDCARD_T0 = t0 + 0.15
    _ecd = float(_cm.get("end_card_dur", 2.4))   # meta « end_card_dur » : écran de fin plus court (ép. 077 : 1,3 s ; LIKE et SUBSCRIBE sont en place à 1,05 s)
    pieces.append(np.zeros(int(_ecd * SR), np.float32)); plan[-1]["end"] += _ecd; t0 += _ecd
TOTAL = t0 + 0.6
vo = np.concatenate(pieces + [np.zeros(int(0.6 * SR), np.float32)])
# meta « cap_hold_last » : le dernier sous-titre reste affiché jusqu'à la dernière image (fin sans image vide, ép. 044)
if _cm.get("cap_hold_last") and plan and plan[-1]["caps"]:
    _c = plan[-1]["caps"][-1]; plan[-1]["caps"][-1] = (_c[0], TOTAL + 1.0, _c[2], _c[3])

# Short : accroche écrite en grand dès la première image (meta « hook_text », sinon short_title sans emoji ni #shorts)
HOOK, HOOK_Y = "", 0.16   # hook_y (meta) : hauteur du bandeau d'accroche, en fraction de H
if MODE == "short":
    _mp = EP + f"/meta_{LANG}.json"
    _mp = _mp if os.path.exists(_mp) else EP + "/meta.json"
    try:
        _m = json.load(open(_mp, encoding="utf-8"))
        HOOK = _m.get("hook_text") or _m.get("short_title", "")
        HOOK_Y = float(_m.get("hook_y", HOOK_Y))
    except Exception:
        HOOK = ""
    HOOK = "".join(ch for ch in HOOK.replace("#shorts", "") if ord(ch) < 0x2190).strip().upper()

def draw_hook(ctx, a):
    if not HOOK or a <= 0: return
    size = 78 * U; font(ctx, size)
    words, lines, cur = HOOK.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if ctx.text_extents(test).width > W * 0.84 and cur: lines.append(cur); cur = w
        else: cur = test
    lines.append(cur)
    if len(lines) == 2:   # 2 lignes équilibrées (évite un mot seul en 2e ligne, ex. « THINK / AGAIN »)
        best = min(((max(ctx.text_extents(" ".join(words[:k])).width, ctx.text_extents(" ".join(words[k:])).width), k) for k in range(1, len(words))))
        if best[0] <= W * 0.84: lines = [" ".join(words[:best[1]]), " ".join(words[best[1]:])]
    lh = size * 1.18; y0 = H * HOOK_Y
    bw = max(ctx.text_extents(l).width for l in lines) + 70 * U
    rrect(ctx, CX - bw / 2, y0 - lh * 0.75, bw, lh * len(lines) + lh * 0.5, 28 * U); rgba(ctx, (0.02, 0.03, 0.10), (0.97 if TNOW < 2.0 / FPS else 0.82) * a); ctx.fill()
    rrect(ctx, CX - bw / 2, y0 - lh * 0.75, bw, lh * len(lines) + lh * 0.5, 28 * U); rgba(ctx, GOLD, 0.95 * a); ctx.set_line_width(5 * U); ctx.stroke()
    for i, l in enumerate(lines): text(ctx, l, CX, y0 + i * lh, size, GOLD if i == len(lines) - 1 else WHITE, a)

# musique d'ambiance générée (libre de droits) : nappe douce Am - F - C - G ; meta « music » = "none" : aucune musique (voix + bruitages seulement — Nazik ajoute sa propre musique)
def music(total, sr=SR):
    n = int(total * sr); tt = np.arange(n) / sr; out = np.zeros(n, np.float32)
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    L = 4.0
    for ci in range(int(total / L) + 2):
        c = chords[ci % 4]; st = ci * L
        idx = (tt >= st - 0.5) & (tt < st + L + 1.5)
        loc = tt[idx] - st
        env = np.clip((loc + 0.5) / 1.5, 0, 1) * np.clip((L + 1.5 - loc) / 2.0, 0, 1)
        sig = sum(np.sin(2 * np.pi * f * tt[idx]) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt[idx]) + 0.15 * np.sin(2 * np.pi * f * 2 * tt[idx]) for f in c)
        sig += 0.8 * np.sin(2 * np.pi * c[0] / 2 * tt[idx])
        out[idx] += (sig * env).astype(np.float32)
    out /= np.max(np.abs(out)) + 1e-9
    fade = np.clip(tt / 2, 0, 1) * np.clip((total - tt) / 2.5, 0, 1)
    return out * fade * 0.08
def music_mystery(total, sr=SR):
    """Ambiance « enquête » : drone grave en ré mineur qui respire, horloge, pluie douce."""
    n = int(total * sr); tt = np.arange(n) / sr; out = np.zeros(n, np.float32)
    for f, a in [(73.42, 1.0), (87.31, 0.5), (110.0, 0.6), (146.83, 0.25)]:
        out += (a * np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.1 * tt))).astype(np.float32)
    out *= (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt - 1.5) ** 2).astype(np.float32)
    out /= np.max(np.abs(out)) + 1e-9
    L = int(0.03 * sr); tk = np.sin(2 * np.pi * 2400 * np.arange(L) / sr) * np.exp(-np.arange(L) / (0.004 * sr))
    for s0 in np.arange(0.5, total, 0.5):
        i = int(s0 * sr)
        if i + L < n: out[i:i + L] += (0.35 if int(s0 * 2) % 2 else 0.22) * tk
    # pulsation de basse (croches ~100 bpm) qui donne de l'élan, plus forte vers la fin
    beat = 60 / 100 / 2; Lb = int(0.16 * sr)
    for j, s0 in enumerate(np.arange(0.0, total, beat)):
        i = int(s0 * sr)
        if i + Lb < n:
            f0 = 73.42 if (j // 8) % 2 == 0 else 65.41
            env = np.exp(-np.arange(Lb) / (0.05 * sr)) * (0.55 + 0.45 * min(1.0, s0 / max(1.0, total * 0.8)))
            out[i:i + Lb] += (0.55 if j % 2 == 0 else 0.35) * (np.sin(2 * np.pi * f0 * np.arange(Lb) / sr) * env).astype(np.float32)
    rng = np.random.default_rng(3); rain = rng.standard_normal(n).astype(np.float32)
    rain = np.convolve(rain, np.ones(24) / 24, mode="same"); out += 0.25 * rain / (np.max(np.abs(rain)) + 1e-9)
    out /= np.max(np.abs(out)) + 1e-9
    fade = np.clip(tt / 1.0, 0, 1) * np.clip((total - tt) / 1.5, 0, 1)
    return out * fade * 0.16

def music_upbeat(total, sr=SR, bpm=122):
    """Musique énergique originale (générée, libre de droits) : kick sur chaque temps, clap sur 2 et 4,
    charleston en contretemps, basse en croches et arpège pluck en doubles-croches sur La m - Fa - Do - Sol."""
    n = int(total * sr); tt = np.arange(n) / sr; out = np.zeros(n, np.float32)
    rng = np.random.default_rng(9)
    beat = 60.0 / bpm
    roots = [110.0, 87.31, 130.81, 98.0]                       # A2 F2 C3 G2
    chords = [[440.0, 523.25, 659.25], [349.23, 440.0, 523.25], [523.25, 659.25, 783.99], [392.0, 493.88, 587.33]]
    def add(t0, sig, g):
        i = int(t0 * sr); j = min(n, i + len(sig))
        if 0 <= i < n: out[i:j] += (g * sig[:j - i]).astype(np.float32)
    Lk = int(0.28 * sr); tk = np.arange(Lk) / sr
    kick = np.sin(2 * np.pi * (45 * tk + 75 * (1 - np.exp(-tk / 0.035)) * 0.035 * 10)) * np.exp(-tk / 0.11)
    Lc = int(0.18 * sr); clap = rng.standard_normal(Lc) * np.exp(-np.arange(Lc) / (0.035 * sr))
    clap = np.convolve(clap, [1, -0.9], mode="same")
    Lh = int(0.05 * sr); hat = np.diff(rng.standard_normal(Lh + 1)) * np.exp(-np.arange(Lh) / (0.012 * sr))
    nb = int(total / beat) + 1
    for b in range(nb):
        t0 = b * beat; bar = (b // 4) % 4
        add(t0, kick, 0.9)
        if b % 4 in (1, 3): add(t0, clap, 0.35)
        add(t0 + beat / 2, hat, 0.22)
        for e in (0, 1):                                          # basse en croches
            Lb = int(beat / 2 * 0.9 * sr); tb = np.arange(Lb) / sr; f = roots[bar]
            bass = (np.sin(2 * np.pi * f * tb) + 0.4 * np.sin(2 * np.pi * 2 * f * tb) + 0.2 * np.sin(2 * np.pi * 3 * f * tb)) * np.exp(-tb / 0.18)
            add(t0 + e * beat / 2, bass, 0.32 if e == 0 else 0.22)
        for q in range(4):                                        # arpège pluck en doubles-croches
            f = chords[bar][(b * 4 + q) % 3] * (2 if q == 3 else 1)
            Lp = int(0.16 * sr); tp = np.arange(Lp) / sr
            pl = (np.sin(2 * np.pi * f * tp) + 0.3 * np.sin(2 * np.pi * 2 * f * tp)) * np.exp(-tp / 0.06)
            add(t0 + q * beat / 4, pl, 0.10)
    out /= np.max(np.abs(out)) + 1e-9
    fade = np.clip(tt / 0.3, 0, 1) * np.clip((total - tt) / 1.5, 0, 1)
    return out * fade * 0.25   # ~14 dB sous la voix : présente mais sans gêner

def music_westcoast(total, sr=SR, bpm=92):
    """Beat hip-hop « West Coast » ORIGINAL (généré, libre de droits ; demande de Nazik 2026-11-12 : une ambiance façon
    Dr. Dre, sans reprendre aucune mélodie existante) : tempo posé, grosse caisse lourde, caisse claire sur 2 et 4,
    charleston en croches swinguées, basse grave, accords de piano sombres Mi m - Do maj7 - La m7 - Si7 et petite
    nappe aiguë qui glisse (couleur G-funk)."""
    n = int(total * sr); tt = np.arange(n) / sr; out = np.zeros(n, np.float32)
    rng = np.random.default_rng(23)
    beat = 60.0 / bpm; s16 = beat / 4; swing = 0.18 * s16
    roots = [82.41, 65.41, 55.0, 61.74]                        # E2 C2 A1 B1
    chords = [[329.63, 392.0, 493.88], [261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0], [246.94, 311.13, 369.99, 440.0]]
    def add(t0, sig, g):
        i = int(t0 * sr); j = min(n, i + len(sig))
        if 0 <= i < n: out[i:j] += (g * sig[:j - i]).astype(np.float32)
    Lk = int(0.35 * sr); tk = np.arange(Lk) / sr
    kick = np.sin(2 * np.pi * (48 * tk + 90 * 0.04 * (1 - np.exp(-tk / 0.04)))) * np.exp(-tk / 0.16)
    kick = np.tanh(2.2 * kick)
    Ls = int(0.25 * sr); ts = np.arange(Ls) / sr
    snare = (0.7 * rng.standard_normal(Ls) * np.exp(-ts / 0.07) + 0.6 * np.sin(2 * np.pi * 190 * ts) * np.exp(-ts / 0.05))
    snare = np.convolve(snare, [1, -0.6], mode="same")
    Lh = int(0.06 * sr); hat = np.diff(rng.standard_normal(Lh + 1)) * np.exp(-np.arange(Lh) / (0.014 * sr))
    Lo = int(0.22 * sr); ohat = np.diff(rng.standard_normal(Lo + 1)) * np.exp(-np.arange(Lo) / (0.07 * sr))
    def piano(freqs, dur, g):
        L = int(dur * sr); tp = np.arange(L) / sr; sig = np.zeros(L)
        for f in freqs:
            for h, a in ((1, 1.0), (2, 0.45), (3, 0.2), (4, 0.1)):
                sig += a * np.sin(2 * np.pi * f * h * tp) * np.exp(-tp * (1.6 + 0.9 * h))
        sig *= np.clip(tp / 0.004, 0, 1)
        return sig / max(1, len(freqs)) * g
    nbar = int(total / (4 * beat)) + 1
    for bar in range(nbar):
        t0 = bar * 4 * beat; c = bar % 4
        for k16 in (0, 7, 8, 10):                                  # grosse caisse (motif boom-bap)
            add(t0 + k16 * s16, kick, 0.95 if k16 in (0, 8) else 0.6)
        for k16 in (4, 12):                                        # caisse claire sur 2 et 4
            add(t0 + k16 * s16, snare, 0.55)
        for e in range(8):                                         # charleston en croches swinguées
            tt0 = t0 + e * 2 * s16 + (swing if e % 2 else 0)
            if c == 3 and e == 7: add(tt0, ohat, 0.16)
            else: add(tt0, hat, 0.20 if e % 2 == 0 else 0.13)
        Lb = int(beat * 1.8 * sr); tb = np.arange(Lb) / sr; f = roots[c]   # basse
        bass = np.tanh(1.5 * (np.sin(2 * np.pi * f * tb) + 0.3 * np.sin(2 * np.pi * 2 * f * tb))) * np.exp(-tb / 0.9)
        add(t0, bass, 0.42); add(t0 + 2.5 * beat, bass[: int(beat * sr)], 0.30)
        add(t0, piano(chords[c], 2.6 * beat, 1.0), 0.30)           # accord de piano sur le 1
        add(t0 + 2.5 * beat, piano(chords[c], 1.2 * beat, 1.0), 0.16)   # rappel plus léger sur le « et » du 3
        if c in (1, 3):                                            # nappe aiguë qui glisse (sinus, couleur G-funk)
            L = int(2 * beat * sr); tl = np.arange(L) / sr
            f0, f1 = (987.77, 880.0) if c == 1 else (1174.66, 987.77)
            fr = f0 + (f1 - f0) * np.clip(tl / (2 * beat), 0, 1)
            lead = np.sin(2 * np.pi * np.cumsum(fr) / sr) * np.sin(np.pi * np.clip(tl / (2 * beat), 0, 1)) ** 2
            add(t0 + 2 * beat, lead, 0.06)
    out /= np.max(np.abs(out)) + 1e-9
    fade = np.clip(tt / 0.3, 0, 1) * np.clip((total - tt) / 1.5, 0, 1)
    return out * fade * 0.27   # sous la voix

def music_hype(total, sr=SR, bpm=140):
    """Musique très énergique originale (générée, libre de droits ; demande de Nazik 2026-11-10 : « plus de dynamisme ») :
    140 bpm, kick à chaque temps + basse « pompée » (sidechain), clap sur 2 et 4, charleston en doubles-croches,
    stabs de synthé en contretemps, montée (riser) toutes les 4 mesures et crash au début de chaque phrase."""
    n = int(total * sr); tt = np.arange(n) / sr; out = np.zeros(n, np.float32); rng = np.random.default_rng(5)
    beat = 60.0 / bpm; bar = 4 * beat
    roots = [110.0, 87.31, 130.81, 98.0]
    chords = [[440.0, 523.25, 659.25], [349.23, 440.0, 523.25], [523.25, 659.25, 783.99], [392.0, 493.88, 587.33]]
    def add(t0, sig, g):
        i = int(t0 * sr); j = min(n, i + len(sig))
        if 0 <= i < n: out[i:j] += (g * sig[:j - i]).astype(np.float32)
    Lk = int(0.22 * sr); tk = np.arange(Lk) / sr
    kick = np.sin(2 * np.pi * (50 * tk + 2.6 * (1 - np.exp(-tk / 0.03)))) * np.exp(-tk / 0.09)
    Lc = int(0.16 * sr); clap = np.convolve(rng.standard_normal(Lc) * np.exp(-np.arange(Lc) / (0.03 * sr)), [1, -0.95], mode="same")
    Lh = int(0.035 * sr); hat = np.diff(rng.standard_normal(Lh + 1)) * np.exp(-np.arange(Lh) / (0.008 * sr))
    Lo = int(0.12 * sr); ohat = np.diff(rng.standard_normal(Lo + 1)) * np.exp(-np.arange(Lo) / (0.04 * sr))
    # basse continue « pompée » par le kick (effet sidechain)
    bass = np.zeros(n, np.float32)
    for b in range(int(total / beat) + 1):
        f = roots[(b // 4) % 4]; i0 = int(b * beat * sr); L = int(beat * sr); i1 = min(n, i0 + L)
        if i0 >= n: break
        tb = np.arange(i1 - i0) / sr
        env = np.clip(tb / (beat * 0.45), 0, 1) ** 1.5                                   # remonte après chaque kick
        bass[i0:i1] = (np.sign(np.sin(2 * np.pi * f * tb)) * 0.35 + np.sin(2 * np.pi * f * tb)) * env
    bass = np.convolve(bass, np.ones(12) / 12, mode="same")
    out += 0.30 * bass
    for b in range(int(total / beat) + 1):
        t0 = b * beat; ci = (b // 4) % 4
        add(t0, kick, 1.0)
        if b % 4 in (1, 3): add(t0, clap, 0.45)
        for q in range(4): add(t0 + q * beat / 4, hat, 0.20 if q % 2 else 0.12)
        add(t0 + beat / 2, ohat, 0.18)
        Ls = int(0.11 * sr); ts = np.arange(Ls) / sr
        stab = sum(np.sign(np.sin(2 * np.pi * f * ts)) for f in chords[ci]) / 3 * np.exp(-ts / 0.05)
        add(t0 + beat / 2, stab, 0.16)
    # riser (bruit qui monte) sur la dernière mesure de chaque phrase de 4 mesures, crash au début de la suivante
    Lcr = int(1.2 * sr); crash = rng.standard_normal(Lcr) * np.exp(-np.arange(Lcr) / (0.35 * sr))
    for ph in range(int(total / (4 * bar)) + 1):
        t0 = ph * 4 * bar
        add(t0, crash, 0.20)
        Lr = int(bar * sr); tr = np.arange(Lr) / sr
        riser = rng.standard_normal(Lr) * (tr / bar) ** 2
        add(t0 + 3 * bar, np.convolve(riser, np.ones(4) / 4, mode="same"), 0.16)
    out /= np.max(np.abs(out)) + 1e-9
    fade = np.clip(tt / 0.05, 0, 1) * np.clip((total - tt) / 1.2, 0, 1)
    return out * fade * 0.30   # ~12 dB sous la voix

_SFXF = {}
def _sfx_file(path, sr):
    """Bruitage enregistré (fichier de build/, ex. craquement de doigts généré pour l'ép. 068), décodé une seule fois."""
    if path not in _SFXF:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(WD, path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout
        _SFXF[path] = np.frombuffer(pcm, dtype=np.float32).copy()
    return _SFXF[path]

def sfx_track(total, events, sr=SR):
    """Bruitages : thunder (coup de tonnerre), heartbeat (battements qui accélèrent, dur), riser, whoosh, ping (sonar), shimmer (scintillement), tick (chrono), ding (bonne réponse), hit (impact grave),
    file (fichier audio de build/ : {"type": "file", "file": "rw/sfx/x.wav", "vol": 0.6})."""
    n = int(total * sr); out = np.zeros(n, np.float32); rng = np.random.default_rng(11)
    for ev in events:
        i0 = int(ev["t"] * sr); kind = ev["type"]
        if kind == "thunder":
            L = int(3.0 * sr); x = rng.standard_normal(L).astype(np.float32)
            x = np.convolve(x, np.ones(60) / 60, mode="same")
            env = np.exp(-np.arange(L) / (0.9 * sr)); env[:int(0.05 * sr)] *= np.linspace(0, 1, int(0.05 * sr))
            crack = rng.standard_normal(L).astype(np.float32) * np.exp(-np.arange(L) / (0.08 * sr)) * 0.5
            seg = (x / (np.max(np.abs(x)) + 1e-9) * env + crack) * 0.9 * float(ev.get("vol", 1.0))
        elif kind == "heartbeat":
            dur = ev.get("dur", 3.0); L = int(dur * sr); seg = np.zeros(L, np.float32); s0 = 0.0; per = 0.9
            while s0 < dur - 0.3:
                for off, amp in [(0, 1.0), (0.2, 0.7)]:
                    j = int((s0 + off) * sr); m = int(0.18 * sr)
                    if j + m < L: seg[j:j + m] += amp * np.sin(2 * np.pi * 55 * np.arange(m) / sr) * np.exp(-np.arange(m) / (0.05 * sr))
                s0 += per; per = max(0.45, per * 0.88)
            seg *= 0.9
        elif kind == "riser":   # montée de tension (bruit filtré + glissando) avant une question
            dur = ev.get("dur", 2.0); L = int(dur * sr); tl = np.arange(L) / sr
            x = rng.standard_normal(L).astype(np.float32); x = np.convolve(x, np.ones(8) / 8, mode="same")
            sweep = np.sin(2 * np.pi * (200 * tl + 400 * tl ** 2 / dur))
            seg = ((0.5 * x / (np.max(np.abs(x)) + 1e-9) + 0.4 * sweep) * (tl / dur) ** 2 * 0.8).astype(np.float32)
        elif kind == "whoosh":   # transition rapide (bruit filtré qui monte puis retombe)
            dur = ev.get("dur", 0.45); L = int(dur * sr); tl = np.arange(L) / sr
            x = rng.standard_normal(L).astype(np.float32)
            x = np.convolve(x, np.ones(6) / 6, mode="same") - np.convolve(x, np.ones(40) / 40, mode="same")
            env = np.sin(np.pi * np.clip(tl / dur, 0, 1)) ** 2
            seg = (x / (np.max(np.abs(x)) + 1e-9) * env * 0.55 * float(ev.get("vol", 1.0))).astype(np.float32)
        elif kind == "ping":   # « ping » de sonar (ép. 035) : sinus aigu, décroissance lente + 2 échos
            L = int(2.2 * sr); tl = np.arange(L) / sr; seg = np.zeros(L, np.float32)
            for dl, amp in ((0.0, 1.0), (0.55, 0.35), (1.1, 0.15)):
                j = int(dl * sr); m = L - j
                seg[j:] += (amp * np.sin(2 * np.pi * 1180 * tl[:m]) * np.exp(-tl[:m] / 0.32) * np.minimum(1, tl[:m] / 0.005)).astype(np.float32)
            seg *= 0.35 * float(ev.get("vol", 1.0))
        elif kind == "shimmer":   # scintillement doux (lueur, bioluminescence) : notes aiguës qui s'égrènent
            L = int(1.8 * sr); tl = np.arange(L) / sr; seg = np.zeros(L, np.float32)
            for i, f in enumerate((1568, 2093, 2637, 3136, 2349)):
                j = int(i * 0.16 * sr); m = L - j
                seg[j:] += (np.sin(2 * np.pi * f * tl[:m]) * np.exp(-tl[:m] / 0.45)).astype(np.float32)
            seg *= 0.10 * float(ev.get("vol", 1.0))
        elif kind == "tick":   # tic de chronomètre (ép. 049, quiz) : clic de bois bref et aigu
            L = int(0.09 * sr); tl = np.arange(L) / sr
            seg = ((np.sin(2 * np.pi * 1900 * tl) + 0.5 * np.sin(2 * np.pi * 3100 * tl)) * np.exp(-tl / 0.012) * np.minimum(1, tl / 0.001)).astype(np.float32)
            seg *= 0.30 * float(ev.get("vol", 1.0))
        elif kind == "file":
            seg = _sfx_file(ev["file"], sr) * float(ev.get("vol", 1.0))
        elif kind == "ding":   # bonne réponse (ép. 049, quiz) : deux notes claires montantes
            L = int(0.9 * sr); tl = np.arange(L) / sr; seg = np.zeros(L, np.float32)
            for dl, f in ((0.0, 1318.5), (0.09, 1760.0)):
                j = int(dl * sr); m = L - j
                seg[j:] += (np.sin(2 * np.pi * f * tl[:m]) * np.exp(-tl[:m] / 0.22) * np.minimum(1, tl[:m] / 0.003)).astype(np.float32)
            seg *= 0.22 * float(ev.get("vol", 1.0))
        else:  # hit
            L = int(1.5 * sr); seg = (np.sin(2 * np.pi * 45 * np.arange(L) / sr) * np.exp(-np.arange(L) / (0.35 * sr))).astype(np.float32)
        j1 = min(n, i0 + len(seg))
        if j1 > i0: out[i0:j1] += seg[:j1 - i0]
    return out

def _lowpass(x, fc, sr=SR, order=2):
    """Filtre passe-bas doux (dans le domaine fréquentiel ; pas de dépendance scipy)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1.0 / sr)
    return np.fft.irfft(X / (1 + (f / fc) ** 2) ** (order / 2), len(x)).astype(np.float32)

def music_dramatic(total, sr=SR):
    """Nappe cinématographique sombre ORIGINALE (générée, libre de droits ; demande de Nazik 2026-11-12 pour un sujet
    d'actualité grave) : cordes graves en ré mineur (Ré m - Si♭ - Sol m - La, 4 s par accord, attaques lentes),
    violoncelles à l'octave grave, timbale feutrée à chaque accord, pulsation sourde façon battement de cœur au milieu,
    note tenue aiguë (pas de mélodie) dans la 2e moitié ; léger crescendo puis fondu final."""
    n = int(total * sr); tt = np.arange(n) / sr
    pad = np.zeros(n, np.float32); low = np.zeros(n, np.float32); top = np.zeros(n, np.float32); hits = np.zeros(n, np.float32)
    rng = np.random.default_rng(31)
    L = 4.0
    chords = [[146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [98.0, 116.54, 146.83], [110.0, 138.59, 164.81]]   # Ré m, Si♭, Sol m, La
    roots = [73.42, 58.27, 49.0, 55.0]
    tops = [440.0, 587.33, 587.33, 554.37]
    def strings(f, tl, nh=8, vib=0.0025):
        s_ = np.zeros(len(tl))
        for dt in (-0.004, 0.0, 0.0035):                          # 3 pupitres légèrement désaccordés (effet d'ensemble)
            ph = 2 * np.pi * f * (1 + dt) * (tl + vib / (2 * np.pi * 5.2) * np.sin(2 * np.pi * 5.2 * tl + 7 * dt))
            for h in range(1, nh + 1): s_ += np.sin(h * ph) / h
        return s_ / 3
    for ci in range(int(total / L) + 2):
        c = ci % 4; st = ci * L; a0, a1 = st - 0.8, st + L + 1.8
        idx = (tt >= max(0, a0)) & (tt < a1)
        if not idx.any(): continue
        tl = tt[idx]; loc = tl - a0
        env = np.clip(loc / 1.6, 0, 1) ** 1.5 * np.clip((a1 - tl) / 2.2, 0, 1)
        pad[idx] += (sum(strings(f, tl) for f in chords[c]) * env).astype(np.float32)
        low[idx] += (strings(roots[c], tl, 10, 0.0) * env).astype(np.float32)
        if st >= 15.5: top[idx] += (strings(tops[c], tl, 6, 0.004) * env).astype(np.float32)
        i0 = int(st * sr)
        if i0 < n:                                                # timbale feutrée au début de chaque accord
            Lt = min(int(1.6 * sr), n - i0); tk = np.arange(Lt) / sr
            f0 = roots[c] * (1 + 0.25 * np.exp(-tk / 0.03))
            tim = np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.exp(-tk / 0.55) + 0.25 * _lowpass(rng.standard_normal(Lt), 300, sr) * np.exp(-tk / 0.08)
            tim *= np.clip(tk / 0.006, 0, 1)                      # attaque de 6 ms : pas de clic
            hits[i0:i0 + Lt] += (0.9 * tim).astype(np.float32)
    beat = 1.0                                                    # pulsation « cœur » (60 bpm) de 7 s à 31 s
    Lp = int(0.22 * sr); tp = np.arange(Lp) / sr; thump = np.sin(2 * np.pi * 52 * tp) * np.exp(-tp / 0.07)
    for s0 in np.arange(7.0, min(total - 3, 31.0), beat):
        for off, g in ((0.0, 0.55), (0.26, 0.35)):
            i = int((s0 + off) * sr); j = min(n, i + Lp)
            if i < n: hits[i:j] += (g * thump[:j - i]).astype(np.float32)
    pad = _lowpass(pad, 1500, sr); low = _lowpass(low, 380, sr); top = _lowpass(top, 2600, sr)
    def nz(x): return x / (np.max(np.abs(x)) + 1e-9)
    out = 1.0 * nz(pad) + 0.7 * nz(low) + 0.32 * nz(top) + 0.55 * nz(hits)
    out = nz(out)
    swell = 0.75 + 0.25 * np.clip((tt - 4) / 24, 0, 1)
    fade = np.clip(tt / 1.2, 0, 1) * np.clip((total - tt) / 2.5, 0, 1)
    return (out * swell * fade * MUSIC_DRAMATIC_GAIN).astype(np.float32)
MUSIC_DRAMATIC_GAIN = 0.14   # ≈ 15-16 dB sous la voix (mesuré sur l’ép. 030) : présente, jamais devant le texte

_MOOD, _SFX, _mm = "", [], {}
try:
    _mm = json.load(open(EP + f"/meta_{LANG}.json", encoding="utf-8")) if os.path.exists(EP + f"/meta_{LANG}.json") else {}
    _MOOD = _mm.get("music", "")
    for ev in _mm.get("sfx", []):
        seg0 = next((sg for sg in plan if sg["scene"] == ev["scene"]), None)
        if seg0: _SFX.append({**ev, "t": seg0["start"] + ev.get("at", 0.0)})
except Exception:
    pass
_SFX += [dict(e) for e in globals().get("SFX_EXTRA", [])]   # bruitages calés par le scenes.py lui-même (temps absolus « t », ex. un craquement à chaque « POP! »)
SFX_TIMES = [(e["t"], e["type"]) for e in _SFX]
_NOFADE = float(_mm.get("fade", 0.3)) == 0
_CAM = float(_mm.get("cam", 1.0))   # meta « cam » = 0 : pas de zoom/panoramique automatique (les scènes gèrent leur caméra)
_FD = max(0.01, float(_mm.get("fade", 0.3)))   # durée du fondu au noir entre scènes (meta « fade » ; 0.06 ≈ cut sec)
_MUSIC = {"mystery": music_mystery, "upbeat": music_upbeat, "hype": music_hype, "westcoast": music_westcoast, "dramatic": music_dramatic}
mus = np.zeros(len(vo), np.float32) if _MOOD == "none" else _MUSIC.get(_MOOD, music)(len(vo) / SR)
if _mm.get("music_file"):   # musique ORIGINALE générée (ex. Runway, ép. 035 : la nappe « mystery » était inaudible sur téléphone)
    _pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(WD, _mm["music_file"]), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                          capture_output=True, check=True).stdout
    _m = np.frombuffer(_pcm, dtype=np.float32).copy()[:len(vo)]; _m = np.pad(_m, (0, len(vo) - len(_m)))
    _act = np.abs(vo) > 0.02
    _vr = np.sqrt(np.mean(vo[_act] ** 2)) if _act.any() else 0.1
    _m *= _vr * 10 ** (float(_mm.get("music_gain_db", -15)) / 20) / (np.sqrt(np.mean(_m ** 2)) + 1e-9)
    _env = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")   # baisse sous la voix (−4 dB)
    _m *= (1 - 0.37 * np.clip(_env / (_vr * 0.5 + 1e-9), 0, 1)).astype(np.float32)
    _tt = np.arange(len(_m)) / SR; _T = len(_m) / SR
    _m *= np.clip(_tt / 0.3, 0, 1) * np.clip((_T - _tt) / 1.2, 0, 1)
    mus = _m.astype(np.float32)
for _t0, _d, _db in globals().get("MUSIC_DUCK", []):   # (début, durée, dB) : la musique s'efface sous un bruitage clé (ép. 071 : les bâillements)
    _tt = np.arange(len(mus)) / SR
    _w = np.clip((_tt - (_t0 - 0.15)) / 0.15, 0, 1) * np.clip(((_t0 + _d + 0.25) - _tt) / 0.25, 0, 1)
    mus = (mus * (1 - _w * (1 - 10 ** (-abs(_db) / 20)))).astype(np.float32)
if _SFX:   # longueurs alignées sur la voix (int(total*sr) peut donner 1 échantillon de moins que la musique externe)
    _s = sfx_track(len(vo) / SR, _SFX); _s = np.pad(_s, (0, max(0, len(vo) - len(_s))))[:len(vo)]
    mus = np.pad(mus, (0, max(0, len(vo) - len(mus))))[:len(vo)] + _s
if len(mus) < len(vo): mus = np.pad(mus, (0, len(vo) - len(mus)))   # arrondi int(total*sr) : 1 échantillon de moins possible
mixd = vo * 0.95 + mus[:len(vo)]
mixd /= max(1.0, np.max(np.abs(mixd)) / 0.97)
sf.write(WD + f"/audio_{MODE}.wav", mixd, SR)

out = WD + f"/video_{MODE}.mp4"
STILLS = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
# finition « cinéma » appliquée par ffmpeg : halo lumineux (bloom) sur les zones claires, vignette, grain très léger ;
# la vidéo longue est agrandie en 1440p (YouTube attribue alors un meilleur codec/débit, image nettement plus nette).
FINISH = ("format=gbrp,split[a][b];[b]colorlevels=rimin=0.5:gimin=0.5:bimin=0.5,gblur=sigma=%d[g];[a][g]blend=all_mode=screen:all_opacity=0.55,"
          "colorbalance=rs=0.03:bs=0.07:bm=0.03:rh=0.02,eq=saturation=1.75:contrast=1.1:brightness=0.025:gamma=1.06,vibrance=intensity=0.35,vignette=angle=PI/5,noise=alls=2:allf=t" % int(18 * U))
if MODE == "long" and TOTAL <= 330: FINISH += ",scale=2560:1440:flags=lanczos"   # > 5 min 30 : reste en 1080p (fichier < 100 Mo)   # (pas de grain : il alourdit trop le fichier, limite GitHub 100 Mo)
elif MODE == "long": FINISH += ",noise=alls=2:allf=t"
if MODE == "short": FINISH += ",unsharp=5:5:0.5:5:5:0.0"
# séquences filmées (clips générés par IA, meta « finish » = "photo") : finition légère, sinon la peau devient orange
if _mm.get("finish") == "photo":
    FINISH = "eq=saturation=1.12:contrast=1.04,vibrance=intensity=0.18,vignette=angle=PI/5" + (",unsharp=5:5:0.6:5:5:0.0" if MODE == "short" else "")   # Short rendu nativement en 1440×2560, sans grain, léger piqué (demande de Nazik 2026-11-08)
# couleurs exactes (meta « finish » = "flat", ép. 059 : simulation de la vision du chien, la saturation +75 % rendait le brun terne jaune vif)
if _mm.get("finish") == "flat":
    FINISH = "eq=saturation=1.05:contrast=1.04,vignette=angle=PI/5" + (",unsharp=5:5:0.5:5:5:0.0" if MODE == "short" else "")
if "vignette" in _mm:   # meta « vignette » : angle de la vignette ffmpeg (défaut PI/5 ; "PI/9" = bords moins sombres, false = aucune) — ép. 090 v2
    _vg = _mm["vignette"]
    FINISH = FINISH.replace(",vignette=angle=PI/5", (",vignette=angle=%s" % _vg) if _vg else "")
if MODE == "short" and _mm.get("out_size"):   # ex. "1080x1920" : export à la taille demandée (rendu interne 1440×2560)
    FINISH += ",scale=%s:flags=lanczos" % _mm["out_size"].replace("x", ":")
class _N:
    def write(self, b): pass
    def close(self): pass
class _P:
    stdin=_N()
    def wait(self): pass
ff = _P() if STILLS else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", WD + f"/audio_{MODE}.wav", "-vf", FINISH, "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", ("19" if MODE == "long" else "18"), *(["-maxrate", f"{int(_mm.get('maxrate_k', 1500))}k", "-bufsize", f"{2 * int(_mm.get('maxrate_k', 1500))}k"] if MODE == "long" else []), "-pix_fmt", "yuv420p", "-r", str(FPS),
                       "-c:a", "aac", "-b:a", "192k", "-flags:a", "+bitexact", "-fflags", "+bitexact", "-map_metadata", "-1",   # métadonnées neutres (Nazik, 2026-12-05)
                       "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
nf = int(TOTAL * FPS)
for f in (STILLS or range(nf)):
    TNOW = f if STILLS else f / FPS
    seg = next((p for p in plan if p["start"] <= TNOW < p["end"]), plan[-1])
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0, 0, 0); ctx.paint()   # repartir d'une image vide (évite les restes de la scène précédente)
    lt, d = TNOW - seg["start"], seg["end"] - seg["start"]
    # Short : les 2 premières images servent de couverture (Instagram/TikTok prennent la 1re image) :
    # on y montre la scène d'accroche déjà bien avancée (illustration complète) + l'accroche écrite.
    if MODE == "short" and seg is plan[0] and TNOW < 2.0 / FPS: lt = min(d * 0.6, 2.4)
    # mouvement de caméra (zoom lent + léger panoramique, sens alterné d'une scène à l'autre)
    si = plan.index(seg); z = 1 + 0.045 * _CAM * ease(lt / d); px = _CAM * (1 if si % 2 else -1) * 14 * U * (lt / d - 0.5)
    ctx.save(); ctx.translate(CX + px, CY); ctx.scale(z, z); ctx.translate(-CX, -CY)
    SCENES[seg["scene"]](ctx, lt, d)
    ctx.restore()
    for (a, b, s, wt) in (seg["caps"] if ENDCARD_T0 is None or TNOW < ENDCARD_T0 else []):
        if a <= TNOW < b:
            act = None if wt is None else max([0] + [i for i, (u, v) in enumerate(wt) if u <= TNOW + 0.02])
            draw_caption(ctx, s, (TNOW - a) / max(b - a, 1e-6), act); break
    # fondu entre scènes
    fade = min(clamp(lt / _FD), clamp((d - lt) / _FD)) if seg is not plan[0] or lt > _FD else clamp(lt / _FD)
    if MODE == "short" and seg is plan[0]: fade = clamp((d - lt) / _FD)   # Short : pas d'écran noir au départ
    if _NOFADE: fade = 1.0   # meta « fade » = 0 : coupes franches, jamais d'image noire (ni entre les scènes ni à la fin)
    if MODE == "short": draw_hook(ctx, 1 - prog(TNOW, 2.6, 3.2))
    if ENDCARD_T0 is not None and TNOW >= ENDCARD_T0: end_card(ctx, TNOW - ENDCARD_T0, TOTAL - ENDCARD_T0)
    if fade < 1: ctx.set_source_rgba(0, 0, 0, 1 - fade); ctx.paint()
    surf.flush()
    ff.stdin.write(surf.get_data())
    if STILLS: surf.write_to_png(WD + f"/still_{MODE}_{TNOW:05.1f}.png")
    if not STILLS and f % 300 == 0: print(MODE, f, "/", nf, flush=True)
ff.stdin.close(); ff.wait()
# métadonnées neutres sur le fichier livré (demande de Nazik, 2026-12-05) : ni balises d'encodeur ni chaîne « x264 - core … »
if not STILLS: subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "clean_meta.py"), out], check=True)
print("OK", out, TOTAL)
