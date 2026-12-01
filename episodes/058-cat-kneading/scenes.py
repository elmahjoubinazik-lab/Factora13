exec(open("engine/photo.py", encoding="utf-8").read())   # load_img, paint, scrim, poster_text, frame
# Épisode 058 (Short seul, 9:16, ≈ 25 s) — « Your Cat Kneads Like a Newborn Kitten 🐱 ». Demande de Nazik (2026-12-01) :
# accroche dès la 1re seconde, chat hyper mignon aux grands yeux, un plan nouveau au moins toutes les ~2 s, gros titres
# colorés, et un enseignement à retenir. Fil : le pétrissage vient de la tétée (les chatons poussent le ventre de leur mère
# pour faire venir le lait) ; l'adulte le garde quand il se sent en sécurité et content ; les coussinets ont des glandes
# odorantes (marquage) ; leçon : si les griffes font mal, ne pas le repousser, poser une couverture (signe de confiance).
# Images : Runway (nano-banana-2.1, 9:16, même chat de référence), 4 clips gen-4.5. Voix : Jessica via Runway (eleven_v4).
# Musique originale Runway. L'écran de fin (chouette, LIKE, SUBSCRIBE) est ajouté par le moteur.
import json as _json, re as _re

_TLL = _json.load(open(EP + "/build/timeline.json", encoding="utf-8"))
_TL = {sg["scene"]: sg for sg in _TLL}
_FIRST = _TLL[0]["scene"]
def S0(sc): return 0.0 if sc == _FIRST else _TL[sc]["start"]
def S1(sc): return _TL[sc]["end"]
def WT(sc, word):
    """Instant estimé d'un mot (proportionnel aux caractères : la voix « files » n'a pas d'horodatage par mot)."""
    for se in _TL[sc]["sents"]:
        m = _re.search(r"(?<![\w'])" + _re.escape(word) + r"(?![\w'])", se["text"], _re.I)
        if m: return se["start"] + (se["end"] - se["start"]) * m.start() / max(1, len(se["text"]))
    return S0(sc)
def lerp(a, b, k): return a + (b - a) * k
def pk(T, a, dur=0.30): return prog(T, a, a + dur)
DARK = (0.02, 0.03, 0.08)
PINKY = (1.0, 0.42, 0.70)
IMG = os.path.join(RW, "img")
_EC = {}
def emo(n):
    if n not in _EC: _EC[n] = cairo.ImageSurface.create_from_png(os.path.join(IMG, f"emo_{n}.png"))
    return _EC[n]

def draw_emoji(ctx, n, x, y, h, a=1.0):
    """Émoji (Noto Color, avec transparence) centré en (x, y), hauteur h, contour blanc « autocollant »."""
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

# ---------------------------------------------------------------- découpage en plans (≤ ~2 s chacun)
# src : ("img", fichier, z0, z1, fx, fy) ou ("clip", nom, départ dans le clip, z, fx, fy)
def _shots():
    h_its, h_new = WT("hook", "It's"), WT("hook", "newborn")
    return [
        (0.0,                      ("img", "c_hero.png", 1.18, 1.08, 0.5, 0.40)),       # image 1 : grands yeux, plein cadre
        (0.85,                     ("clip", "hero", 0.4, 1.06, 0.5, 0.45)),            # il pétrit la couverture
        (h_its - 0.05,             ("clip", "paws", 0.3, 1.05, 0.5, 0.55)),            # gros plan des pattes
        (h_new - 0.15,             ("clip", "newborn", 1.3, 1.04, 0.5, 0.45)),         # le nouveau-né
        (S0("milk"),               ("clip", "nursing", 0.3, 1.06, 0.5, 0.58)),         # la tétée
        (WT("milk", "belly") - 0.1, ("img", "c_kitpaws.png", 1.05, 1.18, 0.45, 0.50)),  # petites pattes sur le ventre
        (S0("safe"),               ("clip", "hero", 2.6, 1.10, 0.5, 0.40)),            # adulte : yeux plissés de bonheur
        (WT("safe", "when") - 0.1, ("img", "c_lap.png", 1.04, 1.16, 0.40, 0.55)),       # sur les genoux, câlin
        (S0("scent"),              ("clip", "paws", 2.9, 1.12, 0.5, 0.55)),            # les pattes
        (WT("scent", "scent") - 0.15, ("img", "c_beans.png", 1.02, 1.14, 0.45, 0.42)), # coussinets + traînée de parfum
        (WT("scent", "so") - 0.1,  ("clip", "hero", 1.0, 1.18, 0.5, 0.55)),            # chaque poussée
        (WT("scent", "you're") - 0.15, ("img", "c_hero.png", 1.45, 1.55, 0.5, 0.40)),  # gros plan des yeux : « you're mine »
        (S0("lesson"),             ("img", "c_claws.png", 1.04, 1.12, 0.45, 0.55)),     # aïe, les griffes
        (WT("lesson", "don't") - 0.1, ("img", "c_claws.png", 1.55, 1.65, 0.45, 0.42)), # son regard innocent
        (WT("lesson", "Grab") - 0.1, ("img", "c_blanket.png", 1.04, 1.14, 0.5, 0.52)), # la couverture
        (WT("lesson", "It's") - 0.15, ("img", "c_hero.png", 1.08, 1.18, 0.5, 0.40)),  # retour à l'image 1 (boucle) + la leçon
    ]
