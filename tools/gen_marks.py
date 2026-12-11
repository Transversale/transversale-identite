"""Génère les marques SVG des trois pistes « mix » de Transversale.

Usage : python gen_marks.py <dossier_polices> <dossier_sortie>
Dépendances : fonttools, uharfbuzz. Polices : YoungSerif.ttf, Archivo.ttf, Anybody.ttf
(Google Fonts, OFL). Les textes des logotypes sont vectorisés : les SVG ne dépendent
d'aucune police installée.

Les coups de pinceau sont tirés d'un générateur à graine fixe : chaque trait a son
épaisseur qui gonfle puis maigrit, un départ arrondi et une fin sèche en poils.
"""
import math
import os
import random
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- couleurs
INK = "#1E0B12"        # encre prune presque noire
PAPER = "#FFFFFF"
# piste 1 (héritée de la première proposition, réchauffée)
P1 = dict(brique="#2D1D16", terracotta="#D9481C", ocre="#F29A1F", sarcelle="#0B8F96", prune="#4A1230")
# piste 2
P2 = dict(vermillon="#E5310F", orange="#FF8A1F", prune="#3A0B24", rose="#F6C4D6")
# piste 3 : une couleur par projet
P3 = [
    ("Potlatch Orchestra", "#E5310F"),
    ("L'Épicerie Musicale", "#FF8A1F"),
    ("Canti d'Acqua", "#0B8F96"),
    ("Caliban et la Macrale", "#3A0B24"),
    ("Un Dimanche au Soleil", "#FFC21A"),
    ("Ateliers Voix et Rythmes", "#C8175D"),
    ("Lutherie Récup'", "#9A5428"),
    ("Balade Contes et Musique", "#3C7A35"),
    ("IMANA", "#2741A6"),
]


# ---------------------------------------------------------------- outils
def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
    return x, y


