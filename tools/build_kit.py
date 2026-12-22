#!/usr/bin/env python3
"""Régénère le pack ZIP téléchargeable du kit de marque Transversale ASBL (« Le Trait »).

Lancer depuis la racine du dépôt : python3 tools/build_kit.py
"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build_zip():
    zip_path = ROOT / 'assets' / 'transversale-brand-kit.zip'
    readme_txt = """TRANSVERSALE ASBL — KIT DE MARQUE « LE TRAIT »
==============================================

Identité officielle de TRANSVERSALE ASBL
Kruipweg 7, 1120 Neder-over-Heembeek
info@transversale.be · transversale.be
N° BCE : 0823.876.725
Avec le soutien de la Ville de Bruxelles

1. LOGOS (dossier logos/)
   - mark-color.svg / mark-bw.svg / mark-white.svg : le signe « t » seul
   - lockup-color.svg / lockup-bw.svg / lockup-white.svg : le logotype complet
   - barre-vermillon.svg / barre-orange.svg / barre-blanche.svg : la barre transversale

   Règles rapides :
   - Préserver autour du logo une zone libre égale à la largeur du signe « t ».
   - Taille minimale : lockup >= 110 px (30 mm) ; mark >= 24 px (8 mm).
   - Sur fond blanc ou clair : utiliser les versions couleur.
   - Sur fond prune (#4A1230) ou photo sombre : utiliser les versions blanches.
   - La barre transversale s'incline en léger biais (−3° à −6°).

2. PALETTE OFFICIELLE (5 couleurs)
   - Prune     : #4A1230 | RGB 74, 18, 48    | CMJN 55, 95, 45, 55
   - Vermillon : #E8361F | RGB 232, 54, 31   | CMJN 0, 88, 95, 0
   - Orange    : #FF9A1F | RGB 255, 154, 31  | CMJN 0, 45, 95, 0
   - Sarcelle  : #0B8F96 | RGB 11, 143, 150  | CMJN 85, 20, 40, 0
   - Blanc     : #FFFFFF | RGB 255, 255, 255 | CMJN 0, 0, 0, 0

3. TYPOGRAPHIES VALIDÉES (Google Fonts, licence OFL, incluses dans fonts/)
   - Titres et accroches : Shrikhand (Regular 400)
   - Corps de texte et interfaces : Alegreya Sans (Regular 400, Bold 700, ExtraBold 800)

4. MODÈLE DE DOCUMENT A4
   - Ouvrir modele-document.html dans un navigateur moderne pour rédiger un courrier
     ou un dossier officiel et l'imprimer / l'enregistrer en PDF A4.
"""

    doc_template = (ROOT / 'modele-document.html').read_text(encoding='utf-8')
    # Adapter les chemins de logos pour un usage autonome depuis le ZIP décompressé
    doc_template_zip = (
        doc_template
        .replace('logos/le-trait/', 'logos/')
        .replace('href="index.html#modele-document"', 'href="https://brand-transversale.aubuscule.com/"')
    )

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for svg in sorted((ROOT / 'logos' / 'le-trait').glob('*.svg')):
            zf.write(svg, f'logos/{svg.name}')
        for f in sorted((ROOT / 'fonts').iterdir()):
            if f.is_file():
                zf.write(f, f'fonts/{f.name}')
        zf.writestr('modele-document.html', doc_template_zip)
        zf.writestr('PALETTE-ET-REGLES.txt', readme_txt)
    return zip_path


if __name__ == '__main__':
    zp = build_zip()
    print(f'Generated {zp.relative_to(ROOT)} ({zp.stat().st_size} bytes)')
