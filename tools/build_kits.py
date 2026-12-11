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
  symbol="Le nom est écrit au pinceau, en minuscules. La barre du premier t part en biais et passe au-dessus de tout le mot : c’est elle, la transversale. Seule, elle traverse une page, une affiche ou une photo.",
  dark=('Suie', '#1A0F0C'), ink='#1A0F0C', ink_name='suie',
  palette=[('Vermillon', '#D42A1C', 'fond et lettrage'), ('Orange pinceau', '#FF8A1F', 'la barre'),
           ('Brique', '#7E1D12', 'texte sur blanc'), ('Suie', '#1A0F0C', 'encre'), ('Blanc', '#FFFFFF', 'fond')],
  rule="L’orange ne sert jamais au texte sur blanc : il reste pour la barre et les aplats, avec du texte suie dessus.",
  title_font=('Shrikhand', 'Google Fonts, OFL'), text_font=('Alegreya Sans', 'Google Fonts, OFL'),
  scale=[('Titre', 56, 'tf', 'Créer, transmettre'), ('Sous-titre', 32, 'tf', 'Potlatch Orchestra'),
         ('Texte', 18, 'xf', 'Au croisement de la création artistique, de la participation citoyenne et de la vie locale.'),
         ('Légende', 13, 'xf b', 'Neder-over-Heembeek · mai 2027')],
  min=dict(mark=16, mark_mm=8, lock=110, lock_mm=28),
  do1=("Blanc sur vermillon ou sur suie, couleur sur blanc.", 'on-dark'),
  do2=("La barre orange traverse la photo : elle signe sans répéter le logo.", 'signature'),
  dont2=("Mark couleur sur le vermillon : le t disparaît.", '#D42A1C'),
  avatars=[('#D42A1C', 'mark-white', 74, None), ('#FFFFFF', 'mark-color', 74, '1px solid #ccc')],
  fav=('mark-bw', 'mark-color'),
 ),
 dict(
  slug='gaffer', file='gaffer.html', dir='logos/le-gaffer', n=2, name='Le Gaffer', desc='bandes de scène',
  symbol="Sur une scène, on marque au gaffer l’endroit où chacun se place. Trois bandes déchirées se croisent au même point : créer, transmettre, accompagner.",
  dark=('Noir plateau', '#141414'), ink='#141414', ink_name='noir plateau',
  palette=[('Noir plateau', '#141414', 'fond'), ('Rouge gaffer', '#E8361F', 'bande'), ('Orange fluo', '#FF8A00', 'repère, bouton'),
           ('Bordeaux', '#B0182F', 'bande, jamais texte sur noir'), ('Blanc', '#FFFFFF', 'texte sur noir')],
  rule="Le bordeaux reste une bande : jamais du texte sur noir. L’orange fluo marque les repères et les boutons.",
  title_font=('Big Shoulders Display', 'Google Fonts, OFL'), text_font=('Archivo', 'Google Fonts, OFL'),
  scale=[('Titre', 72, 'tf', 'Créer, transmettre'), ('Sous-titre', 38, 'tf', 'Caliban et la Macrale'),
         ('Texte', 18, 'xf', 'Au croisement de la création artistique, de la participation citoyenne et de la vie locale.'),
         ('Légende', 13, 'xf b', 'Neder-over-Heembeek · mai 2027')],
  min=dict(mark=20, mark_mm=8, lock=110, lock_mm=30),
  do1=("Blanc sur noir plateau : il se lit de loin sur un mur clair.", 'on-dark'),
  do2=("La date sur une bande, comme un repère collé au sol.", 'signature'),
  dont2=("Mark couleur sur le rouge : les bandes se noient.", '#E8361F'),
  avatars=[('#141414', 'mark-color', 80, None), ('#FF8A00', 'mark-bw', 80, None)],
  fav=('mark-bw', 'mark-color'),
 ),
 dict(
  slug='place-libre', file='place-libre.html', dir='logos/la-place-libre', n=3, name='La Place libre', desc='cercle de pastilles',
  symbol="Sur les photos des balades contées, le public est assis en cercle dans l’herbe autour de la conteuse. Le mark garde ce cercle : huit pastilles découpées aux ciseaux, et une place vide pour qui arrive.",
  dark=('Vert pelouse', '#123622'), ink='#123622', ink_name='vert pelouse',
  palette=[('Vert pelouse', '#123622', 'fond'), ('Vermillon', '#E8361F', 'pastille'), ('Orange', '#FF9A1F', 'titres sur vert'),
           ('Grenat', '#B01E2F', 'nom, titres sur blanc'), ('Rose', '#FF6F91', 'pastille'), ('Jaune', '#F2C200', 'bouton')],
  rule="Le vermillon sur le vert sert aux pastilles, jamais à du texte.",
  title_font=('Young Serif', 'Google Fonts, OFL'), text_font=('Atkinson Hyperlegible', 'Google Fonts, OFL'),
  scale=[('Titre', 56, 'tf', 'Créer, transmettre'), ('Sous-titre', 32, 'tf', 'Balade contes et musique'),
         ('Texte', 18, 'xf', 'Au croisement de la création artistique, de la participation citoyenne et de la vie locale.'),
         ('Légende', 13, 'xf b', 'Neder-over-Heembeek · mai 2027')],
  min=dict(mark=24, mark_mm=10, lock=130, lock_mm=35),
  do1=("Couleur sur blanc, blanc sur vert pelouse.", 'on-dark'),
  do2=("Le cercle encadre une photo ou un message : la place libre reste ouverte.", 'signature'),
  dont2=("Mark couleur sur l’orange : les pastilles se confondent avec le fond.", '#FF9A1F'),
  avatars=[('#FFFFFF', 'mark-color', 86, '1px solid #ccc'), ('#123622', 'mark-white', 86, None)],
  fav=('mark-bw', 'mark-color'),
 ),
 dict(
  slug='strates', file='strates.html', dir='logos/strates', n=4, name='Strates, en plus gras', desc='trois strates et un point',
  symbol="Trois strates peintes pour créer, transmettre, accompagner, et un point sarcelle, la seule couleur froide. C’est le dessin de la première proposition, presque inchangé, avec des traits plus gras et quatre couleurs au lieu de deux.",
  dark=('Prune', '#4A1230'), ink='#1E0B12', ink_name='noir prune',
  palette=[('Prune', '#4A1230', 'strate, titres'), ('Terracotta', '#D9481C', 'strate, titres seulement'),
           ('Terracotta texte', '#B8300E', 'liens, boutons'), ('Ocre', '#F29A1F', 'strate'),
           ('Sarcelle', '#0B8F96', 'le point'), ('Blanc', '#FFFFFF', 'fond principal')],
  rule="Le terracotta #D9481C reste pour les titres et les aplats ; liens et boutons prennent le terracotta texte #B8300E. À 16 px, le favicon se fait en noir.",
  title_font=('Young Serif', 'Google Fonts, OFL'), text_font=('Archivo', 'Google Fonts, OFL'),
  scale=[('Titre', 56, 'tf', 'Créer, transmettre'), ('Sous-titre', 32, 'tf', 'Balade contes et musique'),
         ('Texte', 18, 'xf', 'Au croisement de la création artistique, de la participation citoyenne et de la vie locale.'),
         ('Légende', 13, 'xf cond', 'Agenda · Fanfare · Jeune public')],
  min=dict(mark=24, mark_mm=10, lock=140, lock_mm=35),
  do1=("Couleur sur blanc, blanc sur prune ou sur terracotta.", 'on-dark'),
  do2=("Une photo découpée dans une strate.", 'signature'),
  dont2=("Mark couleur sur le terracotta : la strate terracotta disparaît.", '#D9481C'),
  avatars=[('#FFFFFF', 'mark-color', 72, '1px solid #ccc'), ('#D9481C', 'mark-white', 74, None)],
  fav=('mark-bw', 'mark-color'),
 ),
]

