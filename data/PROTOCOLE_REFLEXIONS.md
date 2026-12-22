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
