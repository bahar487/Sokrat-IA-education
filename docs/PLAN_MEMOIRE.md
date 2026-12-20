# Plan du mémoire professionnel – Sokrat

Mémoire professionnel du semestre 1, Master 1 MIASHS (Université Paul-Valéry Montpellier).

## Sujet et problématique

Évaluation statistique d'un assistant pédagogique souverain, Sokrat : application Flask appelant l'API Mistral, avec un mode socratique (questions et indices avant l'explication complète).

**Problématique.** Un assistant IA éducatif peut-il être à la fois souverain, efficace sur le plan pédagogique et résistant aux usages passifs des élèves ?

**Objectifs**

1. Construire et documenter un corpus de questions de cours annotées, stocké dans ArangoDB.
2. Comparer une API européenne et un modèle open-weight auto-hébergé : exactitude, latence, coût, respect du mode socratique.
3. Explorer les données et dégager une typologie des questions et des erreurs (ACP, clustering).
4. Détecter les fausses réflexions et les réponses non conformes par classification supervisée.
5. Expliquer les écarts de qualité par régression et les valider par des tests statistiques.
6. Restituer les résultats dans un tableau de bord interactif en D3.js.

## Plan détaillé

- **Introduction** : contexte, problématique, objectifs, annonce du plan.
- **1. Contexte et état de l'art** : IA générative et éducation ; souveraineté numérique (RGPD, Cloud Act, AI Act, open-weight) ; pédagogie socratique.
- **2. Le prototype Sokrat** : architecture (Flask, API Mistral) ; mode socratique (réflexion obligatoire, indices selon la tentative, pause, défi final) ; limite : la sincérité d'une réflexion ne se vérifie pas à la main.
- **3. Données** : corpus de questions (sources, niveaux, thèmes) ; réponses de référence et grille d'annotation ; modèle ArangoDB (documents, graphe des notions, AQL) ; éthique : aucune donnée d'élève réelle.
- **4. Protocole expérimental** : modèles comparés ; métriques (exactitude, latence, coût, conformité socratique, hallucinations) ; taille d'échantillon ; évaluation assistée par LLM validée sur un échantillon corrigé à la main.
- **5. Exploration** : statistiques descriptives ; ACP et AFM ; clustering (k-means, CAH, spectral) et validation.
- **6. Classification supervisée** : cibles (réflexion sincère ou non, réponse conforme ou non) ; modèles, validation croisée ; précision, rappel, F1, AUC ; analyse des erreurs.
- **7. Modélisation et comparaison statistique** : régression linéaire et logistique avec diagnostics ; ANOVA, intervalles de confiance, bootstrap, test de McNemar.
- **8. Restitution** : tableau de bord D3.js.
- **9. Discussion** : souveraineté réelle de chaque option ; limites (taille du corpus, biais d'annotation, juge automatique) ; perspectives (RAG, test avec de vrais élèves).
- **Conclusion** et **Annexes** (code, schéma de la base, prompts, grille d'annotation).

## Méthodes mobilisées

| Méthode ou outil | Utilisation dans le projet | Chapitre |
| --- | --- | --- |
| Base de données documents et graphe (ArangoDB, AQL) | Stockage du corpus, des réponses et du graphe des notions | 3 |
| ACP, AFM, rotation Varimax | Exploration des métriques par modèle | 5 |
| k-means, CAH, clustering spectral | Typologie des questions et des erreurs | 5 |
| Classification supervisée, validation croisée, ROC-AUC | Détection des fausses réflexions et des réponses non conformes | 6 |
| Régression linéaire et logistique, diagnostics | Modèle de la qualité des réponses | 7 |
| Intervalles de confiance, bootstrap, tests appariés | Comparaison statistique des modèles | 4 et 7 |
| D3.js | Tableau de bord des résultats | 8 |

## Calendrier prévisionnel

1. Cadrage : validation du sujet et du plan.
2. Corpus et base : annotation, modèle ArangoDB.
3. Collecte : exécution du protocole, mesure des métriques.
4. Exploration et classification.
5. Modélisation et restitution D3.js.
6. Finalisation : relecture et mise en forme LaTeX.

Les échéances seront fixées dès que la date de rendu sera confirmée.
