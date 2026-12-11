#!/usr/bin/env python3
"""Génère index.html et les 4 pages de kit (trait.html, gaffer.html, place-libre.html, strates.html).

Une seule structure (fonction `kit_page`) pour les 4 kits : seules les données de BRANDS changent.
Lancer depuis la racine du dépôt :  python3 tools/build_kits.py
"""
import re, pathlib, html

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
    if r >= 7: return 'AAA'
    if r >= 4.5: return 'AA'
    if r >= 3: return 'grand'
    return 'non'

def fr(x): return f'{x:.1f}'.replace('.', ',')
def rgb(h): h = h.lstrip('#'); return ', '.join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))

def viewbox_ratio(path):
    m = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', (ROOT / path).read_text()[:600])
    return float(m.group(1)) / float(m.group(2))

# ---------------------------------------------------------------- données des 4 marques
PHOTO_HERO, PHOTO_AFF, PHOTO_POST = 'photos/potlatch32.jpg', 'photos/potlatch-tournai.jpg', 'photos/soiree-spectacles-13.jpg'

BRANDS = [
 dict(
  slug='trait', file='trait.html', dir='logos/le-trait', n=1, name='Le Trait', desc='lettrage au pinceau',
  symbol="Le nom est écrit au pinceau, en minuscules, couleur prune. La barre vermillon du premier t part en biais et passe au-dessus de tout le mot : c’est elle, la transversale. Seule, elle traverse une page, une affiche ou une photo.",
  dark=('Prune', '#4A1230'), ink='#4A1230', ink_name='prune',
  palette=[('Prune', '#4A1230', 'lettrage et fond'), ('Vermillon', '#E8361F', 'la barre'),
           ('Orange', '#FF9A1F', 'accent'), ('Sarcelle', '#0B8F96', 'accent froid'), ('Blanc', '#FFFFFF', 'fond')],
  title_font=('Shrikhand', 'Google Fonts, OFL'), text_font=('Alegreya Sans', 'Google Fonts, OFL'),
 ),
 dict(
  slug='gaffer', file='gaffer.html', dir='logos/le-gaffer', n=2, name='Le Gaffer', desc='bandes de scène',
  symbol="Sur une scène, on marque au gaffer l’endroit où chacun se place. Trois bandes déchirées, sarcelle, vermillon et orange, se croisent au même point : créer, transmettre, accompagner.",
  dark=('Vert plateau', '#123622'), ink='#123622', ink_name='vert plateau',
  palette=[('Vert plateau', '#123622', 'fond'), ('Vermillon', '#E8361F', 'bande'), ('Sarcelle', '#0B8F96', 'bande'),
           ('Orange fluo', '#FF9A1F', 'repère, bouton'), ('Blanc', '#FFFFFF', 'texte sur vert')],
  title_font=('Big Shoulders Display', 'Google Fonts, OFL'), text_font=('Archivo', 'Google Fonts, OFL'),
 ),
 dict(
  slug='place-libre', file='place-libre.html', dir='logos/la-place-libre', n=3, name='La Place libre', desc='cercle de pastilles',
  symbol="Sur les photos des balades contées, le public est assis en cercle dans l’herbe autour de la conteuse. Le mark garde ce cercle : huit pastilles découpées aux ciseaux, rouges, roses, jaunes et vertes comme l’herbe, et une place vide pour qui arrive.",
  dark=('Vert pelouse', '#123622'), ink='#123622', ink_name='vert pelouse',
  palette=[('Vert pelouse', '#123622', 'fond'), ('Vermillon', '#E8361F', 'pastille'), ('Orange', '#FF9A1F', 'titres sur vert'),
           ('Grenat', '#B01E2F', 'nom, titres sur blanc'), ('Rose', '#FF6F91', 'pastille'), ('Jaune', '#F2C200', 'bouton')],
  title_font=('Young Serif', 'Google Fonts, OFL'), text_font=('Atkinson Hyperlegible', 'Google Fonts, OFL'),
 ),
 dict(
  slug='strates', file='strates.html', dir='logos/strates', n=4, name='Strates, en plus gras', desc='trois strates et un point',
  symbol="Trois strates peintes pour créer, transmettre, accompagner, et un point sarcelle, la seule couleur froide. C’est le dessin de la première proposition, presque inchangé, avec des traits plus gras et quatre couleurs au lieu de deux.",
  dark=('Prune', '#4A1230'), ink='#1E0B12', ink_name='noir prune',
  palette=[('Prune', '#4A1230', 'strate, titres'), ('Terracotta', '#D9481C', 'strate, titres seulement'),
           ('Terracotta texte', '#B8300E', 'liens, boutons'), ('Ocre', '#F29A1F', 'strate'),
           ('Sarcelle', '#0B8F96', 'le point'), ('Blanc', '#FFFFFF', 'fond principal')],
  title_font=('Young Serif', 'Google Fonts, OFL'), text_font=('Archivo', 'Google Fonts, OFL'),
 ),
]

