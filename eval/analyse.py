"""Analyses statistiques du mémoire : à lancer une fois les réponses collectées et annotées.

Entrées dans --dir (défaut : results) : raw.jsonl, annotations.csv (rempli), cle_annotation.csv
Sorties dans <dir>/analyse/ : tableaux CSV et figures PNG.

Étapes :
  1. Statistiques descriptives par modèle et tentative, avec intervalles de confiance bootstrap
  2. Comparaison appariée de deux modèles (test de McNemar exact)
  3. Exploration : ACP puis k-means (silhouette) sur les variables des réponses
  4. Classification supervisée de la conformité socratique (validation croisée, F1, AUC)
  5. Régression : exactitude ~ modèle + tentative + niveau + thème, avec diagnostics
"""
import argparse
import csv
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score, silhouette_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.miscmodels.ordinal_model import OrderedModel

ROOT = Path(__file__).resolve().parent.parent
RNG = np.random.default_rng(42)


def charger(d):
    questions = pd.DataFrame(list(csv.DictReader((ROOT / "data" / "questions.csv").open(encoding="utf-8"))))
    questions["niveau"] = questions["niveau"].astype(int)
    raw = pd.DataFrame([json.loads(l) for l in (d / "raw.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()])
    raw = raw[raw.get("error").isna()] if "error" in raw else raw
    ann = pd.read_csv(d / "annotations.csv")
    cle = pd.read_csv(d / "cle_annotation.csv")
    ann = ann.merge(cle, on="annotation_id")
    for c in ["exactitude", "hallucination", "socratique", "clarte"]:
        ann[c] = pd.to_numeric(ann[c], errors="coerce")
    ann = ann.dropna(subset=["exactitude", "hallucination", "socratique", "clarte"], how="all")
    df = raw.merge(ann[["id", "model", "attempt", "exactitude", "hallucination", "socratique", "clarte"]],
                   on=["id", "model", "attempt"]).merge(questions[["id", "theme", "niveau"]], on="id")
    return df


def variables_texte(df):
    t = df["answer"].fillna("")
    df["n_mots"] = t.str.split().str.len()
    df["n_questions"] = t.str.count(r"\?")
    df["n_lignes"] = t.str.count("\n") + 1
    df["a_defi"] = t.str.contains(r"À toi de jouer", regex=True).astype(int)
    df["n_puces"] = t.str.count(r"(?m)^\s*(?:[-*•]|\d+[.)])\s")
    return df


def ic_bootstrap(x, B=2000):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) < 2:
        return (np.nan, np.nan)
    m = RNG.choice(x, (B, len(x))).mean(axis=1)
    return tuple(np.percentile(m, [2.5, 97.5]))


def etape1(df, out):
    lignes = []
    for (m, a), g in df.groupby(["model", "attempt"]):
        r = {"model": m, "attempt": a, "n": len(g)}
        for c in ["exactitude", "hallucination", "socratique", "clarte", "latency_s", "tokens_out"]:
            lo, hi = ic_bootstrap(g[c])
            r[c] = round(g[c].mean(), 3)
            r[c + "_ic_bas"], r[c + "_ic_haut"] = round(lo, 3), round(hi, 3)
        lignes.append(r)
    t = pd.DataFrame(lignes)
    t.to_csv(out / "1_descriptif.csv", index=False)
    return t


def etape2(df, out):
    modeles = sorted(df["model"].unique())
    if len(modeles) < 2:
        return None
    a, b = modeles[:2]
    res = []
    for att in sorted(df["attempt"].unique()):
        p = df[df.attempt == att].pivot_table(index="id", columns="model", values="socratique")
        p = p[[a, b]].dropna()
        x, y = p[a] == 1, p[b] == 1
        tab = [[int((x & y).sum()), int((x & ~y).sum())], [int((~x & y).sum()), int((~x & ~y).sum())]]
        r = mcnemar(tab, exact=True)
        res.append({"attempt": att, "critere": "socratique", "A": a, "B": b, "n_paires": len(p),
                    "A_seul": tab[0][1], "B_seul": tab[1][0], "p_valeur": round(float(r.pvalue), 4)})
    t = pd.DataFrame(res)
    t.to_csv(out / "2_mcnemar.csv", index=False)
    return t


def etape3(df, out):
    X = df[["latency_s", "tokens_out", "n_mots", "n_questions", "n_lignes", "n_puces", "a_defi"]].astype(float)
    Z = StandardScaler().fit_transform(X)
    pca = PCA().fit(Z)
    pd.DataFrame({"axe": range(1, len(pca.explained_variance_ratio_) + 1),
                  "inertie": pca.explained_variance_ratio_.round(4),
                  "cumul": pca.explained_variance_ratio_.cumsum().round(4)}).to_csv(out / "3_acp_inertie.csv", index=False)
    pd.DataFrame(pca.components_[:2].T, index=X.columns, columns=["axe1", "axe2"]).round(3).to_csv(out / "3_acp_saturations.csv")
    F = pca.transform(Z)[:, :2]
    scores = {}
    for k in range(2, 6):
        scores[k] = silhouette_score(F, KMeans(k, n_init=10, random_state=0).fit_predict(F))
    k_opt = max(scores, key=scores.get)
    df["classe"] = KMeans(k_opt, n_init=10, random_state=0).fit_predict(F)
    pd.Series(scores, name="silhouette").round(3).to_csv(out / "3_silhouette.csv")
    fig, ax = plt.subplots(figsize=(6, 5))
    for m, g in df.groupby("model"):
        ax.scatter(F[g.index, 0], F[g.index, 1], label=m, alpha=.7)
    ax.set_xlabel(f"Axe 1 ({pca.explained_variance_ratio_[0]:.0%})")
    ax.set_ylabel(f"Axe 2 ({pca.explained_variance_ratio_[1]:.0%})")
    ax.legend()
    ax.set_title(f"ACP des réponses (k-means optimal : k = {k_opt})")
    fig.tight_layout()
    fig.savefig(out / "3_acp.png", dpi=150)
    plt.close(fig)
    return k_opt, scores


def etape4(df, out):
    tous = ["n_mots", "n_questions", "n_lignes", "n_puces", "a_defi", "attempt"]
    # a_defi et attempt quasi-définissent le label socratique : on rapporte aussi un jeu sans eux (circularité)
    jeux = {"avec_defi_et_tentative": tous,
            "sans_defi_ni_tentative": [c for c in tous if c not in ("a_defi", "attempt")]}
    d = df.dropna(subset=["socratique"])
    y = d["socratique"].astype(int).values
    if min(np.bincount(y, minlength=2)) < 5:
        print("Étape 4 ignorée : moins de 5 exemples dans une classe.")
        return None
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    modeles = {"regression_logistique": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
               "foret_aleatoire": RandomForestClassifier(300, random_state=0)}
    lignes = []
    for jeu, cols in jeux.items():
        for nom, mod in modeles.items():
            proba = cross_val_predict(mod, d[cols].astype(float), y, cv=cv, method="predict_proba")[:, 1]
            lignes.append({"variables": jeu, "modele": nom, "F1": round(f1_score(y, proba > .5), 3),
                           "AUC": round(roc_auc_score(y, proba), 3), "n": len(y)})
    t = pd.DataFrame(lignes)
    t.to_csv(out / "4_classification.csv", index=False)
    return t


def etape5(df, out):
    d = df.dropna(subset=["exactitude"]).copy()
    d["niveau"] = d["niveau"].astype(int)
    f = "exactitude ~ C(model) + C(attempt) + niveau + C(theme)"
    m = smf.ols(f, d).fit()
    tab = pd.DataFrame({"coef": m.params, "ic_bas": m.conf_int()[0], "ic_haut": m.conf_int()[1], "p": m.pvalues}).round(4)
    tab.to_csv(out / "5_regression.csv")
    diag = {"R2": round(m.rsquared, 3), "R2_ajuste": round(m.rsquared_adj, 3),
            "F_p": round(float(m.f_pvalue), 4),
            "shapiro_p": round(float(stats.shapiro(m.resid).pvalue), 4),
            "breusch_pagan_p": round(float(het_breuschpagan(m.resid, m.model.exog)[1]), 4)}
    pd.Series(diag).to_csv(out / "5_diagnostics.csv", header=["valeur"])
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].scatter(m.fittedvalues, m.resid, alpha=.6)
    ax[0].axhline(0, color="k", lw=.8)
    ax[0].set_xlabel("Valeurs ajustées")
    ax[0].set_ylabel("Résidus")
    stats.probplot(m.resid, plot=ax[1])
    fig.tight_layout()
    fig.savefig(out / "5_diagnostics.png", dpi=150)
    plt.close(fig)
    return tab, diag


def etape6(df, out):
    """Régression logistique ordinale sur l'exactitude (0/1/2), plus adaptée qu'une OLS à une note discrète."""
    d = df.dropna(subset=["exactitude"]).copy()
    d["niveau"] = d["niveau"].astype(int)
    d["tentative"] = d["attempt"].astype(str)
    X = pd.get_dummies(d[["model", "theme", "tentative"]], drop_first=True).astype(float)
    X["niveau"] = d["niveau"].astype(float)
    X = X.loc[:, X.nunique() > 1]
    y = pd.Categorical(d["exactitude"].astype(int), ordered=True)
    res = OrderedModel(y, X, distr="logit").fit(method="bfgs", disp=False, maxiter=500)
    ci = res.conf_int().loc[X.columns]
    tab = pd.DataFrame({"odds_ratio": np.exp(res.params[X.columns]), "ic_bas": np.exp(ci[0]), "ic_haut": np.exp(ci[1]),
                        "p": res.pvalues[X.columns]}).round(4)
    tab.to_csv(out / "6_ordinale.csv")
    mods = sorted(d["model"].unique())
    mw = None
    if len(mods) == 2:
        u = stats.mannwhitneyu(d.loc[d.model == mods[0], "exactitude"], d.loc[d.model == mods[1], "exactitude"])
        mw = round(float(u.pvalue), 4)
        pd.Series({"mannwhitney_p": mw, "n": len(d)}).to_csv(out / "6_mannwhitney.csv", header=["valeur"])
    return tab, mw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="results")
    args = ap.parse_args()
    d = ROOT / args.dir
    out = d / "analyse"
    out.mkdir(exist_ok=True)
    df = variables_texte(charger(d)).reset_index(drop=True)
    print(f"{len(df)} réponses annotées\n")
    print("1. Descriptif\n", etape1(df, out)[["model", "attempt", "n", "exactitude", "socratique", "hallucination", "latency_s"]].to_string(index=False))
    r2 = etape2(df, out)
    print("\n2. McNemar\n", r2.to_string(index=False) if r2 is not None else "un seul modèle : ignoré")
    k, sc = etape3(df, out)
    print(f"\n3. ACP + k-means : k optimal = {k} (silhouettes : { {a: round(b, 3) for a, b in sc.items()} })")
    t4 = etape4(df, out)
    print("\n4. Classification\n", t4.to_string(index=False) if t4 is not None else "ignorée")
    tab, diag = etape5(df, out)
    print("\n5. Régression\n", tab.to_string(), "\n", diag)
    try:
        t6, mw = etape6(df, out)
        print("\n6. Régression ordinale (odds ratios)\n", t6.to_string(), "\n Mann-Whitney exactitude, modèle A contre B : p =", mw)
    except Exception as e:  # convergence, effectifs trop faibles
        print("\n6. Régression ordinale ignorée :", e)
    print(f"\nTableaux et figures dans {out}")


if __name__ == "__main__":
    main()
