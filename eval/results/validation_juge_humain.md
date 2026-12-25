# Validation de l'annotation par le juge (version provisoire)

## Tableau à insérer dans le mémoire

Accord entre l'annotation humaine et l'annotation du juge LLM, sur un échantillon de 14 réponses (tirage fixe, annotation humaine en aveugle).

| Critère | n | Accord brut | Kappa de Cohen |
| --- | --- | --- | --- |
| Exactitude (kappa pondéré, tentative 3 uniquement) | 6 | 0,33 | 0,00 |
| Hallucination | 14 | 0,50 | 0,11 |
| Socratique | 14 | 0,43 | -0,14 |
| Clarté (kappa pondéré) | 14 | 0,07 | -0,06 |

## Paragraphe pour la section « Limites »

L'annotation des 96 réponses repose sur un seul juge, un modèle de langage distinct des deux modèles évalués, en une seule passe. Pour contrôler sa fiabilité, un échantillon de 14 réponses a été annoté à la main par l'auteur. L'accord obtenu est proche du hasard (kappa de -0,14 à 0,11 selon le critère). Cet échantillon est petit : l'intervalle de confiance d'un kappa calculé sur 14 réponses est très large, et le critère d'exactitude ne repose que sur 6 réponses (tentative 3). L'annotation humaine a de plus été réalisée rapidement, avec une échelle de clarté peu utilisée dans toute son étendue. Les résultats comparatifs entre les deux modèles sont donc présentés comme **exploratoires** et ne doivent pas être lus comme une mesure validée de la qualité des réponses.

## Pistes pour une version définitive

- Annoter à la main un échantillon plus grand (au moins 30 réponses), avec une seconde annotation humaine.
- Lever les désaccords sur la règle du critère socratique, puis réannoter.
- Passer le corpus à environ 60 questions pour gagner en puissance statistique.
