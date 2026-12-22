"""Prépare la feuille d'annotation à l'aveugle.

Lit results/raw.jsonl et data/questions.csv, mélange les réponses, masque le modèle
et écrit :
  results/annotations.csv       (à remplir : exactitude, hallucination, socratique, clarte)
  results/cle_annotation.csv    (correspondance annotation_id -> question, modèle, tentative)

Usage : python eval/annotation_sheet.py [--dir results] [--seed 42]
"""
import argparse
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="results")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    d = ROOT / args.dir

    questions = {r["id"]: r for r in csv.DictReader((ROOT / "data" / "questions.csv").open(encoding="utf-8"))}
    rows = [json.loads(l) for l in (d / "raw.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if not r.get("error")]
    random.Random(args.seed).shuffle(rows)

    ann, key = [], []
    for i, r in enumerate(rows, 1):
        aid = f"A{i:04d}"
        q = questions[r["id"]]
        ann.append({"annotation_id": aid, "condition": f"tentative {r['attempt']}",
                    "question": q["question"], "reference": q["reference"], "reponse": r["answer"],
                    "exactitude": "", "hallucination": "", "socratique": "", "clarte": "", "commentaire": ""})
        key.append({"annotation_id": aid, "id": r["id"], "model": r["model"], "attempt": r["attempt"]})

    for name, data in [("annotations.csv", ann), ("cle_annotation.csv", key)]:
        with (d / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            w.writeheader()
            w.writerows(data)
    print(f"{len(ann)} réponses à annoter -> {d / 'annotations.csv'}")


if __name__ == "__main__":
    main()
