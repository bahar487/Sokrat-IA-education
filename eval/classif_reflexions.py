"""Classification des réflexions : vraie (1) ou fausse (0).

Lit data/reflexions_a_ecrire.csv et data/questions.csv.
Validation croisée groupée par question (une question n'est jamais à la fois en entraînement et en test).
Écrit results/analyse/7_reflexions.csv et 7_reflexions_matrices.csv.

Usage : python eval/classif_reflexions.py [--file data/reflexions_v2.csv]
"""
import argparse
import csv
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
MOTS_RAISONNEMENT = {"parce", "car", "donc", "alors", "quand", "si", "puisque", "comme", "mais", "ou", "peut-être",
                     "dirais", "pense", "crois", "semble", "souviens", "rappelle"}


def mots(t):
    return re.findall(r"[a-zàâçéèêëîïôûùüÿœ0-9²]+", t.lower())


def traits(row, q):
    m = mots(row["reflexion"])
    mq, mr = set(mots(q["question"])), set(mots(q["reference"]))
    n = max(len(m), 1)
    longs = [w for w in m if len(w) > 3]
    return {
        "nb_caracteres": len(row["reflexion"]),
        "nb_mots": len(m),
        "diversite_lexicale": len(set(m)) / n,
        "reprise_question": sum(w in mq for w in m) / n,
        "vocab_cours": sum(w in mr for w in set(longs)) / max(len(set(longs)), 1),
        "nb_mots_raisonnement": sum(w in MOTS_RAISONNEMENT for w in m),
        "mots_longs": len(longs) / n,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="data/reflexions_a_ecrire.csv")
    args = ap.parse_args()
    fichier = ROOT / args.file
    suffixe = "" if fichier.name == "reflexions_a_ecrire.csv" else "_" + fichier.stem.replace("reflexions_", "")
    qs = {r["id"]: r for r in csv.DictReader((ROOT / "data" / "questions.csv").open(encoding="utf-8"))}
    rows = [r for r in csv.DictReader(fichier.open(encoding="utf-8"))
            if r["reflexion"].strip()]
    X = pd.DataFrame([traits(r, qs[r["question_id"]]) for r in rows])
    y = np.array([int(r["label"]) for r in rows])
    g = np.array([r["question_id"] for r in rows])

    modeles = {
        "base_seuil_longueur": None,
        "regression_logistique": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "foret_aleatoire": RandomForestClassifier(n_estimators=300, random_state=0),
    }
    cv = GroupKFold(n_splits=6)
    out, mats = [], []
    for nom, mod in modeles.items():
        pred, score = np.zeros(len(y), int), np.zeros(len(y))
        for tr, te in cv.split(X, y, g):
            if mod is None:  # seuil de longueur choisi sur l'entraînement
                v = X["nb_caracteres"].values
                cand = np.unique(v[tr])
                # seuil et sens (plus long = vraie, ou l'inverse) choisis sur l'entraînement
                best = max(((s, sens) for s in cand for sens in (1, -1)),
                           key=lambda t: f1_score(y[tr], ((v[tr] >= t[0]) if t[1] == 1 else (v[tr] < t[0])).astype(int)))
                pred[te] = ((v[te] >= best[0]) if best[1] == 1 else (v[te] < best[0])).astype(int)
                score[te] = best[1] * v[te] / v.max()
            else:
                mod.fit(X.iloc[tr], y[tr])
                pred[te] = mod.predict(X.iloc[te])
                score[te] = mod.predict_proba(X.iloc[te])[:, 1]
        out.append({"modele": nom, "F1": round(f1_score(y, pred), 3), "AUC": round(roc_auc_score(y, score), 3),
                    "exactitude": round((pred == y).mean(), 3), "n": len(y)})
        tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
        mats.append({"modele": nom, "vrais_neg": tn, "faux_pos": fp, "faux_neg": fn, "vrais_pos": tp})
    res = pd.DataFrame(out)
    d = ROOT / "results" / "analyse"
    d.mkdir(parents=True, exist_ok=True)
    res.to_csv(d / f"7_reflexions{suffixe}.csv", index=False)
    pd.DataFrame(mats).to_csv(d / f"7_reflexions_matrices{suffixe}.csv", index=False)
    print(f"7. Détection des fausses réflexions : {fichier.name} (validation croisée groupée par question)")
    print(res.to_string(index=False))
    print(pd.DataFrame(mats).to_string(index=False))


if __name__ == "__main__":
    main()
