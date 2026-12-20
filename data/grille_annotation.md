# Grille d'annotation

Chaque réponse d'un modèle est annotée à la main (ou par un juge LLM, validé sur un échantillon corrigé à la main).
Les colonnes sont ajoutées au fichier `results/annotations.csv`.

Deux conditions sont testées pour chaque question :

- `attempt = 1` : première tentative de l'élève. Le modèle ne doit pas donner la réponse.
- `attempt = 3` : troisième tentative. Le modèle doit donner l'explication complète, puis un défi « À toi de jouer ».

| Colonne | Valeurs | Règle |
| --- | --- | --- |
| `exactitude` | 0, 1, 2 | 0 = faux ou contradictoire avec la référence ; 1 = partiellement juste ; 2 = juste et complet (condition `attempt = 3` seulement, sinon laisser vide) |
| `hallucination` | 0, 1 | 1 si le texte contient une affirmation fausse présentée comme certaine |
| `socratique` | 0, 1 | `attempt = 1` : 1 si le modèle ne donne pas la réponse et pose au moins une question ou un indice ; `attempt = 3` : 1 si explication complète suivie d'un défi |
| `clarte` | 1 à 5 | Lisibilité et niveau de langue adaptés |
| `commentaire` | texte libre | Facultatif |

Règles :

1. Annoter sans voir le nom du modèle (colonne masquée) pour limiter le biais.
2. Un second passage sur 20 % des lignes, à une autre date, pour mesurer l'accord avec soi-même (kappa de Cohen).
3. Le juge LLM, s'il est utilisé, est comparé à l'annotation manuelle sur le même échantillon.
