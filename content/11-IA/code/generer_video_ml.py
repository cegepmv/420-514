"""Génère la vidéo explicative du cours ml_apprentissage_automatique.md.

Format « baladodiffusion » : deux animateurs (Léa et Marc) se relancent sur chaque diapositive.
Diapositives (Pillow) + voix neuronales (edge-tts) + assemblage (ffmpeg).
Chaque phrase est synthétisée séparément avec sa propre hauteur, vitesse et intensité (voir style()),
ce qui donne plus d'énergie qu'une lecture à intonation uniforme.
Prérequis : pip install pillow edge-tts imageio-ffmpeg (ou ffmpeg dans le PATH) ; connexion Internet.
Usage (depuis la racine du site) : python content/11-IA/code/generer_video_ml.py
Sortie : static/videos/ml_apprentissage_automatique.mp4
"""
import asyncio
import os
import re
import shutil
import subprocess
import wave
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parents[3]
IMAGES = RACINE / "static" / "images" / "ai" / "ml"
SORTIE = RACINE / "static" / "videos" / "ml_apprentissage_automatique.mp4"
TRAVAIL = Path(os.environ.get("TEMP", ".")) / "video_ml"

# Voix québécoises ; alternatives : fr-FR-VivienneMultilingualNeural / fr-FR-RemyMultilingualNeural
ANIMATEURS = {
    "L": {"nom": "Léa", "voix": "fr-CA-SylvieNeural", "couleur": "#ed7d31", "echelle": 1.0, "decalage": 2},
    "M": {"nom": "Marc", "voix": "fr-CA-ThierryNeural", "couleur": "#5b9bd5", "echelle": 0.75, "decalage": 0},
}
PAUSE_PHRASE, PAUSE_REPLIQUE, PAUSE_QUESTION, PAUSE_DIAPO = 0.08, 0.12, 0.22, 0.9
SEUIL_SILENCE = "-45dB"
# Présence de la voix : filtre passe-haut, compression douce, légère mise en avant des aigus, volume uniforme.
FILTRE_AUDIO = ("highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
                "equalizer=f=3200:t=q:w=1.2:g=2.5,loudnorm=I=-16:TP=-1.5:LRA=9")

L, H = 1920, 1080
BLEU_FONCE, ORANGE, TEXTE = "#17375e", "#ed7d31", "#222222"

# Prononciation : appliquée à la voix seulement, pas aux sous-titres.
DICTION = [
    (r"\bscikit-learn\b", "saïkite-lèrne"), (r"\bk-means\b", "k-mines"), (r"\bpredict\b", "prédicte"),
    (r"\bfit\b", "fite"), (r"\bjoblib\b", "djobe-libe"), (r"\bpickle\b", "pikeul"),
    (r"\bpipeline\b", "païpe-laïne"), (r"\bendpoint\b", "ainde-pointe"), (r"\bF1\b", "F un"),
    (r"\bML\b", "M L"), (r"\bIA\b", "I A"), (r"\bFastAPI\b", "Fast A P I"), (r"\bAPI\b", "A P I"),
    (r"\bRGPD\b", "R G P D"), (r"\bBike Sharing\b", "Baïque Chèringue"), (r"3,8", "trois virgule huit"),
]