SHOTS = _shots()
def draw_shot(ctx, T):
    i = max(j for j, (t0, _) in enumerate(SHOTS) if T >= t0 or j == 0)
    t0, src = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else S1("lesson") + 3.0
    lt = T - t0; k = clamp(lt / max(t1 - t0, 0.1))
    punch = 1 + (0.08 if i else 0.0) * math.exp(-lt * 9)                 # « coup de zoom » à chaque coupe
    if src[0] == "img":
        _, f, z0, z1, fx, fy = src
        paint(ctx, load_img(os.path.join(IMG, f)), fx, fy, lerp(z0, z1, k) * punch)
    else:
        _, n, off, z, fx, fy = src
        paint(ctx, frame(n, off + lt), fx, fy, z * (1 + 0.04 * k) * punch)

# ---------------------------------------------------------------- titres (temps absolu T)
def titles(ctx, T):
    e = 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3)    # tout s'efface avant l'écran de fin du moteur
    if e <= 0: return
    Y1, Y2 = H * 0.122, H * 0.205
    def show(a, b): return pk(T, a) * (1 - pk(T, b - 0.12, 0.12)) * e
    h_its, h_new = WT("hook", "It's"), WT("hook", "newborn")
    title(ctx, "BISCUITS?", Y1, 170, GOLD, show(-1, h_new - 0.15) if T >= 0 else 0, "cookie")
    title(ctx, "NOPE!", Y2, 130, CORAL, show(WT("hook", "isn't"), h_new - 0.15), "cross")
    title(ctx, "NEWBORN", Y1, 165, WHITE, show(h_new - 0.2, S1("hook")))
    title(ctx, "MODE", Y2, 165, PINKY, show(h_new + 0.05, S1("hook")), "bottle")
    title(ctx, "BABY KITTENS", Y1, 140, WHITE, show(S0("milk"), S1("milk")))
    title(ctx, "PUSH = MILK", Y2, 140, CYAN, show(WT("milk", "make") - 0.2, S1("milk")), "milk")
    title(ctx, "GROWN CATS TOO", Y1, 128, WHITE, show(S0("safe"), S1("safe")), "cat")
    title(ctx, "SAFE + HAPPY", Y2, 140, GREEN, show(WT("safe", "safe") - 0.25, S1("safe")), "hearteyes")
    title(ctx, "THEIR PAWS", Y1, 150, WHITE, show(S0("scent"), WT("scent", "scent") - 0.15), "paw")
    title(ctx, "SCENT GLANDS", Y1, 140, GOLD, show(WT("scent", "scent") - 0.15, WT("scent", "you're") - 0.15), "sparkles")
    title(ctx, "EVERY PUSH SAYS", Y2, 120, WHITE, show(WT("scent", "so"), WT("scent", "you're") - 0.15))
    title(ctx, "YOU'RE MINE", Y1 + H * 0.02, 175, PINKY, show(WT("scent", "you're") - 0.2, S1("scent")), "paw")
    title(ctx, "CLAWS HURT?", Y1, 150, CORAL, show(S0("lesson"), WT("lesson", "Grab") - 0.1), "grimace")
    title(ctx, "DON'T PUSH AWAY", Y2, 125, WHITE, show(WT("lesson", "don't") - 0.15, WT("lesson", "Grab") - 0.1), "no")
    title(ctx, "GRAB A BLANKET", Y1, 140, GREEN, show(WT("lesson", "Grab") - 0.15, WT("lesson", "It's") - 0.15), "check")
    # la leçon, en grand, jusqu'à l'écran de fin
    tl = WT("lesson", "It's") - 0.2
    title(ctx, "KNEADING", Y1, 185, GOLD, pk(T, tl) * e)
    title(ctx, "= TRUST", Y2 + H * 0.01, 185, PINKY, pk(T, tl + 0.25) * e, "heart")

