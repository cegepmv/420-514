+++
date = '2026-11-22T11:00:00-05:00'
draft = false
title = '🧪 Laboratoire : apprentissage automatique (Bike Sharing)'
weight = 123
+++

## Contexte

Dans le laboratoire d'EDA du chapitre 10, vous avez **décrit** les locations de vélos du système **Capital Bikeshare** (Washington, D.C.). Cette fois, le gestionnaire du service vous demande d'aller plus loin :

> **Peut-on prédire la demande horaire de vélos à partir de l'heure, du calendrier et de la météo ? Et peut-on exposer cette prédiction dans une API ?**

Vous jouez le rôle d'un développeur backend qui doit livrer un **service de prédiction** fiable, pas seulement un modèle qui « marche dans le carnet ».

> Ce laboratoire prolonge le cours [Apprentissage automatique](../ml_apprentissage_automatique/). Relisez-le avant de commencer, en particulier les sections sur l'évaluation et le surapprentissage.

## Objectifs

À la fin du laboratoire, vous serez capable de :

- formuler un problème de ML (cible, variables d'entrée, métrique) ;
- repérer et éviter une **fuite de données** (*data leakage*) ;
- construire une **chaîne de traitement** (*pipeline*) scikit-learn (imputation, mise à l'échelle, encodage, modèle) ;
- comparer un modèle à une **référence naïve** (*baseline*) ;
- entraîner et comparer une régression linéaire et une forêt aléatoire ;
- évaluer avec un découpage **aléatoire** puis **temporel**, et expliquer l'écart ;
- diagnostiquer un surapprentissage avec une courbe de complexité ;
- résoudre un problème de **classification** et interpréter une matrice de confusion ;
- segmenter des observations avec k-means (défi facultatif) ;
- sérialiser la chaîne de traitement et l'exposer dans une **API validée et versionnée** ;
- **interpréter** vos résultats et en nommer les limites.

## Jeu de données

Le même fichier que le laboratoire d'EDA : `hour.csv` (UCI Machine Learning Repository, Fanaee-T, H. (2013), DOI : 10.24432/C5W894). Une ligne = une heure, de janvier 2011 à décembre 2012 (17 379 lignes).

| Variable | Description | Rôle dans ce laboratoire |
|---|---|---|
| `instant` | Numéro de ligne | **À exclure** (identifiant) |
| `dteday` | Date | **À exclure** (on utilise `yr`, `mnth`, `weekday`) |
| `season` | Saison (1 à 4) | Catégorielle |
| `yr` | Année (0 = 2011, 1 = 2012) | Servira au découpage temporel |
| `mnth` | Mois (1 à 12) | Catégorielle |
| `hr` | Heure (0 à 23) | Variable clé (numérique au départ, voir partie 5) |
| `holiday` | Jour férié (0/1) | Binaire |
| `weekday` | Jour de la semaine (0 à 6) | Catégorielle |
| `workingday` | Jour ouvrable (0/1) | Binaire |
| `weathersit` | Météo (1 à 4) | Catégorielle |
| `temp`, `atemp` | Température et température ressentie (normalisées) | Numérique |
| `hum` | Humidité (normalisée) | Numérique |
| `windspeed` | Vent (normalisé) | Numérique |
| `casual` | Utilisateurs occasionnels | **À exclure** (voir ci-dessous) |
| `registered` | Utilisateurs enregistrés | **À exclure** (voir ci-dessous) |
| `cnt` | **Total des locations** | **Cible** |

> **Piège : fuite de données.** On a `cnt = casual + registered`. Utiliser `casual` ou `registered` comme variable d'entrée donnerait la réponse au modèle : les scores seraient excellents, mais le modèle serait inutilisable en production, car ces valeurs ne sont pas connues *avant* l'heure à prédire. De même, `atemp` est presque identique à `temp` : garder les deux n'apporte rien.

Ne modifiez jamais le fichier d'origine.

## Préparation de l'environnement

Créez un dossier de travail et un environnement virtuel :

```bash
mkdir lab-ml-velos && cd lab-ml-velos
python -m venv .venv
# Windows : .venv\Scripts\activate    |    macOS / Linux : source .venv/bin/activate
pip install numpy pandas matplotlib scikit-learn joblib fastapi "uvicorn[standard]" pydantic httpx jupyter
pip freeze > requirements.txt
```

Structure recommandée :

```
lab-ml-velos/
├── data/raw/bike_sharing/hour.csv
├── lab_ml_bike_sharing.ipynb
├── modeles/
│   └── modele_velos_v1.joblib
├── service_ml/
│   └── main.py
└── requirements.txt
```

## Comment travailler

1. Travaillez dans **un seul carnet** (`lab_ml_bike_sharing.ipynb`) : une section Markdown par partie, suivie du code.
2. Fixez `random_state=42` partout pour que vos résultats soient reproductibles.
3. Après chaque résultat, écrivez **une phrase d'interprétation** appuyée sur un chiffre ou un graphique.
4. Avant de terminer, redémarrez le noyau et exécutez tout le carnet de haut en bas pour vérifier qu'il fonctionne.

> Un score sans comparaison n'a aucun sens. « R² = 0,6 » est-il bon ? Cela dépend de la référence naïve, de la métrique et du découpage.

## Travail demandé

### Partie 1 : cadrage et préparation

**1.1** Chargez `hour.csv` dans `df`. Vérifiez la forme, les types, les valeurs manquantes et les doublons.

**1.2** Répondez par écrit :

1. Quelle est la **cible** ? Est-ce un problème de régression ou de classification ?
2. Quelles colonnes excluez-vous, et pourquoi (au moins deux justifications distinctes) ?
3. Quelle métrique principale choisissez-vous (MAE, RMSE, R²) ? Justifiez en une phrase, en pensant à ce que le gestionnaire comprend (« en moyenne, on se trompe de X vélos par heure »).

**1.3** Définissez vos groupes de variables :

```python
cible = "cnt"
num = ["temp", "hum", "windspeed", "hr"]
cat = ["season", "weathersit", "weekday", "mnth"]
binaires = ["holiday", "workingday"]

X = df[num + cat + binaires]
y = df[cible]
```

> Les variables `season`, `weathersit`, `weekday` et `mnth` sont des **codes**, pas des quantités : la saison 4 n'est pas « 4 fois » la saison 1. On les traite comme **catégorielles** (encodage one-hot). Pour l'heure `hr`, on part volontairement d'un traitement **numérique** : vous mesurerez en partie 5 si ce choix est judicieux.

**1.4** Construisez le préprocesseur :

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

preparation = ColumnTransformer(
    [
        ("num", StandardScaler(), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
    ],
    remainder="passthrough",  # les binaires passent tels quels
)
```

### Partie 2 : référence naïve et régression linéaire

**2.1** Séparez les données en entraînement (80 %) et test (20 %), avec un découpage **aléatoire** :

```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
```

**2.2** Définissez une fonction d'évaluation réutilisable :

```python
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def evaluer(nom, y_vrai, y_pred):
    return {
        "modele": nom,
        "MAE": mean_absolute_error(y_vrai, y_pred),
        "RMSE": float(np.sqrt(mean_squared_error(y_vrai, y_pred))),
        "R2": r2_score(y_vrai, y_pred),
    }
```

**2.3** Entraînez une **référence naïve** (`DummyRegressor`, qui prédit toujours la moyenne), puis une `LinearRegression` dans un `Pipeline` avec `preparation`. Complétez :

```python
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline

# À compléter : entraîner `baseline` et `lineaire`, puis remplir `resultats`
resultats = []
```

**2.4** Affichez les résultats dans un `DataFrame` et répondez :

1. De combien le modèle linéaire améliore-t-il la référence naïve (en vélos d'erreur moyenne) ?
2. Le R² est-il satisfaisant ? Que dit-il sur la qualité des prédictions ?
3. **Hypothèse à tester** : la relation entre l'heure et la demande est-elle une droite ? Tracez la demande moyenne par heure (`df.groupby("hr")["cnt"].mean().plot()`) et expliquez pourquoi un modèle linéaire a du mal à la capturer.

> Repère : la référence naïve se trompe d'environ 180 vélos (RMSE). Un modèle linéaire dont le RMSE est très proche de la référence n'apprend presque rien.

### Partie 3 : forêt aléatoire et comparaison

**3.1** Entraînez un `RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)` dans un pipeline avec la même préparation. Ajoutez ses résultats au tableau.

**3.2** Répondez :

1. Quel modèle est le meilleur ? De combien (en MAE) ?
2. Pourquoi une forêt aléatoire gère-t-elle mieux la relation heure/demande ?
3. Le résultat de la forêt vous paraît-il **trop beau** ? Quel soupçon cela devrait-il éveiller ? (La partie 4 vous permet de le vérifier.)

**3.3** Affichez un graphique **valeurs réelles vs valeurs prédites** pour la forêt, avec la diagonale idéale :

```python
import matplotlib.pyplot as plt

plt.figure(figsize=(6, 6))
plt.scatter(y_test, y_pred_rf, s=5, alpha=0.3)
plt.plot([0, y.max()], [0, y.max()], "r--", label="Prédiction parfaite")
plt.xlabel("Réel")
plt.ylabel("Prédit")
plt.legend()
plt.show()
```

Décrivez en deux phrases où le modèle se trompe le plus (faibles ou fortes demandes ?).

### Partie 4 : un découpage plus honnête, le découpage temporel

Un découpage aléatoire place des heures **voisines** dans l'entraînement et dans le test : le modèle a déjà « vu » l'heure précédente et l'heure suivante. En production, on prédit au contraire l'**avenir** à partir du **passé**.

```mermaid
flowchart LR
    subgraph Aléatoire
        direction LR
        a1[Heures de 2011 et 2012 mélangées] --> a2[80 % entraînement]
        a1 --> a3[20 % test]
    end
    subgraph Temporel
        direction LR
        b1[2011] --> b2[Entraînement]
        b3[2012] --> b4[Test]
    end
```

**4.1** Créez un découpage temporel : entraînement sur 2011 (`yr == 0`), test sur 2012 (`yr == 1`). La variable `yr` ne doit alors **plus** être une variable d'entrée (elle est constante dans chaque ensemble).

```python
masque_2011 = df["yr"] == 0
X_t = df[num + cat + binaires]          # sans `yr`
X_train_t, X_test_t = X_t[masque_2011], X_t[~masque_2011]
y_train_t, y_test_t = y[masque_2011], y[~masque_2011]
```

**4.2** Réentraînez la référence naïve, la régression linéaire et la forêt aléatoire avec ce découpage. Complétez un tableau comparatif :

| Modèle | MAE (aléatoire) | MAE (temporel) | R² (aléatoire) | R² (temporel) |
|---|---|---|---|---|
| Référence naïve | | | | |
| Régression linéaire | | | | |
| Forêt aléatoire | | | | |

**4.3** Répondez :

1. Quel découpage donne les meilleurs scores ? Pourquoi ?
2. Lequel reflète le mieux la performance réelle du service ? Justifiez.
3. Le service s'est développé entre 2011 et 2012. Quel impact cela a-t-il sur un modèle entraîné uniquement sur 2011 ? Comment le corriger en production ?

**4.4** Comparez deux validations croisées de la forêt, en R² :

```python
from sklearn.model_selection import KFold, TimeSeriesSplit, cross_val_score

aleatoire = cross_val_score(
    pipeline_rf, X, y, cv=KFold(5, shuffle=True, random_state=42), scoring="r2"
)
temporel = cross_val_score(pipeline_rf, X, y, cv=TimeSeriesSplit(5), scoring="r2")
```

Que remarquez-vous sur la **dispersion** des scores temporels ? Que cela indique-t-il sur la stabilité du modèle ?

> Pour la suite, utilisez le **découpage temporel**, sauf indication contraire. Gardez le meilleur encodage de `hr` trouvé en partie 5.

### Partie 5 : amélioration et explication

**5.1 Amélioration.** Dans les parties précédentes, `hr` est traitée comme une variable **numérique**. Déplacez-la dans `cat` (encodage one-hot) et recommencez l'évaluation temporelle pour la régression linéaire et pour la forêt. Résumez en deux phrases l'effet sur chaque modèle et expliquez pourquoi il diffère d'un modèle à l'autre.

**5.2 Importance des variables.** Calculez l'importance par permutation de la forêt sur le jeu de test et affichez les variables les plus importantes sous forme de graphique à barres horizontales :

```python
from sklearn.inspection import permutation_importance
import pandas as pd

resultat = permutation_importance(
    pipeline_rf, X_test_t, y_test_t, n_repeats=5, random_state=42, n_jobs=-1
)
importance = pd.Series(resultat.importances_mean, index=X_test_t.columns)
importance.sort_values().plot.barh()
```

> L'importance par permutation mesure la **baisse de performance** quand on mélange une variable : plus la baisse est grande, plus le modèle en dépend. Elle porte sur les colonnes d'origine, pas sur les colonnes encodées.

**5.3** Répondez :

1. Quelles sont les trois variables les plus importantes ? Est-ce cohérent avec vos observations du laboratoire d'EDA ?
2. Une variable importante est-elle une **cause** de la demande ? Donnez un exemple où ce raisonnement serait faux.
3. Pourquoi la météo semble-t-elle moins déterminante que l'heure ?

### Partie 6 : surapprentissage

**6.1** Entraînez des arbres de décision de profondeur croissante et mesurez le R² sur l'entraînement **et** sur le test (découpage temporel) :

```python
from sklearn.tree import DecisionTreeRegressor

profondeurs = [1, 2, 3, 5, 8, 12, 20, None]
scores = []
for p in profondeurs:
    arbre = Pipeline([
        ("prep", preparation),
        ("modele", DecisionTreeRegressor(max_depth=p, random_state=42)),
    ])
    # À compléter : entraîner, puis ajouter (p, r2_train, r2_test) à `scores`
```

**6.2** Tracez les deux courbes (R² entraînement et R² test en fonction de la profondeur) et répondez :

1. À partir de quelle profondeur voit-on un écart marqué entre entraînement et test ?
2. Quelle profondeur retenez-vous ? Justifiez.
3. Nommez deux moyens, autres que limiter la profondeur, de réduire le surapprentissage.

### Partie 7 : classification, détecter les heures de forte demande

Le gestionnaire veut un **signal d'alerte** : l'heure à venir sera-t-elle une heure de **forte demande** (pour envoyer des camions rééquilibrer les stations) ?

**7.1** Créez une cible binaire `forte_demande` : 1 si `cnt` est dans le quart supérieur (75ᵉ centile) **calculé sur l'ensemble d'entraînement uniquement**, 0 sinon.

```python
seuil = y_train_t.quantile(0.75)
c_train = (y_train_t >= seuil).astype(int)
c_test = (y_test_t >= seuil).astype(int)
```

> Pourquoi calculer le seuil sur l'entraînement seulement ? Parce que le test simule l'avenir : utiliser ses valeurs pour fixer le seuil serait une forme de fuite de données.

**7.2** Entraînez trois modèles dans un pipeline : `DummyClassifier(strategy="most_frequent")`, `LogisticRegression(max_iter=1000)` et `RandomForestClassifier(n_estimators=200, random_state=42)`.

**7.3** Pour chacun, affichez `classification_report` et la matrice de confusion (`ConfusionMatrixDisplay.from_estimator`).

**7.4** Répondez :

1. Quelle est l'**exactitude** de la référence naïve ? Pourquoi est-elle trompeuse ? (Quelle proportion d'heures est en forte demande ?)
2. Pour le service, qu'est-ce qui coûte le plus cher : un **faux négatif** (heure de forte demande non détectée) ou un **faux positif** (alerte inutile) ? Quelle métrique privilégier (précision ou rappel) ?
3. Avec `predict_proba`, faites varier le seuil de décision (0,3 / 0,5 / 0,7) pour la forêt. Comment évoluent précision et rappel ? Quel seuil recommandez-vous ?

```python
proba = modele_clf.predict_proba(X_test_t)[:, 1]
for s in (0.3, 0.5, 0.7):
    pred = (proba >= s).astype(int)
    # À compléter : afficher précision et rappel pour chaque seuil
```

### Partie 8 : mise en service dans une API

**8.1 Sérialisation.** Entraînez le **meilleur modèle de régression** (pipeline complet) sur **toutes les données**, puis sauvegardez-le :

```python
import joblib

modele_final = pipeline_rf.fit(X_t, y)   # X_t : toutes les lignes, sans `yr`
joblib.dump(modele_final, "modeles/modele_velos_v1.joblib")
```

> Évaluez toujours sur un test **avant** de réentraîner sur toutes les données. Le modèle final est celui que vous avez validé, réentraîné avec davantage de données.

**8.2 Service FastAPI.** Dans `service_ml/main.py`, complétez le squelette :

```python
from contextlib import asynccontextmanager
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

VERSION_MODELE = "v1"
modeles = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    modeles["velos"] = joblib.load("modeles/modele_velos_v1.joblib")
    yield
    modeles.clear()

app = FastAPI(title="API de prédiction de la demande de vélos", lifespan=lifespan)

class DemandeEntree(BaseModel):
    hr: int = Field(ge=0, le=23)
    mnth: int = Field(ge=1, le=12)
    weekday: int = Field(ge=0, le=6)
    season: int = Field(ge=1, le=4)
    weathersit: int = Field(ge=1, le=4)
    holiday: Literal[0, 1]
    workingday: Literal[0, 1]
    temp: float = Field(ge=0, le=1)
    hum: float = Field(ge=0, le=1)
    windspeed: float = Field(ge=0, le=1)

class PredictionSortie(BaseModel):
    velos_estimes: int
    version_modele: str

@app.post("/api/v1/predictions", response_model=PredictionSortie)
def predire(entree: DemandeEntree):
    # À compléter : construire un DataFrame d'une ligne, appeler predict(),
    # arrondir à un entier >= 0 et retourner le résultat avec la version
    ...

@app.get("/api/v1/sante")
def sante():
    return {"statut": "ok", "version_modele": VERSION_MODELE}
```

Lancez le service depuis le dossier du projet :

```bash
uvicorn service_ml.main:app --reload
```

**8.3 Tests manuels.** Ouvrez `http://127.0.0.1:8000/docs` (documentation Swagger générée automatiquement) et testez :

1. Une requête valide (un mardi matin à 8 h, c'est-à-dire `weekday = 2` et `hr = 8`, 15 °C, soit `temp` ≈ 0,4, jour ouvrable).
2. Une requête avec `hr = 27` : quel code HTTP obtenez-vous ?
3. Une requête avec un champ manquant.

Notez les requêtes testées et les réponses reçues dans votre carnet.

> **Sécurité** : ne chargez jamais un fichier `.joblib` ou `.pkl` provenant d'une source non fiable, car il peut exécuter du code arbitraire au chargement. Ici, vous chargez votre propre fichier.

### Partie 9 : synthèse

Rédigez, dans la dernière section du carnet, une synthèse de **10 à 15 lignes** destinée au gestionnaire :

1. Quel modèle recommandez-vous, avec quelle erreur typique (en vélos par heure) ?
2. Dans quelles situations le modèle risque-t-il de se tromper (nouvelle année, événement exceptionnel, tempête) ?
3. Comment surveilleriez-vous sa qualité une fois en production (**dérive** des données, comparaison périodique des prédictions et des valeurs réelles) ?
4. Quelles limites ou risques éthiques identifiez-vous (par exemple : décisions de répartition des vélos qui désavantageraient certains quartiers) ?

## Pour aller plus loin

Si vous avez terminé, choisissez **un** des défis :

- **Clustering** : appliquez `KMeans` sur `temp`, `hum`, `windspeed` et `hr` (standardisés). Testez `k` de 2 à 6, comparez l'inertie (méthode du coude) et le score de silhouette, puis interprétez les groupes obtenus. Les groupes correspondent-ils à des « types » de journées ?
- **Ajustement d'hyperparamètres** : utilisez `GridSearchCV` avec `TimeSeriesSplit` pour régler `n_estimators`, `max_depth` et `min_samples_leaf` de la forêt. Le gain justifie-t-il le temps de calcul ?
- **Intégration NestJS** : ajoutez un endpoint `POST /api/v1/velos/predictions` dans une API NestJS qui valide l'entrée (DTO), appelle le service FastAPI avec un délai d'attente (*timeout*) et renvoie une réponse de repli claire (HTTP 503) si le service ML est indisponible.
- **Prédire sans connaître la météo exacte** : remplacez les variables météo par la prévision (en ajoutant du bruit) et mesurez la perte de performance.

## Ce que vous devriez avoir à la fin

Ce laboratoire n'est **pas noté** : il sert à vous exercer. Voici les éléments à conserver, car ils pourront resservir pour vos projets.

| Élément | Description |
|---|---|
| `lab_ml_bike_sharing.ipynb` | Carnet complet, exécuté de haut en bas, avec vos interprétations |
| `modeles/modele_velos_v1.joblib` | Pipeline sérialisé |
| `service_ml/main.py` | Service FastAPI fonctionnel |
| `requirements.txt` | Dépendances du projet |

Si vous versionnez votre travail avec Git, ajoutez `hour.csv` et le dossier `.venv` à votre `.gitignore`.



## Erreurs fréquentes

| Erreur | Conséquence | Correction |
|---|---|---|
| Garder `casual` ou `registered` en entrée | Scores parfaits, modèle inutilisable | Les exclure (la cible est leur somme) |
| Ajuster le `StandardScaler` sur tout le jeu | Fuite de données | Tout mettre dans un `Pipeline` et appeler `fit` sur l'entraînement |
| Utiliser le test pour choisir des hyperparamètres | Score optimiste | Utiliser la validation croisée sur l'entraînement |
| Comparer des modèles avec des découpages différents | Comparaison invalide | Même découpage et même `random_state` |
| Se fier à l'exactitude sur classes déséquilibrées | Score trompeur | Regarder précision, rappel et matrice de confusion |
| Traiter `hr` ou `weathersit` comme des nombres | Le modèle suppose un ordre ou un écart linéaire | Encodage one-hot (ou modèle à base d'arbres) |
| Conclure à une cause à partir d'une importance | Raisonnement faux | Parler d'association, pas de causalité |
| Fournir à l'API des colonnes nommées autrement qu'à l'entraînement | Erreur ou prédiction fausse | Utiliser un `DataFrame` avec exactement les mêmes noms de colonnes |

## Aide-mémoire

```python
# Séparer, entraîner, prédire, évaluer
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
modele.fit(Xtr, ytr)
pred = modele.predict(Xte)

# Validation croisée (temporelle)
cross_val_score(modele, X, y, cv=TimeSeriesSplit(5), scoring="r2")

# Classification
classification_report(y_vrai, y_pred)
ConfusionMatrixDisplay.from_estimator(modele, Xte, yte)

# Sauvegarder / charger
joblib.dump(modele, "modeles/modele.joblib")
modele = joblib.load("modeles/modele.joblib")
```

## Ressources

[Cours : Apprentissage automatique](../ml_apprentissage_automatique/)

[Documentation scikit-learn : Pipeline et ColumnTransformer](https://scikit-learn.org/stable/modules/compose.html)

[Documentation scikit-learn : importance par permutation](https://scikit-learn.org/stable/modules/permutation_importance.html)

[Documentation scikit-learn : TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)

[FastAPI : validation avec Pydantic](https://fastapi.tiangolo.com/tutorial/body/)

[Bike Sharing Dataset (UCI)](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset)