def smooth(points, closed=True):
    """Catmull-Rom -> courbes de Bézier."""
    n = len(points)
    d = f"M{f(points[0][0])} {f(points[0][1])}"
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        if closed:
            p0, p3 = points[(i - 1) % n], points[(i + 2) % n]
        else:
            p0, p3 = points[max(0, i - 1)], points[min(n - 1, i + 2)]
        p1 = points[i]
        p2 = points[(i + 1) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d + ("Z" if closed else "")


def brush(a, b, w, seed, bend=0.0, swell=0.18, dry=0.45, square=0.0, steps=22):
    """Un coup de pinceau de a vers b, épaisseur w.

    bend : flèche de la courbe (en fraction de la longueur, signe = côté)
    swell : gonflement du milieu
    dry : longueur des poils secs à la fin (en fraction de w)
    square : 0 = départ rond, 1 = départ coupé net (pinceau plat)
    """
    r = random.Random(seed)
    L = math.dist(a, b)
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -dy, dx
    c1 = (a[0] + dx * L * 0.33 + nx * L * bend, a[1] + dy * L * 0.33 + ny * L * bend)
    c2 = (a[0] + dx * L * 0.66 + nx * L * bend * 0.6, a[1] + dy * L * 0.66 + ny * L * bend * 0.6)
    left, right = [], []
    drift = 0.0
    for i in range(steps + 1):
        t = i / steps
        p = bez(a, c1, c2, b, t)
        q = bez(a, c1, c2, b, min(1, t + 0.01)) if t < 1 else p
        if t >= 1:
            q0 = bez(a, c1, c2, b, 0.99)
            tx, ty = p[0] - q0[0], p[1] - q0[1]
        else:
            tx, ty = q[0] - p[0], q[1] - p[1]
        tl = math.hypot(tx, ty) or 1
        tx, ty = tx / tl, ty / tl
        mx, my = -ty, tx
        drift += r.uniform(-0.025, 0.025) * w
        drift *= 0.7
        prof = (0.86 + swell * math.sin(math.pi * min(1, t * 1.35))) * (1 - 0.28 * t**4)
        wl = w / 2 * prof * (1 + r.uniform(-0.035, 0.035))
        wr = w / 2 * prof * (1 + r.uniform(-0.035, 0.035))
        left.append((p[0] + mx * (wl + drift), p[1] + my * (wl + drift)))
        right.append((p[0] - mx * (wr - drift), p[1] - my * (wr - drift)))
    # départ arrondi (ou coupé)
    ex, ey = -dx, -dy
    start = []
    w0 = math.dist(left[0], right[0]) / 2
    for k in range(1, 6):
        ang = math.pi * k / 6
        rad = w0 * (0.85 - 0.55 * square) * r.uniform(0.92, 1.05)
        cx, cy = (left[0][0] + right[0][0]) / 2, (left[0][1] + right[0][1]) / 2
        px = cx - nx * math.cos(ang) * w0 + ex * math.sin(ang) * rad
        py = cy - ny * math.cos(ang) * w0 + ey * math.sin(ang) * rad
        start.append((px, py))
    # fin sèche : poils de longueurs inégales
    tip = []
    nb = r.randint(3, 5)
    pe = right[-1]
    pl = left[-1]
    cuts = sorted(r.uniform(0.12, 0.88) for _ in range(nb - 1))
    edges = [0.0] + cuts + [1.0]
    for k in range(nb):
        s0, s1 = edges[k], edges[k + 1]
        sm = (s0 + s1) / 2
        bx = pl[0] + (pe[0] - pl[0]) * sm
        by = pl[1] + (pe[1] - pl[1]) * sm
        ext = w * dry * (0.35 + 0.65 * math.sin(math.pi * sm)) * r.uniform(0.45, 1.1)
        tip.append((bx + dx * ext, by + dy * ext))
        if k < nb - 1:
            bx2 = pl[0] + (pe[0] - pl[0]) * s1
            by2 = pl[1] + (pe[1] - pl[1]) * s1
            back = w * dry * r.uniform(-0.1, 0.3)
            tip.append((bx2 + dx * back, by2 + dy * back))
    # chemin : bord gauche, poils (polyligne), bord droit retour, départ
    d = smooth(left, closed=False)
    for p in [left[-1]] + tip + [right[-1]]:
        d += f"L{f(p[0])} {f(p[1])}"
    back = right[::-1] + start + [left[0]]
    pts = back
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6
        c1y = p1[1] + (p2[1] - p0[1]) / 6
        c2x = p2[0] - (p3[0] - p1[0]) / 6
        c2y = p2[1] - (p3[1] - p1[1]) / 6
        d += f"C{f(c1x)} {f(c1y)} {f(c2x)} {f(c2y)} {f(p2[0])} {f(p2[1])}"
    return d + "Z"


def dab(cx, cy, w, h, ang, seed):
    """Touche de pinceau courte (une goutte posée)."""
    r = random.Random(seed)
    pts = []
    n = 14
    for i in range(n):
        t = 2 * math.pi * i / n
        rx = w / 2 * (1 + r.uniform(-0.06, 0.06))
        ry = h / 2 * (1 + r.uniform(-0.06, 0.06)) * (1.0 + 0.12 * math.cos(t))
        x, y = rx * math.cos(t), ry * math.sin(t)
        ca, sa = math.cos(ang), math.sin(ang)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return smooth(pts)


def touch(cx, cy, w, h, ang, seed):
    """Touche courte : un coup de pinceau posé puis levé, longueur w, épaisseur h."""
    L = max(1.0, w - h * 0.7)
    ca, sa = math.cos(ang), math.sin(ang)
    a = (cx - ca * L / 2, cy - sa * L / 2)
    b = (cx + ca * L / 2, cy + sa * L / 2)
    return brush(a, b, h, seed, bend=0.06, swell=0.25, dry=0.3, steps=14)


# ---------------------------------------------------------------- texte vectorisé
_cache = {}


def text_path(font, text, size, x, y, axes=None, track=0.0, anchor="start"):
    key = (font, tuple(sorted((axes or {}).items())))
    if key not in _cache:
        path = os.path.join(FONTS, font)
        blob = hb.Blob.from_file_path(path)
        face = hb.Face(blob)
        hbf = hb.Font(face)
        if axes:
            hbf.set_variations(axes)
        tt = TTFont(path)
        if axes and "fvar" in tt:
            tt = instantiateVariableFont(tt, axes)
        _cache[key] = (hbf, tt)
    hbf, tt = _cache[key]
    upem = tt["head"].unitsPerEm
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbf, buf, {"kern": True, "liga": True})
    order = tt.getGlyphOrder()
    gs = tt.getGlyphSet()
    s = size / upem
    total = sum(p.x_advance for p in buf.glyph_positions) * s + track * size * (len(text) - 1)
    if anchor == "middle":
        x -= total / 2
    elif anchor == "end":
        x -= total
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cur = x
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        tp = TransformPen(pen, (s, 0, 0, -s, cur + pos.x_offset * s, y - pos.y_offset * s))
        gs[name].draw(tp)
        cur += pos.x_advance * s + track * size
    return pen.getCommands(), total