# ---------------------------------------------------------------- textes communs des mises en situation
TXT = dict(
    kick='Mai 2027 · exemple', h1='Mini-festival', h1b='Mini-<br>festival',
    p='Neuf projets du collectif le même week-end, dehors&nbsp;: fanfare, contes, chant, lutherie.',
    btn='Voir le programme', nav=['Projets', 'Agenda', 'Stages', 'À propos'],
    strip=['À venir', 'Mini-festival · mai 2027', 'Stages · bientôt'],
    date='mai 2027',
    prog="Potlatch Orchestra · L’Épicerie Musicale · Canti d’Acqua · Caliban et la Macrale · Un Dimanche au Soleil · Ateliers Voix et Rythmes · Lutherie Récup’ · Balade Contes et Musique · IMANA",
    post_t='En mai, dehors.', post_s='Mini-festival Transversale · programme à confirmer',
    sig=['Prénom Nom', 'Coordination · Transversale asbl', 'Kruipweg 7, 1120 Neder-over-Heembeek', 'transversale.be · info@transversale.be'],
)

def img(b, f, cls='', alt=''):
    return f'<img class="{cls}" src="{b["dir"]}/{f}.svg" alt="{alt}">'

# ---------------------------------------------------------------- ornements propres à chaque marque (mêmes emplacements)
def orn(b, where):
    s = b['slug']; d = b['dir']
    if s == 'trait':
        return {
         'hero': f'<img class="orn barre" src="{d}/barre-orange.svg" alt="">',
         'poster': f'<img class="orn barre" src="{d}/barre-orange.svg" alt="">',
         'post': f'<i class="orn base"></i><img class="orn barre" src="{d}/barre-orange.svg" alt=""><img class="orn mk" src="{d}/mark-white.svg" alt="">',
        }[where]
    if s == 'gaffer':
        return {
         'hero': f'<span class="orn t1"></span><span class="orn t2"></span>',
         'poster': f'<img class="orn mk" src="{d}/mark-color.svg" alt=""><span class="orn t1"></span>',
         'post': f'<span class="orn t1"></span><img class="orn mk" src="{d}/mark-bw.svg" alt="">',
        }[where]
    if s == 'place-libre':
        return f'<img class="orn ring" src="{d}/mark-color.svg" alt="">'
    return {  # strates
         'hero': '',
         'poster': f'<img class="orn mk" src="{d}/mark-color.svg" alt="">',
         'post': f'<img class="orn mk" src="{d}/mark-bw.svg" alt="">',
    }[where]