# ---------------------------------------------------------------- textes communs des mises en situation
PHOTO_HERO, PHOTO_AFF, PHOTO_POST = 'photos/potlatch32.jpg', 'photos/potlatch-tournai.jpg', 'photos/soiree-spectacles-13.jpg'
TXT = dict(
    kick='Mai 2027 · exemple', h1='Mini-festival', h1b='Mini-<br>festival',
    p='Neuf projets du collectif le même week-end, dehors&nbsp;: fanfare, contes, chant, lutherie.',
    btn='Voir le programme', nav=['Projets', 'Agenda', 'Stages', 'À propos'],
    strip=['À venir', 'Mini-festival · mai 2027', 'Stages · bientôt'],
    date='mai 2027',
    prog="Potlatch Orchestra · L’Épicerie Musicale · Canti d’Acqua · et six autres projets",
    post_t='En mai, dehors.', post_s='Mini-festival Transversale · programme à confirmer',
)

def img(b, f, cls='', alt=''):
    return f'<img class="{cls}" src="{b["dir"]}/{f}.svg" alt="{alt}">'

def orn(b, where):
    s, d = b['slug'], b['dir']
    if s == 'trait':
        return {'hero': f'<img class="orn barre" src="{d}/barre-vermillon.svg" alt="">',
                'poster': f'<img class="orn barre" src="{d}/barre-orange.svg" alt="">',
                'post': f'<i class="orn base"></i><img class="orn barre" src="{d}/barre-orange.svg" alt=""><img class="orn mk" src="{d}/mark-white.svg" alt="">'}[where]
    if s == 'gaffer':
        return {'hero': '<span class="orn t1"></span><span class="orn t2"></span>',
                'poster': f'<img class="orn mk" src="{d}/mark-color.svg" alt=""><span class="orn t1"></span>',
                'post': f'<span class="orn t1"></span><img class="orn mk" src="{d}/mark-white.svg" alt="">'}[where]
    if s == 'place-libre':
        return f'<img class="orn ring" src="{d}/mark-color.svg" alt="">'
    return {'hero': '', 'poster': f'<img class="orn mk" src="{d}/mark-color.svg" alt="">',
            'post': f'<img class="orn mk" src="{d}/mark-bw.svg" alt="">'}[where]

def mock_hero(b):
    t = TXT
    nav = ''.join(f'<span>{x}</span>' for x in t['nav'])
    lock = 'lockup-white' if b['slug'] == 'gaffer' else 'lockup-color'
    kick = f'<span class="tape">{t["kick"]}</span>' if b['slug'] == 'gaffer' else t['kick']
    strip = ''.join(f'<{"b" if i == 0 else "span"}>{x}</{"b" if i == 0 else "span"}>' for i, x in enumerate(t['strip']))
    trait = b['slug'] == 'trait'
    return f'''<div class="frame m-hero">
  <div class="m-nav">{img(b, lock, alt='Transversale')}<nav>{nav}</nav><span class="m-menu">Menu</span></div>
  <div class="m-main">
    <div class="m-txt"><span class="m-kick">{kick}</span><h4>{t['h1']}</h4><p>{t['p']}</p><span class="m-btn">{t['btn']}</span></div>
    <div class="m-ph"><div class="m-img" style="background-image:url({PHOTO_HERO})" role="img" aria-label="Le Potlatch Orchestra"></div>{'' if trait else orn(b, 'hero')}</div>
    {orn(b, 'hero') if trait else ''}
  </div>
  <div class="m-strip">{strip}</div>
</div>'''

def mock_poster(b):
    t = TXT; inside = b['slug'] == 'place-libre'
    lock = 'lockup-white' if b['slug'] in ('trait', 'gaffer', 'place-libre') else 'lockup-color'
    return f'''<div class="frame m-poster">
  <div class="m-ph"><div class="m-img" style="background-image:url({PHOTO_AFF})" role="img" aria-label="Le Potlatch Orchestra"></div>{orn(b, 'poster') if inside else ''}</div>{'' if inside else orn(b, 'poster')}
  <div class="m-body"><h4>{t['h1b']}</h4><div class="m-date">{t['date']} <small>exemple</small></div><p class="m-prog">{t['prog']}</p>{img(b, lock, 'm-foot', 'Transversale')}</div>
</div>'''