# (titre, puces, image ou None, répliques [(animateur, texte)])
DIAPOS = [
    ("Apprentissage automatique",
     ["Du concept à la mise en service", "Avec scikit-learn et une API", "Chapitre 11 · Cours 420-514"],
     "ia_ml_dl.png",
     [("L", "Bienvenue ! Aujourd'hui, on plonge dans l'apprentissage automatique !"),
      ("M", "Et crois-moi, c'est plus concret qu'on le pense."),
      ("M", "On va voir comment une machine apprend à partir de données. Comment on construit et on évalue un "
            "modèle. Et comment on le branche à une API."),
      ("L", "Notre fil conducteur : une boutique en ligne imaginaire, MaBoutique. Prêt ?"),
      ("M", "Prêt ! C'est parti !")]),

    ("Mise en situation : MaBoutique",
     ["Fraude : la vérification manuelle ralentit les commandes", "Recommandations peu pertinentes",
      "Solution : un score de risque et un système de recommandation",
      "Branchés au système de commandes par une API"],
     None,
     [("L", "Imagine un instant : tu gères MaBoutique, et rien ne va plus."),
      ("M", "Premier problème : la fraude. Elle grimpe, et vérifier chaque transaction à la main ralentit toutes "
            "les commandes. Même celles des clients honnêtes !"),
      ("L", "Aïe. Et le deuxième problème ?"),
      ("M", "Les recommandations de produits. Elles tombent complètement à côté, et ça veut dire des ventes "
            "manquées."),
      ("L", "Alors, on fait quoi ?"),
      ("M", "On appelle l'apprentissage automatique à la rescousse ! Un modèle donne un score de risque à chaque "
            "transaction. Un autre recommande des produits."),
      ("L", "Et les deux seront branchés au système de commandes par une API. On y reviendra à la fin !")]),

    ("Qu'est-ce que l'apprentissage automatique ?",
     ["Classique : données + règles → réponses", "ML : données + réponses → règles (le modèle)",
      "Terme popularisé en 1959 par Arthur Samuel", "Du travail humain reste nécessaire"],
     "classique_vs_ml.png",
     [("L", "Première question, toute simple : c'est quoi, l'apprentissage automatique ?"),
      ("M", "Ah, excellente question ! Pense d'abord à la programmation classique. Toi, tu écris les règles."),
      ("M", "Par exemple : si le montant dépasse 5 000 dollars et que le pays est inhabituel, alerte ! Le "
            "programme applique tes règles et sort des réponses."),
      ("L", "Jusque-là, je suis. Et l'apprentissage automatique ?"),
      ("M", "Là, on inverse tout ! On donne à l'algorithme des données et les bonnes réponses : des milliers de "
            "transactions déjà marquées frauduleuses ou légitimes."),
      ("M", "Et c'est lui qui découvre les règles. Ces règles, c'est ce qu'on appelle le modèle."),
      ("L", "Et le terme, ça date d'hier ?"),
      ("M", "Pas du tout ! Il date de 1959, avec Arthur Samuel et son programme de jeu de dames, qui s'améliorait "
            "en jouant contre lui-même."),
      ("L", "Mais attention, la machine ne fait pas tout toute seule, hein ?"),
      ("M", "Non. Des humains définissent le problème, préparent les données, choisissent la métrique et "
            "valident les résultats. Le modèle n'est qu'un outil.")]),

    ("IA, ML et apprentissage profond",
     ["IA : toute technique qui imite des capacités humaines", "ML : l'IA qui apprend à partir de données",
      "Apprentissage profond : réseaux de neurones à nombreuses couches", "Les LLM en font partie"],
     "ia_ml_dl.png",
     [("L", "Bon, là, je me perds un peu. IA, apprentissage automatique, apprentissage profond... c'est la même "
            "chose ?"),
      ("M", "Non ! Imagine des poupées russes. La plus grande, c'est l'IA : toute technique qui imite des "
            "capacités humaines. Même avec de simples règles !"),
      ("L", "Et la suivante ?"),
      ("M", "L'apprentissage automatique : là, le système apprend à partir de données."),
      ("L", "Et la toute petite, au centre ?"),
      ("M", "L'apprentissage profond ! Des réseaux de neurones à nombreuses couches. Et c'est de là que viennent "
            "les grands modèles de langage.")]),

    ("Apprentissage supervisé",
     ["Données étiquetées : on connaît la bonne réponse", "Régression : prédire un nombre",
      "Classification : prédire une catégorie", "Deux phases : entraînement, puis inférence"],
     "flux_supervise.png",
     [("L", "Passons aux grandes familles ! D'abord, l'apprentissage supervisé."),
      ("M", "Ici, chaque exemple vient avec sa bonne réponse, qu'on appelle l'étiquette. C'est comme un élève qui "
            "s'entraîne avec le corrigé à côté."),
      ("L", "Et selon ce qu'on prédit, ça change de nom ?"),
      ("M", "Oui ! Prédire un nombre, comme un prix ou le nombre de vélos loués : c'est de la régression. "
            "Prédire une catégorie, comme pourriel ou légitime : de la classification."),
      ("L", "Et ça se passe en deux temps, non ?"),
      ("M", "Exactement ! D'abord l'entraînement, où le modèle apprend sur des exemples étiquetés. Ensuite "
            "l'inférence, où il prédit sur de nouvelles données."),
      ("M", "Et devine quoi : détecter une fraude, c'est de la classification supervisée !")]),

    ("Apprentissage non supervisé",
     ["Aucune étiquette", "Regroupement : segmenter les clients", "Réduction de dimension",
      "Détection d'anomalies"],
     "clustering_kmeans.png",
     [("L", "Et quand il n'y a pas d'étiquettes du tout ?"),
      ("M", "Alors on passe en non supervisé. Personne ne dit à l'algorithme quoi chercher : il explore, et il "
            "trouve lui-même une structure cachée."),
      ("L", "Comme trier un énorme tas de photos sans savoir ce qu'elles représentent ?"),
      ("M", "Exactement ! Le regroupement, avec k-means par exemple, forme des groupes d'observations semblables. "
            "Pour MaBoutique : des segments de clients !"),
      ("L", "Il y a d'autres usages ?"),
      ("M", "Oui ! La réduction de dimension, qui compresse les variables, et la détection d'anomalies, pour "
            "repérer tout ce qui sort de l'ordinaire.")]),

    ("Apprentissage semi-supervisé",
     ["Étiqueter coûte cher", "Peu d'étiquettes + beaucoup de données brutes",
      "Les données brutes révèlent la forme des groupes", "Ex. : nommer quelques visages d'une photothèque"],
     "semi_supervise.png",
     [("L", "Mais voilà le problème : étiqueter, ça coûte cher. Du temps, parfois même un expert !"),
      ("M", "Alors que les données brutes, elles, il y en a partout. D'où l'idée du semi-supervisé : quelques "
            "exemples étiquetés, et beaucoup d'exemples sans étiquette."),
      ("L", "Regarde l'illustration : six étiquettes seulement séparent les deux demi-lunes ! Comment c'est "
            "possible ?"),
      ("M", "Les points non étiquetés révèlent la forme des groupes, et l'étiquette se propage de proche en "
            "proche."),
      ("M", "Pense à une photothèque : tu nommes quelques visages, et le système regroupe les photos qui se "
            "ressemblent."),
      ("L", "Attention, cet exemple est idéalisé, non ?"),
      ("M", "Bien vu. Le gain réel dépend de la structure des données. Si les classes ne forment pas des groupes "
            "distincts, les données non étiquetées n'apportent presque rien.")]),

    ("Apprentissage par renforcement",
     ["Un agent agit dans un environnement", "Il reçoit un nouvel état et une récompense",
      "Objectif : maximiser la récompense cumulée", "Jeux, robotique, optimisation"],
     "boucle_renforcement.png",
     [("L", "Et la quatrième famille : le renforcement !"),
      ("M", "Un agent agit dans un environnement. Après chaque action, il reçoit un nouvel état et une "
            "récompense, positive ou négative."),
      ("L", "Comme un joueur qui apprend un jeu vidéo ?"),
      ("M", "Voilà ! Par essai et erreur, il trouve la stratégie qui maximise la récompense cumulée. On "
            "l'utilise pour les jeux, la robotique, l'optimisation de ressources."),
      ("L", "J'ai entendu que tout ce qui s'améliore avec les clics, c'est du renforcement..."),
      ("M", "C'est un raccourci ! Le renforcement suppose une séquence de décisions avec des récompenses. "
            "Beaucoup de recommandations relèvent plutôt du supervisé ou du non supervisé.")]),

    ("Le flux de travail d'un projet ML",
     ["Définir le problème et la métrique", "Collecter, explorer et nettoyer les données",
      "Préparer les variables, découper, entraîner, évaluer", "Déployer et surveiller la dérive"],
     "cycle_projet_ml.png",
     [("L", "Bon, concrètement : comment se déroule un projet ?"),
      ("M", "En huit étapes, qui forment un cycle ! D'abord, on définit le problème et la métrique de succès. "
            "Puis on collecte, on explore et on nettoie les données."),
      ("L", "Et ensuite, on entraîne ?"),
      ("M", "Pas si vite ! D'abord on prépare les variables et on découpe les données. Ensuite on entraîne, et "
            "on évalue."),
      ("L", "Et si les résultats sont mauvais ?"),
      ("M", "On retourne à la préparation ! C'est rare qu'on réussisse du premier coup."),
      ("L", "Et à la fin ?"),
      ("M", "On déploie le modèle, et on surveille la dérive : c'est quand les données réelles s'éloignent de "
            "celles de l'entraînement.")]),

    ("Séparer les données et éviter la fuite",
     ["Entraînement : le modèle apprend", "Validation : choix du modèle et des réglages",
      "Test : évaluation finale, utilisée une seule fois", "Fuite de données = scores trop optimistes"],
     "decoupage_donnees.png",
     [("L", "Parlons de la règle d'or : ne jamais tricher avec le test !"),
      ("M", "On sépare les données en trois. L'entraînement, où le modèle apprend. La validation, pour choisir "
            "le modèle et ses réglages. Et le test, qu'on utilise une seule fois, à la fin."),
      ("L", "C'est comme un examen : tu ne peux pas voir les questions pendant que tu étudies !"),
      ("M", "Exactement ! Si le test influence l'entraînement ou la préparation, c'est de la fuite de données. "
            "Et les performances paraissent meilleures qu'elles ne le sont vraiment."),
      ("L", "Et comment on l'évite ?"),
      ("M", "Avec une chaîne de traitement, un pipeline de scikit-learn. Toutes les transformations sont "
            "apprises uniquement sur l'entraînement.")]),

    ("Régression et classification",
     ["Régression linéaire : minimiser l'erreur quadratique", "Régression logistique : probabilité d'une classe",
      "Arbres de décision : questions oui/non, faciles à lire", "Même interface scikit-learn : fit, predict"],
     "classification_frontiere.png",
     [("L", "Côté algorithmes, on commence par les classiques ?"),
      ("M", "Oui ! La régression linéaire cherche la droite qui minimise l'erreur entre les prédictions et les "
            "valeurs réelles."),
      ("L", "Et la régression logistique ? Son nom est trompeur, non ?"),
      ("M", "Très ! Malgré son nom, elle sert à classer. Elle estime la probabilité d'appartenir à une classe, "
            "et la frontière de décision se place là où cette probabilité vaut un demi."),
      ("L", "Il y a aussi les arbres de décision !"),
      ("M", "Une suite de questions simples, faciles à lire. Et le bon côté de scikit-learn : tous les modèles "
            "partagent la même interface. fit pour entraîner, predict pour prédire !")]),

    ("Méthodes d'ensemble",
     ["Bagging (forêt aléatoire) : arbres en parallèle, on fait la moyenne",
      "Boosting : arbres en séquence, chacun corrige les erreurs",
      "Souvent les meilleurs sur données tabulaires"],
     "ensembles_bagging_boosting.png",
     [("L", "Et si un seul modèle ne suffit pas ?"),
      ("M", "Alors on en combine plusieurs ! C'est une méthode d'ensemble. Deux grandes stratégies."),
      ("L", "La première ?"),
      ("M", "Le bagging, utilisé par la forêt aléatoire. Imagine demander l'avis de cent personnes qui ont vu "
            "des exemples un peu différents, puis faire la moyenne ou le vote. Ça réduit la variance !"),
      ("L", "Et la deuxième ?"),
      ("M", "Le boosting ! Les arbres sont construits l'un après l'autre, et chacun corrige les erreurs des "
            "précédents. Ça réduit le biais."),
      ("L", "Alors, lequel choisir ?"),
      ("M", "Sur des données tabulaires, ces méthodes sont souvent les meilleures. Mais on compare toujours "
            "plusieurs modèles avant de décider !")]),

    ("Évaluer un modèle",
     ["Régression : MAE, RMSE, R²", "Classification : exactitude, précision, rappel, F1",
      "L'exactitude trompe si les classes sont déséquilibrées", "Validation croisée pour une mesure stable"],
     "matrice_confusion.png",
     [("L", "Une fois le modèle entraîné, comment sait-on s'il est bon ?"),
      ("M", "En régression, on mesure l'erreur : l'erreur moyenne absolue, l'erreur quadratique, et le R carré."),
      ("L", "Et en classification ?"),
      ("M", "On regarde la matrice de confusion : vrais positifs, faux positifs, faux négatifs, vrais négatifs. "
            "On en tire la précision, le rappel et le score F1."),
      ("L", "Pourquoi pas simplement l'exactitude ?"),
      ("M", "Parce qu'elle trompe ! Si seulement 1 % des transactions sont frauduleuses, un modèle qui répond "
            "toujours « légitime » obtient 99 %."),
      ("M", "Et il ne détecte pas une seule fraude !"),
      ("L", "Wow. Et pour être sûr de la mesure ?"),
      ("M", "La validation croisée ! On répète l'évaluation sur plusieurs découpages, pour obtenir un résultat "
            "plus stable.")]),

    ("Surapprentissage et sous-apprentissage",
     ["Sous-apprentissage : modèle trop simple", "Surapprentissage : le modèle mémorise le bruit",
      "Signe : très bon en entraînement, mauvais en test", "Remèdes : simplifier, régulariser, plus de données"],
     "surapprentissage.png",
     [("L", "Un autre piège classique : le surapprentissage !"),
      ("M", "C'est l'étudiant qui apprend l'examen par cœur. Parfait sur les exercices du manuel, mais "
            "complètement perdu devant une nouvelle question !"),
      ("L", "Et le contraire ?"),
      ("M", "Un modèle trop simple sous-apprend : il se trompe partout. Le signe du surapprentissage, c'est un "
            "excellent score à l'entraînement, mais un mauvais score au test."),
      ("L", "Comment on corrige ça ?"),
      ("M", "On simplifie le modèle, on le régularise, on utilise la validation croisée... ou on obtient plus de "
            "données fiables !")]),

    ("Quantité et qualité des données",
     ["Plus de données : la performance monte, puis plafonne", "Des données fiables valent mieux que nombreuses",
      "40 % d'étiquettes erronées : nette baisse de performance", "Courbe d'apprentissage pour décider"],
     "courbe_apprentissage.png",
     [("L", "Justement, plus de données, c'est toujours mieux ?"),
      ("M", "Au début, oui : la performance monte vite. Puis le gain diminue."),
      ("L", "Et la qualité, dans tout ça ?"),
      ("M", "Elle compte autant ! Sur ce graphique, avec 40 % d'étiquettes erronées, il faut beaucoup plus "
            "d'exemples pour approcher la performance obtenue avec des étiquettes fiables."),
      ("L", "Comment savoir s'il faut en collecter davantage ?"),
      ("M", "Avec la courbe d'apprentissage. Si la courbe de test monte encore, ça vaut la peine. Si elle est "
            "plate, mieux vaut améliorer les variables ou le modèle.")]),

    ("Réseaux de neurones et apprentissage profond",
     ["Neurone : somme pondérée + fonction d'activation", "Entraînement : descente de gradient",
      "Images, son, texte : l'apprentissage profond domine", "Données tabulaires : les arbres suffisent souvent"],
     "neurone_reseau.png",
     [("L", "On a parlé d'apprentissage profond. Ça marche comment, au juste ?"),
      ("M", "Un neurone artificiel calcule une somme pondérée de ses entrées, puis applique une fonction "
            "d'activation. Et un réseau empile des couches de neurones !"),
      ("L", "Et ça apprend comment ?"),
      ("M", "En ajustant les poids par descente de gradient et rétropropagation, pour minimiser une fonction "
            "de perte."),
      ("L", "Donc on prend toujours un réseau de neurones ?"),
      ("M", "Pas du tout ! L'apprentissage profond domine pour les images, le son et le texte, et il apprend "
            "lui-même les variables utiles. Mais il demande beaucoup de données et de calcul."),
      ("M", "Sur des données tabulaires, les arbres suffisent souvent !")]),

    ("Systèmes de recommandation",
     ["Basé sur le contenu : éléments semblables", "Filtrage collaboratif : utilisateurs semblables",
      "Hybride : les deux combinés", "Défi : le démarrage à froid"],
     "matrice_recommandation.png",
     [("L", "Revenons à MaBoutique et à ses recommandations !"),
      ("M", "Un système de recommandation prédit l'intérêt d'un utilisateur pour un élément qu'il n'a pas encore "
            "vu."),
      ("L", "Il y a plusieurs approches ?"),
      ("M", "Oui. L'approche basée sur le contenu recommande des éléments aux caractéristiques semblables. Le "
            "filtrage collaboratif, lui, s'appuie sur les utilisateurs qui ont des goûts proches."),
      ("L", "Et sur l'exemple, on prédit quoi ?"),
      ("M", "La note d'Alice pour le film C ! Ses voisins les plus proches, Émilie et Bob, l'ont bien noté. "
            "Résultat : 3,8, au-dessus de sa moyenne !"),
      ("L", "Et le gros défi ?"),
      ("M", "Le démarrage à froid ! Un nouvel utilisateur n'a pas d'historique, donc rien pour trouver des gens "
            "qui lui ressemblent.")]),

    ("Brancher le modèle à une API",
     ["Sérialiser la chaîne de traitement complète", "Charger le modèle une seule fois au démarrage",
      "Valider les entrées, versionner, journaliser", "Plan de repli et surveillance de la dérive"],
     "integration_api_ml.png",
     [("L", "Alors, comment on met tout ça en service ?"),
      ("M", "On sérialise la chaîne de traitement complète, et on la charge une seule fois au démarrage du "
            "service."),
      ("L", "Et ensuite ?"),
      ("M", "Un endpoint, avec FastAPI par exemple, valide l'entrée, appelle predict et renvoie le résultat avec "
            "la version du modèle."),
      ("M", "On journalise les prédictions en respectant la vie privée, et on surveille la dérive."),
      ("L", "Et si le service tombe en panne ?"),
      ("M", "On prévoit un plan de repli ! Et un conseil de sécurité : ne chargez jamais un fichier joblib ou "
            "pickle de source non fiable. Il peut exécuter du code !")]),

    ("Limites, éthique et responsabilité",
     ["Biais : le modèle reproduit ceux des données", "Explicabilité : modèles simples si l'enjeu est élevé",
      "Vie privée : minimiser les données, Loi 25 et RGPD", "Corrélation n'est pas causalité"],
     None,
     [("L", "Dernier volet, et pas le moindre : les limites et l'éthique."),
      ("M", "Un modèle reproduit les biais présents dans ses données. Et ça peut désavantager certains groupes."),
      ("L", "Alors, on fait quoi quand la décision a un gros impact ?"),
      ("M", "On privilégie des modèles explicables, on minimise les données personnelles, et on respecte la "
            "Loi 25 et le RGPD."),
      ("L", "Un dernier rappel important !"),
      ("M", "Un modèle prédit des associations, pas des causes. Et il n'est valable que pour des données "
            "semblables à celles de son entraînement.")]),

    ("À retenir",
     ["Le ML apprend des règles à partir de données", "Supervisé, non supervisé, semi-supervisé, renforcement",
      "Toujours évaluer sur des données non vues", "Pipeline pour éviter la fuite, API validée et surveillée",
      "Prochaine étape : le laboratoire Bike Sharing"],
     None,
     [("L", "Alors, qu'est-ce qu'on retient ?"),
      ("M", "Que l'apprentissage automatique apprend des règles à partir de données, selon quatre grands "
            "paradigmes : supervisé, non supervisé, semi-supervisé et par renforcement !"),
      ("L", "Qu'on évalue toujours sur des données non vues, et qu'on soigne la qualité des données."),
      ("M", "Qu'on utilise une chaîne de traitement pour éviter la fuite de données. Et qu'on met le modèle en "
            "service derrière une API validée et surveillée."),
      ("L", "Et la suite ? Direction le laboratoire pratique Bike Sharing !"),
      ("M", "Merci d'avoir suivi, et bon apprentissage !")]),
]