def svg(vb, body, label, defs=""):
    w, h = vb
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" role="img" aria-label="{label}">'
        f"<title>{label}</title>{('<defs>' + defs + '</defs>') if defs else ''}{body}</svg>\n"
    )


def save(name, content):
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(content)


def P(d, fill):
    return f'<path d="{d}" fill="{fill}"/>'


# ================================================================ PISTE 1
# Strates, plus fort : la géométrie de la première proposition (trois strates,
# la médiane qui monte, le point en haut à droite), redessinée plus grasse.
def strates1(cols, seed=11):
    a, b, c, dot = cols
    s = P(brush((16, 34), (100, 30), 17, seed, bend=-0.03), a)
    s += P(brush((12, 70), (106, 52), 19, seed + 1, bend=0.04, swell=0.22), b)
    s += P(brush((20, 98), (100, 92), 17, seed + 2, bend=0.02), c)
    s += P(dab(102, 13, 15, 13, -0.3, seed + 3), dot)
    return s


V1_COLOR = (P1["prune"], P1["terracotta"], P1["ocre"], P1["sarcelle"])
V1_ORIG = (P1["brique"], P1["terracotta"], P1["brique"], P1["terracotta"])
for nm, cols in {"couleur": V1_COLOR, "noir": (INK,) * 4, "blanc": (PAPER,) * 4, "origine": V1_ORIG}.items():
    save(f"p1-symbole-{nm}.svg", svg((120, 120), strates1(cols), "Transversale, symbole piste 1"))


def lockup1(cols, word_col, sub=True):
    body = f'<g transform="translate(0 6)">{strates1(cols)}</g>'
    d, wdt = text_path("YoungSerif.ttf", "Transversale", 62, 136, 92)
    body += P(d, word_col)
    W = 136 + wdt + 8
    if sub:
        d2, _ = text_path("Archivo.ttf", "NEDER-OVER-HEEMBEEK · BRUXELLES", 13.5, 140, 120,
                           {"wght": 600, "wdth": 100}, track=0.08)
        body += P(d2, cols[1] if word_col != PAPER else PAPER)
    return svg((W, 132), body, "Transversale, logotype piste 1"), W


for nm, cols, wc in [("couleur", V1_COLOR, P1["prune"]), ("noir", (INK,) * 4, INK), ("blanc", (PAPER,) * 4, PAPER)]:
    save(f"p1-logotype-{nm}.svg", lockup1(cols, wc)[0])


# ================================================================ PISTE 2
# Trans / vers / ale : le mot coupé en trois strates (pas « sale » seul sur une ligne). Chaque bande a la longueur
# de sa syllabe ; la bande du milieu est décalée, c'est elle la transversale.
AX2 = {"wght": 900, "wdth": 62}


def band(x, y, length, h, seed, bend=0.0):
    return brush((x, y + h / 2), (x + length, y + h / 2 + bend), h, seed, bend=0.0,
                 swell=0.06, dry=0.32, square=0.6, steps=18)


