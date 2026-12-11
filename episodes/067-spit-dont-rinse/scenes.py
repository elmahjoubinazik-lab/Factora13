exec(open("engine/photo.py", encoding="utf-8").read())   # paint, frame, load_img, scrim, poster_text (images Runway)
# Épisode 067 (Short seul, 9:16, ≈ 35 s) — « You've Been Brushing Wrong 🪥 », VERSION RÉALISTE RUNWAY.
# Demande de Nazik (2026-12-11) : « pas convaincue » par la version dessinée (commit 5cf1b07, jamais publiée) → images et clips
# Runway (images clés nano-banana-3 9:16 2K, clips gen-4.5 5 s), sans aucun visage (mains, objets, gros plans seulement).
# Faits (sources dans meta_en.json) : le NHS conseille de cracher sans rincer, car l'eau dilue le fluor concentré laissé par le
# dentifrice et réduit son effet ; même chose pour le bain de bouche (à prendre à un autre moment, ex. après le déjeuner) ;
# l'ADA confirme : laisser le fluor agir aide l'émail à résister aux acides ; si l'on rince, attendre 15 à 20 min.
# Voix : Jessica (ElevenLabs via Runway eleven_v4, une phrase par fichier dans build/rw/voice) ; mots horodatés = build/words.json
# (faster-whisper, corrigé à la main sur « spit, don't rinse » et « Want to rinse? Wait » ; add_words.py les ajoute à timeline.json).
# Clips : build/clips/c_<nom>/ (engine/clips.py, vitesse réelle) ; images clés : build/rw/key_<nom>.png.

import json as _json
_W = _json.load(open(EP + "/build/words.json", encoding="utf-8"))
def WT(word, n=0, end=False):
    hits = [(a, b) for w, a, b in _W if w == word.lower()]
    if n >= len(hits): return 1e9
    return hits[n][1] if end else hits[n][0]
def WTm(word, n=0, d=0.05): return WT(word, n) - d
_TLL = _json.load(open(EP + "/build/timeline.json", encoding="utf-8"))
_TL = {sg["scene"]: sg for sg in _TLL}
def S0(sc): return 0.0 if sc == _TLL[0]["scene"] else _TL[sc]["start"]
def S1(sc): return _TL[sc]["end"]
def lerp(a, b, k): return a + (b - a) * k
def pk(T, a, dur=0.30): return prog(T, a, a + dur)

DARK = (0.02, 0.03, 0.08)
YEL = (1.0, 0.84, 0.08)
RED = (0.96, 0.16, 0.22)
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
    """Petite mention discrète (« Simplified illustration », sources), sous les sous-titres."""
    if a <= 0: return
    font(ctx, 30 * U); w_ = ctx.text_extents(s).width + 40 * U
    x0, y0 = W * 0.055, H * 0.785
    rrect(ctx, x0, y0 - 24 * U, w_, 48 * U, 24 * U); rgba(ctx, (0.0, 0.0, 0.0), 0.55 * a); ctx.fill()
    text(ctx, s, x0 + 20 * U, y0, 30 * U, (0.94, 0.95, 1.0), 0.95 * a, align="l")

def pop(T, t0, dur=0.30): return ease(clamp((T - t0) / dur)) * (1 + 0.12 * math.sin(math.pi * clamp((T - t0) / dur)))

def ring(ctx, x, y, rx, ry, T, k=1.0, col=RED):
    """Cercle rouge (ellipse) qui se dessine autour d'un détail, contour blanc."""
    if k <= 0: return
    pul = 1.0 + 0.035 * math.sin(T * 8)
    ctx.save(); ctx.translate(x, y); ctx.scale(rx * pul, ry * pul)
    ctx.new_path(); ctx.arc(0, 0, 1, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(k * 1.2)); ctx.restore()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(34 * U); rgba(ctx, WHITE, 0.95); ctx.stroke_preserve(); ctx.set_line_width(20 * U); rgba(ctx, col, 1); ctx.stroke()

