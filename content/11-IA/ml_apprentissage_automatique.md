+++
date = '2026-11-22T10:00:00-05:00'
draft = false
title = "📗 Apprentissage automatique (Machine Learning)"
weight = 122
math = true
+++

## Vidéo récapitulative

{{< video src="/420-514/videos/ml_apprentissage_automatique.mp4" alt="Vidéo explicative de ce cours : conversation d'environ 10 minutes entre deux animateurs, avec sous-titres" controls="true" loop="false" />}}

Cette vidéo (environ 10 minutes, sous-titrée) parcourt l'ensemble du cours sous forme de conversation entre deux animateurs, Léa et Marc. Les voix sont des voix de synthèse : la vidéo sert de survol ou de révision, et ne remplace pas la lecture du cours.

[Tous les modèles d'apprentissage automatique expliqués en 25 minutes](https://www.youtube.com/watch?v=kVKalJGngLE)

## Objectifs

- Définir l'apprentissage automatique (ML) et le situer par rapport à la programmation classique, à l'IA et à l'apprentissage profond.
- Distinguer les paradigmes : supervisé, non supervisé, semi-supervisé, par renforcement.
- Connaître les algorithmes de base (régression, classification, regroupement, méthodes d'ensemble).
- Appliquer le flux de travail complet d'un projet ML avec **scikit-learn**.
- Évaluer un modèle, reconnaître le surapprentissage et mesurer l'effet de la quantité et de la qualité des données.
- Décrire le principe d'un système de recommandation.
- Savoir intégrer un modèle dans une API backend.

> Prérequis : NumPy, pandas, matplotlib et l'analyse exploratoire de données (EDA) vus au chapitre 10.

## Mise en situation

*MaBoutique*, une boutique en ligne fictive, a deux problèmes :

1. **Fraude** : les transactions frauduleuses augmentent. La vérification manuelle ralentit le traitement des commandes et nuit à l'expérience des clients honnêtes.
2. **Recommandations** : les suggestions de produits sont peu pertinentes, ce qui fait manquer des ventes.

L'équipe décide d'utiliser l'apprentissage automatique : un modèle attribue en temps réel un **score de risque** à chaque transaction, et un autre prédit les produits susceptibles d'intéresser chaque client. Ces modèles seront branchés sur le système de commandes par une **API**.

Nous reviendrons à ces deux cas tout au long du cours :

| Problème | Type d'apprentissage | Où on en parle |
| --- | --- | --- |
| Détecter une transaction frauduleuse | Supervisé, classification | Sections 2, 4 et 6 |
| Regrouper les clients en segments | Non supervisé, regroupement | Section 2 |
| Recommander des produits | Filtrage collaboratif | Section 9 |
| Brancher le modèle au système de commandes | Mise en service | Section 10 |

## 1. Qu'est-ce que l'apprentissage automatique ?

L'**apprentissage automatique** (*machine learning*, ML) est une branche de l'IA où un programme **apprend des règles à partir de données** plutôt que d'être programmé explicitement avec ces règles. L'expression a été popularisée en 1959 par **Arthur Samuel** (IBM), dont le programme de jeu de dames s'améliorait en jouant contre lui-même.

| Programmation classique | Apprentissage automatique |
| --- | --- |
| Données + **règles** écrites par le développeur → Réponses | Données + **réponses** → Règles (le **modèle**) |
| Ex. : `if montant > 5000 and pays != 'CA': alerte` | Ex. : le modèle apprend à repérer la fraude à partir de milliers de transactions étiquetées |

![Programmation classique vs apprentissage automatique](/420-514/images/ai/ml/classique_vs_ml.png)

### Comparaison des deux approches

| Critère | Approche classique | Apprentissage automatique |
| --- | --- | --- |
| Origine de la logique | Règles écrites par des développeurs | Règles apprises à partir des données |
| Adaptation aux changements | Il faut modifier le code | On réentraîne le modèle avec de nouvelles données |
| Performance | Limitée par la qualité et l'exhaustivité des règles | S'améliore avec des données plus nombreuses **et** plus fiables |
| Explicabilité | Totale : on lit les règles | Variable : simple (arbre) à faible (réseau profond) |
| Rôle humain | Écrire les règles | Définir le problème, préparer les données, choisir la métrique et valider |

> **Précision importante.** L'apprentissage automatique n'est pas magique et ne se fait pas « sans intervention humaine ». Avec le ML **classique** (régression, arbres, forêts aléatoires), c'est vous qui devez choisir et préparer les variables d'entrée (*feature engineering*, voir la section 5). Seul l'**apprentissage profond** apprend lui-même des représentations à partir de données brutes (images, texte, son), au prix de beaucoup plus de données et de calcul.

### ML, apprentissage profond et IA

Ces trois termes sont souvent confondus. Ils sont **emboîtés** : chaque domaine est un sous-ensemble du précédent.

![Relation entre IA, ML et apprentissage profond](/420-514/images/ai/ml/ia_ml_dl.png)

| Domaine | Définition | Exemple |
| --- | --- | --- |
| **IA** | Toute technique qui permet à une machine d'imiter des capacités humaines (raisonner, percevoir, décider). Elle inclut des approches sans apprentissage (règles, recherche). | Système expert, planification d'itinéraire |
| **ML** | Sous-ensemble de l'IA : le système apprend à partir de données. | Filtre anti-pourriel, estimation de prix |
| **Apprentissage profond** (*deep learning*) | Sous-ensemble du ML : réseaux de neurones à nombreuses couches. | Reconnaissance d'images, de la parole, LLM |

### Quand utiliser le ML ?

- Les règles sont trop nombreuses ou trop complexes à écrire (reconnaissance d'images, détection de spam).
- Les règles changent avec le temps (recommandations, fraude).
- On dispose de **suffisamment de données de qualité**.

### Quand ne pas l'utiliser ?

- Une règle simple et déterministe suffit (calcul de taxes, validation d'un format).
- Il y a très peu de données ou elles sont de mauvaise qualité.
- Chaque décision doit être entièrement explicable et garantie (contexte légal strict).

### Vocabulaire essentiel

| Terme | Définition |
| --- | --- |
| **Observation** (échantillon) | Une ligne du jeu de données. |
| **Caractéristiques** (*features*, `X`) | Les variables d'entrée utilisées pour prédire. |
| **Cible** (*target*, *label*, `y`) | La valeur à prédire. |
| **Modèle** | Fonction apprise qui transforme `X` en prédiction. |
| **Entraînement** (*fit*) | Phase où le modèle ajuste ses paramètres sur les données. |
| **Inférence** (*predict*) | Utilisation du modèle entraîné sur de nouvelles données. |
| **Hyperparamètre** | Réglage fixé *avant* l'entraînement (ex. : profondeur d'un arbre). |

## 2. Les paradigmes d'apprentissage

```mermaid
flowchart TD
    ML[Apprentissage automatique]
    ML --> SUP[Supervisé]
    ML --> NSUP[Non supervisé]
    ML --> SEMI[Semi-supervisé]
    ML --> RL[Par renforcement]
    SUP --> REG[Régression : valeur numérique]
    SUP --> CLA[Classification : catégorie]
    NSUP --> CLU[Regroupement / clustering]
    NSUP --> DIM[Réduction de dimension]
    NSUP --> ANO[Détection d'anomalies]
    SEMI --> MIX[Peu d'étiquettes + beaucoup de données brutes]
    RL --> AGT[Agent, environnement, récompense]
```

### 2.1 Apprentissage supervisé

Les données sont **étiquetées** : pour chaque observation, on connaît la bonne réponse. Le modèle apprend la relation entre les entrées (`X`) et la réponse (`y`), puis l'applique à de nouvelles données.

![Apprentissage supervisé : entraînement puis inférence](/420-514/images/ai/ml/flux_supervise.png)

- **Régression** : prédire une valeur continue (prix d'une maison, température, nombre de vélos loués).
- **Classification** : prédire une catégorie (pourriel / légitime, maladie / sain, type de client).

![Régression : une droite ajustée aux observations](/420-514/images/ai/ml/regression_lineaire.png)


![Classification : une frontière sépare les classes](/420-514/images/ai/ml/classification_frontiere.png)

### 2.2 Apprentissage non supervisé

Les données **n'ont pas d'étiquettes**. L'algorithme cherche une structure cachée.

- **Regroupement** (*clustering*) : segmenter des clients en groupes similaires.
- **Réduction de dimension** : compresser les variables en conservant l'essentiel (ex. : PCA), utile pour visualiser.
- **Détection d'anomalies** : repérer des comportements inhabituels.

![Clustering k-means : avant et après](/420-514/images/ai/ml/clustering_kmeans.png)

[Clustering k-means : testez-le](https://bits.csb.pitt.edu/kmeans/)

### 2.3 Apprentissage par renforcement

Un **agent** interagit avec un **environnement** : il effectue une action, puis reçoit un nouvel état et une **récompense** (positive ou négative). Il apprend, par essai et erreur, une stratégie (une *politique*) qui maximise la récompense cumulée (jeux, robotique, optimisation de ressources).

![Boucle de l'apprentissage par renforcement](/420-514/images/ai/ml/boucle_renforcement.png)

> **Attention aux raccourcis.** On entend parfois que tout système qui « s'améliore avec les clics » relève du renforcement. Ce n'est pas le cas général : la plupart des recommandations et des correcteurs automatiques reposent surtout sur de l'apprentissage supervisé ou non supervisé. Le renforcement suppose une **séquence de décisions** dont les conséquences se mesurent par des récompenses.

### 2.4 Apprentissage semi-supervisé

En pratique, **étiqueter coûte cher** (il faut un expert, du temps) alors que les données brutes abondent. L'apprentissage **semi-supervisé** combine :

- **peu de données étiquetées** ;
- **beaucoup de données non étiquetées**, qui révèlent la forme générale des données (zones denses, groupes naturels) et aident à mieux placer la frontière entre les classes.

L'exemple le plus courant est celui d'une photothèque : l'utilisateur nomme quelques visages, et le système regroupe les photos qui se ressemblent pour propager ces noms aux autres photos.

![Semi-supervisé : six étiquettes suffisent quand les données non étiquetées sont exploitées](/420-514/images/ai/ml/semi_supervise.png)

> L'illustration est volontairement idéalisée (deux demi-lunes bien séparées, tirage des six étiquettes choisi pour que l'effet soit lisible). Le gain réel dépend de la structure des données : si les classes ne forment pas des groupes distincts, les données non étiquetées n'apportent presque rien.

```python
from sklearn.semi_supervised import LabelSpreading

# y_partiel vaut -1 pour toutes les observations non étiquetées
modele = LabelSpreading(kernel="knn", n_neighbors=10)
modele.fit(X, y_partiel)
etiquettes_propagees = modele.transduction_
```

> L'apprentissage **auto-supervisé** (les étiquettes sont extraites des données elles-mêmes, par exemple prédire le mot suivant) est à la base des LLM vus dans l'introduction à l'IA. Il se distingue du semi-supervisé : aucune étiquette humaine n'est nécessaire.

### 2.5 Comparer les paradigmes

| Paradigme | Données | Objectif | Exemples |
| --- | --- | --- | --- |
| **Supervisé** | Étiquetées | Prédire une valeur ou une catégorie connue | Prix d'une maison, détection de fraude, tri de déchets |
| **Non supervisé** | Sans étiquette | Découvrir une structure cachée | Segmentation de clients, détection d'anomalies |
| **Semi-supervisé** | Peu d'étiquettes, beaucoup de données brutes | Profiter des données brutes pour réduire le coût d'étiquetage | Classement de photos, diagnostic médical avec peu de cas annotés |
| **Par renforcement** | Interactions avec un environnement | Maximiser une récompense cumulée | Jeux, robotique, gestion d'énergie |

### 2.6 Applications courantes

| Application | Type de problème | Paradigme habituel |
| --- | --- | --- |
| Filtre anti-pourriel | Classification binaire | Supervisé |
| Analyse de sentiment d'un avis client | Classification de texte | Supervisé |
| Prévision de la demande, estimation de prix | Régression | Supervisé |
| Segmentation de la clientèle | Regroupement | Non supervisé |
| Détection de transactions inhabituelles | Détection d'anomalies | Non supervisé (ou supervisé si des fraudes sont étiquetées) |
| Recommandation de produits ou de films | Filtrage collaboratif | Variable selon la méthode (section 9) |
| Agent conversationnel (chatbot) | Génération de langage | Auto-supervisé, puis affinage |
| Voiture autonome, jeu, robot | Décisions séquentielles | Renforcement (avec supervisé pour la perception) |

## 3. Le flux de travail d'un projet ML

![Cycle d'un projet ML](/420-514/images/ai/ml/cycle_projet_ml.png)

1. **Définir le problème** : quelle est la cible ? Quelle métrique de succès ?
2. **Collecter les données** (voir chapitre 10).
3. **Explorer et nettoyer** : valeurs manquantes, doublons, valeurs aberrantes.
4. **Préparer les caractéristiques** : encodage des variables catégorielles, mise à l'échelle, création de nouvelles variables.
5. **Séparer** les données en ensembles d'entraînement et de test.
6. **Entraîner** un ou plusieurs modèles.
7. **Évaluer** sur des données jamais vues.
8. **Déployer** (par exemple derrière une API) et **surveiller** la dérive des données.

### Séparation des données

| Ensemble | Rôle | Proportion typique |
| --- | --- | --- |
| **Entraînement** (*train*) | Le modèle apprend dessus. | 60 à 80 % (60 % sur l'illustration) |
| **Validation** | Choisir le modèle et les hyperparamètres. | 10 à 20 % |
| **Test** | Évaluation finale, utilisée une seule fois. | 10 à 20 % |

![Découpage des données en entraînement, validation et test](/420-514/images/ai/ml/decoupage_donnees.png)

> **Règle d'or** : le jeu de test ne doit jamais influencer l'entraînement ni les choix de préparation. Sinon, il y a **fuite de données** (*data leakage*) et les performances sont faussement optimistes.

## 4. Premier modèle avec scikit-learn

**scikit-learn** est la bibliothèque Python de référence pour le ML classique. Tous ses modèles partagent la même interface : `fit()`, `predict()`, `score()`.

```bash
pip install scikit-learn pandas matplotlib
```

### 4.1 Régression linéaire

La régression linéaire cherche la droite (ou l'hyperplan) qui s'ajuste le mieux aux données :

$$\hat{y} = w_0 + w_1 x_1 + w_2 x_2 + \dots + w_n x_n$$

Les poids $w_i$ sont choisis pour minimiser l'erreur quadratique moyenne :

$$\text{MSE} = \frac{1}{m}\sum_{i=1}^{m}(y_i - \hat{y}_i)^2$$

![La régression linéaire apprend](/420-514/images/ai/ml/regression_descente_gradient.gif)

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

df = pd.read_csv("maisons.csv")
X = df[["superficie", "chambres", "age"]]
y = df["prix"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

modele = LinearRegression()
modele.fit(X_train, y_train)

y_pred = modele.predict(X_test)
print("MAE :", mean_absolute_error(y_test, y_pred))
print("R²  :", r2_score(y_test, y_pred))
```

### 4.2 Classification : régression logistique

Malgré son nom, la **régression logistique** est un algorithme de classification. Elle estime la probabilité d'appartenir à une classe avec la fonction sigmoïde :

$$P(y=1 \mid x) = \frac{1}{1 + e^{-(w_0 + w_1 x_1 + \dots + w_n x_n)}}$$

![Fonction sigmoïde](/420-514/images/ai/ml/sigmoide.png)

```python
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

clf = LogisticRegression(max_iter=1000)
clf.fit(X_train, y_train)

print(clf.predict_proba(X_test[:3]))   # probabilités par classe
print(classification_report(y_test, clf.predict(X_test)))
```

### 4.3 Autres algorithmes courants

| Algorithme | Type | Principe | Points forts | Limites |
| --- | --- | --- | --- | --- |
| **k plus proches voisins [(K-NN)](https://www.luseratech.com/knn-visual)** | Classification / régression | Prédit selon les `k` observations les plus proches. | Simple, sans entraînement. | Lent sur de gros jeux, sensible à l'échelle. |
| **Arbre de décision** | Classification / régression | Suite de questions oui/non sur les variables. | Facile à interpréter. | Surapprend facilement. |
| **Forêt aléatoire** (*Random Forest*) | Classification / régression | Moyenne de nombreux arbres entraînés sur des échantillons différents. | Robuste, bonne performance par défaut. | Moins interprétable. |
| **Gradient boosting** (amplification par gradient ; XGBoost, LightGBM) | Classification / régression | Arbres construits successivement, chacun corrigeant les erreurs du précédent. | Souvent le meilleur sur données tabulaires. | Plus de réglages. |
| **SVM** (machines à vecteurs de support) | Classification / régression | Cherche la frontière à marge maximale. | Efficace en haute dimension. | Coûteux sur de gros volumes. |
| **k-means** | Non supervisé | Regroupe en `k` groupes autour de centres. | Rapide, simple. | `k` à choisir, groupes de forme sphérique. |

Exemple d'arbre de décision : une suite de questions simples, faciles à lire.

![Arbre de décision sur le jeu Iris](/420-514/images/ai/ml/arbre_decision.png)

```python
from sklearn.ensemble import RandomForestClassifier

rf = RandomForestClassifier(n_estimators=200, random_state=42)
rf.fit(X_train, y_train)
print("Exactitude :", rf.score(X_test, y_test))
```

```python
from sklearn.cluster import KMeans

km = KMeans(n_clusters=3, n_init="auto", random_state=42)
df["segment"] = km.fit_predict(X_scaled)
```

> Pour des données **tabulaires** (colonnes de tableur ou de base de données), les méthodes à base d'arbres surpassent souvent les réseaux de neurones. L'apprentissage profond (*deep learning*) domine surtout pour les images, le son et le texte.

### Méthodes d'ensemble : bagging et boosting

Un **ensemble** combine plusieurs modèles simples pour obtenir un modèle plus robuste que chacun pris seul. Deux stratégies dominent.

![Bagging (en parallèle) et boosting (en séquence)](/420-514/images/ai/ml/ensembles_bagging_boosting.png)

| | **Bagging** (forêt aléatoire) | **Boosting** (gradient boosting) |
| --- | --- | --- |
| Construction | Les arbres sont entraînés **en parallèle**, chacun sur un échantillon aléatoire des données. | Les arbres sont entraînés **en séquence** ; chacun se concentre sur les erreurs des précédents. |
| Combinaison | Moyenne (régression) ou vote (classification). | Somme pondérée des arbres. |
| Effet principal | Réduit la **variance** (moins de surapprentissage). | Réduit le **biais** (corrige les erreurs systématiques). |
| Risque | Peu sensible aux réglages. | Surapprentissage si trop d'arbres ou arbres trop profonds. |

```python
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import cross_val_score

X, y = load_breast_cancer(return_X_y=True)
for modele in (
    RandomForestClassifier(n_estimators=200, random_state=42),
    HistGradientBoostingClassifier(random_state=42),
):
    score = cross_val_score(modele, X, y, cv=5).mean()
    print(type(modele).__name__, round(score, 3))
```

Sur ce jeu, les deux méthodes obtiennent une exactitude d'environ 96 %. Dans un vrai projet, on compare toujours plusieurs modèles avec la même validation croisée avant de choisir.

## 5. Préparation des caractéristiques

La qualité des données compte plus que le choix de l'algorithme (« *garbage in, garbage out* »).

| Problème | Technique | Outil scikit-learn |
| --- | --- | --- |
| Valeurs manquantes | Imputer par médiane, moyenne ou valeur la plus fréquente | `SimpleImputer` |
| Variables numériques d'échelles différentes | Standardisation ou normalisation | `StandardScaler`, `MinMaxScaler` |
| Variables catégorielles | Encodage one-hot | `OneHotEncoder` |
| Beaucoup de variables | Sélection ou réduction de dimension | `SelectKBest`, `PCA` |

### Chaîne de traitement (*pipeline*) : éviter la fuite de données

Un `Pipeline` enchaîne préparation et modèle. Les transformations sont **apprises uniquement sur le jeu d'entraînement**, puis appliquées au jeu de test.

```python
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestRegressor

num_cols = ["superficie", "chambres", "age"]
cat_cols = ["quartier", "type"]

preparation = ColumnTransformer([
    ("num", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
])

pipeline = Pipeline([
    ("prep", preparation),
    ("modele", RandomForestRegressor(n_estimators=200, random_state=42)),
])

pipeline.fit(X_train, y_train)
print("R² test :", pipeline.score(X_test, y_test))
```

## 6. Évaluer un modèle

### 6.1 Métriques de régression

| Métrique | Formule | Interprétation |
| --- | --- | --- |
| **MAE** | $\frac{1}{m}\sum\lvert y_i-\hat{y}_i\rvert$ | Erreur moyenne, dans l'unité de la cible. |
| **RMSE** | $\sqrt{\frac{1}{m}\sum(y_i-\hat{y}_i)^2}$ | Pénalise davantage les grosses erreurs. |
| **R²** | $1-\frac{\sum(y_i-\hat{y}_i)^2}{\sum(y_i-\bar{y})^2}$ | Part de la variance expliquée (1 = parfait, 0 = pas mieux que la moyenne). |

### 6.2 Métriques de classification

La **matrice de confusion** compare prédictions et réalité :

| | **Prédit positif** | **Prédit négatif** |
| --- | --- | --- |
| **Réel positif** | Vrai positif (VP) | Faux négatif (FN) |
| **Réel négatif** | Faux positif (FP) | Vrai négatif (VN) |

$$\text{Exactitude} = \frac{VP+VN}{VP+VN+FP+FN} \qquad \text{Précision} = \frac{VP}{VP+FP}$$

$$\text{Rappel} = \frac{VP}{VP+FN} \qquad F_1 = 2\cdot\frac{\text{Précision}\cdot\text{Rappel}}{\text{Précision}+\text{Rappel}}$$

![Matrice de confusion annotée](/420-514/images/ai/ml/matrice_confusion.png)

- **Précision** : parmi ce que le modèle annonce positif, combien le sont vraiment ?
- **Rappel** : parmi tous les vrais positifs, combien le modèle en trouve-t-il ?

> **Piège de l'exactitude** : avec 99 % de transactions légitimes, un modèle qui répond toujours « légitime » a 99 % d'exactitude mais ne détecte aucune fraude. Sur des classes déséquilibrées, utiliser précision, rappel, $F_1$ ou l'AUC-ROC.

```python
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt

y_pred = rf.predict(X_test)
ConfusionMatrixDisplay(confusion_matrix(y_test, y_pred)).plot()
plt.show()
```

### 6.3 Validation croisée

Une seule séparation entraînement/test peut être chanceuse ou malchanceuse. La **validation croisée à `k` plis** entraîne et évalue le modèle `k` fois sur des découpages différents.

![Validation croisée à 5 plis](/420-514/images/ai/ml/validation_croisee.png)

```python
from sklearn.model_selection import cross_val_score

scores = cross_val_score(pipeline, X, y, cv=5, scoring="r2")
print(f"R² moyen : {scores.mean():.3f} (± {scores.std():.3f})")
```

## 7. Surapprentissage et sous-apprentissage

| | **Sous-apprentissage** (*underfitting*) | **Bon ajustement** | **Surapprentissage** (*overfitting*) |
| --- | --- | --- | --- |
| Erreur d'entraînement | Élevée | Faible | Très faible |
| Erreur de test | Élevée | Faible | **Élevée** |
| Cause | Modèle trop simple | Complexité adaptée | Modèle trop complexe, il mémorise le bruit |

![Sous-apprentissage, bon ajustement et surapprentissage](/420-514/images/ai/ml/surapprentissage.png)

C'est le compromis **biais–variance** : plus un modèle est complexe, plus l'erreur d'entraînement baisse, mais l'erreur de test finit par remonter.

![Compromis biais–variance](/420-514/images/ai/ml/biais_variance.png)

### Démonstration interactive

{{< ml-overfitting >}}

### À retenir

- Sous-apprentissage : erreurs élevées.
- Bon ajustement : bonne généralisation.
- Surapprentissage : écart important entre
  les performances d'entraînement et de test.

### Quantité et qualité des données

La performance d'un modèle dépend de **combien** de données il voit, mais aussi de **leur fiabilité**. Le graphique suivant (mesuré sur le jeu de chiffres manuscrits de scikit-learn) compare un entraînement avec des étiquettes fiables à un entraînement où 40 % des étiquettes sont erronées.

![Courbe d'apprentissage : effet de la quantité et de la qualité des données](/420-514/images/ai/ml/courbe_apprentissage.png)

- Avec peu d'exemples, la performance **monte vite** quand on en ajoute, puis **plafonne** : doubler les données rapporte de moins en moins.
- À quantité égale, des données fiables donnent un modèle nettement meilleur. Il faut souvent **plusieurs fois plus de données bruitées** pour atteindre la même performance.
- Pour savoir si plus de données aideraient, tracez cette courbe sur votre propre projet (`sklearn.model_selection.learning_curve`) : si la courbe de test monte encore, collecter des données vaut la peine ; si elle est plate, mieux vaut améliorer les variables ou le modèle.

### Comment réduire le surapprentissage ?

- Obtenir **plus de données**, et surtout des données **fiables** (voir ci-dessus).
- **Simplifier** le modèle (limiter la profondeur d'un arbre, réduire le nombre de variables).
- **Régularisation** (Ridge, Lasso, paramètre `C` de la régression logistique).
- **Validation croisée** pour détecter le problème tôt.
- **Arrêt précoce** (*early stopping*) pour le gradient boosting et les réseaux de neurones.

### Choisir les hyperparamètres

```python
from sklearn.model_selection import GridSearchCV

grille = {
    "modele__n_estimators": [100, 200],
    "modele__max_depth": [5, 10, None],
}
recherche = GridSearchCV(pipeline, grille, cv=5, scoring="r2")
recherche.fit(X_train, y_train)

print(recherche.best_params_)
print("R² test :", recherche.score(X_test, y_test))
```

## 8. Des modèles de ML aux réseaux de neurones

Un **réseau de neurones** est un ensemble de couches de neurones artificiels. Chaque neurone calcule une somme pondérée de ses entrées, puis applique une **fonction d'activation** :

$$a = f\left(\sum_i w_i x_i + b\right)$$

![Neurone artificiel et réseau multicouche](/420-514/images/ai/ml/neurone_reseau.png)

L'**apprentissage profond** (*deep learning*) empile de nombreuses couches. L'entraînement ajuste les poids par **descente de gradient** et **rétropropagation** pour minimiser une fonction de perte.

### ML classique ou apprentissage profond ?

| Critère | ML classique (arbres, régressions) | Apprentissage profond |
| --- | --- | --- |
| Préparation des variables | **Manuelle** : vous choisissez et fabriquez les variables | **Apprise** : le réseau extrait lui-même des représentations |
| Type de données idéal | Tableaux (lignes et colonnes) | Images, son, texte, séries longues |
| Quantité de données nécessaire | Quelques centaines à milliers d'observations | Souvent des dizaines de milliers à des millions |
| Calcul | Un processeur ordinaire suffit | Souvent des GPU |
| Explicabilité | Bonne (arbres, coefficients) | Faible (boîte noire) |

> La capacité d'apprendre « toute seule » les variables utiles est une propriété de l'apprentissage **profond**, pas du ML en général.

| Architecture | Usage principal |
| --- | --- |
| **MLP** (perceptron multicouche) | Données tabulaires simples |
| **CNN** (convolutif) | Images, vidéo |
| **RNN / LSTM** | Séquences (historiquement : texte, séries temporelles) |
| **Transformer** | Texte, et de plus en plus images, audio (base des LLM) |

Bibliothèques : **PyTorch**, **TensorFlow / Keras**.

## 9. Systèmes de recommandation

Un **système de recommandation** prédit l'intérêt d'un utilisateur pour un élément qu'il n'a pas encore vu (produit, film, chanson). Dans notre mise en situation, c'est ce qui permet à *MaBoutique* de proposer des produits pertinents.

### Trois grandes approches

| Approche | Principe | Exemple | Limite principale |
| --- | --- | --- | --- |
| **Basée sur le contenu** | Recommander des éléments dont les **caractéristiques** ressemblent à ceux que l'utilisateur a aimés. | « Vous avez aimé un film de science-fiction, voici un autre film du genre. » | Reste enfermée dans les goûts déjà connus. |
| **Filtrage collaboratif** | S'appuie sur le **comportement d'utilisateurs semblables** (ou d'objets souvent appréciés ensemble). | « Les gens qui ont noté comme vous ont aimé ce film. » | « Démarrage à froid » : inutilisable pour un nouvel utilisateur ou un nouveau produit. |
| **Hybride** | Combine les deux (et souvent la factorisation de matrice ou des réseaux de neurones). | Systèmes des grandes plateformes. | Plus complexe à construire et à expliquer. |

### Le filtrage collaboratif sur un exemple

On dispose d'une matrice de notes (de 1 à 5). Plusieurs cases sont vides : c'est ce qu'il faut prédire.

![Matrice utilisateurs × films avec des notes manquantes](/420-514/images/ai/ml/matrice_recommandation.png)

On prédit la note d'Alice pour le film C à partir des utilisateurs qui lui ressemblent :

1. On **centre** les notes de chaque personne autour de sa propre moyenne (certains notent sévèrement, d'autres généreusement).
2. On calcule la **similarité cosinus** entre utilisateurs.
3. On retient les `k` voisins les plus proches qui ont noté le film C, et on ajoute leur écart moyen à la moyenne d'Alice.

```python
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

notes = pd.DataFrame(
    [[5, 4, np.nan, 1, 1],
     [4, np.nan, 5, 1, 2],
     [1, 1, 2, 5, 4],
     [np.nan, 2, 1, 4, 5],
     [5, 5, 4, np.nan, 1]],
    index=["Alice", "Bob", "Chloé", "David", "Émilie"],
    columns=["Film A", "Film B", "Film C", "Film D", "Film E"],
)

centre = notes.sub(notes.mean(axis=1), axis=0)
similarite = pd.DataFrame(
    cosine_similarity(centre.fillna(0)), index=notes.index, columns=notes.index
)

def predire_note(utilisateur, film, k=2):
    ont_note = notes[film].dropna().index.difference([utilisateur])
    voisins = similarite.loc[utilisateur, ont_note].nlargest(k)
    ecart = (voisins * centre.loc[voisins.index, film]).sum() / voisins.abs().sum()
    return notes.loc[utilisateur].mean() + ecart

print(round(predire_note("Alice", "Film C"), 2))   # 3.8
```

Alice a une moyenne de 2,75. La note prédite de 3,8 est **au-dessus** de sa moyenne : le film C lui sera probablement recommandé. Avec `k = 2`, les voisins retenus sont Émilie et Bob (similarités positives de 0,78 et 0,66), qui ont des goûts proches des siens et ont bien noté le film C. Chloé et David, dont les goûts sont opposés à ceux d'Alice (similarités négatives), ne sont pas utilisés.

### Défis des systèmes de recommandation

- **Démarrage à froid** : aucun historique pour un nouvel utilisateur ou un nouveau produit (solution fréquente : recommandations basées sur le contenu ou sur la popularité au départ).
- **Données éparses** : la plupart des utilisateurs ont noté très peu d'éléments.
- **Biais de popularité** : les produits déjà populaires sont toujours recommandés, ce qui étouffe les nouveautés.
- **Bulle de filtrage** : l'utilisateur ne voit que ce qui ressemble à ce qu'il a déjà consulté.
- **Vie privée** : les recommandations exploitent des données de comportement personnelles (voir chapitre 8).
- **Évaluation** : on mesure l'erreur sur des notes masquées (RMSE) ou la qualité du classement (précision@k), puis on valide par **test A/B** sur de vrais utilisateurs.

Ces systèmes s'exposent comme les autres modèles : par exemple `GET /api/v1/recommandations?utilisateurId=42&limite=5`, avec une réponse de repli (produits populaires) en cas d'indisponibilité.

## 10. Intégrer un modèle dans une API backend

Dans ce cours, un modèle ML est une **ressource de calcul** exposée par une API, comme les services vus aux chapitres précédents. Pour *MaBoutique*, le système de commandes appellerait par exemple `POST /api/v1/fraude/scores` avant de valider un paiement, et suspendrait la commande si le score de risque dépasse un seuil.

![Architecture d'intégration d'un modèle ML derrière une API](/420-514/images/ai/ml/integration_api_ml.png)

### Étapes

1. Entraîner le modèle hors ligne (notebook ou script).
2. **Sérialiser** le pipeline complet (préparation + modèle).
3. Charger le modèle **une seule fois** au démarrage du service.
4. Exposer un endpoint qui **valide** l'entrée, appelle `predict()` et retourne le résultat.

```python
import joblib
joblib.dump(pipeline, "modele_prix_v1.joblib")
```

### Service Python avec FastAPI

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field
import joblib
import pandas as pd

app = FastAPI()
modele = joblib.load("modele_prix_v1.joblib")

class Maison(BaseModel):
    superficie: float = Field(gt=0)
    chambres: int = Field(ge=0)
    age: int = Field(ge=0)
    quartier: str
    type: str

@app.post("/api/v1/predictions")
def predire(maison: Maison):
    donnees = pd.DataFrame([maison.model_dump()])
    prix = float(modele.predict(donnees)[0])
    return {"prix_estime": round(prix, 2), "version_modele": "v1"}
```

### Appeler ce service depuis NestJS

```ts
@Injectable()
export class PredictionService {
  constructor(private readonly http: HttpService) {}

  async estimerPrix(maison: MaisonDto) {
    const { data } = await firstValueFrom(
      this.http.post(`${process.env.ML_URL}/api/v1/predictions`, maison, {
        timeout: 3000,
      }),
    );
    return data;
  }
}
```

### Bonnes pratiques

- **Versionner** le modèle et l'inclure dans la réponse (voir chapitre sur le versionnement d'API).
- **Valider** toutes les entrées (chapitre sécurité) ; ne jamais charger un fichier `joblib` / `pickle` provenant d'une source non fiable, car il peut exécuter du code arbitraire.
- **Journaliser** les prédictions et leurs entrées (en respectant la vie privée, chapitre 8).
- **Surveiller la dérive** (*data drift*) : les données réelles s'éloignent des données d'entraînement et les performances se dégradent.
- Prévoir un **plan de repli** si le service ML est indisponible (timeout, valeur par défaut).

## 11. Limites, éthique et responsabilité

- **Biais** : un modèle reproduit les biais présents dans les données (voir *Défis et questions éthiques*).
- **Explicabilité** : privilégier des modèles simples quand la décision a un impact important ; utiliser SHAP ou LIME pour expliquer les autres.
- **Vie privée** : minimiser les données personnelles, anonymiser, respecter la Loi 25 et le RGPD.
- **Corrélation ≠ causalité** : un modèle prédit des associations, pas des causes.
- **Généralisation** : un modèle n'est valide que pour des données semblables à celles de son entraînement.
- **Pas de magie** : un modèle ne remplace pas la réflexion humaine. Des personnes définissent le problème, préparent les données, choisissent la métrique et assument les décisions.

## Vérifiez votre compréhension

Répondez d'abord de mémoire, puis ouvrez la réponse.

**1.** Quelle phrase décrit le mieux la différence entre la programmation classique et l'apprentissage automatique ?

- A. Le ML n'utilise pas de données.
- B. En ML, les règles sont apprises à partir des données ; en programmation classique, elles sont écrites par le développeur.
- C. Le ML fonctionne sans aucune intervention humaine.
- D. Le ML ne sert qu'à reconnaître des images.

{{% expand "Voir la réponse" %}}
**B.** Le ML apprend les règles à partir d'exemples. Il demande quand même du travail humain (définir le problème, préparer les données, évaluer), et il ne se limite pas aux images.
{{% /expand %}}

**2.** Quelle relation est correcte ?

- A. L'IA est un sous-ensemble de l'apprentissage profond.
- B. L'apprentissage profond est un sous-ensemble du ML, lui-même un sous-ensemble de l'IA.
- C. Le ML et l'IA sont deux domaines distincts.
- D. L'apprentissage profond n'utilise pas de réseaux de neurones.

{{% expand "Voir la réponse" %}}
**B.** Les domaines sont emboîtés : IA ⊃ ML ⊃ apprentissage profond.
{{% /expand %}}

**3.** Une entreprise possède 100 000 courriels dont 300 seulement sont étiquetés « pourriel » ou « légitime ». Quel paradigme est le plus adapté ?

- A. Supervisé pur, sur les 300 courriels.
- B. Semi-supervisé.
- C. Par renforcement.
- D. Aucun : le ML est impossible.

{{% expand "Voir la réponse" %}}
**B.** Peu d'étiquettes et beaucoup de données brutes : c'est le cas typique du semi-supervisé. Un modèle supervisé entraîné sur 300 exemples seulement serait fragile.
{{% /expand %}}

**4.** Un modèle obtient 99 % d'exactitude à l'entraînement et 70 % sur le jeu de test. Quel est le problème le plus probable et quelle action tenter ?

{{% expand "Voir la réponse" %}}
Un **surapprentissage** : le modèle a mémorisé les données d'entraînement. On peut simplifier le modèle (par exemple limiter la profondeur d'un arbre), le régulariser, obtenir plus de données fiables ou utiliser la validation croisée.
{{% /expand %}}

**5.** Seulement 1 % des transactions sont frauduleuses. Un modèle qui répond toujours « légitime » obtient 99 % d'exactitude. Que regardez-vous à la place ?

{{% expand "Voir la réponse" %}}
La **matrice de confusion**, le **rappel** (quelle part des fraudes est détectée), la **précision** (quelle part des alertes est justifiée) et le score $F_1$. L'exactitude est trompeuse quand les classes sont déséquilibrées.
{{% /expand %}}

**6.** Pourquoi faut-il ajuster un `StandardScaler` uniquement sur le jeu d'entraînement ?

{{% expand "Voir la réponse" %}}
Si on l'ajuste sur tout le jeu, la moyenne et l'écart type du jeu de test influencent la préparation : c'est une **fuite de données**, et les scores deviennent trop optimistes. Un `Pipeline` garantit que chaque transformation est apprise sur l'entraînement seulement.
{{% /expand %}}

**7.** Quelle est la différence principale entre une forêt aléatoire et un gradient boosting ?

{{% expand "Voir la réponse" %}}
La forêt aléatoire entraîne de nombreux arbres **en parallèle** sur des échantillons différents et fait leur moyenne (réduit la variance). Le gradient boosting entraîne les arbres **en séquence**, chacun corrigeant les erreurs des précédents (réduit le biais).
{{% /expand %}}

**8.** Un nouveau client n'a encore rien acheté. Pourquoi le filtrage collaboratif est-il en difficulté, et que proposez-vous ?

{{% expand "Voir la réponse" %}}
C'est le problème du **démarrage à froid** : sans historique, on ne peut pas trouver d'utilisateurs semblables. On peut recommander les produits populaires, poser quelques questions à l'inscription ou utiliser une approche basée sur le contenu dès les premiers clics.
{{% /expand %}}

## Récapitulatif

| Concept | À retenir |
| --- | --- |
| ML | Apprendre des règles à partir de données ; sous-ensemble de l'IA, dont l'apprentissage profond est lui-même un sous-ensemble. |
| Supervisé | Données étiquetées : régression (nombre) ou classification (catégorie). |
| Non supervisé | Pas d'étiquettes : regroupement, réduction de dimension. |
| Semi-supervisé | Peu d'étiquettes + beaucoup de données brutes. |
| Par renforcement | Agent, environnement, récompense : on apprend par essai et erreur. |
| Flux de travail | Problème, données, EDA, variables, séparation, entraînement, évaluation, déploiement. |
| Évaluation | Toujours sur des données non vues ; choisir la métrique selon le problème. |
| Surapprentissage | Bon en entraînement, mauvais en test : simplifier, régulariser, obtenir des données plus nombreuses et plus fiables. |
| Données | Plus de données aident, mais des données fiables aident davantage. |
| Méthodes d'ensemble | Bagging (arbres en parallèle) et boosting (arbres en séquence). |
| Chaîne de traitement (*pipeline*) | Évite la fuite de données et facilite le déploiement. |
| Recommandation | Contenu, filtrage collaboratif ou hybride ; attention au démarrage à froid. |
| Déploiement | Modèle sérialisé, exposé par une API validée, versionnée et surveillée. |

## Exercices

1. Charger le jeu de données *Bike Sharing* du chapitre 10 et prédire le nombre de locations avec une régression linéaire, puis une forêt aléatoire. Comparer MAE et R².
2. Sur un jeu de classification (ex. `load_breast_cancer` de scikit-learn), comparer régression logistique, arbre de décision, forêt aléatoire et gradient boosting avec une validation croisée à 5 plis. Afficher la matrice de confusion du meilleur.
3. Provoquer du surapprentissage avec un arbre de décision sans limite de profondeur, puis tracer l'erreur d'entraînement et de test en fonction de `max_depth`.
4. Segmenter des clients avec `KMeans` et choisir `k` avec la méthode du coude ou le score de silhouette.
5. Avec `LabelSpreading`, ne conserver que 5 % des étiquettes d'un jeu de classification et comparer le résultat à un modèle supervisé entraîné sur ces seules étiquettes.
6. Tracer la courbe d'apprentissage (`learning_curve`) d'une forêt aléatoire sur un jeu de votre choix et dire si collecter plus de données est utile.
7. Reprendre l'exemple de recommandation : prédire la note de David pour le film A, puis expliquer le résultat. Que se passe-t-il pour un nouvel utilisateur sans aucune note ?
8. Sérialiser une chaîne de traitement (*pipeline*) et l'exposer avec FastAPI, puis écrire un endpoint NestJS qui l'appelle avec validation des entrées.

## Ressources

[Documentation scikit-learn](https://scikit-learn.org/stable/user_guide.html)

[Choisir un algorithme (carte scikit-learn)](https://scikit-learn.org/stable/machine_learning_map.html)

[Google : Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)

[FastAPI](https://fastapi.tiangolo.com/)

[scikit-learn : apprentissage semi-supervisé](https://scikit-learn.org/stable/modules/semi_supervised.html)

[scikit-learn : méthodes d'ensemble](https://scikit-learn.org/stable/modules/ensemble.html)

[scikit-learn : courbes d'apprentissage](https://scikit-learn.org/stable/modules/learning_curve.html)

[Google : Recommendation Systems (cours)](https://developers.google.com/machine-learning/recommendation)

[Interpretable Machine Learning (C. Molnar)](https://christophm.github.io/interpretable-ml-book/)