def mock_post(b):
    t = TXT; inside = b['slug'] == 'place-libre'
    return f'''<div class="frame m-post">
  <div class="m-ph"><div class="m-img" style="background-image:url({PHOTO_POST})" role="img" aria-label="Soirée de spectacles"></div>{orn(b, 'post') if inside else ''}</div>{'' if inside else orn(b, 'post')}
  <div class="m-body"><h4>{t['post_t']}</h4><p>{t['post_s']}</p></div>
</div>'''

def mock_card(b):
    s, d = b['slug'], b['dir']
    r_lock = {'trait': 'lockup-white', 'gaffer': 'lockup-white', 'place-libre': 'lockup-color', 'strates': 'lockup-color'}[s]
    extra = {'trait': '<img class="orn barre" src="%s/barre-orange.svg" alt="">' % d,
             'gaffer': '<span class="orn t1"></span><span class="orn t2"></span>', 'place-libre': '', 'strates': ''}[s]
    mk = {'trait': 'mark-white', 'gaffer': 'mark-white', 'place-libre': 'mark-white', 'strates': 'mark-white'}[s]
    vextra = {'trait': '<img class="orn barre" src="%s/barre-vermillon.svg" alt="">' % d,
              'gaffer': '<span class="orn t1"></span>', 'place-libre': '', 'strates': ''}[s]
    return f'''<div class="m-cards">
  <div class="frame m-card m-recto"><img class="m-lock" src="{d}/{r_lock}.svg" alt="Transversale">{extra}</div>
  <div class="frame m-card m-verso">{vextra}<img class="m-mk" src="{d}/{mk}.svg" alt="">
    <div class="m-id"><b>Prénom Nom</b><span>Chargé·e de projet · exemple</span></div>
    <div class="m-co"><span>transversale.be</span><span>prenom.nom@transversale.be</span></div></div>
</div>'''

# ---------------------------------------------------------------- pages de mock (affichées dans des iframes)
MOCK_TITLES = {'hero': 'Le site du mini-festival (exemple)', 'poster': 'L’affiche du mini-festival (exemple)', 'post': 'Le post réseaux du mini-festival (exemple)', 'card': 'La carte de visite (exemple)'}

DUO = {'trait': ['#4A1230', '#E8361F', '#FFE6D5'], 'gaffer': ['#123622', '#0B8F96', '#D8F2EF'],
       'place-libre': ['#123622', '#4E8A3C', '#F2C200'], 'strates': ['#4A1230', '#D9481C', '#F29A1F']}

def duo_svg(b):
    cols = [[int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in DUO[b['slug']]]
    f = ''.join('<feFuncR type="table" tableValues="%s"/>' % ' '.join('%.3f' % c[0] for c in cols)
                + '<feFuncG type="table" tableValues="%s"/>' % ' '.join('%.3f' % c[1] for c in cols)
                + '<feFuncB type="table" tableValues="%s"/>' % ' '.join('%.3f' % c[2] for c in cols) for _ in [0])
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="duo" color-interpolation-filters="sRGB">'
            '<feColorMatrix type="matrix" values="0.33 0.59 0.11 0 0  0.33 0.59 0.11 0 0  0.33 0.59 0.11 0 0  0 0 0 1 0"/>'
            '<feComponentTransfer>%s</feComponentTransfer></filter></svg>' % f)

def strate_svg(b):
    out = duo_svg(b)
    if b['slug'] == 'strates':
        clip = (ROOT / 'logos/strates/_clip_soft.txt').read_text().strip()
        out += '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><clipPath id="strate" clipPathUnits="objectBoundingBox"><path d="%s"/></clipPath></svg>' % clip
    return out

MOCK_JS = """<script>(function(){function s(){var h=Math.ceil(document.documentElement.getBoundingClientRect().height);parent.postMessage({mockHeight:h},'*')}addEventListener('load',s);addEventListener('resize',s);if(window.ResizeObserver)new ResizeObserver(s).observe(document.body)})()</script>"""

