+++
title = "📗 Introduction à Power BI"
date = 2026-11-30T12:00:00-05:00
draft = false
weight = 131
description = "Découvrir Power BI comme outil de Business Intelligence dans le cours Collecte et interprétation des données."
+++

## 1. Pourquoi utiliser un outil d'intelligence d'affaire ?

Une organisation accumule quotidiennement des données : ventes, commandes, activités d'un site Web, inventaires ou événements applicatifs. **Avoir des données ne signifie pas encore disposer d'informations utiles.**

La **Business Intelligence** (*informatique décisionnelle*) regroupe les démarches et les outils qui permettent d'exploiter les données pour **suivre des indicateurs, analyser des situations et éclairer les décisions**.

### Mise en situation

Une entreprise vend du matériel informatique. Elle possède un fichier contenant des milliers de transactions et souhaite savoir :

- Quel est le chiffre d'affaires total ?
- Quels produits et catégories génèrent le plus de revenus ?
- Comment les ventes évoluent-elles d'un mois à l'autre ?
- Quels magasins présentent les meilleures performances ?

Un rapport BI permet de répondre à ces questions avec des indicateurs, des graphiques et des filtres interactifs.

> **À retenir :** un outil de BI ne prend pas la décision à notre place. Il facilite l'exploration, la communication et l'interprétation des résultats.

## 2. Qu'est-ce que Power BI ?

**Microsoft Power BI** est une plateforme de Business Intelligence et d'analyse de données. Elle sert à connecter des sources, transformer les données, définir un modèle, calculer des mesures et créer des rapports interactifs.

| Composant | Rôle principal |
|---|---|
| **Power BI Desktop** | Application Windows de création de modèles et de rapports. |
| **Power Query** | Importation, nettoyage et transformation des données. |
| **Modèle sémantique** | Tables, relations et mesures utilisées par le rapport. |
| **DAX** (*Data Analysis Expressions*) | Langage de calcul des mesures et de certaines colonnes calculées. |
| **Rapport Power BI** | Pages de visualisations qui permettent d'explorer les données. |
| **Power BI Service** | Service en ligne de publication, consultation et partage, selon les licences disponibles. |

Pour notre initiation, nous utiliserons principalement **Power BI Desktop**. La publication en ligne n'est pas nécessaire.

## 3. La place de Power BI dans le cours

Les étapes étudiées dans le cours *Collecte et interprétation des données* se retrouvent dans une chaîne de traitement cohérente :

**Collecte → Préparation → Analyse → Visualisation → Interprétation → Décision**

| Étape | Outils / notions déjà abordés ou mobilisés | Apport de Power BI |
|---|---|---|
| **Collecter** | API REST, fichiers CSV, MongoDB | Se connecter à des fichiers et à différentes sources de données. |
| **Préparer** | Python, pandas, nettoyage | Transformer et vérifier les données avec Power Query. |
| **Analyser** | Statistiques descriptives, regroupements, mesures | Calculer des agrégations et des indicateurs (DAX). |
| **Visualiser** | Matplotlib, graphiques Python | Construire des graphiques reliés par des filtres. |
| **Interpréter** | Constat, comparaison, explication, recommandation | Présenter des résultats lisibles pour répondre à une question métier. |

### Python, MongoDB et Power BI : concurrents ou complémentaires ?

Ils sont **complémentaires** :

- **MongoDB** peut stocker les données collectées ;
- **Python / pandas** permet d'automatiser des collectes, de nettoyer des données et d'effectuer des analyses personnalisées ;
- **Power BI** simplifie la construction de rapports interactifs et l'exploration des résultats.

**Exemple de chaîne possible :** une API fournit des données JSON → Python prépare un fichier CSV → Power BI importe ce fichier → un rapport présente les indicateurs → l'équipe interprète les résultats.

## 4. Du jeu de données au rapport

Une démarche simple avec Power BI Desktop :

1. **Importer** un fichier Excel ou CSV avec **Accueil → Obtenir les données**.
2. **Vérifier** les colonnes, les types de données et les valeurs manquantes.
3. **Transformer**, au besoin, les données dans **Power Query**.
4. **Charger** les données dans le modèle Power BI.
5. **Créer** les visualisations adaptées aux questions posées.
6. **Explorer** le rapport à l'aide de segments (*slicers*) et de filtres.
7. **Interpréter** les résultats et formuler un constat justifié.

### Le choix du graphique dépend de la question

| Question | Visualisation appropriée |
|---|---|
| Quel est le chiffre d'affaires total ? | **Carte** présentant un KPI. |
| Quelle catégorie vend le plus ? | **Graphique en barres**. |
| Comment évoluent les ventes mensuelles ? | **Graphique en courbes**. |
| Comment les résultats changent-ils par magasin ? | **Segment** pour filtrer le rapport. |