def timer_ring(ctx, x, y, r, T, kk, a=1.0):
    """Minuteur en surimpression : l'arc vert avance de 0 à 20 min, la fenêtre 15–20 min s'allume en jaune, compteur au centre."""
    if a <= 0: return
    ctx.push_group()
    glow(ctx, x, y, r * 1.5, CYAN, 0.30)
    circle(ctx, x, y, r * 1.06, WHITE, 0.95)
    circle(ctx, x, y, r, DARK, 0.86)
    a0 = -math.pi / 2; mins = 20 * clamp(kk); a1 = a0 + mins / 60 * 2 * math.pi
    ctx.new_path(); ctx.arc(x, y, r * 0.84, a0, a0 + 2 * math.pi); ctx.set_line_width(r * 0.16); rgba(ctx, WHITE, 0.14); ctx.stroke()
    if mins > 0.05:
        ctx.new_path(); ctx.arc(x, y, r * 0.84, a0, a1); ctx.set_line_width(r * 0.16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, GREEN, 1); ctx.stroke()
    if mins > 15:
        ctx.new_path(); ctx.arc(x, y, r * 0.84, a0 + 15 / 60 * 2 * math.pi, a1); ctx.set_line_width(r * 0.16); rgba(ctx, YEL, 1); ctx.stroke()
    for i in range(12):
        an = a0 + i * math.pi / 6
        ctx.new_path(); ctx.move_to(x + 0.66 * r * math.cos(an), y + 0.66 * r * math.sin(an)); ctx.line_to(x + 0.72 * r * math.cos(an), y + 0.72 * r * math.sin(an))
        ctx.set_line_width(6 * U); rgba(ctx, WHITE, 0.7); ctx.stroke()
    text(ctx, f"{int(round(mins))}", x, y - 0.06 * r, 0.62 * r, YEL if mins > 15 else WHITE)
    text(ctx, "MIN", x, y + 0.36 * r, 0.20 * r, WHITE, 0.9)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---------------------------------------------------------------- cadrage des images (même calcul que paint())
def _place(sw, sh, fx, fy, zoom):
    s = max(W / sw, H / sh) * zoom * 1.03
    fx = min(max(fx, CX / (sw * s)), 1 - CX / (sw * s)); fy = min(max(fy, CY / (sh * s)), 1 - CY / (sh * s))
    return s, fx, fy
def to_scr(px, py, fx, fy, zoom, sw=1440, sh=2560):
    """Point (px, py) de l'image (fractions) → position à l'écran, pour poser un repère sur un objet de la photo."""
    s, fx, fy = _place(sw, sh, fx, fy, zoom)
    return CX + (px - fx) * sw * s, CY + (py - fy) * sh * s, s

def CL(name, off=0.0, speed=1.0, fx=0.5, fy=0.5, z=(1.0, 1.04), over=None):
    """Plan filmé : le clip c_<name> à partir de `off` s (vitesse `speed`), recadré (fx, fy) avec un zoom lent z0 → z1."""
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        paint(ctx, frame("c_" + name, off + lt * speed), fx, fy, zz)
        if over: over(ctx, T, lt, k, fx, fy, zz)
    return d

def KF(name, fx=0.5, fy=0.5, z=(1.0, 1.06), over=None):
    """Plan fixe : l'image clé key_<name>.png avec un zoom lent (Ken Burns)."""
    def d(ctx, T, lt, k):
        zz = lerp(z[0], z[1], ease(k))
        im = load_img(os.path.join(RW, f"key_{name}.png"))
        paint(ctx, im, fx, fy, zz)
        if over: over(ctx, T, lt, k, fx, fy, zz, im.get_width(), im.get_height())
    return d

# repères (positions mesurées sur les images : fractions de l'image)
GLASS_CLIP = (0.397, 0.232, 0.133, 0.104)     # verre d'eau sur la 1re image du clip c_hook (centre x, y ; demi-largeur, demi-hauteur), mesuré
GLASS_KEY = GLASS_CLIP                         # même position sur key_hook.png
RING_K = 1.06

def over_glass_ring(t_on, cross_on=None, g=GLASS_CLIP):
    def o(ctx, T, lt, k, fx, fy, zz, sw=1440, sh=2560):
        x, y, s = to_scr(g[0], g[1], fx, fy, zz, sw, sh)
        rx, ry = g[2] * sw * s * RING_K, g[3] * sh * s * RING_K
        ring(ctx, x, y, rx, ry, T, pk(T, t_on, 0.35))
        if cross_on is not None and T >= cross_on:
            draw_emoji(ctx, "cross", x + rx * 0.62, y - ry * 0.70, 210 * U * pop(T, cross_on))
    return o