def mock_page(b, kind):
    body = {'hero': mock_hero, 'poster': mock_poster, 'post': mock_post, 'card': mock_card}[kind](b)
    js = MOCK_JS if kind in ('hero', 'card') else ''
    return ('<!doctype html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s</title><base href="../"><link rel="stylesheet" href="fonts/fonts.css"><link rel="stylesheet" href="mocks.css"></head>\n'
            '<body class="k-%s">%s%s%s</body></html>\n') % (MOCK_TITLES[kind], b['slug'], strate_svg(b), body, js)

def mock_frame(b, kind):
    return '<iframe class="mock mock-%s" src="mocks/%s-%s.html" title="%s" loading="eager"></iframe>' % (kind, b['slug'], kind, MOCK_TITLES[kind])

# ---------------------------------------------------------------- navigation
SHORT = {'trait': 'Trait', 'gaffer': 'Gaffer', 'place-libre': 'Place libre', 'strates': 'Strates'}

def topbar(cur):
    items = [('', 'Les 4', 'Les 4', 'index.html', 'home')] + [(str(b['n']), b['name'].split(',')[0], SHORT[b['slug']], b['file'], b['slug']) for b in BRANDS]
    links = ''.join(
        '<a href="%s"%s><span class="n">%s</span><span class="full">%s</span><span class="short">%s</span></a>'
        % (h, ' aria-current="page"' if sl == cur else '', n, full, short) for n, full, short, h, sl in items)
    return f'<header class="nav top"><a class="skip" href="#main">Aller au contenu</a><div class="bar wrap"><a class="brand" href="index.html">Transversale<span>  · brand kits</span></a><button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button><nav id="menu" aria-label="Les 4 propositions">{links}</nav></div></header>'

HEAD = '''<!doctype html>
<html lang="fr" data-type="service" data-radius="sharp">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="page-type" content="service">
<meta name="site-kind" content="other">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="share.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#000000">
<link rel="icon" href="{icon}">
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="kit.css">
<link rel="stylesheet" href="assets/motion/motion.css">
</head>
'''

def closing(cur):
    links = ''.join(f'<li><a href="{x["file"]}"><span>Kit {x["n"]}</span>{x["name"]}</a></li>' for x in BRANDS if x['slug'] != cur)
    if cur != 'home':
        links = '<li><a href="index.html"><span>Retour</span>Les 4 côte à côte</a></li>' + links
    else:
        links = ''.join(f'<li><a href="{x["file"]}"><span>Kit {x["n"]}</span>{x["name"]}</a></li>' for x in BRANDS)
    return f'''<footer class="closing"><div class="wrap">
  <div class="call"><p class="lead">{'Choisir un kit' if cur == 'home' else 'Voir aussi'}</p><ul>{links}</ul></div>
  <p class="legal">Je n’ai pas redessiné les logos : je les ai mis en forme, un kit par proposition. Photos : Transversale asbl (transversale.be). Fontes : Google Fonts, licence OFL. Le nom, les dates et le lieu du mini-festival de mai sont des exemples, à confirmer.</p>
</div></footer>'''

def dot_img(hx):
    f = 'assets/dots/%s.svg' % hx.lstrip('#').lower()
    (ROOT / f).write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="5" fill="%s"/></svg>\n' % hx)
    return '<img src="%s" alt="">' % f

