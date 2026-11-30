+++
title = "Intelligence d'affaire (BI)"
type = "chapter"
pre = "12. "
weight = 13
draft = false
+++


## 1. L'intelligence d'affaire (BI) 

La **Business Intelligence (BI)** regroupe les méthodes, processus et outils qui permettent de **transformer des données brutes en informations utiles à la prise de décision**.

La BI aide les organisations à :

- **Suivre** leurs activités à l'aide d'indicateurs clés de performance (*KPI*).
- **Analyser** les données pour repérer des tendances, des écarts et des anomalies.
- **Comprendre** les résultats en les reliant au contexte d'affaires.
- **Décider** des actions à entreprendre en s'appuyant sur des faits.

> **Exemple :** Une entreprise peut suivre son chiffre d'affaires, ses ventes par produit et la marge de chacun de ses magasins afin de mieux planifier ses stocks et ses promotions.

## 2. Du traitement des données à la décision

Le processus BI peut être résumé ainsi :

```mermaid
flowchart TD
    A["Sources de données\n(API, CSV, MongoDB, bases SQL)"] --> B["Collecte et préparation\n(extraction, nettoyage, transformation)"]
    B --> C["Données prêtes pour l'analyse"]
    C --> D["Analyse et visualisation\n(KPI, graphiques, rapports Power BI)"]
    D --> E["Interprétation et prise de décision"]
```

Dans le cours *Collecte et interprétation des données*, on a déjà utilisé des outils comme **Python**, **pandas** et **MongoDB** pour collecter, traiter ou explorer les données. Power BI vient compléter cette démarche en facilitant la **construction de rapports interactifs** et la communication des résultats.

## 3. Où se situent les données Gold ?

Dans une architecture de données dite **Medallion**, les données peuvent être organisées en trois niveaux :

| Niveau | Rôle | Exemple |
|---|---|---|
| **Bronze** | Conserver les données brutes provenant des sources. | Transactions importées depuis une API ou un fichier CSV. |
| **Silver** | Nettoyer, valider et structurer les données. | Dates uniformisées, doublons traités, valeurs corrigées selon des règles définies. |
| **Gold** | Préparer les données pour des usages d'analyse et de reporting. | Données de ventes organisées par produit, date et magasin, ou indicateurs déjà calculés. |

**Flux simplifié :**

![Processus BI : sources, Bronze, Silver, Gold, Power BI, décisions](/420-514/images/bi/processus_bi.png)
Schéma conceptuel simplifié : dans une architecture Medallion, les données évoluent de Bronze vers Silver puis Gold avant leur consommation analytique. Power BI peut également exploiter directement d'autres sources de données.

Les **données Gold** sont particulièrement adaptées à la BI, car elles ont été préparées selon des besoins d'analyse précis. Elles peuvent contenir des tables structurées pour le reporting, des regroupements ou des indicateurs d'affaires.

**Important :** les niveaux Bronze, Silver et Gold ne sont pas une obligation pour utiliser Power BI. On peut aussi importer directement un fichier Excel, un CSV ou des tables d'une base de données et effectuer certaines transformations dans **Power Query**.

### Exemple : analyse des ventes

Une entreprise collecte des milliers de transactions :

1. **Bronze :** les transactions originales sont conservées.
2. **Silver :** les données sont nettoyées, les dates et catégories uniformisées.
3. **Gold :** des données fiables sont préparées pour analyser le chiffre d'affaires par mois, les ventes par catégorie et la marge par magasin.
4. **Power BI :** un rapport interactif présente ces indicateurs aux responsables.
5. **Interprétation :** l'équipe identifie les variations et formule des recommandations.

## 4. Power BI : un outil de Business Intelligence

**Microsoft Power BI** est une plateforme qui permet notamment de :

- Se connecter à différentes sources de données.
- Préparer les données avec **Power Query**.
- Organiser les tables et leurs relations dans un **modèle sémantique**.
- Calculer des indicateurs avec **DAX**.
- Explorer et présenter les résultats dans des **rapports interactifs**.

**Power BI Desktop** est l'application Windows utilisée pour concevoir les rapports. **Power BI Service** permet de les publier et de les consulter en ligne, selon les autorisations et licences disponibles.

### Exemple de questions d'affaires

- Quel est le **chiffre d'affaires total** ?
- Comment évoluent les ventes **par mois** ?
- Quels produits ou magasins sont les **plus rentables** ?
- Quels écarts méritent une analyse approfondie ?

Un graphique ne donne pas toujours l'explication d'une variation : il aide d'abord à **l'observer**. Il faut ensuite interpréter les résultats et vérifier les hypothèses avant de recommander une action.

## 5. Vérification rapide des acquis

1. Quel est l'objectif principal de la BI ?
2. Quelle est la différence entre des données **Silver** et des données **Gold** ?
3. Pourquoi des données **Gold** peuvent-elles faciliter le travail dans Power BI ?
4. Peut-on utiliser Power BI sans architecture Bronze/Silver/Gold ?

### À retenir

> **Le pipeline prépare les données ; la BI permet de les analyser, de les visualiser et d'en tirer des informations pour soutenir la décision.** Les données **Gold** constituent un point d'entrée pertinent pour les rapports Power BI, sans être obligatoires.

## Pour aller plus loin

- [Microsoft Learn — Présentation de Power BI](https://learn.microsoft.com/fr-fr/power-bi/fundamentals/power-bi-overview)
- [Microsoft Learn — Prise en main de Power BI Desktop](https://learn.microsoft.com/fr-fr/power-bi/fundamentals/desktop-getting-started)
- [Microsoft Learn — Architecture Medallion (Fabric)](https://learn.microsoft.com/fr-fr/fabric/onelake/onelake-medallion-lakehouse-architecture)