def over_timer(t0, t1):
    def o(ctx, T, lt, k, fx, fy, zz, sw=1440, sh=2560):
        timer_ring(ctx, W * 0.46, H * 0.445, W * 0.21, T, prog(T, t0, t1), pk(T, t0 - 0.05, 0.25))
    return o

# ---------------------------------------------------------------- repères temporels (voix)
A_wrong = WTm("wrong"); A_entire = WTm("entire"); A_its = WTm("it's"); A_two = WTm("two"); A_sec = WTm("seconds")
B_fl = WTm("fluoride"); B_cav = WTm("cavity"); B_paste = WTm("toothpaste"); B_left = WTm("left"); B_enam = WTm("enamel"); B_acid = WTm("acids"); B_cavs = WTm("cavities")
C_but = WTm("but"); C_water = WTm("water"); C_dil = WTm("dilutes"); C_sends = WTm("sends"); C_drain = WTm("drain")
D_that = WTm("that's"); D_dent = WTm("dentists"); D_spit = WTm("spit", 0); D_rinse = WTm("rinse", 1); D_spit2 = WTm("spit", 1); D_leave = WTm("leave")
E_same = WTm("same"); E_mw = WTm("mouthwash"); E_use = WTm("use"); E_after = WTm("after"); E_want = WTm("want"); E_wait = WTm("wait"); E_fif = WTm("fifteen"); E_min = WTm("minutes")
F_spit = WTm("spit", 2); F_dont = WTm("don't", 1); F_send = WTm("send"); F_rinses = WTm("rinses")
SRC = "Advice: NHS · American Dental Association"
SIMPL = "Simplified illustration"
TAGS = [(B_left, C_but, SIMPL), (D_that, D_spit, SRC), (D_leave, E_same, SIMPL)]

# ---------------------------------------------------------------- plans (un nouveau cadrage toutes les ≤ 2 s)
SHOTS = [
    (0.0,      CL("hook", 0.0, 1.0, z=(1.0, 1.05))),                                          # on se brosse les dents, le verre d'eau attend
    (A_entire, CL("hook", A_entire + 0.05, 1.0, 0.46, 0.50, z=(1.10, 1.16))),                    # le verre en main
    (A_its,    KF("hook", 0.40, 0.24, z=(1.92, 2.10), over=over_glass_ring(A_two))),            # « the last two seconds » : le verre, entouré (zoom marqué)
    (B_fl,     CL("paste", 0.0, 1.0, z=(1.0, 1.06))),                                         # le dentifrice et son fluor
    (B_paste,  CL("paste", 1.4, 1.0, 0.45, 0.38, z=(1.32, 1.40))),
    (B_left,   CL("tooth", 0.0, 0.75, z=(1.0, 1.05))),                                        # le film de fluor sur la dent
    (B_enam,   KF("tooth", 0.50, 0.45, z=(1.22, 1.30))),
    (B_acid,   CL("tooth", 0.25, 1.0, 0.50, 0.26, z=(1.40, 1.48))),                             # les gouttes d'acide rebondissent sur le film
    (B_cavs,   KF("tooth", 0.50, 0.60, z=(1.06, 1.12))),
    (C_but,    CL("gulp", 0.0, 0.55, 0.45, 0.40, z=(1.15, 1.22))),                               # une grande gorgée d'eau
    (C_dil,    CL("drain", 0.0, 1.0, z=(1.0, 1.06))),                                         # l'eau emporte le fluor
    (C_sends,  CL("drain", 2.2, 1.0, 0.50, 0.50, z=(1.35, 1.48))),
    (D_that,   KF("dentist", 0.5, 0.45, z=(1.04, 1.14))),                                     # le dentiste
    (D_spit,   CL("spit", 0.0, 1.0, z=(1.0, 1.06))),                                          # on crache
    (D_rinse,  KF("hook", 0.40, 0.24, z=(2.05, 2.12), over=over_glass_ring(-1, D_rinse + 0.05))),   # « don't rinse » : verre ❌
    (D_spit2,  CL("spit", 0.6, 0.9, 0.42, 0.58, z=(1.22, 1.30))),                               # la mousse dans le lavabo
    (D_leave,  KF("tooth", 0.5, 0.45, z=(1.0, 1.08))),                                        # le reste du fluor reste sur la dent
    (E_same,   KF("mouthwash", 0.45, 0.55, z=(1.0, 1.06))),                                   # bain de bouche
    (E_use,    KF("mouthwash", 0.36, 0.62, z=(1.40, 1.48))),
    (E_after,  KF("lunch", 0.5, 0.55, z=(1.0, 1.08))),                                        # après le déjeuner
    (E_want,   KF("timer", 0.80, 0.70, z=(1.65, 1.72))),                                      # envie de rincer ? le verre attend
    (E_wait,   KF("timer", 0.55, 0.70, z=(1.10, 1.16), over=over_timer(E_wait, E_min + 0.3))),  # attendre 15 à 20 min
    (E_min,    KF("timer", 0.55, 0.72, z=(1.24, 1.28), over=over_timer(E_wait, E_min + 0.3))),
    (F_spit,   CL("spit", 0.0, 0.7, 0.45, 0.55, z=(1.08, 1.14))),                               # l'enseignement
    (F_send,   KF("hook", 0.40, 0.20, z=(2.28, 2.34), over=over_glass_ring(F_send, F_send + 0.25))),   # le verre, barré (plus bas, sous le bandeau)
    (F_rinses, CL("hook", 0.0, 0.5, z=(1.0, 1.04))),                                          # retour à l'image 1 (boucle)
]

