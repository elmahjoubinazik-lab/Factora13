exec(open("engine/photo.py", encoding="utf-8").read())   # load_img, paint, scrim, poster_text
# Épisode 056 (Short seul, 9:16, ≈ 33 s) — « How Ozempic Really Works 💉 » (Nazik, 2026-11-28 : « l'explication n'est pas
# claire… pas de lézard… comment fonctionne Ozempic » ; dossier validé, 1er titre). Remplace l'angle du lézard (ép. 055,
# resté privé). Une idée par plan : Ozempic copie le GLP-1 (hormone de l'intestin) → 3 effets numérotés sur le corps
# (cerveau : satiété ; estomac : plus lent ; pancréas : glycémie ↓) → le GLP-1 naturel disparaît en ~2 min → graphique
# dessiné « signal de satiété » sur une semaine (pics de 2 min contre Ozempic qui reste haut) → limites (nausée, reprise de
# poids à l'arrêt) → boucle. Images : Runway (style illustré de la chaîne), repères et graphique dessinés ici.
import json as _json, re as _re

_TLL = _json.load(open(EP + "/build/timeline.json", encoding="utf-8"))
_TL = {sg["scene"]: sg for sg in _TLL}
_FIRST = _TLL[0]["scene"]
END_T = _TLL[-1]["end"] + 0.6
def S0(sc): return 0.0 if sc == _FIRST else _TL[sc]["start"]
def S1(sc): return _TL[sc]["end"]
def WT(sc, word):
    """Instant estimé d'un mot (proportionnel aux caractères : la voix « files » n'a pas d'horodatage par mot)."""
    for se in _TL[sc]["sents"]:
        m = _re.search(r"(?<![\w-])" + _re.escape(word) + r"(?![\w-])", se["text"], _re.I)
        if m: return se["start"] + (se["end"] - se["start"]) * m.start() / max(1, len(se["text"]))
    return S0(sc)
def lerp(a, b, k): return a + (b - a) * k
def pk(T, a, dur=0.35): return prog(T, a, a + dur)
DARK = (0.02, 0.03, 0.08)
IMG = os.path.join(RW, "img")
SOFT = (0.92, 0.94, 1.0)

def still(ctx, name, t, d, z0=1.0, z1=1.07, fx=0.5, fy=0.5, a=1.0):
    paint(ctx, load_img(os.path.join(IMG, name)), fx, fy, lerp(z0, z1, clamp(t / max(d, 0.1))), a)

def img_xy(name, px, py, fx=0.5, fy=0.5, zoom=1.0):
    """Position à l'écran d'un point (px, py) de l'image (fractions), avec le même cadrage que paint()."""
    surf = load_img(os.path.join(IMG, name)); sw, sh = surf.get_width(), surf.get_height()
    s = max(W / sw, H / sh) * zoom * 1.03
    fx = min(max(fx, CX / (sw * s)), 1 - CX / (sw * s)); fy = min(max(fy, CY / (sh * s)), 1 - CY / (sh * s))
    return CX + (px - fx) * sw * s, CY + (py - fy) * sh * s

def tag(ctx, s="Illustration", y=0.083, a=1.0):
    if a <= 0: return
    font(ctx, 32 * U); w_ = ctx.text_extents(s).width + 40 * U
    x0, y0 = W * 0.055, H * y
    rrect(ctx, x0, y0 - 25 * U, w_, 50 * U, 25 * U); rgba(ctx, (0.0, 0.0, 0.0), 0.50 * a); ctx.fill()
    text(ctx, s, x0 + 20 * U, y0, 32 * U, SOFT, 0.92 * a, align="l")

def pill(ctx, s, x, y, col, size=50, k=1.0, fg=DARK):
    if k <= 0: return
    sc_ = 0.6 + 0.4 * ease(k) + 0.08 * math.sin(math.pi * clamp(k))
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    font(ctx, size * U); w_ = ctx.text_extents(s).width + 64 * U; h_ = size * 1.6 * U
    if w_ > W * 0.84:
        size *= W * 0.84 / w_; font(ctx, size * U); w_ = ctx.text_extents(s).width + 64 * U; h_ = size * 1.6 * U
    glow(ctx, 0, 0, w_ * 0.7, col, 0.35 * k)
    rrect(ctx, -w_ / 2, -h_ / 2, w_, h_, h_ / 2); rgba(ctx, col, 0.97 * k); ctx.fill()
    text(ctx, s, 0, 0, size * U, fg, k)
    ctx.restore()