### Qu'est-ce qu'un KPI ?

Un **KPI** (*Key Performance Indicator*) est un indicateur clé de performance qui permet de suivre un résultat important : chiffre d'affaires, nombre de ventes, taux de marge ou taux de conversion. Un KPI est particulièrement utile lorsqu'on le compare à une période antérieure ou à une cible.

## 5. Visualiser n'est pas interpréter

Supposons qu'un graphique indique une baisse des ventes pendant trois mois.

- **Observation :** « Les ventes diminuent pendant trois mois consécutifs. »
- **Hypothèses :** saisonnalité, rupture de stock, diminution de la demande, changement de prix.
- **Vérification :** consulter d'autres données pour distinguer les hypothèses.
- **Recommandation :** proposer une action **uniquement si les données la justifient**.

> Un graphique montre **ce qui est observé** ; l'interprétation cherche à expliquer **ce que cela signifie**, sans confondre corrélation et causalité.

## 6. Mini-laboratoire — Premier rapport Power BI

**Durée : 15 à 20 minutes**  
**Préparation :** Power BI Desktop installé et fichier CSV/Excel contenant au minimum les champs `Date`, `Categorie`, `Magasin`, `Quantite` et `MontantVente`.

### Mandat

La direction d'une entreprise de matériel informatique souhaite obtenir un aperçu rapide de ses ventes.

### Consignes

1. Ouvrir **Power BI Desktop**.
2. Utiliser **Accueil → Obtenir les données** pour importer le fichier de ventes.
3. Vérifier que `Date` est de type date et que `MontantVente` est numérique.
4. Créer une **carte** affichant la somme de `MontantVente`.
5. Créer un **graphique en barres** des ventes par `Categorie`.
6. Créer un **graphique en courbes** des ventes selon le mois (si les données couvrent plusieurs mois).
7. Ajouter un **segment** qui filtre les visualisations par `Magasin`.
8. Tester le filtre et vérifier que les montants affichés changent de manière cohérente.

**Conseil :** pour la carte et les graphiques, vérifier que Power BI applique bien l'agrégation **Somme** au montant des ventes.

### Livrable

Un fichier `.pbix` comportant **une page de rapport**, **au moins trois visualisations** et **un segment**.

### Questions d'interprétation

- Quelle catégorie génère le plus de revenus ?
- Les ventes augmentent-elles, diminuent-elles ou varient-elles selon les mois ?
- Quel magasin contribue le plus au chiffre d'affaires ?
- Quels constats peut-on affirmer avec les données ? Quelles explications resteraient à vérifier ?

## 7. Vérification des acquis

**Question 1.** Quel est le rôle principal d'un outil BI ?

- A. Remplacer les bases de données.
- B. Analyser et communiquer des informations à partir de données.
- C. Programmer des API REST.
- D. Entraîner exclusivement des modèles de Machine Learning.

**Question 2.** À quoi sert principalement Power Query ?

- A. Créer des pages Web.
- B. Nettoyer, combiner et transformer les données.
- C. Héberger MongoDB.
- D. Déployer une API.

**Question 3.** Quel graphique choisir pour comparer les ventes de quatre catégories ? Justifier.

**Question 4.** Quelle différence fait-on entre **observation**, **interprétation** et **recommandation** ?

<details>
<summary>Afficher les réponses et éléments de correction</summary>

1. **B** — la BI aide à exploiter et communiquer des données pour soutenir la décision.
2. **B** — Power Query sert à préparer et transformer les données.
3. **Graphique en barres** — il facilite la comparaison des catégories.
4. **Observation** : résultat directement visible dans les données ; **interprétation** : sens donné à ce résultat, avec prudence ; **recommandation** : action proposée à partir de résultats vérifiés.

</details>

## Synthèse

**Power BI ne remplace pas les compétences de collecte et d'analyse : il les prolonge.** On part de données collectées, on les prépare, on construit des visualisations et on les interprète pour produire des informations exploitables.

Dans ce cours, l'objectif est de **passer du graphique au constat argumenté**, et non simplement de multiplier les visualisations.

## Pour aller plus loin

- [Découvrir Power BI Desktop — Microsoft Learn](https://learn.microsoft.com/fr-fr/power-bi/fundamentals/desktop-getting-started)
- [Introduction à Power Query — Microsoft Learn](https://learn.microsoft.com/fr-fr/power-bi/transform-model/desktop-query-overview)
- [Exemples de jeux de données Power BI — Microsoft Learn](https://learn.microsoft.com/fr-fr/power-bi/create-reports/sample-datasets)
