# Transversale ASBL — kit de marque « Le Trait »

Le kit de marque officiel de **TRANSVERSALE ASBL** (Kruipweg 7, 1120 Neder-over-Heembeek · N° BCE : 0823.876.725 · `info@transversale.be`) : logo, barre transversale, palette, typographie, mises en situation, générateurs interactifs et modèle de document A4.

En ligne : <https://brand-transversale.aubuscule.com/> (branche `main`, déployée avec `wrangler.jsonc`).

## Ouvrir le kit

Ouvrir `index.html` via un serveur statique local (ex. `python3 -m http.server 8000`) pour activer les téléchargements PNG des générateurs sans restriction de sécurité navigateur. Il n'y a pas de build : ce sont des fichiers statiques (`index.html`, `kit.css`, `mocks.css`, `nav.js`, `generators.js`, `modele-document.html`).

## Contenu

| Chemin | Contenu |
|---|---|
| `index.html` | Page principale du kit de marque « Le Trait », incluant les générateurs interactifs de carte de visite et de bannière événement réseaux sociaux. |
| `generators.js` | Moteur Canvas 2D des deux générateurs (carte de visite Recto/Verso 300 DPI `1004 × 650 px` ; bannière événement `1920 × 1005`, post carré `1080 × 1080`, story `1080 × 1920`, avec filtre duotone prune/vermillon). |
| `modele-document.html` | Modèle de document A4 officiel éditable et prêt à imprimer / exporter en PDF (`@page` et `@media print`, modes Courrier officiel et Dossier / note). |
| `logos/le-trait/` | SVG du logo en 3 déclinaisons (`color`, `bw`, `white`) pour `mark-*` et `lockup-*`, plus la barre transversale seule (`barre-vermillon.svg`, `barre-orange.svg`, `barre-blanche.svg`). |
| `fonts/` | Fontes officielles auto-hébergées en `.woff2` (licence libre OFL) : **Shrikhand** (400) et **Alegreya Sans** (400, 700, 800), déclarées dans `fonts/fonts.css`. |
| `mocks/` | Maquettes affichées dans `index.html` : `trait-hero.html` (site web), `trait-poster.html` (affiche), `trait-post.html` (post réseaux), `trait-letter.html` (aperçu A4), `trait-card.html`, `trait-banner.html`. |
| `photos/` | Photos utilisées par les maquettes et proposées par défaut dans le générateur de bannière événement. |
| `assets/` | `transversale-brand-kit.zip` (pack téléchargeable complet) et `motion/` (`motion.css`, `motion.js`). |
| `tools/` | `build_kit.py` pour régénérer `assets/transversale-brand-kit.zip`. |
| `archive/` | Les 4 propositions initiales (exclu du déploiement par `.assetsignore`). |

## Charte validée

- **Palette officielle (5 couleurs) :** Prune `#4A1230`, Vermillon `#E8361F`, Orange `#FF9A1F`, Sarcelle `#0B8F96`, Blanc `#FFFFFF`.
- **Typographie finale :** **Shrikhand** (Regular 400) pour tous les titres et accroches + **Alegreya Sans** (400 / 700 / 800) pour le corps de texte et les interfaces.
- **Codes graphiques :** barre transversale en biais (−3° à −6°), filtre duotone prune/vermillon pour les visuels promo/événements, logo couleur sur fond clair et blanc sur fond prune ou photo sombre.
- **Pouvoir subsidiant :** Ville de Bruxelles uniquement.

## Régénérer le pack ZIP

Depuis la racine du dépôt :

```sh
python3 tools/build_kit.py
```

Met à jour `assets/transversale-brand-kit.zip` avec les 9 SVG, les fontes officielles (`Shrikhand` + `Alegreya Sans`), `modele-document.html` (chemins adaptés pour un usage autonome) et `PALETTE-ET-REGLES.txt`.
