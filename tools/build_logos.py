"""Génère les SVG des trois pistes dans logos/<piste>/.

Usage : python tools/build_logos.py
Dépendance : fonttools (uniquement pour la piste « La Place libre »,
qui convertit Young Serif en tracés). Chemin de la fonte via YOUNG_SERIF
(https://raw.githubusercontent.com/google/fonts/main/ofl/youngserif/YoungSerif-Regular.ttf).
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "logos")


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(pts):
    return "M" + " L".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"


def svg(w, h, body, title, stretch=False):
    par = ' preserveAspectRatio="none"' if stretch else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}"{par} '
        f'width="{fmt(w)}" height="{fmt(h)}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{body}</svg>\n"
    )


def save(piste, name, content):
    d = os.path.join(OUT, piste)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), "w") as f:
        f.write(content)


# ---------------------------------------------------------------- Le Trait
# Lettrage au pinceau dessiné à partir de squelettes : chaque trait gonfle,
# s'amincit, et ses bords bougent un peu. Rien ne vient d'une fonte.

def catmull(pts, n=14):
    out = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t
                       + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                       + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)
                for j in range(2)))
    out.append(pts[-1])
    return out


def brush(pts, width, rnd, start=0.55, end=0.45, wobble=0.06):
    c = catmull(pts)
    n = len(c)
    left, right = [], []
    drift = 0.0
    for i, (x, y) in enumerate(c):
        a = c[max(i - 1, 0)]
        b = c[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        t = i / (n - 1)
        prof = min(1.0, start + (1 - start) * t / 0.18) if t < 0.18 else (
            1.0 if t < 0.72 else 1 - (1 - end) * (t - 0.72) / 0.28)
        drift += rnd.uniform(-1, 1) * wobble * 0.35
        drift *= 0.8
        w = width * prof * (1 + drift)
        left.append((x + nx * w / 2 * (1 + rnd.uniform(-wobble, wobble) * 0.5),
                     y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2 * (1 + rnd.uniform(-wobble, wobble) * 0.5)))
    return left + right[::-1]


# squelettes, unité = hauteur d'x, y vers le bas, ligne de base à 0
TRAIT_LETTERS = {
    "t": ([[(0.26, -1.55), (0.24, -0.7), (0.27, -0.12), (0.45, 0.0), (0.62, -0.08)]], 0.62),
    "r": ([[(0.06, -0.98), (0.07, -0.4), (0.06, 0.02)],
           [(0.08, -0.55), (0.2, -0.9), (0.42, -1.02), (0.6, -0.92)]], 0.62),
    "a": ([[(0.62, -0.78), (0.42, -0.98), (0.14, -0.86), (0.04, -0.45), (0.16, -0.06),
            (0.42, -0.04), (0.6, -0.36)],
           [(0.64, -1.0), (0.63, -0.45), (0.66, -0.06), (0.8, 0.0)]], 0.84),
    "n": ([[(0.06, -1.0), (0.06, -0.45), (0.06, 0.02)],
           [(0.08, -0.62), (0.28, -0.98), (0.52, -0.98), (0.62, -0.68), (0.62, -0.25), (0.64, 0.02)]], 0.78),
    "s": ([[(0.56, -0.88), (0.36, -1.0), (0.1, -0.88), (0.14, -0.6), (0.44, -0.46),
            (0.58, -0.2), (0.4, -0.01), (0.04, -0.1)]], 0.66),
    "v": ([[(0.0, -1.0), (0.18, -0.48), (0.33, 0.0)], [(0.33, 0.0), (0.48, -0.5), (0.66, -1.02)]], 0.7),
    "e": ([[(0.08, -0.5), (0.4, -0.52), (0.6, -0.62), (0.52, -0.92), (0.3, -1.0), (0.08, -0.78),
            (0.05, -0.3), (0.26, -0.01), (0.5, -0.02), (0.64, -0.18)]], 0.7),
    "l": ([[(0.14, -1.62), (0.12, -0.8), (0.14, -0.12), (0.3, 0.0), (0.42, -0.06)]], 0.48),
}


def trait_word(word, x0, y0, size, rnd, stroke=0.2):
    paths = []
    x = x0
    positions = []
    for ch in word:
        strokes, adv = TRAIT_LETTERS[ch]
        dy = rnd.uniform(-0.04, 0.04) * size
        rot = math.radians(rnd.uniform(-3, 3))
        for s in strokes:
            pts = []
            for (px, py) in s:
                rx = px * math.cos(rot) - py * math.sin(rot)
                ry = px * math.sin(rot) + py * math.cos(rot)
                pts.append((x + rx * size, y0 + ry * size + dy))
            paths.append(poly(brush(pts, stroke * size, rnd)))
        positions.append(x)
        x += (adv + rnd.uniform(0.0, 0.06)) * size
    return paths, x, positions


def trait_bar(x1, x2, y1, y2, size, rnd):
    n = 6
    pts = [(x1 + (x2 - x1) * i / (n - 1),
            y1 + (y2 - y1) * (i / (n - 1)) ** 1.3 + rnd.uniform(-0.03, 0.03) * size)
           for i in range(n)]
    return poly(brush(pts, 0.19 * size, rnd, start=0.7, end=0.35, wobble=0.1))


def build_trait():
    P = "le-trait"
    inks = {
        "bw": ("#111111", "#111111", ""),
        "color": ("#D42A1C", "#FF8A1F", ' style="mix-blend-mode:multiply"'),
    }
    for mode, (c_letters, c_bar, blend) in inks.items():
        # mark : le t seul, sa barre déborde à droite
        rnd = random.Random(11)
        size = 300
        letters, _, _ = trait_word("t", 150, 470, size, rnd, stroke=0.24)
        bar = trait_bar(40, 470, 175, 150, size * 1.05, random.Random(5))
        body = "".join(f'<path d="{d}" fill="{c_letters}"/>' for d in letters)
        body += f'<path d="{bar}" fill="{c_bar}" fill-opacity="{0.92 if mode == "color" else 1}"{blend}/>'
        save(P, f"mark-{mode}.svg", svg(512, 512, body, "Transversale, mark Le Trait"))

        # lockup : le mot entier, la barre du t traverse tout le mot
        rnd = random.Random(23)
        size = 120
        letters, xend, pos = trait_word("transversale", 40, 262, size, rnd)
        bar = trait_bar(14, xend + 34, 262 - 1.08 * size, 262 - 1.98 * size, size, random.Random(8))
        body = "".join(f'<path d="{d}" fill="{c_letters}"/>' for d in letters)
        body += f'<path d="{bar}" fill="{c_bar}" fill-opacity="{0.92 if mode == "color" else 1}"{blend}/>'
        save(P, f"lockup-{mode}.svg", svg(xend + 70, 300, body, "Transversale, lockup Le Trait"))
    # versions inversées pour les mises en situation (sur fond rouge ou noir)
    for name in ("mark", "lockup"):
        src = open(os.path.join(OUT, P, f"{name}-bw.svg")).read()
        save(P, f"{name}-white.svg", src.replace("#111111", "#FFFFFF"))


# --------------------------------------------------------------- Le Gaffer
# Bandes de gaffer déchirées à la main : droites, mais bouts dentelés,
# angles un peu faux, recouvrements visibles.

def strip(p0, p1, w, rnd, over=0.0):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    # dépasse un peu à chaque bout, comme une bande posée à l'œil
    e0 = over + rnd.uniform(-0.15, 0.25) * w
    e1 = over + rnd.uniform(-0.15, 0.25) * w
    x0, y0 = x0 - ux * e0, y0 - uy * e0
    x1, y1 = x1 + ux * e1, y1 + uy * e1
    nx, ny = -uy, ux
    teeth = 5

    def tear(cx, cy, sign):
        pts = []
        for k in range(teeth + 1):
            f = -0.5 + k / teeth
            j = rnd.uniform(-0.09, 0.09) * w * sign
            pts.append((cx + nx * f * w + ux * j, cy + ny * f * w + uy * j))
        return pts

    a = tear(x0, y0, -1)
    b = tear(x1, y1, 1)
    return [a[0]] + [b[0]] + b[1:] + [a[-1]] + a[::-1][1:-1]


GAFFER = {
    # traits en unités : hauteur 6, épaisseur de bande 1.25
    "T": ([((0, 0.6), (4.2, 0.6)), ((2.1, 0), (2.1, 6))], 4.2),
    "R": ([((0.6, 0), (0.6, 6)), ((0, 0.6), (3.6, 0.6)), ((3.4, 0), (3.4, 3.2)),
           ((0, 2.9), (3.8, 2.9)), ((1.6, 2.9), (3.8, 6))], 3.9),
    "A": ([((0.2, 6), (2.0, 0)), ((2.0, 0), (3.9, 6)), ((0.6, 4.1), (3.5, 4.1))], 4.1),
    "N": ([((0.6, 0), (0.6, 6)), ((3.5, 0), (3.5, 6)), ((0.6, 0.2), (3.5, 5.8))], 4.1),
    "S": ([((0, 0.6), (3.8, 0.6)), ((0.6, 0), (0.6, 3.2)), ((0, 3.0), (3.8, 3.0)),
           ((3.2, 2.6), (3.2, 6)), ((0, 5.4), (3.8, 5.4))], 3.8),
    "V": ([((0.1, 0), (1.95, 6)), ((1.95, 6), (3.8, 0))], 3.9),
    "E": ([((0.6, 0), (0.6, 6)), ((0, 0.6), (3.5, 0.6)), ((0, 3.0), (3.0, 3.0)),
           ((0, 5.4), (3.6, 5.4))], 3.6),
    "L": ([((0.6, 0), (0.6, 6)), ((0, 5.4), (3.5, 5.4))], 3.5),
}

GAFFER_COLORS = ["#E8361F", "#FF8A00", "#B0182F", "#FF5A3C"]


def gaffer_word(word, x0, y0, u, rnd, colors, gap=0.75):
    out = []
    x = x0
    for i, ch in enumerate(word):
        segs, adv = GAFFER[ch]
        rot = math.radians(rnd.uniform(-2.5, 2.5))
        cx, cy = adv / 2, 3
        for j, (a, b) in enumerate(segs):
            def tr(p):
                px, py = p[0] - cx, p[1] - cy
                return (x + (cx + px * math.cos(rot) - py * math.sin(rot)) * u,
                        y0 + (cy + px * math.sin(rot) + py * math.cos(rot)) * u + rnd.uniform(-0.05, 0.05) * u)
            col = colors[(i + j) % len(colors)]
            out.append((poly(strip(tr(a), tr(b), 1.2 * u, rnd)), col))
        x += (adv + gap) * u
    return out, x


def gaffer_star(cx, cy, r, w, rnd, colors):
    out = []
    angles = [12, 71, 128]
    for k, a in enumerate(angles):
        a = math.radians(a + rnd.uniform(-3, 3))
        ox, oy = rnd.uniform(-0.04, 0.04) * r, rnd.uniform(-0.04, 0.04) * r
        p0 = (cx + ox - math.cos(a) * r, cy + oy - math.sin(a) * r)
        p1 = (cx + ox + math.cos(a) * r, cy + oy + math.sin(a) * r)
        out.append((poly(strip(p0, p1, w, rnd)), colors[k % len(colors)]))
    return out


def gaffer_render(items, mode, seam=7):
    body = ""
    for d, col in items:
        if mode == "bw":
            # en noir et blanc, le recouvrement se lit par un liseré blanc
            body += f'<path d="{d}" fill="#111111" stroke="#FFFFFF" stroke-width="{seam}" stroke-linejoin="round" paint-order="stroke"/>'
        elif mode == "white":
            body += f'<path d="{d}" fill="#FFFFFF" stroke="#141414" stroke-width="{seam}" stroke-linejoin="round" paint-order="stroke"/>'
        else:
            body += f'<path d="{d}" fill="{col}" fill-opacity="0.9"/>'
    return body


def build_elements():
    """Éléments graphiques pour les mises en situation (pas des logos)."""
    for col, name in (("#FF8A1F", "barre-orange"), ("#FFFFFF", "barre-blanche"), ("#D42A1C", "barre-vermillon")):
        bar = trait_bar(20, 1580, 70, 40, 260, random.Random(3))
        save("le-trait", f"{name}.svg", svg(1600, 110, f'<path d="{bar}" fill="{col}"/>', "barre au pinceau"))
    for col, name in (("#FF8A00", "bande-orange"), ("#E8361F", "bande-rouge"), ("#FFFFFF", "bande-blanche")):
        d = poly(strip((30, 60), (970, 60), 100, random.Random(9 + len(name))))
        save("le-gaffer", f"{name}.svg", svg(1000, 120, f'<path d="{d}" fill="{col}"/>', "bande de gaffer", stretch=True))


def build_gaffer():
    P = "le-gaffer"
    for mode in ("bw", "color", "white"):
        rnd = random.Random(31)
        items = gaffer_star(256, 256, 215, 118, rnd, ["#E8361F", "#FF8A00", "#B0182F"])
        save(P, f"mark-{mode}.svg", svg(512, 512, gaffer_render(items, mode), "Transversale, mark Le Gaffer"))

        rnd = random.Random(42)
        star = gaffer_star(150, 150, 118, 64, random.Random(31), ["#E8361F", "#FF8A00", "#B0182F"])
        word, xend = gaffer_word("TRANSVERSALE", 330, 78, 24, rnd, ["#D42A1C"])
        body = gaffer_render(star, mode) + gaffer_render(word, mode, seam=2.5).replace('fill-opacity="0.9"', 'fill-opacity="0.82"')
        save(P, f"lockup-{mode}.svg", svg(xend + 10, 300, body, "Transversale, lockup Le Gaffer"))


# --------------------------------------------------------- La Place libre
# Neuf places autour d'un conteur, huit pastilles découpées aux ciseaux,
# une place laissée vide pour qui arrive.

PASTILLE_COLORS = ["#E8361F", "#FF9A1F", "#B01E2F", "#FF6F91", "#F2C200", "#E8361F", "#C8501A", "#FF6F91"]


def pastille(cx, cy, r, rnd):
    n = rnd.randint(11, 15)
    pts = []
    rx, ry = r * rnd.uniform(0.93, 1.07), r * rnd.uniform(0.93, 1.07)
    rot = rnd.uniform(0, math.pi)
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.12, 0.12)
        rr = 1 + rnd.uniform(-0.035, 0.035)
        x, y = math.cos(a) * rx * rr, math.sin(a) * ry * rr
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    d = f"M{fmt(mids[-1][0])} {fmt(mids[-1][1])}"
    for i in range(n):
        d += f" Q{fmt(pts[i][0])} {fmt(pts[i][1])} {fmt(mids[i][0])} {fmt(mids[i][1])}"
    return d + " Z"


def place_ring(cx, cy, R, r, rnd, empty=6):
    items = []
    for k in range(9):
        a = -math.pi / 2 + 2 * math.pi * k / 9 + rnd.uniform(-0.07, 0.07)
        rr = r * rnd.uniform(0.72, 1.16)
        RR = R * rnd.uniform(0.95, 1.05)
        if k == empty:
            continue
        items.append((pastille(cx + math.cos(a) * RR, cy + math.sin(a) * RR, rr, rnd),
                      PASTILLE_COLORS[k % len(PASTILLE_COLORS)]))
    return items


def young_serif_path(text, x, y, size, tracking=0):
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    f = TTFont(os.environ.get("YOUNG_SERIF", "YoungSerif-Regular.ttf"))
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    s = size / f["head"].unitsPerEm
    out = []
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
        out.append(pen.getCommands())
        x += gs[g].width * s + tracking
    return " ".join(out), x


def build_place():
    P = "la-place-libre"
    for mode in ("bw", "color", "white"):
        fill = {"bw": "#111111", "white": "#FFFFFF"}
        items = place_ring(256, 256, 172, 66, random.Random(7))
        body = "".join(f'<path d="{d}" fill="{fill.get(mode, c)}"/>' for d, c in items)
        save(P, f"mark-{mode}.svg", svg(512, 512, body, "Transversale, mark La Place libre"))

        items = place_ring(140, 140, 96, 37, random.Random(7))
        body = "".join(f'<path d="{d}" fill="{fill.get(mode, c)}"/>' for d, c in items)
        d, xend = young_serif_path("transversale", 300, 178, 128, tracking=-2)
        word_col = {"bw": "#111111", "white": "#FFFFFF"}.get(mode, "#B01E2F")
        body += f'<path d="{d}" fill="{word_col}"/>'
        save(P, f"lockup-{mode}.svg", svg(xend + 30, 280, body, "Transversale, lockup La Place libre"))


if __name__ == "__main__":
    build_trait()
    build_gaffer()
    build_place()
    build_elements()
    print("ok", OUT)
