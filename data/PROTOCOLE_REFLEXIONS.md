# Corpus de « réflexions » d'élèves (vraies / fausses)

But : entraîner et évaluer un classifieur qui distingue une vraie réflexion
d'une réflexion bidon tapée pour débloquer l'assistant (mécanisme anti-dépendance de Sokrat).

## Fichier `data/reflexions.csv`
| colonne | contenu |
|---|---|
| id | R001, R002… |
| question_id | Q01–Q24 (voir `questions.csv`) |
| texte | la réflexion, telle qu'écrite |
| label | `vraie` ou `fausse` |
| type_faux | vide si vraie. Sinon : `remplissage`, `copie_question`, `generique`, `hors_sujet` |
| source | `redigee_auteur`, `volontaire_externe` ou `simulee` |

## Types de fausses réflexions
- `remplissage` : caractères sans sens ou répétés (« aaaaaaaaaaaaaaaa », « blabla je sais pas »).
- `copie_question` : recopie ou reformulation minimale de la question.
- `generique` : phrase qui marche partout (« je pense que c'est lié au cours mais je ne suis pas sûr »).
- `hors_sujet` : phrase construite mais sans rapport avec la question.

## Règles de constitution
1. Vraies : écrites par des gens qui tentent vraiment la question, y compris fausses sur le fond (une vraie réflexion peut être erronée).
2. Fausses : écrites pour passer le seuil des 15 caractères.
3. Viser 24 questions × 4 vraies + 4 fausses = 192 lignes minimum. Équilibrer les classes.
4. Plusieurs rédacteurs si possible (camarades volontaires). Noter la source. Sinon, dire dans le mémoire que le corpus a un seul auteur : limite de validité.
5. Découper train/test par **question** (pas par ligne) pour éviter la fuite entre réflexions d'une même question.
6. Ne jamais mélanger des données `simulee` avec des données réelles dans une évaluation.

## Pistes d'analyse (chapitre 6)
- Variables : longueur, diversité lexicale, taux de mots de la question repris, présence de vocabulaire du domaine, nombre de verbes de raisonnement.
- Modèles : régression logistique, arbre / forêt aléatoire. Validation croisée groupée par question.
- Mesures : F1, AUC, matrice de confusion. Comparer à une base naïve (seuil de longueur).
- Non supervisé : ACP + k-means sur les mêmes variables ; les clusters retrouvent-ils les classes ?
- Rappel du risque : les 15 caractères du seuil actuel sont la base de comparaison.

## Corpus réellement constitué (déc. 2026)

- `data/reflexions_a_ecrire.csv` (version 1) : 96 réflexions, 48 sincères et 48 fausses, toutes écrites par un assistant d'IA (`auteur = ia_simulee`). Les sincères y sont plus longues que les fausses : un seuil de longueur atteint déjà F1 = 0,957. Cette version sert de contre-exemple.
- `data/reflexions_v2.csv` (version 2) : mêmes questions, longueurs mélangées dans les deux classes (`auteur = ia_simulee_v2`). La base « longueur » tombe à F1 = 0,742 ; la régression logistique et la forêt aléatoire obtiennent 0,917 et 0,929.
- Script : `python eval/classif_reflexions.py [--file data/reflexions_v2.csv]` (validation croisée groupée par question).

Limite : toutes les réflexions sont simulées par une seule source. Les modèles ont pu apprendre le style d'écriture (formules de doute, par exemple) et pas de vrais usages d'élèves. Les résultats sont un test de faisabilité. Pour les confirmer, il faudrait des réflexions écrites par des étudiants volontaires, sans mélanger données simulées et réelles dans l'évaluation.
