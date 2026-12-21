#!/usr/bin/env python3
"""Génère le brand kit général de Transversale asbl (index.html) et le pack ZIP téléchargeable.

Lancer depuis la racine du dépôt : python3 tools/build_kit.py
"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- contraste WCAG
def lum(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def ratio(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)

def verdict(r):
    if r >= 7:
        return 'AAA · tout texte', True
    if r >= 4.5:
        return 'AA · tout texte', True
    if r >= 3:
        return 'AA grand · titres ≥ 18 pt', True
    return 'Décoratif uniquement', False

def fr(x):
    return f'{x:.1f}'.replace('.', ',')

def rgb(h):
    h = h.lstrip('#')
    return ', '.join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))

PALETTE = [
    ('Prune', '#4A1230', '55, 95, 45, 55', 'Lettrage, fonds sombres, boutons'),
    ('Vermillon', '#E8361F', '0, 88, 95, 0', 'La barre transversale, accents forts'),
    ('Orange', '#FF9A1F', '0, 45, 95, 0', 'Dates, accents chauds sur prune'),
    ('Sarcelle', '#0B8F96', '85, 20, 40, 0', 'Accent froid, repères'),
    ('Blanc', '#FFFFFF', '0, 0, 0, 0', 'Fond principal, texte sur prune'),
]

PAIRS = [
    ('Blanc', '#FFFFFF', 'Prune', '#4A1230', 'Textes et titres sur fond prune'),
    ('Prune', '#4A1230', 'Blanc', '#FFFFFF', 'Textes et titres sur fond blanc'),
    ('Orange', '#FF9A1F', 'Prune', '#4A1230', 'Dates et accroches sur fond prune'),
    ('Prune', '#4A1230', 'Orange', '#FF9A1F', 'Texte sur pastille ou étiquette orange'),
    ('Blanc', '#FFFFFF', 'Sarcelle', '#0B8F96', 'Titres ou boutons sur sarcelle'),
    ('Blanc', '#FFFFFF', 'Vermillon', '#E8361F', 'Grands titres ou filets sur vermillon'),
]

def build_zip():
    zip_path = ROOT / 'assets' / 'transversale-brand-kit.zip'
    readme_txt = """TRANSVERSALE ASBL — KIT DE MARQUE (LE TRAIT)
============================================

