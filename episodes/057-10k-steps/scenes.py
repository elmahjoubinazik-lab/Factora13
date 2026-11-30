exec(open("engine/photo.py", encoding="utf-8").read())   # load_img, paint, scrim, poster_text
# Épisode 057 (Short seul, 9:16, ≈ 27 s) — « 10,000 Steps a Day Started as an Ad 👟 » (Nazik, 2026-11-30 : « Fais un short
# sur 10k pas par jour », dossier validé, « à poster ce soir »). Fil : le chiffre vient du podomètre japonais manpo-kei (1965) ;
# quand la science l'a testé, le bénéfice plafonne vers 6–8K pas après 60 ans et 8–10K avant (Paluch, Lancet Public Health
# 2022) ; dès ~4 000 pas, association avec une mortalité plus basse (Lee 2019, Banach 2023) ; « slogan… presque juste ».
# Images : Runway (style illustré de la chaîne) ; graphique dessiné ici (schéma simplifié, source affichée).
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
    still(ctx, "s_hook.png", t, d, 1.04, 1.12, 0.5, 0.55)
    scrim(ctx, 0.30, 0.55)
    big(ctx, "10,000 STEPS?", W * 0.46, H * 0.120, 160, GOLD)                 # 2 mots à la 1re seconde
    pill(ctx, "NOT A DOCTOR'S IDEA", W * 0.46, H * 0.205, CORAL, 52, pk(T, max(1.0, WT("hook", "doctors") - 0.3)), fg=WHITE)
    pill(ctx, "A PEDOMETER AD", W * 0.46, H * 0.280, WHITE, 52, pk(T, WT("hook", "sell") - 0.2))
    tag(ctx, y=0.340, a=prog(t, 1.2, 1.6))

def sc_origin(ctx, t, d):
    T = S0("origin") + t
    still(ctx, "s_1965.png", t, d, 1.0, 1.08, 0.5, 0.50)
    scrim(ctx, 0.30, 0.55)
    pill(ctx, "1965 · JAPAN", W * 0.46, H * 0.085, WHITE, 44, pk(T, S0("origin") + 0.05))
    big(ctx, "MANPO-KEI", W * 0.46, H * 0.170, 150, GOLD, pk(T, WT("origin", "manpo-kei") - 0.3))
    pill(ctx, "= “10,000-STEP METER”", W * 0.46, H * 0.250, CYAN, 50, pk(T, WT("origin", "ten-thousand-step") - 0.3))
    tag(ctx, y=0.310)

def benefit_graph(ctx, T):
    """Schéma simplifié : bénéfice (baisse du risque de mort précoce) en fonction des pas par jour ; la courbe monte puis
    plafonne ; zones de plateau 6–8K (60 ans et plus) et 8–10K (moins de 60 ans) d'après Paluch et al., 2022."""
    x0, x1, y0, y1 = W * 0.07, W * 0.85, H * 0.075, H * 0.49
    ka = pk(T, S0("science") + 0.05, 0.4)
    if ka <= 0: return
    rrect(ctx, x0, y0, x1 - x0, y1 - y0, 30 * U); rgba(ctx, (0.02, 0.03, 0.09), 0.86 * ka); ctx.fill()
    text(ctx, "HEALTH BENEFIT vs DAILY STEPS", (x0 + x1) / 2, y0 + 52 * U, 40 * U, WHITE, ka)
    gx0, gx1, gyb, gyt = x0 + 60 * U, x1 - 50 * U, y1 - 120 * U, y0 + 120 * U
    def X(k): return gx0 + (gx1 - gx0) * (k - 2) / 10.0             # k = milliers de pas (2 → 12)
    def Y(v): return gyb - (gyb - gyt) * v
    # zones de plateau
    for lab, a_, b_, col, word in (("60+", 6, 8, GOLD, "six"), ("UNDER 60", 8, 10, CYAN, "younger")):
        kb = pk(T, WT("science", word) - 0.3, 0.4)
        if kb <= 0: continue
        rgba(ctx, col, 0.22 * kb); ctx.rectangle(X(a_), gyt - 10 * U, X(b_) - X(a_), gyb - gyt + 10 * U); ctx.fill()
        text(ctx, lab, (X(a_) + X(b_)) / 2, gyt + 26 * U, 30 * U, col, kb)
        text(ctx, f"{a_}-{b_}K", (X(a_) + X(b_)) / 2, gyb - 34 * U, 34 * U, col, kb)
    # axe
    ctx.set_line_width(4 * U); rgba(ctx, (1, 1, 1), 0.4 * ka); ctx.move_to(gx0, gyb); ctx.line_to(gx1, gyb); ctx.stroke()
    for k in (2, 4, 6, 8, 10, 12):
        text(ctx, f"{k}K", X(k), gyb + 34 * U, 30 * U, SOFT, 0.85 * ka)
    # courbe : monte vite puis plafonne
    kc = prog(T, S0("science") + 0.3, WT("science", "leveled") + 0.4)
    if kc > 0:
        ctx.new_path(); n = 80
        for i in range(n + 1):
            k = 2 + 10 * kc * i / n
            v = 0.92 * (1 - math.exp(-(k - 2) / 2.7))
            (ctx.move_to if i == 0 else ctx.line_to)(X(k), Y(v))
        ctx.set_line_width(11 * U); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        rgba(ctx, GREEN, ka); ctx.stroke()
    text(ctx, "Paluch et al., Lancet Public Health, 2022 · simplified", (x0 + x1) / 2, y1 - 40 * U, 24 * U, SOFT, 0.7 * ka)

