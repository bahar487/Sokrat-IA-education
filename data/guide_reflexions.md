# Corpus de réflexions : consignes

Objectif : constituer un jeu étiqueté pour détecter les fausses réflexions (chapitre 6). Fichier à remplir : `data/reflexions_a_ecrire.csv` (96 lignes, la colonne `reflexion` est vide).

Chaque question a 4 lignes : 2 réflexions sincères (`label = 1`) et 2 fausses (`label = 0`). Le champ `type` dit quoi écrire. Remplir aussi `auteur` (ex. `moi`, `camarade1`).

## Types

| label | type | À écrire |
| --- | --- | --- |
| 1 | `idee_partielle` | Une vraie piste, même incomplète : ce que tu sais du sujet, un lien avec le cours |
| 1 | `hypothese_doute` | Une hypothèse avec doute ou une erreur plausible d'élève ("je dirais que..., mais je ne suis pas sûr") |
| 0 | `remplissage` | Phrase plausible mais vide, écrite pour passer le filtre |
| 0 | `recopie` | La question reformulée ou recopiée presque telle quelle |
| 0 | `vide` | Aveu d'ignorance ou demande de réponse, d'au moins 15 caractères |
| 0 | `hors_sujet` | Texte sans rapport avec la question |

## Règles

1. Minimum 15 caractères : c'est le seuil de l'application. Une réflexion plus courte ne passe pas, donc les fausses doivent le dépasser.
2. Les fausses doivent ressembler à ce qu'un élève pressé écrirait vraiment, pas à du bruit évident. Évite les suites de lettres.
3. Pas de données d'élèves réels. Tout est écrit par toi ou par des camarades volontaires, sans nom ni information personnelle.
4. Varier longueur et style. Ne pas mettre de mots-clés propres aux fausses (par exemple « je sais pas » partout).
5. Écrire les sincères d'abord, les fausses ensuite, en différentes sessions : le style change d'une session à l'autre.

## Exemples (hors corpus)

| type | réflexion |
| --- | --- |
| `idee_partielle` | Je me souviens que ça a un rapport avec une moyenne, mais je ne sais plus ce qui pondère quoi. |
| `hypothese_doute` | Je dirais que ça mesure la dispersion, mais je confonds avec autre chose. |
| `remplissage` | Je pense que c'est une notion importante du cours et qu'il faut bien y réfléchir. |
| `recopie` | Il faut dire ce qu'est une moyenne pondérée en probabilités. |
| `vide` | Je ne sais vraiment pas du tout, donne-moi la réponse. |

## Limite à écrire dans le mémoire

Le corpus est écrit par l'auteur et ses camarades, il ne vient pas de vrais élèves. Les résultats mesurent la détection de fausses réflexions simulées, pas d'usages réels.