def lockup2(cols, letters, mode="mask"):
    """cols = 3 bandes + point ; letters = couleur des lettres (None = évidées)."""
    size = 62
    rows = [("TRANS", 0, 1), ("VERS", 40, -2), ("ALE", 14, 1)]
    h = 66
    gap = 6
    bands, words, y = [], [], 10
    for i, (syl, dx, bnd) in enumerate(rows):
        d, wdt = text_path("Archivo.ttf", syl, size, 0, 0, AX2, track=0.01)
        x0 = 10 + dx
        L = wdt + 50
        bands.append((band(x0, y, L, h, 40 + i * 7, bnd), cols[i]))
        words.append((f'<path d="{d}" transform="translate({f(x0 + 20)} {f(y + h / 2 + size * 0.355)})"/>'))
        y += h + gap
    ends = [10 + rows[i][1] + text_path("Archivo.ttf", rows[i][0], size, 0, 0, AX2, 0.01)[1] + 50 for i in range(3)]
    W = max(ends) + 20
    dx_dot = ends[1] + 30
    W = max(W, dx_dot + 20)
    dot = P(dab(dx_dot, 10 + h + gap + h / 2 - 4, 24, 21, -0.35, 77), cols[3])
    H = y + 6
    if mode == "mask":
        defs = (f'<mask id="m2" maskUnits="userSpaceOnUse" x="0" y="0" width="{f(W)}" height="{f(H)}">'
                f'<rect width="{f(W)}" height="{f(H)}" fill="#fff"/><g fill="#000">{"".join(words)}</g></mask>')
        body = f'<g mask="url(#m2)">' + "".join(P(d, c) for d, c in bands) + "</g>" + dot
    else:
        defs = ""
        body = "".join(P(d, c) for d, c in bands) + f'<g fill="{letters}">{"".join(words)}</g>' + dot
    return svg((W, H), body, "Transversale, logotype empilé piste 2", defs), W, H


V2_COLOR = (P2["vermillon"], P2["prune"], P2["orange"], P2["vermillon"])
save("p2-logotype-couleur.svg", lockup2(V2_COLOR, None)[0])
save("p2-logotype-noir.svg", lockup2((INK,) * 4, None)[0])
save("p2-logotype-blanc.svg", lockup2((PAPER,) * 4, None)[0])
save("p2-logotype-plein.svg", lockup2(V2_COLOR, PAPER, mode="fill")[0])


def symbole2(cols, seed=40):
    # les trois bandes sans lettres, proportions du logotype
    s = P(band(8, 20, 78, 22, seed), cols[0])
    s += P(band(24, 49, 64, 22, seed + 7, -1), cols[1])
    s += P(band(12, 78, 52, 22, seed + 14), cols[2])
    s += P(dab(100, 24, 17, 15, -0.35, 77), cols[3])
    return s


for nm, cols in {"couleur": V2_COLOR, "noir": (INK,) * 4, "blanc": (PAPER,) * 4}.items():
    save(f"p2-symbole-{nm}.svg", svg((120, 120), symbole2(cols), "Transversale, symbole piste 2"))


def ligne2(cols, word_col):
    body = symbole2(cols)
    d, wdt = text_path("Archivo.ttf", "TRANSVERSALE", 66, 128, 86, AX2, track=0.01)
    body += P(d, word_col)
    return svg((128 + wdt + 10, 120), body, "Transversale, logotype en ligne piste 2")


save("p2-ligne-couleur.svg", ligne2(V2_COLOR, P2["prune"]))
save("p2-ligne-noir.svg", ligne2((INK,) * 4, INK))
save("p2-ligne-blanc.svg", ligne2((PAPER,) * 4, PAPER))


# ================================================================ PISTE 3
# Strates éclatées : chaque strate se casse en touches, neuf touches pour neuf
# projets. La forme reste, les couleurs tournent selon ce qu'on annonce.
GRID = [
    # (cx, cy, w, h, angle) : trois rangées, la médiane monte
    (24, 34, 26, 18, -0.10), (55, 31, 28, 19, -0.04), (86, 30, 25, 18, 0.05),
    (20, 68, 27, 19, -0.30), (52, 61, 30, 20, -0.22), (86, 53, 27, 19, -0.16),
    (27, 96, 25, 18, 0.02), (58, 95, 28, 19, -0.05), (89, 94, 24, 18, 0.06),
]


