"""Vérifie le corpus de réflexions : complétude, longueur minimale, équilibre, doublons."""
import csv
import sys
from collections import Counter
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "data" / "reflexions_a_ecrire.csv"
rows = list(csv.DictReader(p.open(encoding="utf-8")))
vides = [r["id_reflexion"] for r in rows if not r["reflexion"].strip()]
courtes = [r["id_reflexion"] for r in rows if r["reflexion"].strip() and len(r["reflexion"].strip()) < 15]
vus, dupl = {}, []
for r in rows:
    t = r["reflexion"].strip().lower()
    if t:
        if t in vus:
            dupl.append((vus[t], r["id_reflexion"]))
        vus[t] = r["id_reflexion"]
sans_auteur = [r["id_reflexion"] for r in rows if r["reflexion"].strip() and not r["auteur"].strip()]
print(f"{len(rows)} lignes, {len(rows) - len(vides)} remplies, {len(vides)} à écrire")
print("Équilibre :", dict(Counter(r["label"] for r in rows if r["reflexion"].strip())))
print("Types remplis :", dict(Counter(r["type"] for r in rows if r["reflexion"].strip())))
for nom, l in [("Trop courtes (< 15 caractères)", courtes), ("Doublons", dupl), ("Sans auteur", sans_auteur)]:
    print(f"{nom} : {l if l else 'aucune'}")
sys.exit(1 if courtes or dupl else 0)