def kit_page(b, i):
    d = b['dir']
    next_b = BRANDS[(i + 1) % 4]
    tiles = ''.join(
        '<figure class="tile %s"><div class="art"><img src="%s/%s-%s.svg" alt="%s %s, %s"></div></figure>'
        % (kind, d, kind, v, kind.capitalize(), b['name'], name.lower())
        for kind in ('mark', 'lockup') for v, name in (('color', 'couleur'), ('bw', 'noir et blanc')))
    files = [('mark-color', 'Mark couleur'), ('mark-bw', 'Mark noir et blanc'), ('mark-white', 'Mark blanc'),
             ('lockup-color', 'Lockup couleur'), ('lockup-bw', 'Lockup noir et blanc'), ('lockup-white', 'Lockup blanc')]
    dl = ''.join('<li><a href="%s/%s.svg" download>%s<i> ↓</i></a></li>' % (d, f, n) for f, n in files)
    dots = ''.join('<li>%s<code>%s</code></li>' % (dot_img(hx), hx) for _, hx, _r in b['palette'])
    tf, xf = b['title_font'][0], b['text_font'][0]
    desc = '%s : %s. Direction d’identité %d sur 4 pour Transversale asbl.' % (b['name'], b['desc'], b['n'])
    return HEAD.format(title='%s · direction d’identité Transversale' % b['name'], icon='%s/mark-color.svg' % d, desc=desc) + f'''<body class="k-{b['slug']}">
<script>document.documentElement.classList.add('js','m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
{topbar(b['slug'])}
<main id="main">

<section class="intro hero" data-enter>
  <div class="wrap">
    <img class="hero__bg" src="{d}/mark-color.svg" alt="">
    <div class="hero-text">
      <p class="num">Direction {b['n']} sur 4</p>
      <h1>{b['name']}, direction d’identité</h1>
      <p class="desc">{b['desc']}</p>
      <p class="sym">{b['symbol']}</p>
      <a class="btn" href="#logo">Voir le logo</a>
    </div>
  </div>
</section>

<section id="logo">
  <div class="wrap">
    <h2>Mark et lockup</h2>
    <div class="tiles">{tiles}</div>
    <ul class="dl">{dl}</ul>
  </div>
</section>

<section id="couleurs" class="alt">
  <div class="wrap">
    <h2>Palette et fontes</h2>
    <ul class="dots">{dots}</ul>
    <div class="pair">
      <div><p class="tf head">Créer, transmettre, accompagner</p><p class="fname">{tf} · titres</p></div>
      <div><p class="xf body">Parce que la culture est un formidable vecteur de rencontre, Transversale imagine des projets ouverts à toutes et tous.</p><p class="fname">{xf} · texte</p></div>
    </div>
  </div>
</section>

<section id="situations">
  <div class="wrap">
    <h2>Le site du mini-festival</h2>
    {mock_frame(b, 'hero')}
  </div>
</section>

<section id="affiche" class="alt">
  <div class="wrap">
    <div class="split">
      <div class="side">
        <h2>L’affiche et le post</h2>
        <p>Les mêmes éléments sur deux formats : le logo, la palette, la fonte.</p>
      </div>
      <div class="duo-box"><div class="duo">{mock_frame(b, 'poster')}{mock_frame(b, 'post')}</div></div>
    </div>
  </div>
</section>

<section id="carte">
  <div class="wrap">
    <div class="split">
      <div class="side">
        <h2>La carte de visite</h2>
        <p>Recto et verso, au format 85 × 55 mm.</p>
        <a class="btn dark" href="{next_b['file']}">Direction suivante : {next_b['name'].split(',')[0]}</a>
      </div>
      {mock_frame(b, 'card')}
    </div>
  </div>
</section>

</main>
{closing(b['slug'])}
<script src="assets/motion/motion.js" defer></script>
<script src="nav.js" defer></script>
</body>
</html>
'''

def home():
    marks = ''.join('<li><a href="%s" aria-label="Direction %d, %s"><img src="%s/mark-color.svg" alt=""></a></li>' % (x['file'], x['n'], x['name'], x['dir']) for x in BRANDS)
    cards = ''.join('<li class="card c-%s"><div class="body"><span class="c-mark"><img src="%s/mark-color.svg" alt=""></span><a class="h" href="%s">%s</a></div></li>' % (x['slug'], x['dir'], x['file'], x['name']) for x in BRANDS)
    return HEAD.format(title='Transversale · 4 brand kits', icon='logos/le-trait/mark-color.svg',
        desc='Quatre propositions d’identité pour Transversale asbl : Le Trait, Le Gaffer, La Place libre, Strates.') + f'''<body class="home">
<script>document.documentElement.classList.add('js','m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
{topbar('home')}
<main id="main">
<section class="intro hero" data-enter>
  <div class="wrap">
    <div class="hero-text">
      <h1>Transversale asbl : 4 propositions d’identité</h1>
      <p class="desc">Un kit par proposition, construits de la même façon.</p>
      <a class="btn" href="#choix">Voir les 4 choix</a>
      <ul class="marks">{marks}</ul>
    </div>
  </div>
</section>
<section id="choix" class="alt">
  <div class="wrap">
    <h2>Les 4 choix</h2>
    <ul class="cards">{cards}</ul>
  </div>
</section>
</main>
{closing('home')}
<script src="assets/motion/motion.js" defer></script>
<script src="nav.js" defer></script>
</body>
</html>
'''

if __name__ == '__main__':
    (ROOT / 'index.html').write_text(home())
    (ROOT / 'mocks').mkdir(exist_ok=True)
    for i, b in enumerate(BRANDS):
        (ROOT / b['file']).write_text(kit_page(b, i))
        for kind in ('hero', 'poster', 'post', 'card'):
            (ROOT / 'mocks' / ('%s-%s.html' % (b['slug'], kind))).write_text(mock_page(b, kind))
    print('ok')