1. LOGOS (dossier logos/)
   - mark-color.svg / mark-bw.svg / mark-white.svg : le signe « t » seul
   - lockup-color.svg / lockup-bw.svg / lockup-white.svg : le logotype complet
   - barre-vermillon.svg / barre-orange.svg / barre-blanche.svg : la barre transversale

   Règles rapides :
   - Préserver autour du logo une zone libre égale à la hauteur de l'œil du « t ».
   - Taille minimale : lockup >= 110 px (30 mm) ; mark >= 24 px (8 mm).
   - Sur fond prune (#4A1230) ou photo sombre, utiliser les versions blanches.

2. PALETTE
   - Prune     : #4A1230 | RGB 74, 18, 48    | CMJN 55, 95, 45, 55
   - Vermillon : #E8361F | RGB 232, 54, 31   | CMJN 0, 88, 95, 0
   - Orange    : #FF9A1F | RGB 255, 154, 31  | CMJN 0, 45, 95, 0
   - Sarcelle  : #0B8F96 | RGB 11, 143, 150  | CMJN 85, 20, 40, 0
   - Blanc     : #FFFFFF | RGB 255, 255, 255 | CMJN 0, 0, 0, 0

3. TYPOGRAPHIES (Google Fonts, licence OFL, incluses dans fonts/)
   - Titres : Shrikhand (Regular 400)
   - Textes : Alegreya Sans (Regular 400, Bold 700, ExtraBold 800)
"""
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for svg in sorted((ROOT / 'logos' / 'le-trait').glob('*.svg')):
            zf.write(svg, f'logos/{svg.name}')
        for f in sorted((ROOT / 'fonts').iterdir()):
            if f.is_file():
                zf.write(f, f'fonts/{f.name}')
        zf.writestr('PALETTE-ET-REGLES.txt', readme_txt)
    return zip_path

def build_html():
    swatches_html = []
    for name, hx, cmyk, role in PALETTE:
        chip_cls = 'chip w' if hx == '#FFFFFF' else 'chip'
        style = '' if hx == '#FFFFFF' else f' style="background:{hx}"'
        swatches_html.append(
            f'<li class="swatch"><span class="{chip_cls}"{style}></span>'
            f'<div class="meta"><strong>{name}</strong><span class="role">{role}</span>'
            f'<span class="spec"><span>HEX</span><code>{hx}</code></span>'
            f'<span class="spec"><span>RGB</span><code>{rgb(hx)}</code></span>'
            f'<span class="spec"><span>CMJN</span><code>{cmyk}</code></span>'
            f'<button class="copy-btn" type="button" data-copy="{hx}">Copier {hx}</button>'
            f'</div></li>'
        )

    wcag_rows = []
    for fg_name, fg, bg_name, bg, use in PAIRS:
        r = ratio(fg, bg)
        v, ok = verdict(r)
        badge_cls = 'badge ok' if ok else 'badge'
        wcag_rows.append(
            f'<tr><td><span class="sample" style="color:{fg};background:{bg};'
            f'{"box-shadow:inset 0 0 0 1px #d4d4d4;" if bg == "#FFFFFF" else ""}">{fg_name} sur {bg_name}</span></td>'
            f'<td><code>{fr(r)} : 1</code></td>'
            f'<td><span class="{badge_cls}">{v}</span></td>'
            f'<td>{use}</td></tr>'
        )

    return f'''<!doctype html>
<html lang="fr" data-type="service" data-radius="sharp">
<head>
<meta name="robots" content="noindex">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="page-type" content="service">
<meta name="site-kind" content="other">
<title>Transversale · Kit de marque</title>
<meta name="description" content="Charte graphique et kit de marque officiel de Transversale asbl : logo Le Trait, barre transversale, palette, typographies et mises en situation.">
<meta property="og:title" content="Transversale · Kit de marque">
<meta property="og:description" content="Charte graphique et kit de marque officiel de Transversale asbl : logo Le Trait, barre transversale, palette, typographies et mises en situation.">
<meta name="theme-color" content="#4A1230">
<link rel="icon" href="logos/le-trait/mark-color.svg">
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="kit.css">
<link rel="stylesheet" href="assets/motion/motion.css">
</head>
<body class="k-trait">
<script>document.documentElement.classList.add('js','m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <filter id="duo-kit" color-interpolation-filters="sRGB">
    <feColorMatrix type="matrix" values="0.33 0.59 0.11 0 0  0.33 0.59 0.11 0 0  0.33 0.59 0.11 0 0  0 0 0 1 0"/>
    <feComponentTransfer>
      <feFuncR type="table" tableValues="0.290 0.910 1.000"/>
      <feFuncG type="table" tableValues="0.071 0.212 0.902"/>
      <feFuncB type="table" tableValues="0.188 0.122 0.835"/>
    </feComponentTransfer>
  </filter>
</svg>

<header class="nav top">
  <a class="skip" href="#main">Aller au contenu</a>
  <div class="bar wrap">
    <a class="brand" href="#top">Transversale<span>  · kit de marque</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
    <nav id="menu" aria-label="Sections du kit">
      <a href="#logo"><span class="n">1</span><span>Logo</span></a>
      <a href="#barre"><span class="n">2</span><span>La barre</span></a>
      <a href="#couleurs"><span class="n">3</span><span>Couleurs</span></a>
      <a href="#typo"><span class="n">4</span><span>Typo</span></a>
      <a href="#situations"><span class="n">5</span><span>Exemples</span></a>
      <a href="#telechargements"><span class="n">6</span><span>Kit (.zip)</span></a>
    </nav>
  </div>
</header>

<main id="main">

<section id="top" class="intro hero" data-enter>
  <div class="wrap">
    <img class="hero__bg" src="logos/le-trait/mark-color.svg" alt="">
    <div class="hero-text">
      <p class="num">Charte graphique &amp; kit de marque · asbl</p>
      <h1>Transversale</h1>
      <p class="desc">Créer, transmettre, accompagner</p>
      <p class="sym">Le nom est écrit au pinceau, en minuscules, couleur prune. La barre vermillon du premier <em>t</em> part en biais et passe au-dessus de tout le mot : c’est elle, la transversale. Seule, elle traverse une page, une affiche ou une photo.</p>
      <div class="actions-row">
        <a class="btn" href="assets/transversale-brand-kit.zip" download>Télécharger le kit (.zip)</a>
        <a class="btn outline" href="#logo">Explorer la charte</a>
      </div>
    </div>
  </div>
</section>

<section id="logo">
  <div class="wrap">
    <h2>Le logo</h2>
    <p class="lead-p">Deux formats complémentaires : le <strong>lockup</strong> (nom complet) pour les en-têtes, affiches et documents ; le <strong>mark</strong> (le signe «&nbsp;t&nbsp;» seul) pour les icônes, pastilles et petits espaces.</p>

    <h3 class="subhead">Mark (signe seul)</h3>
    <div class="tiles-3">
      <figure class="tile mark"><div class="art"><img src="logos/le-trait/mark-color.svg" alt="Mark Transversale couleur"></div><figcaption class="cap"><span>Couleur · fond clair</span><a href="logos/le-trait/mark-color.svg" download>SVG ↓</a></figcaption></figure>
      <figure class="tile mark"><div class="art"><img src="logos/le-trait/mark-bw.svg" alt="Mark Transversale noir et blanc"></div><figcaption class="cap"><span>Noir &amp; blanc</span><a href="logos/le-trait/mark-bw.svg" download>SVG ↓</a></figcaption></figure>
      <figure class="tile mark dark"><div class="art"><img src="logos/le-trait/mark-white.svg" alt="Mark Transversale blanc"></div><figcaption class="cap"><span>Blanc · fond prune ou photo</span><a href="logos/le-trait/mark-white.svg" download>SVG ↓</a></figcaption></figure>
    </div>

    <h3 class="subhead">Lockup (logotype complet)</h3>
    <div class="tiles-3">
      <figure class="tile lockup"><div class="art"><img src="logos/le-trait/lockup-color.svg" alt="Lockup Transversale couleur"></div><figcaption class="cap"><span>Couleur · fond clair</span><a href="logos/le-trait/lockup-color.svg" download>SVG ↓</a></figcaption></figure>
      <figure class="tile lockup"><div class="art"><img src="logos/le-trait/lockup-bw.svg" alt="Lockup Transversale noir et blanc"></div><figcaption class="cap"><span>Noir &amp; blanc</span><a href="logos/le-trait/lockup-bw.svg" download>SVG ↓</a></figcaption></figure>
      <figure class="tile lockup dark"><div class="art"><img src="logos/le-trait/lockup-white.svg" alt="Lockup Transversale blanc"></div><figcaption class="cap"><span>Blanc · fond prune ou photo</span><a href="logos/le-trait/lockup-white.svg" download>SVG ↓</a></figcaption></figure>
    </div>

    <div class="rules">
      <div class="rule">
        <h3>Zone de protection</h3>
        <p>Laisser tout autour du logo un espace vide au moins égal à la largeur du signe «&nbsp;t&nbsp;» afin qu’il respire et reste lisible.</p>
      </div>
      <div class="rule">
        <h3>Tailles minimales</h3>
        <p>Lockup : minimum 110 px à l’écran (30 mm en impression). En dessous, basculer sur le mark seul (minimum 24 px / 8 mm).</p>
      </div>
      <div class="rule">
        <h3>À éviter</h3>
        <p>Ne pas déformer les proportions, ne pas modifier les couleurs du tracé, et ne pas poser le lockup couleur sur une photo chargée.</p>
      </div>
    </div>
  </div>
</section>

<section id="barre" class="alt">
  <div class="wrap">
    <h2>La barre et la photo</h2>
    <p class="lead-p">Extraite du <em>t</em> initial, la barre devient le signe graphique autonome de Transversale. Posée en léger biais (−3° à −6°), elle sépare les zones, souligne un titre ou traverse une photographie.</p>

    <div class="tiles-3">
      <figure class="tile barre on-white"><div class="art"><img src="logos/le-trait/barre-vermillon.svg" alt="Barre vermillon"></div><figcaption class="cap"><span>Barre vermillon · défaut</span><a href="logos/le-trait/barre-vermillon.svg" download>SVG ↓</a></figcaption></figure>
      <figure class="tile barre on-white"><div class="art"><img src="logos/le-trait/barre-orange.svg" alt="Barre orange"></div><figcaption class="cap"><span>Barre orange · sur prune</span><a href="logos/le-trait/barre-orange.svg" download>SVG ↓</a></figcaption></figure>
      <figure class="tile barre dark"><div class="art"><img src="logos/le-trait/barre-blanche.svg" alt="Barre blanche"></div><figcaption class="cap"><span>Barre blanche · sur couleur</span><a href="logos/le-trait/barre-blanche.svg" download>SVG ↓</a></figcaption></figure>
    </div>

    <h3 class="subhead">Traitement photographique</h3>
    <div class="photo-grid">
      <div class="photo-card">
        <div class="ph-box duo">
          <img class="ph" src="photos/potlatch-tournai.jpg" alt="Exemple de traitement duotone prune et vermillon">
          <img class="barre" src="logos/le-trait/barre-orange.svg" alt="">
        </div>
        <p><strong>Duotone Prune / Vermillon</strong> — À privilégier pour les affiches, couvertures et visuels réseaux sociaux afin d’unifier les prises de vue hétérogènes.</p>
      </div>
      <div class="photo-card">
        <div class="ph-box">
          <img class="ph" src="photos/balade-contee32.jpg" alt="Exemple de photo en couleurs naturelles avec la barre vermillon">
          <img class="barre" src="logos/le-trait/barre-vermillon.svg" alt="">
        </div>
        <p><strong>Photo naturelle + barre</strong> — Pour les reportages, galeries et dossiers de presse : la photo reste en couleurs naturelles, signée par la barre.</p>
      </div>
    </div>
  </div>
</section>

<section id="couleurs">
  <div class="wrap">
    <h2>Palette de couleurs</h2>
    <p class="lead-p">Cinq couleurs nettes : le prune ancre l’identité, le vermillon et l’orange portent l’énergie du trait, le sarcelle apporte un contrepoint froid.</p>

    <ul class="swatches">
      {''.join(swatches_html)}
    </ul>

    <h3 class="subhead">Contrastes accessibles (WCAG)</h3>
    <table class="wcag">
      <thead>
        <tr><th>Combinaison</th><th>Ratio</th><th>Niveau</th><th>Usage recommandé</th></tr>
      </thead>
      <tbody>
        {''.join(wcag_rows)}
      </tbody>
    </table>
  </div>
</section>

<section id="typo" class="alt">
  <div class="wrap">
    <h2>Typographie</h2>
    <p class="lead-p">Deux fontes libres (Google Fonts, licence OFL) hébergées en local dans le kit : aucune dépendance externe obligatoire.</p>
    <div class="pair">
      <div>
        <p class="tf head">Créer, transmettre, accompagner</p>
        <p class="alpha tf">Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz · 0123456789</p>
        <p class="fname"><strong id="tf-meta">Shrikhand · Regular 400 · Titres, affiches, accroches</strong></p>
      </div>
      <div>
        <p class="xf body">Parce que la culture est un formidable vecteur de rencontre, Transversale imagine des projets ouverts à toutes et tous : fanfare, contes, chant, lutherie.</p>
        <div class="weights">
          <span style="font-weight:400">Alegreya Sans Regular 400 — Corps de texte courant</span>
          <span style="font-weight:700">Alegreya Sans Bold 700 — Intertitres et légendes</span>
          <span style="font-weight:800">Alegreya Sans ExtraBold 800 — Boutons, navigation, dates</span>
        </div>
        <p class="fname"><strong>Alegreya Sans</strong> · 400 / 700 / 800 · Textes et interfaces</p>
      </div>
    </div>
  </div>
</section>

<section id="situations">
  <div class="wrap">
    <h2>Mises en situation</h2>
    <p class="lead-p">Exemples d’application sur le web, l’imprimé et les réseaux sociaux.</p>

    <h3 class="subhead">Site web (en-tête)</h3>
    <iframe class="mock mock-hero" src="mocks/trait-hero.html" title="Le site du mini-festival (exemple)" loading="eager"></iframe>

    <h3 class="subhead">Affiche &amp; post réseaux sociaux</h3>
    <div class="split">
      <div class="side">
        <p>Les mêmes repères sur deux formats : photo en duotone prune/vermillon, barre orange en biais, titre en Shrikhand et date en orange sur fond prune.</p>
      </div>
      <div class="duo-box"><div class="duo"><iframe class="mock mock-poster" src="mocks/trait-poster.html" title="L’affiche du mini-festival (exemple)" loading="eager"></iframe><iframe class="mock mock-post" src="mocks/trait-post.html" title="Le post réseaux du mini-festival (exemple)" loading="eager"></iframe></div></div>
    </div>

    <h3 class="subhead">Carte de visite (85 × 55 mm)</h3>
    <iframe class="mock mock-card" src="mocks/trait-card.html" title="La carte de visite (exemple)" loading="eager"></iframe>

    <h3 class="subhead">En-tête de document A4 &amp; bannière réseaux</h3>
    <div class="split">
      <iframe class="mock mock-letter" src="mocks/trait-letter.html" title="En-tête de document A4 (exemple)" loading="eager"></iframe>
      <div class="side">
        <p style="margin-bottom:20px">Gabarit de courrier ou dossier A4 : lockup couleur sur fond blanc, barre vermillon sous l’en-tête et pied de page prune.</p>
        <iframe class="mock mock-banner" src="mocks/trait-banner.html" title="Bannière réseaux sociaux (exemple)" loading="eager"></iframe>
        <p style="margin-top:14px">Bannière large (16:6) pour couvertures Facebook, LinkedIn ou billetterie.</p>
      </div>
    </div>
  </div>
</section>

</main>

<footer id="telechargements" class="closing">
  <div class="wrap">
    <div class="call">
      <p class="lead">Télécharger le kit</p>
      <ul>
        <li><a href="assets/transversale-brand-kit.zip" download><span>Pack complet (SVG, fontes, guide)</span>transversale-brand-kit.zip ↓</a></li>
        <li><a href="logos/le-trait/lockup-color.svg" download><span>Logo principal vectoriel</span>lockup-color.svg ↓</a></li>
        <li><a href="logos/le-trait/mark-color.svg" download><span>Signe seul vectoriel</span>mark-color.svg ↓</a></li>
        <li><a href="logos/le-trait/barre-vermillon.svg" download><span>La barre transversale</span>barre-vermillon.svg ↓</a></li>
      </ul>
    </div>
    <p class="legal">Transversale asbl · Kit de marque «&nbsp;Le Trait&nbsp;» · Fontes Shrikhand et Alegreya Sans sous licence libre OFL.</p>
  </div>
</footer>

<aside class="typo-float" aria-label="Tester une fonte de titres">
  <div class="tf-head">
    <span>Fonte des titres (en direct)</span>
    <button class="tf-toggle" type="button" aria-expanded="true" aria-controls="tf-list">Réduire</button>
  </div>
  <div class="tf-list" id="tf-list">
    <button class="tf-opt" type="button" data-typo="" data-meta="Shrikhand · Regular 400 · Titres, affiches, accroches" aria-pressed="true"><span>Shrikhand</span><small>initiale</small></button>
    <button class="tf-opt" type="button" data-typo="t1" data-meta="Bricolage Grotesque · Bold 700 / ExtraBold 800 · Titres et affiches" aria-pressed="false"><span>Bricolage Grotesque</span><small>éditorial</small></button>
    <button class="tf-opt" type="button" data-typo="t2" data-meta="Barlow Condensed · Bold 700 / ExtraBold 800 · Titres et affiches" aria-pressed="false"><span>Barlow Condensed</span><small>affiche</small></button>
    <button class="tf-opt" type="button" data-typo="t3" data-meta="DM Serif Display · Regular 400 · Titres, affiches, accroches" aria-pressed="false"><span>DM Serif Display</span><small>contraste</small></button>
  </div>
</aside>

<script src="assets/motion/motion.js" defer></script>
<script src="nav.js" defer></script>
<script>
document.querySelectorAll('.copy-btn').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    var hex = btn.getAttribute('data-copy');
    if (navigator.clipboard) {{
      navigator.clipboard.writeText(hex).then(function () {{
        btn.textContent = 'Copié : ' + hex;
        setTimeout(function () {{ btn.textContent = 'Copier ' + hex; }}, 1500);
      }});
    }}
  }});
}});

(function () {{
  var box = document.querySelector('.typo-float');
  var toggle = box.querySelector('.tf-toggle');
  var opts = box.querySelectorAll('.tf-opt');
  var metaEl = document.getElementById('tf-meta');
  var frames = document.querySelectorAll('iframe.mock');

  function applyTypo(code, pushUrl) {{
    document.body.classList.remove('t1', 't2', 't3');
    if (code) document.body.classList.add(code);
    opts.forEach(function (b) {{
      var active = b.getAttribute('data-typo') === code;
      b.setAttribute('aria-pressed', active ? 'true' : 'false');
      if (active && metaEl) metaEl.textContent = b.getAttribute('data-meta');
    }});
    frames.forEach(function (f) {{
      try {{ f.contentWindow.postMessage({{ typo: code }}, '*'); }} catch (e) {{}}
    }});
    if (pushUrl && history.replaceState) {{
      var u = new URL(location.href);
      if (code) u.searchParams.set('typo', code); else u.searchParams.delete('typo');
      history.replaceState(null, '', u.toString());
    }}
  }}

  opts.forEach(function (b) {{
    b.addEventListener('click', function () {{
      applyTypo(b.getAttribute('data-typo'), true);
    }});
  }});

  toggle.addEventListener('click', function () {{
    var c = box.classList.toggle('collapsed');
    toggle.setAttribute('aria-expanded', c ? 'false' : 'true');
    toggle.textContent = c ? 'Agrandir' : 'Réduire';
  }});

  var init = new URLSearchParams(location.search).get('typo') || '';
  if (init === 't1' || init === 't2' || init === 't3') {{
    applyTypo(init, false);
    frames.forEach(function (f) {{
      f.addEventListener('load', function () {{
        try {{ f.contentWindow.postMessage({{ typo: init }}, '*'); }} catch (e) {{}}
      }});
    }});
  }}
}})();
</script>
</body>
</html>
'''

TYPO_PISTES = [
    dict(
        code='t1', file='typo-1.html', n='1', short='Bricolage',
        title='Bricolage Grotesque + Alegreya Sans',
        subtitle='Éditorial &amp; vivant',
        rationale="On conserve Alegreya Sans pour les textes courants et on remplace Shrikhand par Bricolage Grotesque : une grotesque expressive et contemporaine dont les courbes dialoguent avec le geste du pinceau, sans côté rétro.",
        head_font='Bricolage Grotesque', head_meta='Bricolage Grotesque · Bold 700 / ExtraBold 800 · Titres et affiches',
        body_font='Alegreya Sans', body_meta='Alegreya Sans · 400 / 700 / 800 · Textes et interfaces',
        weights=[('400', 'Regular 400 — Corps de texte courant'), ('700', 'Bold 700 — Intertitres et légendes'), ('800', 'ExtraBold 800 — Boutons, navigation, dates')],
    ),
    dict(
        code='t2', file='typo-2.html', n='2', short='Barlow Condensed',
        title='Barlow Condensed + Alegreya Sans',
        subtitle='Affiche &amp; scène',
        rationale="Barlow Condensed apporte une énergie d’affiche et de spectacle vivant : étroite, haute, très lisible même en grand format. Elle laisse toute la place au geste du pinceau du logo et s’accorde naturellement avec Alegreya Sans.",
        head_font='Barlow Condensed', head_meta='Barlow Condensed · Bold 700 / ExtraBold 800 · Titres, affiches, accroches',
        body_font='Alegreya Sans', body_meta='Alegreya Sans · 400 / 700 / 800 · Textes et interfaces',
        weights=[('400', 'Regular 400 — Corps de texte courant'), ('700', 'Bold 700 — Intertitres et légendes'), ('800', 'ExtraBold 800 — Boutons, navigation, dates')],
    ),
    dict(
        code='t3', file='typo-3.html', n='3', short='DM Serif Display',
        title='DM Serif Display + Alegreya Sans',
        subtitle='Contraste éditorial',
        rationale="DM Serif Display offre une alternative serif nette et tranchée, sans côté rond ni rétro : un fort contraste plein/délié qui donne une allure éditoriale et culturelle affirmée face à la rondeur d’Alegreya Sans.",
        head_font='DM Serif Display', head_meta='DM Serif Display · Regular 400 · Titres, affiches, accroches',
        body_font='Alegreya Sans', body_meta='Alegreya Sans · 400 / 700 / 800 · Textes et interfaces',
        weights=[('400', 'Regular 400 — Corps de texte courant'), ('700', 'Bold 700 — Intertitres et légendes'), ('800', 'ExtraBold 800 — Boutons, navigation, dates')],
    ),
]


def build_typo_page(p):
    q = f'?typo={p["code"]}'
    nav_links = [f'<a href="index.html"><span class="n">0</span><span>Actuelle · Shrikhand</span></a>']
    for item in TYPO_PISTES:
        cur = ' aria-current="page"' if item['code'] == p['code'] else ''
        nav_links.append(f'<a href="{item["file"]}"{cur}><span class="n">{item["n"]}</span><span>{item["short"]}</span></a>')

    weights_html = ''.join(f'<span style="font-weight:{w}">{p["body_font"]} {label}</span>' for w, label in p['weights'])

    others_li = ['<li><a href="index.html"><span>Kit actuel</span>Shrikhand + Alegreya Sans</a></li>']
    for item in TYPO_PISTES:
        if item['code'] != p['code']:
            others_li.append(f'<li><a href="{item["file"]}"><span>Piste {item["n"]}</span>{item["title"]}</a></li>')

    return f'''<!doctype html>
<html lang="fr" data-type="service" data-radius="sharp">
<head>
<meta name="robots" content="noindex">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p["title"]} · Exploration typo · Transversale</title>
<meta name="theme-color" content="#4A1230">
<link rel="icon" href="logos/le-trait/mark-color.svg">
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="kit.css">
<link rel="stylesheet" href="assets/motion/motion.css">
</head>
<body class="k-trait {p["code"]}">
<script>document.documentElement.classList.add('js','m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<header class="nav top">
  <a class="skip" href="#main">Aller au contenu</a>
  <div class="bar wrap">
    <a class="brand" href="index.html">Transversale<span>  · exploration typo</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
    <nav id="menu" aria-label="Pistes typographiques">
      {''.join(nav_links)}
    </nav>
  </div>
</header>

<main id="main">

<section class="intro hero" data-enter>
  <div class="wrap">
    <img class="hero__bg" src="logos/le-trait/mark-color.svg" alt="">
    <div class="hero-text">
      <p class="num">Exploration typo · Piste {p["n"]} sur 3</p>
      <h1>{p["title"]}</h1>
      <p class="desc">{p["subtitle"]}</p>
      <p class="sym">{p["rationale"]}</p>
      <div class="actions-row">
        <a class="btn" href="#situations">Voir les mises en situation</a>
        <a class="btn outline" href="index.html">Retour au kit actuel</a>
      </div>
    </div>
  </div>
</section>

<section id="typo" class="alt">
  <div class="wrap">
    <h2>Spécimen typographique</h2>
    <div class="pair">
      <div>
        <p class="tf head">Créer, transmettre, accompagner</p>
        <p class="alpha tf">Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz · 0123456789</p>
        <p class="fname"><strong>{p["head_meta"]}</strong></p>
      </div>
      <div>
        <p class="xf body">Parce que la culture est un formidable vecteur de rencontre, Transversale imagine des projets ouverts à toutes et tous : fanfare, contes, chant, lutherie.</p>
        <div class="weights">{weights_html}</div>
        <p class="fname"><strong>{p["body_meta"]}</strong></p>
      </div>
    </div>
  </div>
</section>

<section id="situations">
  <div class="wrap">
    <h2>Mises en situation avec {p["title"]}</h2>

    <h3 class="subhead">Site web (en-tête)</h3>
    <iframe class="mock mock-hero" src="mocks/trait-hero.html{q}" title="Site web ({p["title"]})" loading="eager"></iframe>

    <h3 class="subhead">Affiche &amp; post réseaux sociaux</h3>
    <div class="split">
      <div class="side">
        <p>Comparaison directe sur les formats événementiels : titre, date en orange, programme et pied de page.</p>
      </div>
      <div class="duo-box"><div class="duo"><iframe class="mock mock-poster" src="mocks/trait-poster.html{q}" title="Affiche ({p["title"]})" loading="eager"></iframe><iframe class="mock mock-post" src="mocks/trait-post.html{q}" title="Post réseaux ({p["title"]})" loading="eager"></iframe></div></div>
    </div>

    <h3 class="subhead">Carte de visite (85 × 55 mm)</h3>
    <iframe class="mock mock-card" src="mocks/trait-card.html{q}" title="Carte de visite ({p["title"]})" loading="eager"></iframe>

    <h3 class="subhead">En-tête de document A4 &amp; bannière réseaux</h3>
    <div class="split">
      <iframe class="mock mock-letter" src="mocks/trait-letter.html{q}" title="En-tête A4 ({p["title"]})" loading="eager"></iframe>
      <div class="side">
        <p style="margin-bottom:20px">Gabarit de courrier ou dossier A4 : l’équilibre entre le titre et le texte courant est particulièrement visible ici.</p>
        <iframe class="mock mock-banner" src="mocks/trait-banner.html{q}" title="Bannière ({p["title"]})" loading="eager"></iframe>
      </div>
    </div>
  </div>
</section>

</main>

<footer class="closing">
  <div class="wrap">
    <div class="call">
      <p class="lead">Comparer les combinaisons</p>
      <ul>{''.join(others_li)}</ul>
    </div>
    <p class="legal">Exploration typographique pour Transversale asbl · Identité «&nbsp;Le Trait&nbsp;».</p>
  </div>
</footer>

<script src="assets/motion/motion.js" defer></script>
<script src="nav.js" defer></script>
</body>
</html>
'''


if __name__ == '__main__':
    zp = build_zip()
    (ROOT / 'index.html').write_text(build_html(), encoding='utf-8')
    print(f'Generated index.html and {zp.relative_to(ROOT)} ({zp.stat().st_size} bytes)')
