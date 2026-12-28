# Coût : exécution locale et équivalent API

## Ce qui est mesuré

Jetons et temps relevés dans `raw.jsonl` (48 réponses par modèle, 24 questions × 2 tentatives).

| Modèle (local, Ollama) | Réponses | Jetons en entrée | Jetons en sortie | Temps total | Temps moyen |
| --- | --- | --- | --- | --- | --- |
| Mistral 7B | 48 | 64 448 | 8 852 | 1 880 s | 39,2 s |
| Llama 3.2 3B | 48 | 55 452 | 6 056 | 755 s | 15,7 s |

Mistral prend environ 2,5 fois plus de temps que Llama.

## Équivalent API (estimation, pas une facturation)

Tarif de la documentation officielle de Mistral pour Mistral Small 4 : 0,15 $ par million de jetons en entrée, 0,60 $ par million en sortie (page sans date de mise à jour). Des sites tiers indiquent 0,10 $ et 0,30 $. Le calcul utilise les jetons mesurés avec Mistral 7B en local, qui servent d'approximation (le découpage en jetons diffère d'un modèle à l'autre).

| Hypothèse de tarif | 48 réponses | Par réponse | Pour 1 000 réponses |
| --- | --- | --- | --- |
| Officiel (0,15 $ / 0,60 $) | 0,015 $ | 0,00031 $ | 0,31 $ |
| Tiers (0,10 $ / 0,30 $) | 0,009 $ | 0,00019 $ | 0,19 $ |

Le prompt système pèse environ 1 340 jetons par requête, contre environ 184 jetons de réponse : l'entrée représente donc l'essentiel de la consommation.

## Coût de l'exécution locale (hypothèse)

La puissance de l'ordinateur n'a pas été mesurée. Hypothèse : entre 15 et 45 W pour le processeur en charge (aucune carte graphique), électricité à 0,20 €/kWh.

| Puissance supposée | Énergie Mistral 7B (1 880 s) | Coût |
| --- | --- | --- |
| 15 W | 0,008 kWh | 0,002 € |
| 30 W | 0,016 kWh | 0,003 € |
| 45 W | 0,024 kWh | 0,005 € |

## Lecture

- À cette échelle, le coût marginal est négligeable dans les deux cas (moins d'un centime).
- Le coût réel du local est ailleurs : le matériel déjà acheté, le temps d'attente (39 s par réponse) et la maintenance.
- Pour l'API, le premier obstacle est le dépôt minimal de 10 €, soit environ 600 fois le coût de cette expérience.
- Ces chiffres ne comparent pas la qualité des réponses : l'API aurait un modèle plus grand que Mistral 7B.
