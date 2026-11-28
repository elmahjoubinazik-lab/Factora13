exec(open("engine/photo.py", encoding="utf-8").read())   # load_img, paint, scrim, poster_text
# Épisode 055 (Short seul, 9:16, ≈ 33 s) — « A Lizard Led to Drugs Like Ozempic 🦎 » (sujet de Nazik, 2026-11-28 :
# « Faisons un short sur le GLP-1 » ; dossier en 10 points validé, 1er titre). Fil : le GLP-1 de l'intestin (satiété,
# glycémie) est détruit en ~2 min (DPP-4) ; l'exendine-4 du venin du monstre de Gila (Eng, 1992) dure des heures →
# exénatide, 1er médicament GLP-1 (FDA, 2005) ; les versions actuelles durent ~1 semaine. Nuance tenue : le sémaglutide
# n'est PAS tiré du venin (« the first drug LIKE Ozempic »). Images : Runway (nano-banana-2.1, 9:16, style illustré de la
# chaîne, schémas simplifiés signalés). Voix : Jessica via Runway (eleven_v4). Musique originale Runway.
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

def still(ctx, name, t, d, z0=1.0, z1=1.07, fx=0.5, fy=0.5, a=1.0):
    paint(ctx, load_img(os.path.join(IMG, name)), fx, fy, lerp(z0, z1, clamp(t / max(d, 0.1))), a)

def tag(ctx, s="Illustration", y=0.083, a=1.0):
    if a <= 0: return
    font(ctx, 32 * U); w_ = ctx.text_extents(s).width + 40 * U
    x0, y0 = W * 0.055, H * y
    rrect(ctx, x0, y0 - 25 * U, w_, 50 * U, 25 * U); rgba(ctx, (0.0, 0.0, 0.0), 0.50 * a); ctx.fill()
    text(ctx, s, x0 + 20 * U, y0, 32 * U, (0.92, 0.94, 1.0), 0.92 * a, align="l")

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

def hook_title(ctx, a):
    big(ctx, "FROM THIS", W * 0.46, H * 0.115, 120, WHITE, a)
    big(ctx, "LIZARD", W * 0.46, H * 0.185, 170, GOLD, a)

# ---------------------------------------------------------------- scènes (t local, T absolu)
def sc_hook(ctx, t, d):
    still(ctx, "g_hook.png", t, d, 1.30, 1.38, 0.40, 0.64)
    scrim(ctx, 0.26, 0.55)
    hook_title(ctx, 1.0)                                  # ≤ 3 mots dès la 1re image
    tag(ctx, "Illustration", y=0.255, a=prog(t, 1.2, 1.6))

def sc_gut(ctx, t, d):
    T = S0("gut") + t
    still(ctx, "g_gut.png", t, d, 1.0, 1.07, 0.5, 0.45)
    scrim(ctx, 0.24, 0.45)
    big(ctx, "GLP-1", W * 0.46, H * 0.120, 150, GOLD, pk(T, WT("gut", "GLP-1") - 0.3))
    pill(ctx, "“I'M FULL” SIGNAL", W * 0.46, H * 0.200, WHITE, 46, pk(T, WT("gut", "full") - 0.4))
    tag(ctx, "Simplified diagram", y=0.265)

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
    a = pk(T, S0("fade") + 0.1)
    timer_ring(ctx, W * 0.46, H * 0.135, 112 * U, prog(T, S0("fade") + 0.4, S1("fade") - 0.3), a)
    pill(ctx, "GONE IN ~2 MINUTES", W * 0.46, H * 0.245, CORAL, 50, pk(T, WT("fade", "destroys") - 0.3), fg=WHITE)
    tag(ctx, y=0.305)