def mock_hero(b):
    t = TXT; nav = ''.join(f'<span>{x}</span>' for x in t['nav'])
    lock = 'lockup-white' if b['slug'] == 'gaffer' else 'lockup-color'
    h1 = t['h1']
    kick = f'<span class="tape">{t["kick"]}</span>' if b['slug'] == 'gaffer' else t['kick']
    strip = ''.join(f'<{"b" if i == 0 else "span"}>{x}</{"b" if i == 0 else "span"}>' for i, x in enumerate(t['strip']))
    return f'''<div class="frame m-hero">
  <div class="m-nav">{img(b, lock, alt='Transversale')}<nav>{nav}</nav></div>
  <div class="m-main">
    <div class="m-txt"><span class="m-kick">{kick}</span><h4>{h1}</h4><p>{t['p']}</p><span class="m-btn">{t['btn']}</span></div>
    <div class="m-ph"><div class="m-img" style="background-image:url({PHOTO_HERO})" role="img" aria-label="Le Potlatch Orchestra"></div>{'' if b['slug'] == 'trait' else orn(b, 'hero')}</div>
    {orn(b, 'hero') if b['slug'] == 'trait' else ''}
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
  <div class="m-ph"><div class="m-img" style="background-image:url({PHOTO_POST})" role="img" aria-label="Soirée spectacles"></div>{orn(b, 'post') if inside else ''}</div>{'' if inside else orn(b, 'post')}
  <div class="m-body"><h4>{t['post_t']}</h4><p>{t['post_s']}</p></div>
</div>'''

def mock_sig(b):
    s = TXT['sig']
    return f'''<div class="m-sig">
  <div class="m-sig-body">Bonjour,<br>je vous envoie le dossier du mini-festival en pièce jointe.<br>Bonne journée,</div>
  <div class="m-sig-row">{img(b, 'mark-color', '', 'Transversale')}<div><b>{s[0]}</b><br><span class="role">{s[1]}</span><br>{s[2]}<br><span class="lnk">{s[3]}</span></div></div>
</div>'''

def mock_avatars(b):
    A, B = b['avatars']
    def av(c, size):
        bg, f, w, bd = c
        st = f'width:{size}px;height:{size}px;background:{bg};' + (f'border:{bd};' if bd else '')
        return f'<div class="av" style="{st}"><img src="{b["dir"]}/{f}.svg" style="width:{w}%" alt="Avatar"></div>'
    return f'<div class="m-avatars">{av(A, 136)}{av(B, 136)}{av(A, 40)}</div>'

