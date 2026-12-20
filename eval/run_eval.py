"""Interroge un ou plusieurs modèles sur le corpus et enregistre les résultats.

Usage :
    python eval/run_eval.py --models mistral-small-latest --attempts 1 3
    python eval/run_eval.py --models mistral-small-latest ollama:mistral --attempts 1 3
    python eval/run_eval.py --dry-run

Reprise automatique : les couples (question, modèle, tentative) déjà présents
dans results/raw.jsonl sont ignorés.
"""
import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app import SYSTEM_PROMPT, MISTRAL_API_URL  # noqa: E402

load_dotenv(ROOT / ".env")
QUESTIONS = ROOT / "data" / "questions.csv"
RAW = ROOT / "results" / "raw.jsonl"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
REFLEXION = "Je pense à ce que j'ai vu en cours, mais je ne suis pas sûr de bien m'en souvenir."


def build_messages(question, attempt):
    system = SYSTEM_PROMPT.replace("{attempt}", str(attempt))
    user = f"Réflexion : {REFLEXION}\nQuestion : {question}"
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def call_mistral(model, messages):
    key = os.environ.get("MISTRAL_API_KEY")
    if not key:
        raise RuntimeError("MISTRAL_API_KEY absente (voir .env)")
    t0 = time.perf_counter()
    r = requests.post(
        MISTRAL_API_URL,
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model, "messages": messages, "temperature": 0.4, "max_tokens": 700},
        timeout=60,
    )
    latency = time.perf_counter() - t0
    r.raise_for_status()
    data = r.json()
    usage = data.get("usage", {})
    return data["choices"][0]["message"]["content"], latency, usage.get("prompt_tokens"), usage.get("completion_tokens")


def call_ollama(model, messages):
    t0 = time.perf_counter()
    r = requests.post(
        OLLAMA_URL,
        json={"model": model, "messages": messages, "stream": False,
              "options": {"temperature": 0.4, "num_predict": 700}},
        timeout=300,
    )
    latency = time.perf_counter() - t0
    r.raise_for_status()
    data = r.json()
    return data["message"]["content"], latency, data.get("prompt_eval_count"), data.get("eval_count")


def call_model(name, messages):
    if name.startswith("ollama:"):
        return call_ollama(name.split(":", 1)[1], messages)
    return call_mistral(name, messages)


def load_done():
    done = set()
    if RAW.exists():
        for line in RAW.read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                if not d.get("error"):
                    done.add((d["id"], d["model"], d["attempt"]))
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["mistral-small-latest"])
    ap.add_argument("--attempts", nargs="+", type=int, default=[1, 3])
    ap.add_argument("--limit", type=int, default=None, help="n'utiliser que les n premières questions")
    ap.add_argument("--dry-run", action="store_true", help="liste les appels sans les faire")
    args = ap.parse_args()

    rows = list(csv.DictReader(QUESTIONS.open(encoding="utf-8")))[: args.limit]
    done = load_done()
    todo = [(r, m, a) for r in rows for m in args.models for a in args.attempts
            if (r["id"], m, a) not in done]
    print(f"{len(todo)} appels à faire ({len(done)} déjà enregistrés)")
    if args.dry_run:
        for r, m, a in todo[:5]:
            print(f"  {r['id']} | {m} | tentative {a}")
        return

    RAW.parent.mkdir(exist_ok=True)
    with RAW.open("a", encoding="utf-8") as out:
        for i, (r, m, a) in enumerate(todo, 1):
            rec = {"id": r["id"], "model": m, "attempt": a}
            try:
                text, lat, tin, tout = call_model(m, build_messages(r["question"], a))
                rec.update(answer=text, latency_s=round(lat, 3), tokens_in=tin, tokens_out=tout)
            except Exception as e:  # on garde la trace et on continue
                rec["error"] = str(e)
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out.flush()
            print(f"[{i}/{len(todo)}] {r['id']} {m} t{a} {'ERREUR' if 'error' in rec else 'ok'}")
            time.sleep(1)  # limite de débit du palier gratuit


if __name__ == "__main__":
    main()
