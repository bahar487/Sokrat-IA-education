"""Charge le corpus et les résultats dans ArangoDB.

Modèle de données :
    questions  (document)  : id, theme, niveau, question, reference
    notions    (document)  : une notion de cours
    reponses   (document)  : réponse d'un modèle (modèle, tentative, latence, tokens, annotations)
    teste      (arête)     : question -> notion
    repond_a   (arête)     : reponse  -> question

Usage : docker compose -f db/docker-compose.yml up -d
        python db/load_arango.py
"""
import csv
import json
import os
from pathlib import Path

from arango import ArangoClient
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

client = ArangoClient(hosts=os.environ.get("ARANGO_HOST", "http://localhost:8529"))
sys_db = client.db("_system", username="root", password=os.environ.get("ARANGO_PASSWORD", "sokrat"))
if not sys_db.has_database("sokrat"):
    sys_db.create_database("sokrat")
db = client.db("sokrat", username="root", password=os.environ.get("ARANGO_PASSWORD", "sokrat"))

for name, edge in [("questions", False), ("notions", False), ("reponses", False),
                   ("teste", True), ("repond_a", True)]:
    if not db.has_collection(name):
        db.create_collection(name, edge=edge)

questions, notions = db.collection("questions"), db.collection("notions")
teste, reponses, repond_a = db.collection("teste"), db.collection("reponses"), db.collection("repond_a")

for r in csv.DictReader((ROOT / "data" / "questions.csv").open(encoding="utf-8")):
    questions.insert({"_key": r["id"], "theme": r["theme"], "niveau": int(r["niveau"]),
                      "question": r["question"], "reference": r["reference"]}, overwrite=True)
    for n in r["notions"].split(";"):
        notions.insert({"_key": n}, overwrite=True)
        teste.insert({"_key": f"{r['id']}-{n}", "_from": f"questions/{r['id']}",
                      "_to": f"notions/{n}"}, overwrite=True)

raw = ROOT / "results" / "raw.jsonl"
if raw.exists():
    for line in raw.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        if d.get("error"):
            continue
        key = f"{d['id']}-{d['model'].replace(':', '_')}-t{d['attempt']}"
        reponses.insert({"_key": key, **d}, overwrite=True)
        repond_a.insert({"_key": key, "_from": f"reponses/{key}", "_to": f"questions/{d['id']}"},
                        overwrite=True)

# Annotations (juge LLM) : jointure annotation_id -> (question, modèle, tentative)
ann_file, cle_file = ROOT / "results" / "annotations.csv", ROOT / "results" / "cle_annotation.csv"
if ann_file.exists() and cle_file.exists():
    cle = {r["annotation_id"]: r for r in csv.DictReader(cle_file.open(encoding="utf-8"))}
    n_ann = 0
    for a in csv.DictReader(ann_file.open(encoding="utf-8-sig")):
        k = cle.get(a["annotation_id"])
        if not k or a["hallucination"] == "":
            continue
        key = f"{k['id']}-{k['model'].replace(':', '_')}-t{k['attempt']}"
        champs = {c: (int(a[c]) if a[c] != "" else None)
                  for c in ["exactitude", "hallucination", "socratique", "clarte"]}
        reponses.update({"_key": key, **champs})
        n_ann += 1
    print(f"{n_ann} réponses annotées ajoutées")

print({c: db.collection(c).count() for c in ["questions", "notions", "reponses", "teste", "repond_a"]})