def draw_shot(ctx, T):
    i = max(j for j, (t0, _) in enumerate(SHOTS) if T >= t0 or j == 0)
    t0, fn = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else S1("lesson") + 3.0
    lt = max(0.0, T - t0); k = clamp(lt / max(t1 - t0, 0.1))
    punch = 1 + (0.06 if i else 0.0) * math.exp(-lt * 9)
    ctx.save(); ctx.translate(CX, CY); ctx.scale(punch, punch); ctx.translate(-CX, -CY)
    fn(ctx, T, lt, k)
    ctx.restore()

# ---------------------------------------------------------------- titres (temps absolu T)
def titles(ctx, T):
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    if e <= 0: return
    Y1, Y2 = H * 0.105, H * 0.185
    def show(a, b): return (1.0 if a <= 0 and T < b - 0.12 else pk(T, a)) * (1 - pk(T, b - 0.12, 0.12)) * e
    title(ctx, "YOU'RE BRUSHING", Y1, 175, WHITE, show(-1, A_its), "brush")
    title(ctx, "WRONG", Y2, 250, CORAL, show(A_wrong, A_its), "cross")
    title(ctx, "THE LAST", Y1, 210, WHITE, show(A_its, B_fl))
    title(ctx, "2 SECONDS", Y2, 210, YEL, show(A_two, B_fl), "stopwatch")
    title(ctx, "FLUORIDE", Y1, 230, CYAN, show(B_fl, B_left))
    title(ctx, "CAVITY FIGHTER", Y2, 160, WHITE, show(B_cav, B_left), "muscle")
    title(ctx, "LEFT ON", Y1, 220, WHITE, show(B_left, B_enam))
    title(ctx, "YOUR TEETH", Y2, 200, YEL, show(WTm("teeth", 1), B_enam), "sparkles")
    title(ctx, "STRONGER", Y1, 220, CYAN, show(B_enam, C_but))
    title(ctx, "ENAMEL", Y2, 210, WHITE, show(B_enam, B_acid), "shield")
    title(ctx, "VS ACIDS", Y2, 210, GREEN, show(B_acid, C_but), "angry")
    title(ctx, "ONE BIG RINSE", Y1, 180, WHITE, show(C_but, C_sends), "splash")
    title(ctx, "DILUTES IT", Y2, 200, CORAL, show(C_dil, C_sends), "drop")
    title(ctx, "DOWN THE", Y1, 210, WHITE, show(C_sends, D_that))
    title(ctx, "DRAIN", Y2, 250, CYAN, show(C_drain, D_that), "cyclone")
    title(ctx, "DENTISTS SAY", Y1, 190, YEL, show(D_that, D_spit), "tooth")
    title(ctx, "SPIT", Y1, 250, GREEN, show(D_spit, D_leave), "check")
    title(ctx, "DON'T RINSE", Y2, 200, CORAL, show(D_rinse, D_leave), "cross")
    title(ctx, "LEAVE", Y1, 240, WHITE, show(D_leave, E_same))
    title(ctx, "THE REST", Y2, 210, YEL, show(WTm("rest"), E_same), "sparkles")
    title(ctx, "MOUTHWASH", Y1, 210, CYAN, show(E_same, E_want), "lotion")
    title(ctx, "NOT RIGHT AFTER", Y2, 150, CORAL, show(E_mw, E_use), "cross")
    title(ctx, "ANOTHER TIME", Y2, 170, YEL, show(E_use, E_after), "clock")
    title(ctx, "AFTER LUNCH", Y2, 180, GREEN, show(E_after, E_want), "sandwich")
    title(ctx, "WANT TO RINSE?", Y1, 170, WHITE, show(E_want, E_wait), "thinking")
    title(ctx, "WAIT", Y1, 250, YEL, show(E_wait, F_spit))
    title(ctx, "15 TO 20 MIN", Y2, 210, CYAN, show(E_fif, F_spit), "hourglass")
    # l'enseignement, en grand jusqu'à l'écran de fin
    title(ctx, "SPIT", Y1, 250, GREEN, show(F_spit, 1e9), "check")
    title(ctx, "DON'T RINSE", Y2, 200, CORAL, show(F_dont, 1e9), "cross")
    if T >= F_send:
        pill(ctx, "SEND THIS TO SOMEONE WHO RINSES", W * 0.46, H * 0.252, CYAN, 40, pk(T, F_send) * e, emoji="point")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.62)
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    for a, b, s in TAGS:
        if a <= T < b: tag(ctx, s, e)
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "fluor", "rinse", "fix", "bonus", "lesson")}
SHORT_SCENES = ["hook", "fluor", "rinse", "fix", "bonus", "lesson"]