def big(ctx, s, x, y, size, col, a=1.0, maxw=None):
    if a <= 0: return
    ctx.push_group(); poster_text(ctx, s, x, y, size * U, col, maxw or W * 0.80); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def small_box(ctx, s, y, sz, k):
    if k <= 0: return
    font(ctx, sz * U); w_ = ctx.text_extents(s).width + 44 * U; h_ = sz * 1.6 * U
    rrect(ctx, W * 0.46 - w_ / 2, H * y - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0.0, 0.0, 0.0), 0.62 * k); ctx.fill()
    text(ctx, s, W * 0.46, H * y, sz * U, SOFT, 0.95 * k)

# ---------------------------------------------------------------- scènes (t local, T absolu)
def sc_hook(ctx, t, d):
    T = S0("hook") + t
    still(ctx, "o_hook.png", t, d, 1.05, 1.12, 0.45, 0.48)
    scrim(ctx, 0.28, 0.55)
    big(ctx, "OZEMPIC", W * 0.46, H * 0.125, 200, GOLD)                       # 1 mot à la 1re seconde
    pill(ctx, "DOESN'T BURN FAT", W * 0.46, H * 0.215, CORAL, 56, pk(T, max(1.0, WT("hook", "burn") - 0.2)), fg=WHITE)
    pill(ctx, "IT COPIES A HORMONE", W * 0.46, H * 0.290, WHITE, 46, pk(T, WT("hook", "copies") - 0.2))
    tag(ctx, y=0.345, a=prog(t, 1.2, 1.6))

def sc_gut(ctx, t, d):
    T = S0("gut") + t
    still(ctx, "g_gut.png", t, d, 1.0, 1.07, 0.5, 0.45)
    scrim(ctx, 0.24, 0.45)
    big(ctx, "GLP-1", W * 0.46, H * 0.115, 150, GOLD, pk(T, WT("gut", "GLP-1") - 0.3))
    pill(ctx, "THE “I'M FULL” MESSENGER", W * 0.46, H * 0.195, WHITE, 44, pk(T, WT("gut", "full") - 0.5))
    tag(ctx, "Simplified diagram", y=0.260)

ORG = (("brain", 0.50, 0.14, "I'M FULL", GOLD, 92), ("stomach", 0.545, 0.56, "STOMACH SLOWER", CYAN, 72),
       ("pancreas", 0.535, 0.665, "BLOOD SUGAR \u2193", GREEN, 58))
def sc_organs(ctx, t, d):
    """Les 3 effets du GLP-1 : un cercle numéroté sur chaque organe + une légende numérotée à gauche (lisible, hors sous-titres)."""
    T = S0("organs") + t
    FX, FY, Z = 0.5, 0.53, 1.0
    still(ctx, "o_organs.png", t, d, Z, Z, FX, FY)
    starts = (S0("organs") + 0.05, WT("organs", "slows") - 0.2, WT("organs", "blood") - 0.3)
    lx, ly0, dy = W * 0.05, H * 0.265, H * 0.068
    kt = pk(T, S0("organs") + 0.05)
    if kt > 0: text(ctx, "WHAT GLP-1 DOES", lx + 6 * U, ly0 - dy * 0.95, 40 * U, WHITE, kt, align="l")
    for j, ((nm, px, py, lab, col, rr), t0) in enumerate(zip(ORG, starts)):
        k = pk(T, t0, 0.4)
        if k <= 0: continue
        x, y = img_xy("o_organs.png", px, py, FX, FY, Z)
        r = rr * U
        glow(ctx, x, y, r * 1.6, col, 0.35 * k)
        ctx.new_path(); ctx.arc(x, y, r * (0.8 + 0.2 * ease(k)), 0, 2 * math.pi); ctx.set_line_width(8 * U); rgba(ctx, col, k); ctx.stroke()
        bx, by = x + r * 0.78, y - r * 0.78
        circle(ctx, bx, by, 28 * U, col, k); text(ctx, str(j + 1), bx, by, 34 * U, DARK, k)
        # légende : « n  ÉTIQUETTE »
        yy = ly0 + j * dy
        font(ctx, 42 * U); w_ = ctx.text_extents(lab).width + 110 * U; h_ = 70 * U
        rrect(ctx, lx, yy - h_ / 2, w_, h_, h_ / 2); rgba(ctx, col, 0.96 * k); ctx.fill()
        circle(ctx, lx + 38 * U, yy, 24 * U, DARK, k); text(ctx, str(j + 1), lx + 38 * U, yy, 32 * U, col, k)
        text(ctx, lab, lx + 72 * U, yy, 42 * U, DARK, k, align="l")
    tag(ctx, "Simplified diagram", y=0.600)

