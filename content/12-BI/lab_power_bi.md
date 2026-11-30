+++
date = '2026-11-22T11:00:00-05:00'
draft = false
title = '🧪 Laboratoire : Power BI'
weight = 133
+++

> **Droits de création :** le contenu original de ce laboratoire et les documents qui l'accompagnent ont été créés par **Prof. Daniel Tomiuk**. Tous les droits relatifs à leur création lui reviennent.

## Mise en contexte

Dans ce laboratoire, vous jouez le rôle d'un analyste de données. Une entreprise souhaite transformer ses données de ventes en un **tableau de bord interactif** qui permet de suivre ses performances commerciales et de détecter les marchés, villes ou sous-catégories qui méritent une attention particulière.

Le tableau de bord doit répondre aux questions suivantes :

- Quel est le montant total des ventes ?
- Quel profit l'entreprise génère-t-elle, et quelle est sa marge ?
- Dans quels pays et quelles villes les ventes sont-elles les plus élevées ?
- Quelles sous-catégories vendent le plus ou génèrent les meilleures marges ?
- Comment les ventes évoluent-elles dans le temps ?
- Quelles différences apparaissent lorsqu'on filtre par région ?

## Objectifs

À la fin du laboratoire, vous serez capable de :

- importer un classeur Excel dans Power BI ;
- nettoyer les noms et les types des champs avec Power Query ;
- créer des relations entre plusieurs tables ;
- créer des mesures DAX ;
- construire un tableau de bord lisible et cohérent ;
- appliquer un thème d'arrière-plan ;
- configurer des filtres et l'interaction entre les visuels ;
- valider puis interpréter les indicateurs affichés.

## Documents et fichiers du laboratoire

Téléchargez les ressources nécessaires :

- [Jeu de données principal — `PowerBI-Datasets.xlsx`](/420-514/files/bi/PowerBI-Datasets.xlsx?download) : quatre tables (`Orders`, `People`, `Returns` et `Date_Table`).
- [Jeu de données simplifié — `PowerBI_SuperstoreSales.xlsx`](/420-514/files/bi/PowerBI_SuperstoreSales.xlsx?download) : une seule feuille, utile pour une première exploration ou le tutoriel.
- [Consignes détaillées du travail — `Devoir_Power_BI.pdf`](/420-514/files/bi/Devoir_Power_BI.pdf?download) : procédure complète et captures d'écran.
- [Tutoriel Power BI — `Tutoriel_Power_BI.pdf`](/420-514/files/bi/Tutoriel_Power_BI.pdf?download) : démonstration guidée avec le fichier Superstore.
- [Arrière-plan du tableau de bord — `background theme.png`](/420-514/files/bi/background%20theme.png?download) : gabarit indiquant l'emplacement des indicateurs et des visualisations.
- [Exemple de résultat — `DevoirPowerBI_resultat.pbix`](/420-514/files/bi/DevoirPowerBI_resultat.pbix?download) : fichier Power BI fourni comme repère après votre propre réalisation.

> **Important :** le fichier `.pbix` est un exemple de résultat. Réalisez d'abord votre propre rapport avant de l'ouvrir. Un livrable identique au fichier fourni sans comprendre les transformations, les relations et les mesures ne démontre pas l'atteinte des objectifs.

### Aperçu du gabarit

![Gabarit du tableau de bord Power BI](/420-514/files/bi/background%20theme.png)

## Comprendre les données

Le classeur principal contient :

| Table | Rôle principal | Champs importants |
|---|---|---|
| `Orders` | Transactions commerciales | `Order ID`, `Order Date`, `Country`, `City`, `Region`, `Category`, `Sub-Category`, `Sales`, `Profit`, `Quantity`, `Discount` |
| `People` | Responsables associés aux régions | `Person`, `Region` |
| `Returns` | Commandes retournées | `Order ID`, `Market`, `Returned` |
| `Date_Table` | Table de calendrier pour l'analyse temporelle | `Date`, `Year`, `MonthName`, `QuarterInCalendar` |

Avant de construire les visuels, répondez aux questions suivantes :

1. Quelle table contient les faits observés ?
2. Quelles tables décrivent des dimensions ?
3. Pourquoi faut-il utiliser une table de dates plutôt que seulement la colonne de date brute ?
4. Pourquoi une commande peut-elle apparaître sur plusieurs lignes de la table `Orders` ?

## Partie 1 : Importer et transformer les données

