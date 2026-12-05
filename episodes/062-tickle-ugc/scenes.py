exec(open("engine/photo.py", encoding="utf-8").read())   # paint, frame, scrim, poster_text
# Épisode 062 (Short seul, 9:16, ≈ 30 s) — 1er UGC IA (demande de Nazik, 2026-12-05 : « créons un UGC IA ») :
# « Why can't you tickle yourself? » présenté face caméra par une animatrice FICTIVE générée par IA (selfie au lit, le soir),
# voix Jessica (Runway eleven_v4), lèvres synchronisées par l'animation de visage de Runway sur la même piste de voix.
# Deux prises de la même voix → montage « deux caméras » : WIDE (tête et épaules) et CLOSE (gros plan), un plan ≤ ~2 s.
# Prépa : prep_talk.py (recadrage 9:16 qui suit le visage) → build/clips/wide, build/clips/close ; image du robot = rw/robot.png.
# Faits : le cervelet prédit les conséquences sensorielles de nos propres mouvements et atténue la sensation (Blakemore,
# Wolpert & Frith, Nature Neuroscience 1998 ; Nature 2000) ; robot : un délai de 100 à 300 ms entre le mouvement et le
# contact rend l'auto-chatouillement plus chatouilleux (Blakemore, Frith & Wolpert, J. Cogn. Neurosci. 1999).
# Mention IA : petite pastille « AI HOST » en permanence + description + cases IA des plateformes.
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
def pk(T, a, dur=0.30): return prog(T, a, a + dur)

DARK = (0.02, 0.03, 0.08)
YEL = (1.0, 0.84, 0.08)
IMG = os.path.join(RW, "img")
_FACE = {n: _json.load(open(os.path.join(CLIPS, n, "face.json"))) for n in ("wide", "close") if os.path.exists(os.path.join(CLIPS, n, "face.json"))}

# ---------------------------------------------------------------- émojis + gros titres (repris de l'ép. 061)
_EC = {}
def emo(n):
    if n not in _EC: _EC[n] = cairo.ImageSurface.create_from_png(os.path.join(IMG, f"emo_{n}.png"))
    return _EC[n]

