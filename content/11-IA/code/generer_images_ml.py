"""Génère les illustrations du cours ml_apprentissage_automatique.md.

Usage (depuis la racine du site) : python content/11-IA/code/generer_images_ml.py
Sortie : static/images/ai/ml/
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits, load_iris, make_blobs, make_classification, make_moons
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.semi_supervised import LabelSpreading
from sklearn.tree import DecisionTreeClassifier, plot_tree

SORTIE = Path(__file__).resolve().parents[3] / "static" / "images" / "ai" / "ml"
SORTIE.mkdir(parents=True, exist_ok=True)

BLEU, ORANGE, VERT, VIOLET, GRIS = "#5b9bd5", "#ed7d31", "#2eaa9e", "#7e57c2", "#888888"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})


def sauver(nom):
    plt.savefig(SORTIE / nom, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close()
    print("OK", nom)


def boite(ax, x, y, w, h, texte, couleur, tc="white", fs=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=couleur, ec=couleur))
    ax.text(x + w / 2, y + h / 2, texte, ha="center", va="center", color=tc, fontsize=fs, weight="bold")


def fleche(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=18, color="#444"))


# 1. Programmation classique vs ML
def classique_vs_ml():
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.5))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 3)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("Programmation classique", loc="left", weight="bold")
    boite(ax, 0.2, 1.7, 2, 0.9, "Données", BLEU)
    boite(ax, 0.2, 0.2, 2, 0.9, "Règles", ORANGE)
    boite(ax, 4, 0.9, 2.4, 1, "Programme", GRIS)
    boite(ax, 7.8, 0.9, 2, 1, "Réponses", VERT)
    fleche(ax, 2.3, 2.1, 3.9, 1.6)
    fleche(ax, 2.3, 0.7, 3.9, 1.2)
    fleche(ax, 6.5, 1.4, 7.7, 1.4)

    ax = axes[1]
    ax.set_title("Apprentissage automatique", loc="left", weight="bold")
    boite(ax, 0.2, 1.7, 2, 0.9, "Données", BLEU)
    boite(ax, 0.2, 0.2, 2, 0.9, "Réponses", VERT)
    boite(ax, 4, 0.9, 2.4, 1, "Apprentissage", GRIS)
    boite(ax, 7.8, 0.9, 2, 1, "Règles = modèle", ORANGE)
    fleche(ax, 2.3, 2.1, 3.9, 1.6)
    fleche(ax, 2.3, 0.7, 3.9, 1.2)
    fleche(ax, 6.5, 1.4, 7.7, 1.4)
    sauver("classique_vs_ml.png")


# 2. Régression linéaire
def regression():
    rng = np.random.default_rng(1)
    x = rng.uniform(40, 220, 40)
    y = 1800 * x + 40000 + rng.normal(0, 45000, 40)
    m = LinearRegression().fit(x.reshape(-1, 1), y)
    droite = m.predict(np.array([[35], [225]]))
    pred = m.predict(x.reshape(-1, 1))

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.vlines(x, y, pred, color=ORANGE, alpha=0.5, lw=1, label="Erreurs (résidus)")
    ax.scatter(x, y, color=BLEU, zorder=3, label="Observations")
    ax.plot([35, 225], droite, color="#222", lw=2.5, label="Modèle appris")
    ax.set_xlabel("Superficie (m²)")
    ax.set_ylabel("Prix ($)")
    ax.set_title("Régression linéaire : la droite minimise les erreurs")
    ax.legend()
    sauver("regression_lineaire.png")


# 3. Sigmoïde
def sigmoide():
    z = np.linspace(-8, 8, 200)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(z, 1 / (1 + np.exp(-z)), color=VIOLET, lw=3)
    ax.axhline(0.5, color=GRIS, ls="--", lw=1)
    ax.axvline(0, color=GRIS, ls="--", lw=1)
    ax.fill_between(z, 0, 1, where=z > 0, color=VERT, alpha=0.08)
    ax.fill_between(z, 0, 1, where=z < 0, color=ORANGE, alpha=0.08)
    ax.text(4, 0.15, "Classe 1", color=VERT, weight="bold", ha="center")
    ax.text(-4, 0.85, "Classe 0", color=ORANGE, weight="bold", ha="center")
    ax.set_xlabel("z = w₀ + w₁x₁ + … + wₙxₙ")
    ax.set_ylabel("Probabilité P(y = 1)")
    ax.set_title("Fonction sigmoïde (régression logistique)")
    sauver("sigmoide.png")


# 4. Frontière de décision (classification)
def classification():
    X, y = make_classification(n_samples=200, n_features=2, n_redundant=0, n_informative=2,
                               n_clusters_per_class=1, class_sep=1.3, random_state=3)
    clf = LogisticRegression().fit(X, y)
    xx, yy = np.meshgrid(np.linspace(X[:, 0].min() - 1, X[:, 0].max() + 1, 300),
                         np.linspace(X[:, 1].min() - 1, X[:, 1].max() + 1, 300))
    zz = clf.predict_proba(np.c_[xx.ravel(), yy.ravel()])[:, 1].reshape(xx.shape)

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.contourf(xx, yy, zz, levels=20, cmap="RdBu_r", alpha=0.35)
    ax.contour(xx, yy, zz, levels=[0.5], colors="#222", linewidths=2.5)
    ax.scatter(X[y == 0, 0], X[y == 0, 1], color=BLEU, edgecolor="white", label="Classe 0")
    ax.scatter(X[y == 1, 0], X[y == 1, 1], color=ORANGE, edgecolor="white", label="Classe 1")
    ax.set_xlabel("Variable 1")
    ax.set_ylabel("Variable 2")
    ax.set_title("Classification : frontière de décision (P = 0,5)")
    ax.legend()
    sauver("classification_frontiere.png")


# 5. Clustering k-means
def clustering():
    X, _ = make_blobs(n_samples=300, centers=3, cluster_std=1.1, random_state=7)
    km = KMeans(n_clusters=3, n_init="auto", random_state=0).fit(X)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharex=True, sharey=True)
    axes[0].scatter(X[:, 0], X[:, 1], color=GRIS, edgecolor="white")
    axes[0].set_title("Avant : données sans étiquettes")
    for k, c in enumerate([BLEU, ORANGE, VERT]):
        axes[1].scatter(*X[km.labels_ == k].T, color=c, edgecolor="white", label=f"Groupe {k + 1}")
    axes[1].scatter(*km.cluster_centers_.T, marker="X", s=250, color="#222", edgecolor="white", label="Centres")
    axes[1].set_title("Après : k-means (k = 3)")
    axes[1].legend()
    for ax in axes:
        ax.set_xlabel("Variable 1")
    axes[0].set_ylabel("Variable 2")
    sauver("clustering_kmeans.png")


# 6. Séparation train / validation / test
def decoupage():
    fig, ax = plt.subplots(figsize=(10, 2.8))
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 3)
    for x0, w, c, t, d in [(0, 60, BLEU, "Entraînement\n60 %", "Le modèle apprend"),
                           (60, 20, ORANGE, "Validation\n20 %", "Choix du modèle\net des réglages"),
                           (80, 20, VERT, "Test\n20 %", "Évaluation finale\n(une seule fois)")]:
        ax.add_patch(Rectangle((x0, 1), w, 1, fc=c, ec="white", lw=2))
        ax.text(x0 + w / 2, 1.5, t, ha="center", va="center", color="white", weight="bold")
        ax.text(x0 + w / 2, 0.8, d, ha="center", va="top", color=c)
    ax.set_title("Découpage des données")
    sauver("decoupage_donnees.png")


# 7. Validation croisée
def validation_croisee():
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    for i in range(5):
        for j in range(5):
            test = i == j
            ax.add_patch(Rectangle((1.5 + j * 1.8, 5 - i), 1.8, 0.8, fc=ORANGE if test else BLEU, ec="white", lw=2))
        ax.text(1.2, 5.4 - i, f"Itération {i + 1}", ha="right", va="center")
    ax.add_patch(Rectangle((1.5, -0.3), 0.6, 0.4, fc=BLEU))
    ax.text(2.2, -0.1, "Entraînement", va="center")
    ax.add_patch(Rectangle((4.8, -0.3), 0.6, 0.4, fc=ORANGE))
    ax.text(5.5, -0.1, "Évaluation", va="center")
    ax.text(9, -0.1, "Score final = moyenne des 5 scores", va="center", weight="bold")
    ax.set_title("Validation croisée à 5 plis")
    sauver("validation_croisee.png")


# 8. Matrice de confusion annotée
def matrice_confusion():
    fig, ax = plt.subplots(figsize=(6, 5))
    vals = [[85, 15], [10, 90]]
    noms = [["Vrais positifs\n(VP)", "Faux négatifs\n(FN)"], ["Faux positifs\n(FP)", "Vrais négatifs\n(VN)"]]
    couleurs = [[VERT, ORANGE], [ORANGE, VERT]]
    for i in range(2):
        for j in range(2):
            ax.add_patch(Rectangle((j, 1 - i), 1, 1, fc=couleurs[i][j], alpha=0.85, ec="white", lw=3))
            ax.text(j + 0.5, 1.5 - i + 0.1, str(vals[i][j]), ha="center", va="center", fontsize=24,
                    color="white", weight="bold")
            ax.text(j + 0.5, 1.5 - i - 0.22, noms[i][j], ha="center", va="center", color="white", fontsize=10)
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_xticks([0.5, 1.5], ["Prédit positif", "Prédit négatif"])
    ax.set_yticks([0.5, 1.5], ["Réel négatif", "Réel positif"])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Matrice de confusion\nPrécision = 85/95 ≈ 0,89   Rappel = 85/100 = 0,85")
    sauver("matrice_confusion.png")


# 9. Sous-apprentissage / bon ajustement / surapprentissage
def surapprentissage():
    rng = np.random.default_rng(4)
    x = np.sort(rng.uniform(0, 1, 25))
    y = np.sin(2 * np.pi * x) + rng.normal(0, 0.25, 25)
    xs = np.linspace(0, 1, 300).reshape(-1, 1)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, deg, titre in zip(axes, [1, 3, 15], ["Sous-apprentissage\n(degré 1)", "Bon ajustement\n(degré 3)",
                                                  "Surapprentissage\n(degré 15)"]):
        m = make_pipeline(PolynomialFeatures(deg), LinearRegression()).fit(x.reshape(-1, 1), y)
        ax.scatter(x, y, color=BLEU, edgecolor="white", zorder=3)
        ax.plot(xs, np.sin(2 * np.pi * xs), color=GRIS, ls="--", label="Vraie relation")
        ax.plot(xs, m.predict(xs), color=ORANGE, lw=2.5, label="Modèle")
        ax.set_ylim(-1.8, 1.8)
        ax.set_title(titre, weight="bold")
    axes[0].legend(loc="lower left")
    sauver("surapprentissage.png")


# 10. Compromis biais-variance
def courbe_complexite():
    c = np.linspace(0.3, 10, 200)
    entr = 1.6 / c + 0.05
    test = 1.6 / c + 0.015 * c ** 2 + 0.05
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(c, entr, color=BLEU, lw=3, label="Erreur d'entraînement")
    ax.plot(c, test, color=ORANGE, lw=3, label="Erreur de test")
    opt = c[np.argmin(test)]
    ax.axvline(opt, color=VERT, ls="--")
    ax.set_ylim(0, 3.2)
    ax.text(opt + 0.15, 2.0, "Complexité\noptimale", color=VERT, weight="bold")
    ax.text(1.9, 2.7, "Sous-apprentissage\n(biais élevé)", color=GRIS, ha="center")
    ax.text(8.4, 2.7, "Surapprentissage\n(variance élevée)", color=GRIS, ha="center")
    ax.set_xlabel("Complexité du modèle")
    ax.set_ylabel("Erreur")
    ax.set_title("Compromis biais–variance")
    ax.legend(loc="center right", bbox_to_anchor=(1, 0.55))
    sauver("biais_variance.png")


# 11. Arbre de décision
def arbre():
    iris = load_iris()
    X, y = iris.data[:, 2:], iris.target
    clf = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, y)
    fig, ax = plt.subplots(figsize=(10, 5))
    plot_tree(clf, feature_names=["longueur pétale", "largeur pétale"],
              class_names=["setosa", "versicolor", "virginica"], filled=True, rounded=True, ax=ax)
    ax.set_title("Arbre de décision (jeu de données Iris, profondeur 2)")
    sauver("arbre_decision.png")


# 12. Neurone artificiel + réseau
def reseau():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1, 1.2]})
    ax = axes[0]
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_title("Neurone artificiel", weight="bold")
    for i, (y, t) in enumerate([(5, "x₁"), (3, "x₂"), (1, "x₃")]):
        ax.add_patch(plt.Circle((1, y), 0.45, fc=BLEU))
        ax.text(1, y, t, ha="center", va="center", color="white", weight="bold")
        fleche(ax, 1.5, y, 4.3, 3 + (y - 3) * 0.25)
        ax.text(2.7, 3 + (y - 3) * 0.62 + 0.2, f"w{'₁₂₃'[i]}", color=ORANGE, weight="bold")
    ax.add_patch(plt.Circle((5, 3), 0.75, fc=VIOLET))
    ax.text(5, 3, "Σ", ha="center", va="center", color="white", fontsize=22, weight="bold")
    ax.text(5, 4.2, "+ biais b", ha="center", color=GRIS)
    fleche(ax, 5.8, 3, 7, 3)
    boite(ax, 7, 2.5, 2.6, 1, "f(·)\nactivation", VERT)
    ax.text(5, 0.5, "a = f(Σ wᵢxᵢ + b)", ha="center", fontsize=13)

    ax = axes[1]
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_title("Réseau multicouche (MLP)", weight="bold")
    tailles = [3, 4, 4, 2]
    xs = [1, 3.7, 6.3, 9]
    noms = ["Entrée", "Cachée 1", "Cachée 2", "Sortie"]
    cols = [BLEU, VIOLET, VIOLET, VERT]
    pos = [[(x, 3 + (k - (n - 1) / 2) * 1.2) for k in range(n)] for x, n in zip(xs, tailles)]
    for c in range(3):
        for p in pos[c]:
            for q in pos[c + 1]:
                ax.plot([p[0], q[0]], [p[1], q[1]], color="#ccc", lw=0.8, zorder=1)
    for c, couche in enumerate(pos):
        for p in couche:
            ax.add_patch(plt.Circle(p, 0.3, fc=cols[c], zorder=2))
        ax.text(xs[c], 0.2, noms[c], ha="center", weight="bold", color=cols[c])
    sauver("neurone_reseau.png")


# 13. Cycle de vie d'un projet ML
def cycle_vie():
    etapes = ["1. Problème", "2. Données", "3. EDA /\nnettoyage", "4. Variables", "5. Découpage\ndes données",
              "6. Entraîner", "7. Évaluer", "8. Déployer\n+ suivre"]
    couleurs = [ORANGE, BLEU, BLEU, BLEU, VIOLET, VIOLET, VIOLET, VERT]
    fig, ax = plt.subplots(figsize=(15, 3.6))
    ax.axis("off")
    ax.set_xlim(-0.2, 18.2)
    ax.set_ylim(-1.6, 2)
    for i, (t, c) in enumerate(zip(etapes, couleurs)):
        x = i * 2.3
        boite(ax, x, 0.4, 1.7, 1.2, t, c, fs=10)
        if i < len(etapes) - 1:
            fleche(ax, x + 1.75, 1, x + 2.25, 1)
    ax.add_patch(FancyArrowPatch((6 * 2.3 + 0.85, 0.3), (3 * 2.3 + 0.85, 0.3), connectionstyle="arc3,rad=-0.35",
                                 arrowstyle="-|>", mutation_scale=18, color="#c0392b", lw=2))
    ax.text(9.3, -1.0, "Si les résultats sont insuffisants : retour à la préparation des données",
            ha="center", color="#c0392b", weight="bold")
    ax.set_title("Cycle d'un projet d'apprentissage automatique", weight="bold")
    sauver("cycle_projet_ml.png")


# 14. Architecture d'intégration backend
def architecture():
    fig, ax = plt.subplots(figsize=(13, 3.8))
    ax.axis("off")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 4)
    boite(ax, 0.2, 1.4, 2.2, 1.2, "Client\n(web / mobile)", BLEU)
    boite(ax, 3.6, 1.4, 2.6, 1.2, "API NestJS\nvalidation, auth", ORANGE)
    boite(ax, 7.4, 1.4, 2.6, 1.2, "Service ML\n(FastAPI)", VIOLET)
    boite(ax, 11.0, 1.4, 2.0, 1.2, "Modèle\n.joblib v1", VERT)
    boite(ax, 14.0, 1.4, 1.9, 1.2, "Logs +\nsurveillance", GRIS, fs=10)
    for a, b in [(2.4, 3.6), (6.2, 7.4), (10, 11.0), (13.0, 14.0)]:
        fleche(ax, a, 2, b, 2)
    ax.text(8.7, 0.7, "Le modèle est chargé une seule fois au démarrage ; chaque requête appelle predict()",
            ha="center", color="#444")
    ax.set_title("Intégration d'un modèle ML derrière une API", weight="bold")
    sauver("integration_api_ml.png")


# 15. Relation IA / ML / apprentissage profond
def venn_ia_ml_dl():
    fig, ax = plt.subplots(figsize=(9, 7.2))
    ax.set_xlim(-4.2, 4.2)
    ax.set_ylim(-0.1, 6.4)
    ax.set_aspect("equal")
    ax.axis("off")
    for r, c, a in [(3.0, BLEU, 0.25), (2.1, ORANGE, 0.3), (1.3, VERT, 0.35), (0.6, VIOLET, 0.45)]:
        ax.add_patch(plt.Circle((0, r), r, fc=c, alpha=a, ec=c, lw=2))
    ax.text(0, 5.35, "Intelligence artificielle (IA)", ha="center", weight="bold", fontsize=13, color="#1f4e79")
    ax.text(0, 4.8, "règles, recherche, logique, planification", ha="center", fontsize=9.5, color="#1f4e79")
    ax.text(0, 3.75, "Apprentissage\nautomatique (ML)", ha="center", va="center", weight="bold", fontsize=11.5,
            color="#a24d0e")
    ax.text(0, 3.15, "régression, arbres, k-means", ha="center", fontsize=9, color="#a24d0e")
    ax.text(0, 2.15, "Apprentissage\nprofond", ha="center", va="center", weight="bold", fontsize=10.5, color="#0b6b60")
    ax.text(0, 1.55, "(deep learning)", ha="center", fontsize=8.5, color="#0b6b60")
    ax.text(0, 0.6, "LLM,\nIA générative", ha="center", va="center", fontsize=8.5, weight="bold", color="#4527a0")
    ax.set_title("IA ⊃ ML ⊃ apprentissage profond", weight="bold")
    sauver("ia_ml_dl.png")


# 16. Flux supervisé : entraînement puis inférence
def flux_supervise():
    fig, ax = plt.subplots(figsize=(12, 4.6))
    ax.axis("off")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 6)
    ax.text(0.1, 5.6, "Phase 1 : entraînement (données étiquetées)", weight="bold", color=BLEU, fontsize=12)
    boite(ax, 0.1, 3.5, 3.6, 1.3, "Courriels (X)\nreçus et lus", BLEU)
    boite(ax, 0.1, 1.9, 3.6, 1.3, "Étiquettes (y)\nspam / légitime", VERT)
    boite(ax, 5.8, 2.7, 3.2, 1.5, "Algorithme\nd'apprentissage", GRIS)
    boite(ax, 11.2, 2.7, 2.8, 1.5, "Modèle", ORANGE)
    fleche(ax, 3.8, 4.1, 5.7, 3.7)
    fleche(ax, 3.8, 2.6, 5.7, 3.2)
    fleche(ax, 9.1, 3.45, 11.1, 3.45)
    ax.text(0.1, 1.2, "Phase 2 : inférence (nouvelles données)", weight="bold", color=ORANGE, fontsize=12)
    boite(ax, 0.1, 0.0, 3.6, 0.9, "Nouveau courriel", BLEU, fs=10)
    boite(ax, 5.8, 0.0, 3.2, 0.9, "Modèle entraîné", ORANGE, fs=10)
    boite(ax, 11.2, 0.0, 4.2, 0.9, "Prédiction : spam (92 %)", VIOLET, fs=10)
    fleche(ax, 3.8, 0.45, 5.7, 0.45)
    fleche(ax, 9.1, 0.45, 11.1, 0.45)
    ax.plot([12.6, 12.6], [2.6, 0.95], color="#444", ls=":", lw=1.5)
    ax.text(12.8, 1.7, "même modèle\nréutilisé", color="#444", fontsize=9.5)
    ax.set_title("Apprentissage supervisé : entraîner, puis prédire", weight="bold", loc="left")
    sauver("flux_supervise.png")


# 17. Semi-supervisé
def semi_supervise():
    X, y = make_moons(n_samples=300, noise=0.07, random_state=3)
    rng = np.random.default_rng(2)  # tirage choisi pour que l'effet soit lisible
    connus = np.concatenate([rng.choice(np.where(y == k)[0], 3, replace=False) for k in (0, 1)])
    y_partiel = np.full_like(y, -1)
    y_partiel[connus] = y[connus]

    seul = KNeighborsClassifier(n_neighbors=1).fit(X[connus], y[connus])
    semi = LabelSpreading(kernel="knn", n_neighbors=10).fit(X, y_partiel)
    acc_seul = (seul.predict(X) == y).mean()
    acc_semi = (semi.transduction_ == y).mean()
    print(f"semi-supervisé : seul={acc_seul:.2f} semi={acc_semi:.2f}")

    couleurs = np.array([BLEU, ORANGE])
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.4), sharex=True, sharey=True)
    axes[0].scatter(X[:, 0], X[:, 1], color="#cccccc", edgecolor="white")
    axes[0].scatter(X[connus, 0], X[connus, 1], c=couleurs[y[connus]], s=150, edgecolor="black", lw=1.5, zorder=3)
    axes[0].set_title("Données : 6 étiquetées, 294 sans étiquette")
    axes[1].scatter(X[:, 0], X[:, 1], c=couleurs[seul.predict(X)], edgecolor="white", alpha=0.85)
    axes[1].scatter(X[connus, 0], X[connus, 1], c=couleurs[y[connus]], s=150, edgecolor="black", lw=1.5, zorder=3)
    axes[1].set_title(f"Supervisé seul (6 exemples)\nexactitude : {acc_seul:.0%}")
    axes[2].scatter(X[:, 0], X[:, 1], c=couleurs[semi.transduction_], edgecolor="white", alpha=0.85)
    axes[2].scatter(X[connus, 0], X[connus, 1], c=couleurs[y[connus]], s=150, edgecolor="black", lw=1.5, zorder=3)
    axes[2].set_title(f"Semi-supervisé (6 + 294 non étiquetées)\nexactitude : {acc_semi:.0%}")
    for ax in axes:
        ax.set_xlabel("Variable 1")
    axes[0].set_ylabel("Variable 2")
    sauver("semi_supervise.png")


# 18. Boucle de renforcement
def boucle_renforcement():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    boite(ax, 0.5, 2.1, 3.2, 1.6, "Agent\n(politique)", BLEU)
    boite(ax, 8.3, 2.1, 3.2, 1.6, "Environnement", VERT)
    ax.add_patch(FancyArrowPatch((3.7, 3.4), (8.3, 3.4), connectionstyle="arc3,rad=-0.35", arrowstyle="-|>",
                                 mutation_scale=20, color="#444", lw=2))
    ax.text(6, 4.75, "Action", ha="center", weight="bold", fontsize=12)
    ax.add_patch(FancyArrowPatch((8.3, 2.4), (3.7, 2.4), connectionstyle="arc3,rad=-0.35", arrowstyle="-|>",
                                 mutation_scale=20, color=ORANGE, lw=2))
    ax.text(6, 1.05, "Nouvel état + récompense", ha="center", weight="bold", fontsize=12, color=ORANGE)
    ax.text(6, 3.0, "essai et erreur\nmaximiser la récompense\ncumulée", ha="center", va="center", fontsize=9.5, color="#444")
    ax.text(6, 0.2, "Ex. : jeu vidéo — action = déplacement, récompense = points gagnés ou perdus", ha="center",
            fontsize=9.5, color="#444")
    ax.set_title("Apprentissage par renforcement", weight="bold")
    sauver("boucle_renforcement.png")


# 19. Courbe d'apprentissage : quantité et qualité des données
def courbe_apprentissage():
    X, y = load_digits(return_X_y=True)
    Xa, Xt, ya, yt = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
    tailles = [20, 40, 80, 150, 300, 600, 1000, len(Xa)]
    rng = np.random.default_rng(0)

    def exactitude(n, bruit):
        scores = []
        for _ in range(6):
            idx = rng.choice(len(Xa), n, replace=False)
            yy = ya[idx].copy()
            if bruit:
                sel = rng.random(n) < bruit
                yy[sel] = rng.integers(0, 10, sel.sum())
            m = LogisticRegression(max_iter=3000).fit(Xa[idx] / 16, yy)
            scores.append(m.score(Xt / 16, yt))
        return np.mean(scores)

    propre = [exactitude(n, 0) for n in tailles]
    bruite = [exactitude(n, 0.4) for n in tailles]
    print("courbe", [round(v, 2) for v in propre], [round(v, 2) for v in bruite])
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(tailles, propre, "o-", color=BLEU, lw=2.5, label="Étiquettes fiables")
    ax.plot(tailles, bruite, "s--", color=ORANGE, lw=2.5, label="40 % d'étiquettes erronées")
    ax.set_xscale("log")
    ax.set_xlabel("Nombre d'exemples d'entraînement (échelle log)")
    ax.set_ylabel("Exactitude sur le jeu de test")
    ax.set_ylim(0, 1.02)
    ax.set_title("Plus de données aident, des données fiables aident davantage\n(chiffres manuscrits, régression logistique)")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)
    sauver("courbe_apprentissage.png")


# 20. Bagging vs boosting
def ensembles():
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    for ax in axes:
        ax.axis("off")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
    ax = axes[0]
    ax.set_title("Bagging (forêt aléatoire) : en parallèle", weight="bold")
    boite(ax, 0.2, 2.4, 1.8, 1.2, "Données", BLEU)
    for i, y0 in enumerate([4.2, 2.4, 0.6]):
        boite(ax, 3.4, y0, 2.0, 1.1, f"Arbre {i + 1}", VERT, fs=10)
        fleche(ax, 2.1, 3.0, 3.3, y0 + 0.55)
        fleche(ax, 5.5, y0 + 0.55, 6.6, 3.0)
    boite(ax, 6.7, 2.2, 3.0, 1.6, "Moyenne\nou vote", ORANGE)
    ax.text(5, 0.0, "arbres indépendants, échantillons différents", ha="center", fontsize=9.5, color="#444")
    ax = axes[1]
    ax.set_title("Boosting (gradient boosting) : en séquence", weight="bold")
    for i, x0 in enumerate([0.2, 3.7, 7.2]):
        boite(ax, x0, 3.0, 1.8, 1.3, f"Arbre {i + 1}", VERT, fs=10)
        if i < 2:
            fleche(ax, x0 + 1.85, 3.65, x0 + 3.65, 3.65)
            ax.text(x0 + 2.75, 3.85, "corrige\nles erreurs", ha="center", va="bottom", fontsize=8.5, color="#c0392b")
    fleche(ax, 8.1, 2.9, 8.1, 1.9)
    boite(ax, 5.9, 0.7, 3.8, 1.2, "Somme pondérée", ORANGE)
    ax.text(5, 0.0, "chaque arbre corrige les erreurs des précédents", ha="center", fontsize=9.5, color="#444")
    sauver("ensembles_bagging_boosting.png")


# 21. Système de recommandation (filtrage collaboratif)
def recommandation():
    nan = np.nan
    notes = np.array([[5, 4, nan, 1, 1], [4, nan, 5, 1, 2], [1, 1, 2, 5, 4], [nan, 2, 1, 4, 5], [5, 5, 4, nan, 1]])
    users = ["Alice", "Bob", "Chloé", "David", "Émilie"]
    films = ["Film A", "Film B", "Film C", "Film D", "Film E"]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.imshow(np.nan_to_num(notes, nan=0), cmap="Blues", vmin=0, vmax=6)
    for i in range(5):
        for j in range(5):
            if np.isnan(notes[i, j]):
                ax.text(j, i, "?", ha="center", va="center", fontsize=16, weight="bold", color=ORANGE)
            else:
                ax.text(j, i, int(notes[i, j]), ha="center", va="center", fontsize=13,
                        color="white" if notes[i, j] > 3 else "#222")
    ax.add_patch(Rectangle((1.5, -0.5), 1, 1, fill=False, ec=ORANGE, lw=3))
    ax.set_xticks(range(5), films)
    ax.set_yticks(range(5), users)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Matrice utilisateurs × films (notes de 1 à 5)\nAlice aimera-t-elle le film C ?")
    sauver("matrice_recommandation.png")


if __name__ == "__main__":
    for f in (classique_vs_ml, regression, sigmoide, classification, clustering, decoupage, validation_croisee,
              matrice_confusion, surapprentissage, courbe_complexite, arbre, reseau, cycle_vie, architecture,
              venn_ia_ml_dl, flux_supervise, semi_supervise, boucle_renforcement, courbe_apprentissage,
              ensembles, recommandation):
        f()