# ---------------------------------------------------------------- vignettes usages
def usage(b):
    d = b['dir']; dn = b['dark'][1]
    def tile(kind, body, cap, bg='#fff', extra=''):
        ok = kind == 'ok'
        return f'''<figure class="use {'ok' if ok else 'no'}"><div class="use-art" style="background:{bg}">{body}</div>
<figcaption><b>{'À faire' if ok else 'À éviter'}</b> {cap}</figcaption></figure>'''
    sig_body = {
      'trait': f'<div class="ph" style="background-image:url({PHOTO_POST})"></div><img class="bar" src="{d}/barre-orange.svg" alt="">',
      'gaffer': f'<div class="ph" style="background-image:url({PHOTO_POST})"></div><span class="tp"></span><span class="tape big">{"mai 2027"}</span>',
      'place-libre': f'<div class="ph circ" style="background-image:url({PHOTO_POST})"></div><img class="ring" src="{d}/mark-color.svg" alt="">',
      'strates': f'<div class="ph strate" style="background-image:url({PHOTO_POST})"></div>',
    }[b['slug']]
    return ''.join([
      tile('ok', f'<img class="u-lock" src="{d}/lockup-white.svg" alt="">', b['do1'][0], bg=dn),
      tile('ok', f'<div class="u-sig u-{b["slug"]}">{sig_body}</div>', b['do2'][0], bg='#fff'),
      tile('no', f'<img class="u-mark stretch" src="{d}/mark-color.svg" alt="">', "Ne pas étirer ni pencher le logo.", bg='#fff'),
      tile('no', f'<img class="u-mark" src="{d}/mark-color.svg" alt="">', b['dont2'][0], bg=b['dont2'][1]),
    ])

# ---------------------------------------------------------------- navigation
def topbar(cur):
    items = [('Les 4', 'index.html', 'home')] + [(f'{b["n"]} {b["name"].split(",")[0]}', b['file'], b['slug']) for b in BRANDS]
    cur_attr = ' aria-current="page"'
    links = ''.join('<a href="%s"%s>%s</a>' % (h, cur_attr if sl == cur else '', t) for t, h, sl in items)
    return f'<header class="top"><div class="wrap"><a class="brand" href="index.html">Transversale · brand kits</a><nav aria-label="Les 4 propositions">{links}</nav></div></header>'

HEAD = '''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" href="{icon}">
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="kit.css">
</head>
'''

def swatch_row(b):
    out = []
    ink = b['ink']
    for name, hx, role in b['palette']:
        rw, ri = ratio(hx, '#FFFFFF'), ratio(hx, ink)
        best = '#FFFFFF' if rw >= ri else ink
        bd = ' style="box-shadow:inset 0 0 0 1px #ccc"' if hx == '#FFFFFF' else ''
        out.append(f'''<div class="sw"><div class="chip" style="background:{hx};color:{best}"{bd}>Aa</div>
<div class="info"><b>{name}</b><span class="role">{role}</span>
<dl><dt>HEX</dt><dd>{hx}</dd><dt>RVB</dt><dd>{rgb(hx)}</dd></dl>
<table class="wcag"><tr><th>Texte</th><th>Rapport</th><th>WCAG</th></tr>
<tr><td>blanc</td><td>{fr(rw)}:1</td><td class="v-{verdict(rw).replace(' ', '-')}">{verdict(rw)}</td></tr>
<tr><td>encre</td><td>{fr(ri)}:1</td><td class="v-{verdict(ri).replace(' ', '-')}">{verdict(ri)}</td></tr></table></div></div>''')
    return ''.join(out)