def cover(ctx):
    """Affiche : la 1re image (brosse moussante + verre d'eau), le verre entouré et barré ❌ ;
    « YOU'RE BRUSHING WRONG ❌ » + bandeau « THE LAST 2 SECONDS ⏱️ ». Essentiel entre 14 % et 86 % de H (grilles Instagram / TikTok)."""
    T = 0.42
    im = load_img(os.path.join(RW, "key_hook.png")); sw, sh = im.get_width(), im.get_height()
    fx, fy, zz = 0.50, 0.40, 1.20            # le verre descend sous la bande des 14 % (grilles Instagram / TikTok)
    paint(ctx, im, fx, fy, zz)
    g = GLASS_KEY
    x, y, s = to_scr(g[0], g[1], fx, fy, zz, sw, sh)
    rx, ry = g[2] * sw * s * RING_K, g[3] * sh * s * RING_K
    g2 = cairo.LinearGradient(0, H * 0.60, 0, H); g2.add_color_stop_rgba(0, 0, 0.01, 0.02, 0); g2.add_color_stop_rgba(1, 0, 0.01, 0.02, 0.70)
    ctx.rectangle(0, H * 0.60, W, H * 0.40); ctx.set_source(g2); ctx.fill()
    ring(ctx, x, y, rx, ry, T, 1.0)
    draw_emoji(ctx, "cross", x + rx * 0.70, y - ry * 0.62, 230 * U)
    poster_text(ctx, "YOU'RE BRUSHING", W * 0.5, H * 0.640, 150 * U, WHITE, W * 0.92)
    font(ctx, 250 * U); tw = ctx.text_extents("WRONG").width; eh = 230 * U
    ew = emo("cross").get_width() * eh / emo("cross").get_height() + 36 * U
    f = min(1.0, W * 0.92 / (tw + ew)); x0 = W * 0.5 - (tw + ew) * f / 2
    poster_text(ctx, "WRONG", x0 + tw * f / 2, H * 0.730, 250 * U * f, CORAL)
    draw_emoji(ctx, "cross", x0 + tw * f + ew * f - (ew * f - 36 * U * f) / 2, H * 0.725, eh * f)
    pill(ctx, "THE LAST 2 SECONDS", W * 0.5, H * 0.820, YEL, 62, 1.0, emoji="stopwatch")
