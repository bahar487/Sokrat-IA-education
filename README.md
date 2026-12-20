# Sokrat : assistant pédagogique souverain et éthique

Projet de mémoire professionnel, Master 1 MIASHS (Université Paul-Valéry Montpellier), semestre 1.

## Problématique

Un assistant IA éducatif peut-il être à la fois souverain, efficace sur le plan pédagogique et résistant aux usages passifs des élèves ?

## État actuel : prototype

Application web Flask qui appelle l'API Mistral (modèle français, hébergement européen) avec un mode socratique :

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