def sc_venom(ctx, t, d):
    T = S0("venom") + t
    still(ctx, "g_lab.png", t, d, 1.0, 1.07, 0.5, 0.45)
    scrim(ctx, 0.24, 0.50)
    pill(ctx, "EARLY 1990s", W * 0.46, H * 0.105, WHITE, 42, pk(T, S0("venom") + 0.1))
    pill(ctx, "GILA MONSTER VENOM", W * 0.46, H * 0.170, CORAL, 50, pk(T, WT("venom", "Gila") - 0.3))
    pill(ctx, "LASTS HOURS", W * 0.46, H * 0.235, GREEN, 54, pk(T, WT("venom", "hours") - 0.5))
    tag(ctx, y=0.295)

def sc_week(ctx, t, d):
    T = S0("week") + t
    still(ctx, "g_week.png", t, d, 1.15, 1.22, 0.45, 0.60)
    scrim(ctx, 0.30, 0.55)
    pill(ctx, "2005: FIRST GLP-1 DRUG", W * 0.46, H * 0.105, GOLD, 48, pk(T, S0("week") + 0.2))
    ys = H * 0.185
    t_ = (S0("week") + 0.9, S0("week") + 1.5, WT("week", "Today's") - 0.1)     # la frise est complète dès « Today's versions »
    for j, (s_, col) in enumerate((("2 MIN", CORAL), ("HOURS", GREEN), ("1 WEEK", CYAN))):
        x_ = W * (0.20 + 0.26 * j)
        pill(ctx, s_, x_, ys, col, 46, pk(T, t_[j]), fg=DARK)
        if j < 2:
            ka = pk(T, t_[j + 1] - 0.15)
            if ka > 0: text(ctx, "→", x_ + W * 0.13, ys, 56 * U, WHITE, ka)
    tag(ctx, y=0.255)

def sc_end(ctx, t, d):
    T = S0("end") + t
    still(ctx, "g_hook.png", t, d, 1.38, 1.30, 0.40, 0.64)        # retour à l'image 1 : la boucle se referme
    scrim(ctx, 0.26, 0.55)
    hook_title(ctx, pk(T, WT("end", "lizard") - 0.4, 0.5))
    k = pk(T, END_T - 1.8, 0.4)
    if k > 0:
        for s_, y_, sz in (("Not medical advice", 0.262, 32), ("FACTORA", 0.305, 40)):
            font(ctx, sz * U); w_ = ctx.text_extents(s_).width + 44 * U; h_ = sz * 1.6 * U
            rrect(ctx, W * 0.46 - w_ / 2, H * y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, (0.0, 0.0, 0.0), 0.62 * k); ctx.fill()
            text(ctx, s_, W * 0.46, H * y_, sz * U, (0.95, 0.96, 1.0), 0.95 * k)

SCENES = dict(hook=sc_hook, gut=sc_gut, fade=sc_fade, venom=sc_venom, week=sc_week, end=sc_end)
SHORT_SCENES = ["hook", "gut", "fade", "venom", "week", "end"]

def cover(ctx):
    """Affiche TikTok/Instagram : « OZEMPIC » en très gros, « + THIS LIZARD », bandeau « WHAT'S THE LINK? »."""
    paint(ctx, load_img(os.path.join(IMG, "g_hook.png")), 0.40, 0.62, 1.30)
    scrim(ctx, 0.34, 0.62)
    # Nazik (2026-11-28) : « je veux qqch qui mentionne Ozempic » → OZEMPIC d'abord, en très gros ; le lien reste une question
    poster_text(ctx, "OZEMPIC", W * 0.46, H * 0.175, 230 * U, GOLD, W * 0.84)
    poster_text(ctx, "+ THIS LIZARD", W * 0.46, H * 0.270, 130 * U, WHITE, W * 0.80)
    txt = "WHAT'S THE LINK?"; fs = 74 * U; font(ctx, fs)
    if ctx.text_extents(txt).width > W * 0.74: fs *= W * 0.74 / ctx.text_extents(txt).width; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 80 * U; h_ = fs * 1.9; y_ = H * 0.775
    glow(ctx, W * 0.46, y_, w_ * 0.6, GREEN, 0.30)
    rrect(ctx, W * 0.46 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, GREEN, 0.97); ctx.fill()
    text(ctx, txt, W * 0.46, y_, fs, DARK)
    tag(ctx, y=0.330)
