# Lot 01 — Animations pédagogiques ML pour Hugo

## Contenu livré

5 concepts × 3 ressources : GIF animé (4 secondes), MP4 (4 secondes, muet) et image d'aperçu PNG.

- ML-002 : Caractéristiques, cible et labels
- ML-003 : Entraînement / validation / test
- ML-005 : Apprentissage supervisé (illustration conceptuelle d'une frontière de classification)
- ML-006 : Apprentissage non supervisé (illustration de regroupements avec de véritables itérations K-means, calculées en NumPy)
- ML-004 : Pipeline de Machine Learning

**Note scientifique :** L'animation ML-005 illustre le principe de décision supervisée : elle ne présente pas le résultat mesuré d'une optimisation d'un modèle scikit-learn. ML-006 calcule de véritables affectations et centroïdes K-means en NumPy; les transitions sont pédagogiquement simplifiées.

## Installation dans Hugo 0.152+

1. Copier le contenu du dossier `static/` de l'archive dans le dossier `static/` de la racine du projet Hugo.
2. Copier `layouts/_shortcodes/ml-media.html` dans le dossier correspondant du projet Hugo.
3. Copier les exemples de `content-exemples/integration-hugo.md` dans le chapitre Markdown concerné, à l'endroit approprié.
4. Redémarrer `hugo server -D`.

Un fichier `static/animations/ml/fondations/exemple.gif` devient accessible via `/animations/ml/fondations/exemple.gif` (l'usage du shortcode `relURL` respecte le sous-chemin éventuel du site).

Pour afficher un GIF sans shortcode : `![Animation](/animations/ml/fondations/ml-002-features-target-labels.gif)` (adapter les chemins pour un site publié sous un sous-chemin si nécessaire).

## Sources de génération

`sources/generate_lot01.py` : script autonome Python. Dépendances : `pip install pillow numpy imageio imageio-ffmpeg`.

Relancer : `python sources/generate_lot01.py` depuis le dossier du lot (il crée les images, GIF et MP4 dans `static/animations/ml/fondations/`).

`sources/manifest.json` : inventaire des livrables.

## Contraintes et améliorations

Les animations sont volontairement silencieuses et durent 4 s chacune pour validation de la direction graphique. Elles sont des prototypes visuels de base; une V2 peut ajouter des annotations plus riches, la lecture en étapes, des exercices et des vidéos narrées plus longues.
