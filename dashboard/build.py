"""Construit dashboard/index.html à partir des résultats.

Entrées (par défaut dans results/) : raw.jsonl, annotations.csv (rempli), cle_annotation.csv.
Corpus : data/questions.csv. Classifieur de réflexions : results/analyse/7_reflexions*.csv.
Le tableau de bord est un fichier unique (données incluses) : il s'ouvre dans un navigateur, sans serveur.

Usage : python dashboard/build.py [--dir results]
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parent.parent


def lire(p, enc="utf-8-sig"):
    return list(csv.DictReader(p.open(encoding=enc)))


def entier(x):
    return int(x) if str(x).strip() != "" else None


def mcnemar_exact(a, b):
    """a, b : listes 0/1 appariées. p exact bilatéral sur les paires discordantes."""
    a_seul = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    b_seul = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n = a_seul + b_seul
    return (a_seul, b_seul, 1.0 if n == 0 else binomtest(min(a_seul, b_seul), n, 0.5).pvalue)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="results")
    args = ap.parse_args()
    d = ROOT / args.dir

    qs = {r["id"]: r for r in lire(ROOT / "data" / "questions.csv")}
    raw = [json.loads(l) for l in (d / "raw.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    raw = {(r["id"], r["model"], r["attempt"]): r for r in raw if not r.get("error")}
    cle = {r["annotation_id"]: r for r in lire(d / "cle_annotation.csv")}
    lignes = []
    for a in lire(d / "annotations.csv"):
        k = cle[a["annotation_id"]]
        r = raw[(k["id"], k["model"], int(k["attempt"]))]
        q = qs[k["id"]]
        lignes.append({
            "q": k["id"], "theme": q["theme"], "niveau": int(q["niveau"]), "question": q["question"],
            "modele": k["model"].replace("ollama:", ""), "tentative": int(k["attempt"]),
            "latence": round(r["latency_s"], 2), "jetons_sortie": r["tokens_out"],
            "exactitude": entier(a["exactitude"]), "hallucination": entier(a["hallucination"]),
            "socratique": entier(a["socratique"]), "clarte": entier(a["clarte"]),
            "reponse": r["answer"].strip()[:600],
        })
    lignes.sort(key=lambda x: (x["q"], x["modele"], x["tentative"]))

    # McNemar exact, par tentative, apparié par question (llama contre mistral)
    tests = []
    for crit in ("socratique", "hallucination"):
        for t in (1, 3):
            par = {}
            for l in lignes:
                if l["tentative"] == t:
                    par.setdefault(l["q"], {})[l["modele"]] = l[crit]
            ll = [v["llama3.2"] for v in par.values()]
            mm = [v["mistral"] for v in par.values()]
            a, b, p = mcnemar_exact(ll, mm)
            tests.append({"critere": crit, "tentative": t, "llama_seul": a, "mistral_seul": b, "p": round(p, 4)})

    refl = []
    for nom, f in (("v1", "7_reflexions.csv"), ("v2", "7_reflexions_v2.csv")):
        p = d / "analyse" / f
        if p.exists():
            for r in lire(p):
                refl.append({"corpus": nom, "modele": r["modele"], "F1": float(r["F1"]), "AUC": float(r["AUC"])})

    data = {"lignes": lignes, "tests": tests, "reflexions": refl}
    tpl = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
    out = tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    (ROOT / "dashboard" / "index.html").write_text(out, encoding="utf-8")
    print(f"{len(lignes)} réponses, {len(tests)} tests, {len(refl)} lignes de réflexions -> dashboard/index.html")


if __name__ == "__main__":
    main()
