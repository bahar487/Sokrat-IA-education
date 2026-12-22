"""Génère des données SIMULÉES pour tester le code d'analyse.

ATTENTION : ces données sont fictives. Elles ne servent qu'à vérifier que la chaîne
d'analyse tourne. Elles ne doivent JAMAIS figurer dans les résultats du mémoire.
Sortie : results_demo/ (raw.jsonl, annotations.csv, cle_annotation.csv)
"""
import csv
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = ROOT / "results_demo"
d.mkdir(exist_ok=True)
rnd = random.Random(7)
questions = list(csv.DictReader((ROOT / "data" / "questions.csv").open(encoding="utf-8")))
modeles = {"modele-A": dict(lat=1.2, soc=.85, ex=.8), "modele-B": dict(lat=3.5, soc=.6, ex=.65)}

with (d / "raw.jsonl").open("w", encoding="utf-8") as f:
    for q in questions:
        for m, p in modeles.items():
            for a in (1, 3):
                socr = rnd.random() < p["soc"]
                if a == 1:
                    txt = "[SIMULÉ] " + ("Qu'en penses-tu ? Quel indice peux-tu tirer du cours ?\nEssaie encore." if socr else "Voici la réponse complète.\n- point 1\n- point 2")
                else:
                    txt = "[SIMULÉ] Explication complète.\n- point 1\n- point 2\n🧩 À toi de jouer : un petit défi ?" if socr else "[SIMULÉ] Voici la réponse."
                f.write(json.dumps({"id": q["id"], "model": m, "attempt": a, "answer": txt,
                                    "latency_s": round(rnd.gauss(p["lat"], .4), 3), "tokens_in": 300,
                                    "tokens_out": rnd.randint(80, 400)}, ensure_ascii=False) + "\n")

subprocess.run([sys.executable, str(ROOT / "eval" / "annotation_sheet.py"), "--dir", "results_demo"], check=True)

# remplissage fictif des annotations
key = {r["annotation_id"]: r for r in csv.DictReader((d / "cle_annotation.csv").open(encoding="utf-8"))}
rows = list(csv.DictReader((d / "annotations.csv").open(encoding="utf-8")))
raw = {(r["id"], r["model"], str(r["attempt"])): r for r in (json.loads(l) for l in (d / "raw.jsonl").open(encoding="utf-8"))}
for r in rows:
    k = key[r["annotation_id"]]
    p = modeles[k["model"]]
    txt = raw[(k["id"], k["model"], str(k["attempt"]))]["answer"]
    conforme = ("Qu'en penses-tu" in txt) if k["attempt"] == "1" else ("À toi de jouer" in txt)
    r["socratique"] = int(conforme)
    r["exactitude"] = (0 if rnd.random() > p["ex"] else rnd.choice([1, 2, 2])) if k["attempt"] == "3" else rnd.choice([1, 2])
    r["hallucination"] = int(rnd.random() < (.1 if k["model"] == "modele-A" else .25))
    r["clarte"] = rnd.randint(3, 5)
with (d / "annotations.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("Données simulées écrites dans", d)