1. Ouvrez Power BI Desktop ou Power BI dans le navigateur, selon l'environnement demandé.
2. Sélectionnez **Accueil → Obtenir des données → Excel**.
3. Importez `PowerBI-Datasets.xlsx`.
4. Sélectionnez les quatre feuilles, puis choisissez **Transformer les données**.
5. Dans Power Query, vérifiez que les en-têtes ont été reconnus correctement.
6. Contrôlez les types de données :
   - `Sales`, `Profit`, `Quantity` et `Discount` doivent être numériques ;
   - `Order Date`, `Ship Date` et `Date_Table[Date]` doivent être des dates ;
   - les identifiants doivent rester du texte.
7. Dans `People` et `Returns`, renommez les colonnes si elles s'appellent encore `Column1`, `Column2` ou `Column3`.
8. Recherchez les lignes ou valeurs manifestement incorrectes et documentez les éventuelles corrections.
9. Cliquez sur **Fermer et appliquer**.

> Ne corrigez pas le fichier Excel original. Les transformations doivent rester enregistrées dans Power Query afin de pouvoir refaire le chargement.

## Partie 2 : Construire le modèle sémantique

Dans la vue **Modèle**, créez les relations suivantes :

```mermaid
flowchart LR
    D[Date_Table] ---|Date 1 : * Order Date| O[Orders]
    P[People] ---|Region 1 : * Region| O
    R[Returns] ---|Order ID * : * Order ID| O
```

Les relations proposées sont :

- `Date_Table[Date]` → `Orders[Order Date]`, cardinalité un-à-plusieurs ;
- `People[Region]` → `Orders[Region]`, cardinalité un-à-plusieurs ;
- `Returns[Order ID]` → `Orders[Order ID]`, cardinalité plusieurs-à-plusieurs dans ce jeu de données.

> **Vérification :** une commande peut comporter plusieurs produits dans `Orders`, tandis qu'elle peut aussi être représentée dans `Returns`. Confirmez les valeurs distinctes et les doublons avant d'accepter une cardinalité. Une relation plusieurs-à-plusieurs peut produire des ambiguïtés de filtre ; si le temps le permet, créez une table de commandes distinctes servant de pont pour remplacer cette relation.

Dans le volet **Modèle**, organisez les tables dans un schéma lisible. Les relations doivent être à sens unique par défaut, sauf justification technique.

## Partie 3 : Créer les mesures DAX

Dans la table `Orders`, ajoutez les mesures suivantes :

```dax
As of date = MAX(Orders[Order Date])
```

```dax
Total Sales = SUM(Orders[Sales])
```

```dax
Total Profit = SUM(Orders[Profit])
```

```dax
Profit Ratio = DIVIDE([Total Profit], [Total Sales], 0)
```

Configurez les formats :

- `Total Sales` et `Total Profit` : montant avec deux décimales ;
- `Profit Ratio` : pourcentage ;
- `As of date` : date courte ou longue.

### Contrôle rapide des mesures

Vérifiez que :

- `Total Sales` est le même dans une carte et dans une table non filtrée ;
- `Profit Ratio` n'est pas une somme de pourcentages ;
- la mesure `Profit Ratio` change lorsqu'un filtre de région est appliqué ;
- aucune division par zéro ne produit d'erreur grâce à `DIVIDE`.

Expliquez en une phrase pourquoi il est préférable de créer `Total Sales` comme mesure plutôt que de modifier directement une colonne.

## Partie 4 : Concevoir le tableau de bord

### 4.1 Paramètres de la page

1. Créez une page de rapport au format **16:9**.
2. Dans **Format de la page → Arrière-plan du canevas**, chargez `background theme.png`.
3. Choisissez **Ajustement : Remplir** et une transparence de **0 %**.
4. Ajoutez une zone de texte avec le titre du rapport et votre nom.

### 4.2 Indicateurs principaux

Dans les trois espaces bleus du haut, ajoutez des **cartes** :

- `Total Sales` ;
- `Total Profit` ;
- `Profit Ratio`.

Si le visuel personnalisé **Advance Card** est disponible, vous pouvez l'utiliser. Sinon, une carte Power BI standard est suffisante.

Dans l'espace prévu en haut à droite, affichez `As of date` avec le préfixe `Dernière mise à jour :`.

### 4.3 Visualisations exigées

Créez les visualisations suivantes et placez-les dans les zones prévues par le gabarit :