def timer_ring(ctx, x, y, r, k, a):
    """Chrono circulaire qui se vide (k : 0 → 1) : le GLP-1 naturel disparaît en ~2 minutes."""
    if a <= 0: return
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); rgba(ctx, (0.02, 0.02, 0.06), 0.72 * a); ctx.fill()
    ctx.set_line_width(16 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path(); ctx.arc(x, y, r - 10 * U, 0, 2 * math.pi); rgba(ctx, (1, 1, 1), 0.15 * a); ctx.stroke()
    rest = max(0.001, 1 - k)
    ctx.new_path(); ctx.arc(x, y, r - 10 * U, -math.pi / 2, -math.pi / 2 + 2 * math.pi * rest); rgba(ctx, CORAL, a); ctx.stroke()
    secs = int(round(120 * rest))
    text(ctx, f"{secs // 60}:{secs % 60:02d}", x, y, 64 * U, WHITE, a)

def sc_fade(ctx, t, d):
    T = S0("fade") + t
    still(ctx, "g_fade.png", t, d, 1.0, 1.08, 0.5, 0.50)
    scrim(ctx, 0.26, 0.50)
    timer_ring(ctx, W * 0.46, H * 0.135, 112 * U, prog(T, S0("fade") + 0.4, S1("fade") - 0.3), pk(T, S0("fade") + 0.05))
    pill(ctx, "GONE IN ~2 MINUTES", W * 0.46, H * 0.245, CORAL, 50, pk(T, WT("fade", "destroys") - 0.3), fg=WHITE)
    tag(ctx, y=0.305)

def signal_graph(ctx, T):
    """Graphique dessiné (schéma simplifié) : « signal de satiété » sur une semaine. Pics naturels de ~2 min après
    chaque repas (corail) contre Ozempic qui reste haut toute la semaine (vert)."""
    x0, x1, y0, y1 = W * 0.09, W * 0.83, H * 0.085, H * 0.45       # cadre du panneau (bord droit libre pour l'interface)
    ka = pk(T, S0("week") + 0.05, 0.4)
    if ka <= 0: return
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 30 * U); rgba(ctx, (0.02, 0.03, 0.09), 0.86 * ka); ctx.fill()
    text(ctx, "“I'M FULL” SIGNAL", (x0 + x1) / 2, y0 + 55 * U, 46 * U, WHITE, ka)
    gx0, gx1, gyb, gyt = x0 + 50 * U, x1 - 40 * U, y1 - 110 * U, y0 + 130 * U   # zone du tracé
    ctx.set_line_width(4 * U); rgba(ctx, (1, 1, 1), 0.35 * ka)
    ctx.move_to(gx0, gyb); ctx.line_to(gx1, gyb); ctx.stroke()
    days = ("M", "T", "W", "T", "F", "S", "S")
    for i, dd in enumerate(days):
        text(ctx, dd, gx0 + (i + 0.5) * (gx1 - gx0) / 7, gyb + 34 * U, 30 * U, SOFT, 0.8 * ka)
    # pics naturels : 3 repas par jour, retombent aussitôt
    kn = prog(T, S0("week") + 0.2, S0("week") + 1.6)
    n = 21
    for i in range(int(n * kn)):
        xm = gx0 + (i + 0.5) * (gx1 - gx0) / n
        h = (gyb - gyt) * 0.45
        ctx.new_path(); ctx.move_to(xm - 5 * U, gyb); ctx.line_to(xm, gyb - h); ctx.line_to(xm + 5 * U, gyb)
        ctx.set_line_width(4 * U); ctx.set_line_join(cairo.LINE_JOIN_ROUND); rgba(ctx, CORAL, 0.95 * ka); ctx.stroke()
    # Ozempic : monte puis reste haut toute la semaine
    kg = prog(T, WT("week", "lasts") - 0.3, WT("week", "signal") + 0.2)
    if kg > 0:
        yh = gyt + 8 * U; xe = gx0 + (gx1 - gx0) * kg
        glow(ctx, (gx0 + xe) / 2, yh, max(1.0, (xe - gx0) * 0.5), GREEN, 0.22)
        ctx.new_path(); ctx.move_to(gx0, gyb)
        steps = 60
        for s_ in range(steps + 1):
            xx = gx0 + (xe - gx0) * s_ / steps
            u = (xx - gx0) / (gx1 - gx0)
            yy = gyb - (gyb - yh) * min(1.0, u / 0.06)
            ctx.line_to(xx, yy)
        ctx.set_line_width(12 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, GREEN, 1.0); ctx.stroke()
    # légende
    ly = y1 - 48 * U
    kl1 = pk(T, S0("week") + 0.5); kl2 = pk(T, WT("week", "lasts") - 0.1)
    if kl1 > 0:
        circle(ctx, gx0 + 12 * U, ly, 12 * U, CORAL, kl1)
        text(ctx, "YOUR GLP-1: ~2 MIN", gx0 + 34 * U, ly, 32 * U, CORAL, kl1, align="l")
    if kl2 > 0:
        lx = (gx0 + gx1) / 2 + 40 * U
        circle(ctx, lx, ly, 12 * U, GREEN, kl2)
        text(ctx, "OZEMPIC: ~1 WEEK", lx + 22 * U, ly, 32 * U, GREEN, kl2, align="l")

