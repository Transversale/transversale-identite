# Transversale asbl — identité, piste « mix »

Ouvrir `index.html` dans un navigateur. Trois pistes qui mélangent la première proposition
(Les Strates Vivantes, dossier `transversale-brand`) avec les références du questionnaire
(MetX, Maison de la Création, ReMuA). Recommandation : piste 2.

- `marques/` : SVG des symboles et logotypes (textes vectorisés), bandes et touches utilisées dans les maquettes
- `assets/photos/` : photos des projets reprises du site actuel ; `assets/refs/` : captures des références
- `tools/gen_marks.py` : génère `marques/` (`python gen_marks.py <polices> marques`, avec fonttools + uharfbuzz,
  polices YoungSerif.ttf, Archivo.ttf, Anybody.ttf de Google Fonts)
- `tools/build_page.py` : assemble `index.html` depuis `index.src.html`
- `captures/` : captures d’écran de la page