def kit_page(b, i):
    d = b['dir']
    prev_b, next_b = BRANDS[(i - 1) % 4], BRANDS[(i + 1) % 4]
    lock_ratio = viewbox_ratio(f'{d}/lockup-color.svg')
    lock_h = 240 / lock_ratio
    lock_pad = lock_h / 4
    m = b['min']
    dn_name, dn = b['dark']
    tiles = lambda kind: ''.join(
        f'''<figure class="tile"><div class="art" style="background:{bg}"><img src="{d}/{kind}-{v}.svg" alt="{kind.capitalize()} {name.lower()}"></div>
<figcaption><span>{name}</span><a href="{d}/{kind}-{v}.svg" download>{kind}-{v}.svg ↓</a></figcaption></figure>'''
        for v, name, bg in (('color', 'Couleur', '#fff'), ('bw', 'Noir et blanc', '#fff'), ('white', f'Blanc sur {dn_name.lower()}', dn)))
    sizes = ''.join(f'<figure><img src="{d}/{b["fav"][0] if s == 16 else b["fav"][1]}.svg" width="{s}" height="{s}" alt=""><figcaption>{s}</figcaption></figure>' for s in (16, 24, 32, 48, 96, 192))
    sizes_l = ''.join(f'<figure><img src="{d}/lockup-color.svg" style="width:{w}px" alt=""><figcaption>{w} px</figcaption></figure>' for w in (m['lock'], 220, 400))
    strate_svg = ''
    if b['slug'] == 'strates':
        clip = (ROOT / 'logos/strates/_clip.txt').read_text().strip()
        strate_svg = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><clipPath id="strate" clipPathUnits="objectBoundingBox"><path d="{clip}"/></clipPath></svg>'
    tf, xf = b['title_font'][0], b['text_font'][0]
    scale = ''.join(f'<div class="row"><span class="lab">{n}<em>{px} px</em></span><p class="{c}" style="font-size:{px}px">{txt}</p></div>' for n, px, c, txt in b['scale'])
    return HEAD.format(title=f'{b["name"]} · brand kit Transversale', icon=f'{d}/mark-color.svg') + f'''<body class="k-{b['slug']}">
{topbar(b['slug'])}
<nav class="sub" aria-label="Sections"><div class="wrap"><a href="#logo">Logo</a><a href="#tailles">Tailles</a><a href="#couleurs">Couleurs</a><a href="#typo">Typographie</a><a href="#usages">Usages</a><a href="#situations">Mises en situation</a></div></nav>
<main class="wrap">

<section class="intro" id="piste">
  <p class="num">Kit {b['n']} sur 4</p>
  <h1>{b['name']}</h1>
  <p class="desc">{b['desc']}</p>
  <p class="sym">{b['symbol']}</p>
</section>

<section id="logo">
  <h2><span>1</span>Logo</h2>
  <h3>Mark</h3>
  <div class="tiles">{tiles('mark')}</div>
  <h3>Lockup</h3>
  <div class="tiles">{tiles('lockup')}</div>
</section>

<section id="tailles">
  <h2><span>2</span>Tailles</h2>
  <h3>Mark, du favicon à l’écran d’accueil</h3>
  <div class="sizes">{sizes}</div>
  <h3>Lockup</h3>
  <div class="sizes lock">{sizes_l}</div>
  <div class="rules">
    <figure class="zone"><div class="stage"><div class="zbox" style="padding:30px"><img src="{d}/mark-color.svg" width="120" height="120" alt=""></div></div><figcaption><b>Zone de protection du mark</b>Un quart de la hauteur du mark, libre de tout texte et de tout bord, sur les quatre côtés.</figcaption></figure>
    <figure class="zone"><div class="stage"><div class="zbox" style="padding:{lock_pad:.0f}px"><img src="{d}/lockup-color.svg" width="240" alt=""></div></div><figcaption><b>Zone de protection du lockup</b>Un quart de la hauteur du lockup, sur les quatre côtés.</figcaption></figure>
    <figure class="minsize"><div class="stage"><div class="mbox"><img src="{d}/mark-color.svg" width="{m['mark']}" height="{m['mark']}" alt=""><img src="{d}/lockup-color.svg" width="{m['lock']}" alt=""></div></div><figcaption><b>Taille minimale</b>Mark : {m['mark']} px à l’écran, {m['mark_mm']} mm imprimé.<br>Lockup : {m['lock']} px de large, {m['lock_mm']} mm imprimé.</figcaption></figure>
    <figure class="affmini"><div class="stage"><div class="abox" style="background:{dn}"><img src="{d}/mark-white.svg" alt=""></div></div><figcaption><b>Affiche</b>Mark de la moitié de la largeur de l’affiche, centré ou rogné par un bord.</figcaption></figure>
  </div>
</section>

<section id="couleurs">
  <h2><span>3</span>Couleurs</h2>
  <div class="palette">{swatch_row(b)}</div>
  <p class="note">Contraste WCAG 2.1 du texte sur chaque couleur : AA = 4,5 : 1 pour le texte courant, « grand » = 3 : 1, valable à partir de 24 px (ou 19 px gras). Encre : {b['ink_name']} {b['ink']}. {b['rule']}</p>
</section>

<section id="typo">
  <h2><span>4</span>Typographie</h2>
  <div class="fonts">
    <div class="font"><span class="lab">Titres</span><p class="tf specimen">{tf}</p><span class="meta">{b['title_font'][1]}</span></div>
    <div class="font"><span class="lab">Texte</span><p class="xf specimen">{xf}</p><span class="meta">{b['text_font'][1]}</span></div>
  </div>
  <div class="scale">{scale}</div>
</section>

<section id="usages">
  <h2><span>5</span>Usages, à faire et à éviter</h2>
  <div class="uses">{usage(b)}</div>
</section>

<section id="situations">
  <h2><span>6</span>Mises en situation</h2>
  {strate_svg}
  <h3>Hero du site</h3>
  {mock_hero(b)}
  <p class="cap">Page d’accueil, 1240 px.</p>
  <div class="mock-row">
    <div><h3>Affiche</h3>{mock_poster(b)}<p class="cap">A3.</p></div>
    <div><h3>Post réseaux</h3>{mock_post(b)}<p class="cap">Carré, 1080 px.</p></div>
    <div><h3>Signature de mail</h3>{mock_sig(b)}<p class="cap">Le mark couleur, le reste en texte.</p>
      <h3>Avatar</h3>{mock_avatars(b)}<p class="cap">Rond, 160 et 40 px.</p></div>
  </div>
  <p class="note">Exemple : le nom, les dates et le lieu du mini-festival de mai restent à confirmer. Photos : Transversale asbl (transversale.be).</p>
</section>

<nav class="pager" aria-label="Autres kits">
  <a href="{prev_b['file']}"><span>← Kit {prev_b['n']}</span>{prev_b['name']}</a>
  <a href="index.html"><span>Retour</span>Les 4 côte à côte</a>
  <a href="{next_b['file']}"><span>Kit {next_b['n']} →</span>{next_b['name']}</a>
</nav>
</main>
<footer><div class="wrap">Fontes : Google Fonts, licence OFL. Je n’ai pas redessiné les logos : je les ai mis en forme en kits, un par proposition.</div></footer>
</body>
</html>
'''