def sc_science(ctx, t, d):
    T = S0("science") + t
    still(ctx, "s_park.png", t, d, 1.0, 1.06, 0.5, 0.55)
    scrim(ctx, 0.52, 0.40)
    benefit_graph(ctx, T)
    tag(ctx, "Simplified diagram", y=0.525)

def sc_low(ctx, t, d):
    T = S0("low") + t
    still(ctx, "s_dog.png", t, d, 1.0, 1.07, 0.5, 0.48)
    scrim(ctx, 0.28, 0.55)
    big(ctx, "EVEN ~4,000", W * 0.46, H * 0.120, 140, GREEN, pk(T, WT("low", "four") - 0.3))
    pill(ctx, "LINKED TO LIVING LONGER", W * 0.46, H * 0.205, WHITE, 46, pk(T, WT("low", "living") - 0.3))
    pill(ctx, "vs. barely moving", W * 0.46, H * 0.270, CORAL, 40, pk(T, WT("low", "barely") - 0.3), fg=WHITE)
    tag(ctx, y=0.325)

def sc_end(ctx, t, d):
    T = S0("end") + t
    still(ctx, "s_hook.png", t, d, 1.12, 1.04, 0.5, 0.55)        # retour à l'image 1 : la boucle se referme
    scrim(ctx, 0.30, 0.55)
    e = 1 - pk(T, (ENDCARD_T0 or 1e9) - 0.3, 0.3)                 # les textes s'effacent avant l'écran de fin (moteur)
    big(ctx, "10,000 STEPS?", W * 0.46, H * 0.120, 160, GOLD, e)
    pill(ctx, "A SALES SLOGAN\u2026", W * 0.46, H * 0.205, WHITE, 52, pk(T, S0("end") + 0.05) * e)
    pill(ctx, "\u2026ALMOST RIGHT!", W * 0.46, H * 0.280, GREEN, 56, pk(T, WT("end", "almost") - 0.3) * e)
    small_box(ctx, "10,000 steps \u2248 4-5 miles \u00b7 Not medical advice", 0.345, 30, pk(T, WT("end", "almost") - 0.1) * e)

SCENES = dict(hook=sc_hook, origin=sc_origin, science=sc_science, low=sc_low, end=sc_end)
SHORT_SCENES = ["hook", "origin", "science", "low", "end"]

def cover(ctx):
    """Affiche : « 10,000 STEPS » en très gros, « STARTED AS AN AD », bandeau « WHAT SCIENCE SAYS »."""
    paint(ctx, load_img(os.path.join(IMG, "s_hook.png")), 0.5, 0.58, 1.05)
    scrim(ctx, 0.36, 0.62)
    poster_text(ctx, "10,000", W * 0.46, H * 0.150, 240 * U, GOLD, W * 0.84)
    poster_text(ctx, "STEPS A DAY", W * 0.46, H * 0.235, 130 * U, WHITE, W * 0.80)
    poster_text(ctx, "STARTED AS AN AD", W * 0.46, H * 0.310, 100 * U, CORAL, W * 0.80)
    txt = "WHAT SCIENCE SAYS"; fs = 70 * U; font(ctx, fs)
    if ctx.text_extents(txt).width > W * 0.74: fs *= W * 0.74 / ctx.text_extents(txt).width; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 80 * U; h_ = fs * 1.9; y_ = H * 0.775
    glow(ctx, W * 0.46, y_, w_ * 0.6, GREEN, 0.30)
    rrect(ctx, W * 0.46 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, GREEN, 0.97); ctx.fill()
    text(ctx, txt, W * 0.46, y_, fs, DARK)
    tag(ctx, y=0.370)
