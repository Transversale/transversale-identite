# Transversale asbl — kit de marque « Le Trait »

Le kit de marque retenu pour Transversale asbl : logo, barre transversale, palette, typographie et maquettes. Il s'adresse à celles et ceux qui l'ouvrent pour travailler avec l'identité : le propriétaire, un graphiste, un développeur du site.

En ligne : <https://brand-transversale.aubuscule.com/> (branche `main`, déployée avec `wrangler.jsonc`).

## Ouvrir le kit

Ouvrir `index.html` dans un navigateur. Il n'y a pas de build : ce sont des fichiers statiques (`index.html`, `kit.css`, `mocks.css`, `nav.js`).

## Contenu

| Chemin | Contenu |
|---|---|
| `logos/le-trait/` | SVG du logo en 3 déclinaisons de couleur : `mark-*` (le mark seul), `lockup-*` (mark + nom), en `color`, `bw` (noir & blanc) et `white` (blanc). Plus la barre transversale seule : `barre-orange.svg`, `barre-vermillon.svg`, `barre-blanche.svg`. |
| `fonts/` | Fontes en `.woff2`, hébergées en local (licence libre OFL), et `fonts.css` qui les déclare. |
| `mocks/` | Six maquettes affichées dans `index.html` : `trait-hero.html` (site web), `trait-poster.html` (affiche), `trait-post.html` (post réseaux), `trait-card.html` (carte de visite), `trait-letter.html` (en-tête A4), `trait-banner.html` (bannière). |
| `photos/` | Photos utilisées par les maquettes (hero, affiche, post, bannière) et par `index.html`. |
| `assets/` | `transversale-brand-kit.zip` (pack téléchargeable), `dots/` (19 pastilles SVG) et `motion/` (`motion.css`, `motion.js`, chargés par `index.html`). |
| `tools/` | Scripts Python de régénération (voir plus bas). |
| `archive/` | Les 4 propositions initiales (`4-propositions/`, `transversale-4-propositions.zip`). |

### Pack téléchargeable

`assets/transversale-brand-kit.zip` contient les 9 SVG du logo (dans `logos/`), le dossier `fonts/` et `PALETTE-ET-REGLES.txt` (palette HEX/RVB/CMJN et règles d'usage).

### Palette

Prune `#4A1230`, vermillon `#E8361F`, orange `#FF9A1F`, sarcelle `#0B8F96`, blanc `#FFFFFF` (voir `tools/build_kit.py` et la section Palette de `index.html`).

## Typographie

Ce que montre le code :

- **Titres : Shrikhand** (Regular 400). C'est la fonte par défaut : `kit.css` l'assigne à `.k-trait .tf`, `mocks.css` aux titres des maquettes, et `index.html` l'affiche comme « initiale ».
- **Textes : Alegreya Sans** (400, 700, 800).
- Un sélecteur flottant dans `index.html` permet d'essayer trois autres fontes de titre, en gardant Alegreya Sans pour le texte : Bricolage Grotesque (`.t1`, « éditorial »), Barlow Condensed (`.t2`, « affiche ») et DM Serif Display (`.t3`, « contraste »). Ce sont des variantes d'exploration, pas le choix par défaut. Leurs fichiers sont dans `fonts/`.

TODO(verify): à confirmer avec le propriétaire — la fonte de titre par défaut du kit (Shrikhand) ne correspond pas à la fonte réellement utilisée sur le site transversale-site (Bricolage Grotesque)

## Régénérer

Depuis la racine du dépôt :

```
python3 tools/build_kit.py
```

Réécrit `index.html` et `assets/transversale-brand-kit.zip`. Les pages de `mocks/` et `kit.css` sont éditées à la main.

Deux autres scripts sont des restes de la version à 4 pistes et ne correspondent plus au kit actuel : `tools/build_kits.py` génère l'ancien `index.html` des 4 propositions, et `tools/fetch_fonts.py` ne télécharge que les anciennes fontes (Shrikhand, Alegreya Sans, etc., sans Bricolage Grotesque, Barlow Condensed ni DM Serif Display) et réécrit `fonts/fonts.css`. À ne pas lancer tels quels.

## Archive

`archive/` est exclu du déploiement par `.assetsignore` (tout comme `tools/` et les `*.md`). Les trois pistes non retenues — Le Gaffer, La Place libre, Strates — ont été retirées de `main` et sont conservées sur la branche `archive/autres-pistes-brandkits`.