def hearts(ctx, T, t0, n=9, a=1.0):
    """Cœurs qui montent autour du chat (moment « you're mine » et leçon)."""
    if T < t0 or a <= 0: return
    for i in range(n):
        ph = (T - t0) * 0.55 + i / n; ph -= math.floor(ph)
        side = (i * 0.618) % 1; x = W * (0.04 + 0.14 * side if i % 2 else 0.80 + 0.12 * side); y = H * (0.66 - 0.36 * ph)   # sur les côtés : jamais sur le visage
        draw_emoji(ctx, "hearts" if i % 2 else "heart", x + 18 * U * math.sin(T * 3 + i), y, (58 + 22 * (i % 3)) * U, a * min(1, ph * 4) * (1 - ph))

def sc_all(ctx, t, d, sc):
    T = S0(sc) + t
    if TNOW < 2.0 / FPS: T = TNOW        # 1res images = l'image 1 (le moteur montre sinon l'accroche « avancée »)
    draw_shot(ctx, T)
    scrim(ctx, 0.30, 0.62)
    if sc == "scent": hearts(ctx, T, WT("scent", "you're") - 0.15, 7)
    if sc == "lesson": hearts(ctx, T, WT("lesson", "It's") - 0.15, 9, 1 - pk(T, (globals().get("ENDCARD_T0") or 1e9) - 0.3, 0.3))
    titles(ctx, T)

def _mk(sc): return lambda ctx, t, d: sc_all(ctx, t, d, sc)
SCENES = {sc: _mk(sc) for sc in ("hook", "milk", "safe", "scent", "lesson")}
SHORT_SCENES = ["hook", "milk", "safe", "scent", "lesson"]

def cover(ctx):
    """Affiche = le titre choisi par Nazik (2026-12-01) : « CATS KNEAD / BECAUSE OF / THIS 🍪 », flèche rouge vers les pattes
    qui pétrissent (le « this » sans donner la réponse), bandeau « IT STARTS AT BIRTH »."""
    paint(ctx, load_img(os.path.join(IMG, "c_hero.png")), 0.5, 0.44, 1.10)
    scrim(ctx, 0.40, 0.74)
    poster_text(ctx, "CATS KNEAD", W * 0.46, H * 0.140, 170 * U, WHITE, W * 0.86)
    poster_text(ctx, "BECAUSE OF", W * 0.46, H * 0.222, 140 * U, GOLD, W * 0.80)
    font(ctx, 190 * U); tw = ctx.text_extents("THIS").width; eh = 190 * U * 0.95
    ew = emo("cookie").get_width() * eh / emo("cookie").get_height()
    x0 = W * 0.46 - (tw + ew + 40 * U) / 2
    poster_text(ctx, "THIS", x0 + tw / 2, H * 0.318, 190 * U, PINKY)
    draw_emoji(ctx, "cookie", x0 + tw + 40 * U + ew / 2, H * 0.314, eh)
    red_arrow(ctx, W * 0.90, H * 0.385, W * 0.72, H * 0.690, bend=0.32, width=30)    # vers la patte qui pétrit
    txt = "IT STARTS AT BIRTH"; fs = 70 * U; font(ctx, fs)
    if ctx.text_extents(txt).width > W * 0.74: fs *= W * 0.74 / ctx.text_extents(txt).width; font(ctx, fs)
    w_ = ctx.text_extents(txt).width + 80 * U; h_ = fs * 1.9; y_ = H * 0.815
    glow(ctx, W * 0.46, y_, w_ * 0.6, GOLD, 0.35)
    rrect(ctx, W * 0.46 - w_ / 2, y_ - h_ / 2, w_, h_, h_ / 2); rgba(ctx, GOLD, 0.97); ctx.fill()
    text(ctx, txt, W * 0.46, y_, fs, DARK)
