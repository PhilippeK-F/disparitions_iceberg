## Disparitions d'Enfants : Comprendre l'Iceberg (1980-2026)

Application interactive de visualisation de données et d'analyse prédictive sur les disparitions de mineurs en France. Ce projet vise à fournir une lecture factuelle, nuancée et pédagogique des tendances historiques, en distinguant clairement les données officielles des estimations statistiques.

## Objectifs du projet :

- Visualiser l'évolution des signalements depuis les années 1980 sans alarmisme.

- Contextualiser la hausse des chiffres par la meilleure prise en compte administrative et la fin des tabous sociaux.

- Distinguer les typologies : Fugues (majoritaires), Enlèvements parentaux, Disparitions inquiétantes.

- Garantir la transparence : Toutes les données simulées (âge, région) sont clairement identifiées comme telles.

- Fournir des outils d'analyse : Projections tendancielles, exports de données et rapports PDF.

## Fonctionnalités :

- Dashboard interactif : Graphiques dynamiques (Plotly) avec filtres temporels et indicateurs clés (KPIs).

- Analyse démographique : Répartition par tranche d'âge (données estimées) et par région (carte interactive).

- Module prédictif (ML) : Projections à court terme basées sur un modèle Random Forest, accompagnées d'intervalles de confiance et d'avertissements méthodologiques.

- Transparence des données : Onglet dédié listant les sources, les niveaux de confiance et la méthodologie.

- Exports : Téléchargement des jeux de données nettoyés (CSV) et génération de rapports synthétiques (PDF).

## Architecture des données :

Le projet utilise trois jeux de données principaux situés dans le dossier data/raw/ :

- disparitions_mineurs_france_1980_2026.csv : Série temporelle principale. Contient des données officielles (Ministère de l'Intérieur, 116 000) et des estimations reconstituées (questions parlementaires).

- disparitions_par_age_france.csv : Répartition par tranche d'âge. Données simulées basées sur des ratios qualitatifs publics (rapports 116 000).

- disparitions_par_region_france.csv : Répartition géographique. Données simulées corrélées à la densité de population jeune (source Insee).

## Installation et utilisation locale :

Prérequis
Python 3.11 ou supérieur
Pip (gestionnaire de paquets Python)
Git (optionnel, pour cloner le dépôt)
Installation des dépendances

Créez un environnement virtuel et installez les librairies nécessaires :

python -m venv venv
source venv/bin/activate  # Sur Windows : venv\Scripts\activate
pip install -r requirements.txt

## Lancement de l'application :

Assurez-vous que les fichiers CSV sont présents dans le dossier data/raw/, puis lancez :

streamlit run app.py

L'application s'ouvrira automatiquement dans votre navigateur par défaut (généralement à l'adresse http://localhost:8501).

## Utilisation avec Docker :

Le projet inclut un Dockerfile pour une conteneurisation facile, garantissant la reproductibilité de l'environnement.

Construction de l'image :

- docker build -t disparitions-iceberg .

Lancement du conteneur :

- docker run -p 8501:8501 disparitions-iceberg

Accédez à l'application via http://localhost:8501.

## Structure du projet :

disparitions_iceberg/
├── app.py                      # Point d'entrée principal de l'application Streamlit
├── requirements.txt            # Liste des dépendances Python
├── Dockerfile                  # Configuration pour la conteneurisation
├── README.md                   # Ce fichier
├── data/
│   └── raw/                    # Fichiers CSV bruts (à ne pas committer si sensibles)
│       ├── disparitions_mineurs_france_1980_2026.csv
│       ├── disparitions_par_age_france.csv
│       └── disparitions_par_region_france.csv
└── src/
    ├── __init__.py
    ├── data_processing.py      # Nettoyage et normalisation des données
    └── visualizations.py       # Fonctions de génération des graphiques

## Méthodologie et avertissements :

Ce projet repose sur une démarche de transparence radicale :

- Données officielles : Issues des rapports du Ministère de l'Intérieur et de l'association 116 000 Enfants Disparus.

- Données estimées : Reconstituées à partir de questions parlementaires ou de rapports partiels lorsque les séries officielles sont incomplètes.

- Données simulées : Les répartitions par âge et par région sont des modélisations statistiques basées sur des corrélations démographiques connues, car ces données précises ne sont pas publiées en open data. Elles sont clairement identifiées dans l'application et ne doivent pas être considérées comme des comptages policiers officiels.

- Modèle prédictif : Les projections utilisent un algorithme de Random Forest. Elles extrapolent des tendances mathématiques passées et ne peuvent anticiper des ruptures sociales, législatives ou sanitaires futures. Elles sont fournies à titre indicatif.

## Mise à jour des données :

Pour intégrer les chiffres d'une nouvelle année (généralement publiés en mai par le 116 000) :

- Ouvrez le fichier data/raw/disparitions_mineurs_france_1980_2026.csv.

- Ajoutez une nouvelle ligne avec l'année et les valeurs correspondantes.
  
- Sauvegardez le fichier.
  
- Relancez l'application (ou le conteneur Docker). 

- L'ensemble des graphiques, indicateurs et modèles prédictifs se mettra à jour automatiquement.

## Licence et usage :

Projet à vocation pédagogique et civique. Les données brutes officielles appartiennent à leurs auteurs respectifs (État français, associations). 

Les codes de traitement et de visualisation sont fournis pour faciliter la compréhension des enjeux liés aux disparitions d'enfants.

En cas d'urgence ou de disparition d'un mineur, composez le 116 000 (numéro gratuit, disponible 24h/24 et 7j/7 en Europe).

## Auteur :
Philippe Kirstetter-Fender, Data Engineer, en recherche d'un poste en France ou à l'étranger.