def symbole3(cols, seed=90, dot=None):
    s = ""
    for i, (cx, cy, w, h, a) in enumerate(GRID):
        s += P(touch(cx, cy, w - 1, h * 0.9, a, seed + i), cols[i % len(cols)])
    if dot:
        s += P(dab(108, 13, 13, 12, -0.3, seed + 20), dot)
    return s


MAISON3 = ["#E5310F", "#FF8A1F", "#E5310F", "#FF8A1F", "#C8175D", "#FF8A1F", "#E5310F", "#3A0B24", "#E5310F"]
PROJETS3 = [c for _, c in P3]
for nm, cols, dot in [("maison", MAISON3, "#0B8F96"), ("projets", PROJETS3, "#E5310F"),
                      ("noir", [INK], INK), ("blanc", [PAPER], PAPER)]:
    save(f"p3-symbole-{nm}.svg", svg((120, 120), symbole3(cols, dot=dot), "Transversale, symbole piste 3"))

AX3 = {"wdth": 128, "wght": 820}


def lockup3(cols, dot, word_col):
    body = symbole3(cols, dot=dot)
    d, wdt = text_path("Anybody.ttf", "transversale", 60, 132, 82, AX3, track=-0.01)
    body += P(d, word_col)
    return svg((132 + wdt + 8, 120), body, "Transversale, logotype piste 3")


save("p3-logotype-maison.svg", lockup3(MAISON3, "#0B8F96", "#3A0B24"))
save("p3-logotype-projets.svg", lockup3(PROJETS3, "#E5310F", "#3A0B24"))
save("p3-logotype-noir.svg", lockup3([INK], INK, INK))
save("p3-logotype-blanc.svg", lockup3([PAPER], PAPER, PAPER))

# une marque par projet : la rangée du milieu prend la couleur du projet, le reste reste maison
for i, (nom, c) in enumerate(P3):
    cols = list(MAISON3)
    for k in (3, 4, 5):  # la rangée du milieu, la transversale, prend la couleur du projet
        cols[k] = c
    slug = f"p3-projet-{i + 1}.svg"
    save(slug, svg((120, 120), symbole3(cols, dot="#E5310F" if c != "#E5310F" else "#3A0B24"), f"Transversale × {nom}"))

print("ok", sorted(os.listdir(OUT)))


# ================================================================ éléments de page
# Piste 1 : masque photo en forme de strate (coordonnées 0..1, pour clipPath objectBoundingBox)
def scale_path(d, k):
    import re
    return re.sub(r"-?\d+\.?\d*", lambda m: f"{float(m.group()) * k:.4f}".rstrip("0").rstrip("."), d)


clip = brush((330, 505), (870, 480), 790, 5, bend=-0.02, swell=0.1, dry=0.12, steps=26)
with open(os.path.join(OUT, "_clip-p1.txt"), "w") as fh:
    fh.write(scale_path(clip, 0.001))

# Piste 2 : bandes étirables pour l'agenda
for nm, c in P2.items():
    d = brush((8, 22), (372, 21), 34, sum(map(ord, nm)) % 97, swell=0.05, dry=0.35, square=0.6, steps=30)
    save(f"p2-bande-{nm}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 44" preserveAspectRatio="none"><path d="{d}" fill="{c}"/></svg>\n')
save("p2-bande-blanc.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 44" preserveAspectRatio="none"><path d="{brush((8, 22), (372, 21), 34, 3, swell=0.05, dry=0.35, square=0.6, steps=30)}" fill="#fff"/></svg>\n')

# Piste 3 : une touche par projet
for i, (nom, c) in enumerate(P3):
    save(f"p3-touche-{i + 1}.svg", svg((44, 30), P(touch(22, 15, 38, 22, -0.08, 300 + i), c), nom))
print("page ok")