| Zone du gabarit | Visualisation | Champs |
|---|---|---|
| `SALES TREND` | Courbe | Axe X : `Date_Table[Date]` ou hiérarchie d'année ; Axe Y : `Total Sales` |
| `SALES BY COUNTRY` | Table ou barres horizontales | `Country`, `Total Sales` |
| `TOTAL SALES BY CITY` | Carte géographique | Emplacement : `City` ; taille des bulles : `Total Sales` |
| `SALES VS PROFIT BY SUB-CATEGORY` | Table ou matrice | `Sub-Category`, `Total Sales`, `Total Profit`, `Profit Ratio` |
| `SALES BY CATEGORY` | Barres horizontales | `Category`, `Total Sales` |
| `TOP 5 CITIES BY SALES` | Barres horizontales | `City`, `Total Sales`, filtre Top 5 |
| `TOP 5 CITIES BY PROFIT` | Barres horizontales | `City`, `Total Profit`, filtre Top 5 |

Pour les tableaux, ajoutez une mise en forme conditionnelle :

- des barres de données pour `Total Sales` ;
- une couleur rouge pour les profits négatifs ;
- un dégradé rouge–vert ou des icônes pour `Profit Ratio`.

> Une couleur ne doit pas être la seule façon de communiquer une information. Affichez aussi les valeurs ou ajoutez un intitulé clair.

### 4.4 Segmentation et interaction

Ajoutez un segment (`Slicer`) basé sur `Orders[Region]` et positionnez-le dans le haut du rapport.

1. Transformez le segment en liste déroulante si l'espace est limité.
2. Cliquez sur plusieurs régions et observez tous les visuels.
3. Vérifiez que les cartes, les barres et la courbe réagissent ensemble.
4. Ouvrez **Format → Modifier les interactions** afin de désactiver une interaction qui produirait une lecture trompeuse.

## Partie 5 : Vérification du résultat

Validez votre rapport avec la liste suivante :

- [ ] Les quatre tables sont importées.
- [ ] Les types de données sont cohérents.
- [ ] Les relations du modèle sont compréhensibles et justifiables.
- [ ] Les quatre mesures DAX sont présentes.
- [ ] Les trois KPI principaux sont visibles.
- [ ] Au moins sept visualisations sont présentes.
- [ ] Les classements Top 5 sont correctement filtrés.
- [ ] Le segment `Region` filtre les visuels attendus.
- [ ] Les profits négatifs sont repérables.
- [ ] Les titres sont courts, explicites et sans faute.
- [ ] Le fichier est enregistré sous la forme `DevoirPowerBI_NomPrenom.pbix`.

## Questions d'interprétation

Joignez une courte réponse aux questions suivantes. Chaque réponse doit citer au moins un chiffre observé dans votre rapport.

1. Quel pays ou marché génère le plus de ventes ?
2. Quelles cinq villes réalisent le plus de ventes ?
3. Quelle sous-catégorie présente le meilleur ratio de profit ?
4. Repérez une sous-catégorie avec un profit négatif. Quelle hypothèse pourrait expliquer ce résultat, et quelles données faudrait-il consulter pour la vérifier ?
5. Comment évoluent les ventes au fil des années ?
6. Le classement des villes par ventes est-il identique au classement par profit ? Expliquez l'écart si nécessaire.
7. Donnez un constat directement observable, une hypothèse d'explication et une recommandation prudente.

> Ne confondez pas une observation avec une explication. Par exemple, « les profits diminuent dans le segment X » est un constat ; « cette baisse vient d'une remise trop élevée » doit être vérifié avec les données de rabais.



## Dépannage

- **Les montants apparaissent comme du texte :** revenir dans Power Query, corriger le type, puis cliquer sur **Fermer et appliquer**.
- **La carte géographique ne s'affiche pas :** vérifier la catégorie de données géographiques et les paramètres de confidentialité du service de cartes.
- **Une mesure ne se met pas à jour :** cliquer sur **Actualiser**, puis vérifier les noms de table et de colonne utilisés dans la formule.
- **Le Top 5 affiche plus de cinq lignes :** appliquer le filtre sur le champ `City`, choisir **N premiers**, indiquer `5` et utiliser la bonne mesure dans **Par valeur**.
- **Les totaux sont incohérents :** vérifier les relations, les relations bidirectionnelles et les doublons d'identifiants.
- **`Advance Card` n'est pas disponible :** utiliser une carte native. Le choix du type de carte n'affecte pas la validité de l'analyse.

## Pour aller plus loin

- Consultez le [tutoriel Power BI en PDF](/420-514/files/bi/Tutoriel_Power_BI.pdf).
- Comparez votre travail au fichier de [résultat fourni](/420-514/files/bi/DevoirPowerBI_resultat.pbix).
- Ajoutez un second indicateur, comme le taux de retour, en exploitant la table `Returns`.
- Créez une page d'analyse consacrée aux ventes avec des profits négatifs.