def draw_emoji(ctx, n, x, y, h, a=1.0):
    if a <= 0: return
    s_ = emo(n); k = h / s_.get_height()
    ctx.save(); ctx.translate(x - s_.get_width() * k / 2, y - h / 2); ctx.scale(k, k)
    ctx.set_source_rgba(1, 1, 1, 0.95 * a)
    for i in range(12):
        ang = 2 * math.pi * i / 12; ctx.mask_surface(s_, 5 * math.cos(ang), 5 * math.sin(ang))
    ctx.set_source_surface(s_, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(a)
    ctx.restore()

def title(ctx, s, y, size, col, k, emoji=None, maxw=None):
    """Gros titre qui « claque » (zoom avec rebond), émoji à droite ; centré à 0,46 W (interface Shorts à droite)."""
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

def small_tag(ctx, s, x, y, a=1.0, size=30):
    """Petite mention discrète (« AI HOST », « Simplified illustration »)."""
    if a <= 0: return
    font(ctx, size * U); w_ = ctx.text_extents(s).width + 40 * U
    rrect(ctx, x, y - 24 * U, w_, 48 * U, 24 * U); rgba(ctx, (0.0, 0.0, 0.0), 0.55 * a); ctx.fill()
    text(ctx, s, x + 20 * U, y, size * U, (0.94, 0.95, 1.0), 0.95 * a, align="l")

# ---------------------------------------------------------------- plans
def host(src, zoom=1.0, lift=0.0):
    """Animatrice (prise `src`), zoom centré sur le visage ; `lift` remonte le visage dans le cadre (place des sous-titres)."""
    def fn(ctx, T, lt, k):
        i = max(0, min(len(_FACE[src]) - 1, int(T * 30)))
        fx, fy, _ = _FACE[src][i]
        z = zoom * (1 + 0.025 * k)   # léger travelling avant pendant le plan
        paint(ctx, frame(src, T), fx, fy + lift if z > 1.001 else 0.5, z)
    return fn

def robot(zoom=1.0, fx=0.5, fy=0.5, drift=0.04):
    """Image du robot (illustration simplifiée de l'expérience), lent zoom."""
    def fn(ctx, T, lt, k):
        paint(ctx, load_img(os.path.join(RW, "robot.png")), fx, fy, zoom * (1 + drift * k))
        _TAG[0] = "Simplified illustration"
    return fn

def meter(ctx, T, a, x, y):
    """Jauge « FEELING » : 5 barres qui s'éteignent une à une (le cerveau baisse le volume)."""
    if a <= 0: return
    lvl = 5 - 4 * clamp((T - WT("turns")) / max(WT("down", end=True) - WT("turns"), 0.3))
    w_, h_ = 600 * U, 200 * U
    rrect(ctx, x - w_ / 2, y - h_ / 2, w_, h_, 40 * U); rgba(ctx, (0.03, 0.03, 0.10), 0.78 * a); ctx.fill()
    text(ctx, "FEELING", x - 120 * U, y, 50 * U, WHITE, a)
    for j in range(5):
        on = clamp(lvl - j); col = GREEN if j < 2 else (YEL if j < 4 else CORAL)
        bh = (40 + 22 * j) * U; bx = x + 20 * U + j * 52 * U
        rrect(ctx, bx, y + 60 * U - bh, 36 * U, bh, 8 * U); rgba(ctx, col, (0.18 + 0.82 * on) * a); ctx.fill()

_TAG = [None]
A_ = WT("right", 0) - 0.02          # « Right now. »
B_ = WT("go") - 0.02                # « Go ahead! »
C_ = WT("nothing") - 0.10           # rire + « Nothing, right? »
D_ = WT("right", 1) - 0.02
E_ = WT("that's") - 0.02            # « That's because your brain… »
F_ = WT("spoiler") - 0.02
G_ = WT("every") - 0.02
H_ = WT("predicts") - 0.02
I_ = WT("and", 0) - 0.02            # « …and turns the feeling down. »
J_ = WT("scientists") - 0.02
K_ = WT("tickle", 1) - 0.02         # « tickle robot »
L_ = WT("add") - 0.02
M_ = WT("and", 1) - 0.02            # « …and it starts to tickle! »
N_ = WT("tickle", 2) - 0.02
O_ = WT("tickle", 3) - 0.10       # « A tickle only works… »
P_ = WT("brain", 1) - 0.02
Q_ = WT("send") - 0.02
R_ = WT("person") - 0.02

SHOTS = [(0.0, host("wide", 1.0)),
         (A_, host("close", 1.10, 0.06)),
         (B_, host("wide", 1.22, 0.05)),
         (C_, host("close", 1.10, 0.06)),
         (D_, host("wide", 1.0)),
         (E_, host("wide", 1.30, 0.06)),
         (F_, host("close", 1.10, 0.06)),
         (G_, host("wide", 1.0)),
         (H_, host("wide", 1.35, 0.06)),
         (I_, host("close", 1.10, 0.06)),
         (J_, robot(1.0, 0.5, 0.5)),
         (K_, robot(1.45, 0.47, 0.60)),
         (L_, robot(1.15, 0.55, 0.45)),
         (M_, host("close", 1.10, 0.06)),
         (N_, host("wide", 1.20, 0.05)),
         (O_, host("wide", 1.0)),
         (P_, host("wide", 1.28, 0.06)),
         (Q_, host("close", 1.10, 0.06)),
         (R_, host("wide", 1.0))]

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
    Y1, Y2 = H * 0.115, H * 0.195
    def show(a, b): return (1.0 if a <= 0 and T < b - 0.12 else pk(T, a)) * (1 - pk(T, b - 0.12, 0.12)) * e
    title(ctx, "TICKLE", Y1, 250, YEL, show(-1, A_))
    title(ctx, "YOURSELF", Y2 + 25 * U, 200, WHITE, show(-1, A_), "hush")
    title(ctx, "RIGHT NOW", Y1, 200, WHITE, show(A_, B_), "point")
    title(ctx, "GO!", Y1, 260, GREEN, show(B_, C_))
    title(ctx, "NOTHING?", Y1, 210, CORAL, show(C_, E_), "neutral")
    title(ctx, "YOUR BRAIN", Y1, 190, PINK, show(E_ + 0.7, G_), "brain")
    title(ctx, "IS A SPOILER!", Y2, 150, YEL, show(F_, G_))
    title(ctx, "YOU MOVE", Y1, 200, CYAN, show(WT("move") - 0.05, H_))
    title(ctx, "IT PREDICTS", Y1, 190, PURPLE, show(H_, I_), "crystal")
    title(ctx, "WHAT YOU'LL FEEL", Y2, 120, WHITE, show(WT("feel") - 0.25, I_))
    title(ctx, "TURNS IT DOWN", Y1, 170, CORAL, show(I_, J_), "mute")
    meter(ctx, T, show(I_, J_), W * 0.46, H * 0.26)
    title(ctx, "SCIENTISTS TESTED IT", Y1, 140, WHITE, show(J_, K_))
    title(ctx, "TICKLE ROBOT", Y1, 190, CYAN, show(K_, L_), "robot")
    title(ctx, "+ TINY DELAY", Y1, 190, YEL, show(WT("delay") - 0.1, M_), "timer")
    title(ctx, "A SPLIT SECOND", Y2, 120, WHITE, show(WT("fraction") - 0.1, M_))
    title(ctx, "IT TICKLES!", Y1, 210, GREEN, show(N_ - 0.3, O_), "laugh")
    # enseignement concret, en grand jusqu'à l'écran de fin
    title(ctx, "NO SURPRISE", Y1, 200, YEL, show(O_ + 0.05, 1e9))
    title(ctx, "= NO TICKLE", Y2, 175, CORAL, show(P_, 1e9), "hush")
    if T >= Q_:
        pill(ctx, "SEND THIS TO", W * 0.46, H * 0.285, CYAN, 54, pk(T, Q_) * e, emoji="phone")
    if T >= R_:
        pill(ctx, "YOUR MOST TICKLISH FRIEND", W * 0.46, H * 0.355, WHITE, 46, pk(T, R_) * e, emoji="rofl")

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW
    _TAG[0] = None
    draw_shot(ctx, T)
    scrim(ctx, 0.27, 0.45)
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)
    small_tag(ctx, "AI HOST", W * 0.055, H * 0.035, 0.9 * e, 28)
    if _TAG[0]: small_tag(ctx, _TAG[0], W * 0.055, H * 0.690, e)
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "nothing", "why", "robot", "lesson")}
SHORT_SCENES = ["hook", "nothing", "why", "robot", "lesson"]