def home():
    cards = []
    for b in BRANDS:
        d = b['dir']
        chips = ''.join(f'<i style="background:{hx}" title="{n} {hx}"></i>' for n, hx, _ in b['palette'])
        cards.append(f'''<article class="card">
  <a class="open" href="{b['file']}" aria-label="Ouvrir le kit {b['name']}">
  <p class="num">{b['n']}</p>
  <h2>{b['name']}</h2>
  <p class="desc">{b['desc']}</p>
  <div class="c-mark"><img src="{d}/mark-color.svg" alt="Mark {b['name']}"></div>
  <div class="c-dark" style="background:{b['dark'][1]}"><img src="{d}/lockup-white.svg" alt="Lockup {b['name']} en blanc"></div>
  <div class="c-light"><img src="{d}/lockup-color.svg" alt="Lockup {b['name']}"></div>
  <div class="chips">{chips}</div>
  <p class="fonts"><span class="tf">{b['title_font'][0]}</span> + <span class="xf">{b['text_font'][0]}</span></p>
  <span class="go">Ouvrir le kit →</span></a>
</article>''')
    return HEAD.format(title='Transversale · 4 brand kits', icon='logos/le-trait/mark-color.svg') + f'''<body class="home">
{topbar('home')}
<main class="wrap">
<section class="intro">
  <h1>Transversale asbl, 4 propositions d’identité</h1>
  <p class="desc">Un brand kit par proposition. Les 4 kits ont la même page : logo, tailles, couleurs, typographie, usages, mises en situation.</p>
</section>
<section class="cards">{''.join(cards)}</section>
<p class="note">Exemple : le nom, les dates et le lieu du mini-festival de mai restent à confirmer. Photos : Transversale asbl (transversale.be).</p>
</main>
<footer><div class="wrap">Fontes : Google Fonts, licence OFL. Je n’ai pas redessiné les logos : je les ai mis en forme en kits, un par proposition.</div></footer>
</body>
</html>
'''

if __name__ == '__main__':
    (ROOT / 'index.html').write_text(home())
    for i, b in enumerate(BRANDS):
        (ROOT / b['file']).write_text(kit_page(b, i))
    print('ok')