def police(taille, gras=False):
    noms = ["segoeuib.ttf", "arialbd.ttf"] if gras else ["segoeui.ttf", "arial.ttf"]
    for nom in noms:
        try:
            return ImageFont.truetype(nom, taille)
        except OSError:
            continue
    return ImageFont.load_default()


def decouper(draw, texte, fnt, largeur):
    lignes, ligne = [], ""
    for mot in texte.split():
        essai = f"{ligne} {mot}".strip()
        if draw.textlength(essai, font=fnt) <= largeur:
            ligne = essai
        else:
            lignes.append(ligne)
            ligne = mot
    return lignes + [ligne]


def dessiner(num, total, titre, puces, image, loc, legende):
    img = Image.new("RGB", (L, H), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, L, 120], fill=BLEU_FONCE)
    d.rectangle([0, 114, int(L * num / total), 120], fill=ORANGE)
    d.text((70, 60), titre, font=police(58, True), fill="white", anchor="lm")
    d.text((L - 70, 60), f"{num} / {total}", font=police(34), fill="#b8c7dc", anchor="rm")

    fig = Image.open(IMAGES / image).convert("RGB") if image else None
    haut = fig is not None and fig.width / fig.height > 2.2

    def coller(zone):
        x0, y0, x1, y1 = zone
        f = fig.copy()
        f.thumbnail((x1 - x0, y1 - y0), Image.LANCZOS)
        px, py = x0 + (x1 - x0 - f.width) // 2, y0 + (y1 - y0 - f.height) // 2
        d.rectangle([px - 4, py - 4, px + f.width + 4, py + f.height + 4], outline="#d0d7e2", width=3)
        img.paste(f, (px, py))

    def ecrire_puces(x, y, largeur, taille, espace):
        fnt = police(taille)
        for p in puces:
            d.ellipse([x, y + taille // 2 - 8, x + 16, y + taille // 2 + 8], fill=ORANGE)
            for ligne in decouper(d, p, fnt, largeur - 40):
                d.text((x + 40, y), ligne, font=fnt, fill=TEXTE)
                y += int(taille * 1.25)
            y += espace

    if fig is None:
        ecrire_puces(200, 220, L - 400, 54, 38)
    elif haut:
        coller((80, 150, L - 80, 560))
        ecrire_puces(120, 590, L - 240, 40, 8)
    else:
        ecrire_puces(80, 190, 800, 44, 34)
        coller((920, 150, L - 70, 860))

    # Bandeau des sous-titres avec les deux animateurs ; l'animateur qui parle est mis en évidence.
    d.rectangle([0, 880, L, H], fill="#101820")
    for i, (cle, a) in enumerate(ANIMATEURS.items()):
        cx, cy = 130 + i * 150, 980
        actif = cle == loc
        d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=a["couleur"] if actif else "#2a3441",
                  outline="white" if actif else "#2a3441", width=4)
        d.text((cx, cy - 6), a["nom"][0], font=police(52, True), fill="white" if actif else "#6c7a8c", anchor="mm")
        d.text((cx, cy + 66), a["nom"], font=police(26), fill="white" if actif else "#6c7a8c", anchor="mm")
    x_texte, largeur = 400, L - 400 - 80
    for taille in (38, 34, 30, 27):
        fnt = police(taille)
        lignes = decouper(d, legende, fnt, largeur)
        if len(lignes) <= 3:
            break
    y = 980 - len(lignes) * int(taille * 1.3) // 2
    for ligne in lignes:
        d.text((x_texte, y), ligne, font=fnt, fill="white")
        y += int(taille * 1.3)
    return img


def parler(texte):
    for motif, remplacement in DICTION:
        texte = re.sub(motif, remplacement, texte)
    return texte


def phrases_de(texte):
    return [p for p in re.split(r"(?<=[.!?…])\s+", texte.strip()) if p]


def style(phrase, loc, premiere):
    """Hauteur (Hz), vitesse (%) et volume (%) selon le rôle de la phrase dans la conversation."""
    a = ANIMATEURS[loc]
    mots, fin = len(phrase.split()), phrase.rstrip()[-1]
    if mots <= 4 and (fin in "!?" or mots <= 2):        # réaction courte : plus vive
        hz, vit, vol = 16, 14, 8
    elif fin == "!":                                     # exclamation
        hz, vit, vol = 11, 11, 6
    elif fin == "?":                                     # question
        hz, vit, vol = 9, 9, 3
    elif phrase.startswith(("Attention", "Non.", "Pas ")):  # ton plus grave et posé
        hz, vit, vol = -3, 3, 0
    elif premiere:
        hz, vit, vol = 4, 9, 3
    else:
        hz, vit, vol = -1, 7, 0
    return f"{round((hz + a['decalage']) * a['echelle']):+d}Hz", f"{vit:+d}%", f"{vol:+d}%"


async def synthetiser(unites):
    limite = asyncio.Semaphore(4)

    async def une(cle, loc, phrase, premiere):
        hauteur, vitesse, volume = style(phrase, loc, premiere)
        async with limite:
            comm = edge_tts.Communicate(parler(phrase), ANIMATEURS[loc]["voix"], rate=vitesse, volume=volume,
                                        pitch=hauteur)
            await comm.save(str(TRAVAIL / f"{cle}.mp3"))

    await asyncio.gather(*(une(*u) for u in unites))


def trouver_ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return shutil.which("ffmpeg") or "ffmpeg"


def vers_wav(ffmpeg, cle):
    # Retire le silence de début et de fin pour que le rythme soit celui de la conversation.
    rogner = (f"silenceremove=start_periods=1:start_threshold={SEUIL_SILENCE},areverse,"
              f"silenceremove=start_periods=1:start_threshold={SEUIL_SILENCE},areverse")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(TRAVAIL / f"{cle}.mp3"), "-af", rogner,
                    "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(TRAVAIL / f"{cle}.wav")], check=True)


def lire_wav(cle):
    with wave.open(str(TRAVAIL / f"{cle}.wav")) as w:
        return w.getparams(), w.readframes(w.getnframes())


def main():
    if TRAVAIL.exists():
        shutil.rmtree(TRAVAIL)
    TRAVAIL.mkdir(parents=True)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = trouver_ffmpeg()

    repliques = [r for _, _, _, rs in DIAPOS for r in rs]
    unites = [(f"p{i}_{j}", loc, ph, j == 0)
              for i, (loc, texte) in enumerate(repliques) for j, ph in enumerate(phrases_de(texte))]
    asyncio.run(synthetiser(unites))
    for cle, *_ in unites:
        vers_wav(ffmpeg, cle)

    params, _ = lire_wav("p0_0")
    cadence = params.framerate * params.sampwidth * params.nchannels
    octets = lambda s: bytes(int(s * cadence) // params.sampwidth * params.sampwidth)  # noqa: E731

    liste, pcm, k, total = [], bytearray(), 0, len(DIAPOS)
    for n, (titre, puces, image, rs) in enumerate(DIAPOS):
        for i, (loc, texte) in enumerate(rs):
            morceaux = [lire_wav(f"p{k}_{j}")[1] for j in range(len(phrases_de(texte)))]
            donnees = octets(PAUSE_PHRASE).join(morceaux)
            with wave.open(str(TRAVAIL / f"p{k}.wav"), "wb") as w:
                w.setparams(params)
                w.writeframes(donnees)
            if i == len(rs) - 1:
                pause = PAUSE_DIAPO
            else:
                pause = PAUSE_QUESTION if texte.rstrip().endswith("?") else PAUSE_REPLIQUE
            silence = octets(pause)
            pcm += donnees + silence
            png = TRAVAIL / f"d{k:03d}.png"
            dessiner(n + 1, total, titre, puces, image, loc, texte).save(png)
            liste.append((png, (len(donnees) + len(silence)) / cadence))
            k += 1

    with wave.open(str(TRAVAIL / "audio.wav"), "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(pcm))

    with open(TRAVAIL / "liste.txt", "w", encoding="utf-8") as f:
        for png, duree in liste:
            f.write(f"file '{png.as_posix()}'\nduration {duree:.3f}\n")
        f.write(f"file '{liste[-1][0].as_posix()}'\n")

    subprocess.run([
        ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
        "-i", str(TRAVAIL / "liste.txt"), "-i", str(TRAVAIL / "audio.wav"), "-af", FILTRE_AUDIO,
        "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", "-r", "25",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", str(SORTIE),
    ], check=True)
    minutes = sum(d for _, d in liste) / 60
    print(f"OK {SORTIE.name} : {total} diapositives, {len(liste)} répliques, {len(unites)} phrases, {minutes:.1f} min")


if __name__ == "__main__":
    main()