def sc_week(ctx, t, d):
    T = S0("week") + t
    still(ctx, "g_week.png", t, d, 1.15, 1.22, 0.45, 0.60)
    scrim(ctx, 0.50, 0.45)
    signal_graph(ctx, T)
    tag(ctx, "Simplified diagram", y=0.485)

def sc_catch(ctx, t, d):
    T = S0("catch") + t
    still(ctx, "o_nausea.png", t, d, 1.0, 1.07, 0.55, 0.45)
    scrim(ctx, 0.26, 0.50)
    pill(ctx, "THE CATCH", W * 0.46, H * 0.090, WHITE, 42, pk(T, S0("catch") + 0.05))
    pill(ctx, "NAUSEA IS COMMON", W * 0.46, H * 0.160, CORAL, 52, pk(T, WT("catch", "nausea") - 0.3), fg=WHITE)
    pill(ctx, "STOP → WEIGHT OFTEN RETURNS", W * 0.46, H * 0.230, GOLD, 44, pk(T, WT("catch", "stop") - 0.3))
    tag(ctx, y=0.290)

def sc_end(ctx, t, d):
    T = S0("end") + t
    still(ctx, "o_hook.png", t, d, 1.12, 1.05, 0.45, 0.48)       # retour à l'image 1 : la boucle se referme
    scrim(ctx, 0.28, 0.55)
    big(ctx, "OZEMPIC", W * 0.46, H * 0.125, 200, GOLD)
    pill(ctx, "TURNS DOWN HUNGER", W * 0.46, H * 0.215, GREEN, 56, pk(T, WT("end", "turns") - 0.3))
    k = pk(T, END_T - 1.8, 0.4)
    small_box(ctx, "Not medical advice", 0.285, 32, k)
    small_box(ctx, "FACTORA", 0.330, 40, k)

SCENES = dict(hook=sc_hook, gut=sc_gut, organs=sc_organs, fade=sc_fade, week=sc_week, catch=sc_catch, end=sc_end)
SHORT_SCENES = ["hook", "gut", "organs", "fade", "week", "catch", "end"]

def cover(ctx):
    """Affiche : « OZEMPIC » en très gros, « HOW IT REALLY WORKS », bandeau « IT'S NOT FAT BURNING »."""
    paint(ctx, load_img(os.path.join(IMG, "o_hook.png")), 0.45, 0.50, 1.05)
    scrim(ctx, 0.34, 0.62)
    poster_text(ctx, "OZEMPIC", W * 0.46, H * 0.170, 230 * U, GOLD, W * 0.84)
    poster_text(ctx, "HOW IT REALLY WORKS", W * 0.46, H * 0.255, 100 * U, WHITE, W * 0.80)
    txt = "IT'S NOT FAT BURNING"; fs = 70 * U; font(ctx, fs)
    if ctx.text_extents(txt).width > W * 0.74: fs *= W * 0.74 / ctx.text_extents(txt).width; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 80 * U; h_ = fs * 1.9; y_ = H * 0.775
    glow(ctx, W * 0.46, y_, w_ * 0.6, CORAL, 0.30)
    rrect(ctx, W * 0.46 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, CORAL, 0.97); ctx.fill()
    text(ctx, txt, W * 0.46, y_, fs, WHITE)
    tag(ctx, y=0.315)
