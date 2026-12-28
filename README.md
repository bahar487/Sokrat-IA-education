# Sokrat : assistant pédagogique souverain et éthique

Projet de mémoire professionnel, Master 1 MIASHS (Université Paul-Valéry Montpellier), semestre 1.

## Problématique

Un assistant IA éducatif peut-il être à la fois souverain, efficace sur le plan pédagogique et résistant aux usages passifs des élèves ?

## État actuel : prototype

Application web Flask qui appelle l'API Mistral (modèle d'un éditeur français) avec un mode socratique :

- l'élève doit d'abord écrire sa réflexion (15 caractères minimum) ;
- l'assistant guide par questions, puis indice, puis explication complète ;
- une pause de réflexion est imposée après chaque réponse ;
- chaque explication complète se termine par un défi à résoudre seul ;
- le niveau scolaire (primaire à supérieur) adapte le vocabulaire.

## Suite prévue (cadrage en cours)

- Corpus de questions de cours annotées, stocké dans ArangoDB
- Comparaison d'une API européenne et d'un modèle open-weight auto-hébergé (exactitude, latence, coût, respect du mode socratique)
- Exploration des données : ACP, clustering
- Classification supervisée : détection des fausses réflexions et des réponses non conformes
- Modélisation de la qualité des réponses par régression
- Analyse statistique des comparaisons (intervalles de confiance, tests appariés)
- Tableau de bord interactif en D3.js

## Lancer le prototype

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # puis renseigner MISTRAL_API_KEY dans .env
python app.py
```

Ouvrir ensuite http://127.0.0.1:5000

La clé API se crée sur console.mistral.ai. Le fichier `.env` n'est jamais versionné.

## Limites

Prototype de démonstration : pas d'authentification, pas de persistance des conversations, pas d'hébergement qualifié. La sincérité d'une réflexion écrite ne peut pas être vérifiée automatiquement, ce qui motive la partie classification du mémoire.

## Plan du mémoire

Le plan détaillé du mémoire est dans [docs/PLAN_MEMOIRE.md](docs/PLAN_MEMOIRE.md). Les références de l'état de l'art sont dans [docs/BIBLIOGRAPHIE.md](docs/BIBLIOGRAPHIE.md).

## Protocole d'évaluation (en construction)

- `data/questions.csv` : corpus de 24 questions de cours (4 thèmes, 3 niveaux de difficulté) avec réponse de référence.
- `data/grille_annotation.md` : grille d'annotation (exactitude, hallucination, conformité socratique, clarté).
- `eval/run_eval.py` : interroge les modèles (API Mistral, ou modèle local via Ollama) en tentative 1 et 3, et enregistre réponses, latence et tokens dans `results/raw.jsonl`.
- `db/` : ArangoDB sous Docker (`docker-compose.yml`), chargement du corpus et des résultats (`load_arango.py`), requêtes AQL.

```
python eval/run_eval.py --dry-run
python eval/run_eval.py --models mistral-small-latest --attempts 1 3
docker compose -f db/docker-compose.yml up -d && python db/load_arango.py
```

## Analyse des résultats

Une fois les réponses collectées (`eval/run_eval.py`), la chaîne est la suivante :

1. `python eval/annotation_sheet.py` : prépare `results/annotations.csv` (réponses mélangées, modèle masqué) et la clé de correspondance.
2. Annotation à la main selon `data/grille_annotation.md`.
3. `python eval/analyse.py` : statistiques descriptives avec intervalles bootstrap, test de McNemar, ACP et k-means, classification supervisée avec validation croisée, régression avec diagnostics. Les dépendances sont dans `requirements-analyse.txt`.

`eval/simulate_demo.py` génère des données fictives (dossier `results_demo/`, non versionné) pour vérifier que la chaîne tourne. Ces données ne sont pas des résultats et n'apparaîtront pas dans le mémoire.

## Corpus de réflexions

`data/reflexions_a_ecrire.csv` (96 lignes à écrire) et `data/guide_reflexions.md` (consignes) servent à entraîner la détection des fausses réflexions. `python eval/check_reflexions.py` contrôle la longueur minimale, les doublons et l'équilibre des classes.

## Tableau de bord

`dashboard/index.html` est un tableau de bord D3.js d'un seul fichier (données incluses) : il s'ouvre dans un navigateur, sans serveur. Il compare les deux modèles (mode socratique, hallucination, exactitude, clarté, latence), montre chaque réponse par question, la latence et le classifieur de fausses réflexions. Pour le régénérer après de nouvelles annotations : `python dashboard/build.py` (lit `results/`).

## Usage d'outils d'IA

Ce travail a été réalisé avec l'aide d'un assistant d'IA (Claude, Anthropic). Il a servi à écrire et à corriger le code du prototype et des scripts d'analyse, à relire et à reformuler certains passages, et à jouer le rôle de juge pour annoter les 96 réponses des modèles évalués. Le sujet, le protocole d'évaluation et le corpus de questions sont définis par l'auteur, qui a vérifié les références bibliographiques et annoté à la main un échantillon de 20 réponses pour contrôler le juge. L'accord obtenu étant faible, les résultats sont présentés comme exploratoires (voir `eval/results/validation_juge_humain.md`).