def cover(ctx):
    """Affiche : l'animatrice (plan large, sourire en coin) + « YOU CAN'T TICKLE / YOURSELF 🤭 » + bandeau « HERE'S WHY »."""
    paint(ctx, load_img(os.path.join(CLIPS, "wide", "0001.jpg")), 0.5, 0.5, 1.0)
    scrim(ctx, 0.40, 0.70)
    g = cairo.LinearGradient(0, H * 0.70, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    ctx.rectangle(0, H * 0.70, W, H * 0.30); ctx.set_source(g); ctx.fill()
    poster_text(ctx, "YOU CAN'T", W * 0.5, H * 0.170, 190 * U, WHITE, W * 0.90)
    poster_text(ctx, "TICKLE", W * 0.5, H * 0.262, 230 * U, YEL, W * 0.90)
    font(ctx, 200 * U); tw = ctx.text_extents("YOURSELF").width; eh = 190 * U
    ew = emo("hush").get_width() * eh / emo("hush").get_height() + 40 * U
    f = min(1.0, W * 0.92 / (tw + ew)); x0 = W * 0.5 - (tw + ew) * f / 2
    poster_text(ctx, "YOURSELF", x0 + tw * f / 2, H * 0.350, 200 * U * f, CORAL)
    draw_emoji(ctx, "hush", x0 + tw * f + 40 * U * f + (ew - 40 * U) * f / 2, H * 0.347, eh * f)
    pill(ctx, "HERE'S WHY", W * 0.5, H * 0.80, YEL, 80, 1.0, emoji="brain")
    small_tag(ctx, "AI HOST", W * 0.055, H * 0.035, 0.9, 28)
