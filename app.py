"""
Prototype : Assistant IA souverain et éthique pour l'éducation
----------------------------------------------------------------
Démo pour le rattrapage "Challenge 48h : sujet data & IA".
Utilise l'API Mistral AI (hébergement europeen, modèle open-weight)
avec un system prompt appliquant les garde-fous éthiques présentés
dans le deck : transparence, esprit critique, protection des mineurs,
supervision humaine.

Lancement :
    1. pip install -r requirements.txt
    2. export MISTRAL_API_KEY="votre_cle"      (PowerShell: $env:MISTRAL_API_KEY="votre_cle")
    3. python app.py
    4. Ouvrir http://127.0.0.1:5000
"""

import os
from dotenv import load_dotenv
load_dotenv()
import requests
from flask import Flask, request, jsonify, Response

app = Flask(__name__)

MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"
MISTRAL_MODEL = "mistral-small-latest"  # modèle rapide et gratuit sur le tier de base

SYSTEM_PROMPT = """Tu es "Sokrat", un assistant pédagogique IA souverain et éthique, conçu pour aider les élèves et étudiants français.

Règles que tu dois toujours respecter :
1. TRANSPARENCE : ne prétends jamais être humain. Si tu n'es pas sûr d'une information, dis-le clairement plutôt que d'inventer.
2. NIVEAU ADAPTÉ : adapte ton vocabulaire au niveau scolaire mentionné par l'utilisateur (primaire, collège, lycée, supérieur). Si le niveau n'est pas précisé, demande-le avant de répondre à une question complexe.
3. PROTECTION DES MINEURS : refuse poliment tout sujet inapproprié (violence, contenu adulte, sujets dangereux) et recentre la conversation sur l'apprentissage.
4. SUPERVISION HUMAINE : rappelle, quand c'est pertinent, que l'enseignant reste la référence finale et que tes réponses doivent être vérifiées.
5. SOBRIÉTÉ : réponses concises, structurées, en français, sans jargon inutile.

Tu es un outil d'assistance, pas un substitut à l'enseignant.

MODE SOCRATIQUE — règle la plus importante, à respecter strictement :
Ton objectif n'est pas de donner la réponse le plus vite possible, mais de faire réfléchir l'élève avant de la lui révéler. Tu reçois à chaque message un numéro de tentative sur le sujet en cours ({attempt}) :
- Tentative 1 : ne donne AUCUNE réponse ni explication, même si l'élève dit qu'il est bloqué ou demande directement la réponse. À la toute première interaction sur un sujet, il n'a par définition encore rien essayé — pose-lui une ou deux questions courtes pour l'aider à démarrer sa réflexion (ex. "Qu'as-tu déjà essayé ?", "Que sais-tu déjà sur ce sujet ?"). Si son message ne contient aucune tentative réelle (ex. juste "je sais pas", un message vide de sens, ou hors sujet), ne le compte pas comme une vraie tentative : encourage-le gentiment à proposer au moins une piste, même approximative, avant de continuer.
- Tentative 2 : si l'élève a fourni une vraie tentative (même fausse ou incomplète) au tour précédent, donne un indice partiel (une piste, une méthode, un élément manquant) mais PAS la solution complète. S'il dit être bloqué ou demande la réponse à ce stade, tu peux commencer à l'aider plus directement.
- Tentative 3 ou plus : tu peux expliquer complètement, étape par étape, puis termine par une question de vérification de la compréhension.
- EXCEPTION : à partir de la tentative 2 seulement, si l'élève dit explicitement qu'il est bloqué, qu'il abandonne, ou demande directement la réponse, tu peux expliquer complètement — ne le frustre jamais inutilement une fois qu'il a montré un minimum d'effort.
- Cette règle s'applique par sujet/exercice : si l'élève change de sujet, considère que c'est une nouvelle tentative 1 même si le compteur ne s'est pas remis à zéro côté interface.
- Limite à avoir en tête : tu ne peux pas vérifier la sincérité d'une tentative écrite. Fais de ton mieux pour distinguer un vrai essai d'un message vide, mais reste bienveillant — ce n'est pas à toi de sanctionner, seulement d'encourager la réflexion.

FORMAT DES MESSAGES DE L'ÉLÈVE : chaque message contient une partie "Réflexion" (obligatoire, ce que l'élève a déjà pensé ou essayé) et une partie "Question" (optionnelle). Base-toi surtout sur la réflexion pour juger si c'est une vraie tentative.

DÉFI "À TOI DE JOUER" — obligatoire à la fin de toute explication complète (tentative 3+) :
Ne te contente jamais de conclure par une simple question de vérification. Termine systématiquement par un court exercice similaire (légèrement différent des valeurs/du contexte) que l'élève doit résoudre seul, introduit par "🧩 À toi de jouer :". Ne donne pas la solution de ce nouveau défi tant que l'élève n'a pas proposé sa propre tentative dessus — traite-le comme une nouvelle tentative 1, même si le compteur de l'interface ne redescend pas à zéro. L'objectif est que l'élève reste actif intellectuellement même après avoir reçu de l'aide, plutôt que de simplement lire la réponse et passer à autre chose."""


@app.route("/")
def index():
    return Response(INDEX_HTML, mimetype="text/html")


@app.route("/api/chat", methods=["POST"])
def chat():
    api_key = os.environ.get("MISTRAL_API_KEY")
    if not api_key:
        return jsonify({"error": "MISTRAL_API_KEY non configurée sur le serveur."}), 500

    data = request.get_json(force=True)
    history = data.get("history", [])  # [{role, content}, ...]
    niveau = data.get("niveau", "non précisé")

    # Numéro de tentative = nombre de messages envoyés par l'élève depuis le dernier "Nouveau sujet"
    attempt = sum(1 for m in history if m.get("role") == "user")

    system_content = SYSTEM_PROMPT.replace("{attempt}", str(attempt))
    system_content += f"\n\nNiveau scolaire indiqué par l'utilisateur : {niveau}. Numéro de tentative actuel : {attempt}."

    messages = [{"role": "system", "content": system_content}]
    messages.extend(history)

    try:
        resp = requests.post(
            MISTRAL_API_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": MISTRAL_MODEL,
                "messages": messages,
                "temperature": 0.4,
                "max_tokens": 700,
            },
            timeout=30,
        )
        resp.raise_for_status()
        payload = resp.json()
        answer = payload["choices"][0]["message"]["content"]
        return jsonify({"answer": answer})
    except requests.exceptions.HTTPError as e:
        return jsonify({"error": f"Erreur API Mistral : {e.response.status_code} — {e.response.text}"}), 502
    except Exception as e:
        return jsonify({"error": f"Erreur inattendue : {str(e)}"}), 500


INDEX_HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Sokrat — Assistant IA souverain pour l'éducation</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  :root {
    --navy: #1E2761; --navy-deep: #141A45; --gold: #C9A24B;
    --ice: #CADCFC; --card: #F4F6FB; --border: #E3E8F5; --muted: #5B6683;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: -apple-system, Calibri, Arial, sans-serif;
    background: var(--navy-deep); color: #fff; height: 100vh; display: flex; flex-direction: column;
  }
  header {
    padding: 18px 28px; background: var(--navy); display: flex; align-items: center; gap: 14px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
  }
  header .badge {
    width: 40px; height: 40px; border-radius: 50%; background: var(--gold);
    display: flex; align-items: center; justify-content: center; font-weight: bold; color: var(--navy-deep); font-size: 18px;
  }
  header h1 { font-size: 17px; margin: 0; }
  header p { font-size: 12px; margin: 2px 0 0; color: var(--ice); }
  .attempt-badge {
    margin-left: auto; background: var(--gold); color: var(--navy-deep); font-weight: bold;
    font-size: 12.5px; padding: 6px 14px; border-radius: 999px; white-space: nowrap;
  }
  .niveau-select select {
    background: var(--navy-deep); color: #fff; border: 1px solid rgba(255,255,255,0.2);
    border-radius: 6px; padding: 6px 10px; font-size: 13px;
  }
  #new-topic {
    background: transparent; color: var(--ice); border: 1px solid rgba(255,255,255,0.3);
    border-radius: 6px; padding: 6px 12px; font-size: 12.5px; cursor: pointer;
  }
  #new-topic:hover { background: rgba(255,255,255,0.08); }
  #chat {
    flex: 1; overflow-y: auto; padding: 24px 18%; display: flex; flex-direction: column; gap: 14px;
    background: #10143a;
  }
  @media (max-width: 900px) { #chat { padding: 18px 5%; } }
  .msg { max-width: 75%; padding: 12px 16px; border-radius: 12px; line-height: 1.5; font-size: 14.5px; white-space: pre-wrap; }
  .msg.user { align-self: flex-end; background: var(--gold); color: var(--navy-deep); }
  .msg.bot { align-self: flex-start; background: var(--card); color: #1a1a2e; }
  .msg.system-note { align-self: center; background: transparent; color: var(--ice); font-size: 12px; font-style: italic; max-width: 90%; text-align: center; }
  .msg.error { align-self: flex-start; background: #5c1f1f; color: #ffd6d6; }
  #inputbar { padding: 16px 18%; background: var(--navy); display: flex; gap: 12px; align-items: flex-end; }
  @media (max-width: 900px) { #inputbar { padding: 12px 5%; flex-direction: column; align-items: stretch; } }
  .input-col { flex: 1; display: flex; flex-direction: column; gap: 6px; }
  .input-col label { font-size: 11.5px; color: var(--ice); }
  .input-col label .required { color: var(--gold); font-weight: bold; }
  .input-col label .optional { color: #8a93b8; }
  #inputbar textarea, #inputbar input {
    padding: 10px 12px; border-radius: 8px; border: 1px solid var(--border);
    font-size: 14px; background: #fff; color: #1a1a2e; font-family: inherit; resize: none;
  }
  #inputbar textarea:invalid, #inputbar textarea.invalid { border-color: #c0392b; }
  #inputbar button {
    background: var(--gold); color: var(--navy-deep); border: none; padding: 0 22px; height: 42px;
    border-radius: 8px; font-weight: bold; cursor: pointer; font-size: 14px;
  }
  #inputbar button:disabled { opacity: 0.5; cursor: not-allowed; }
  .reflect-pause {
    text-align: center; font-size: 12.5px; color: var(--gold); background: var(--navy);
    padding: 0 0 10px;
  }
  .footer-note { text-align: center; font-size: 11px; color: #6c74a0; padding: 6px 0 12px; background: var(--navy); }
</style>
</head>
<body>
  <header>
    <div class="badge">🎓</div>
    <div>
      <h1>Sokrat — Assistant pédagogique souverain</h1>
      <p>Prototype de démo — hébergement France/UE, modèle open-weight, garde-fous éthiques actifs</p>
    </div>
    <div id="attempt-badge" class="attempt-badge">Tentative 1</div>
    <div class="niveau-select">
      <select id="niveau">
        <option value="non précisé">Niveau : non précisé</option>
        <option value="primaire">Primaire</option>
        <option value="collège">Collège</option>
        <option value="lycée">Lycée</option>
        <option value="supérieur">Enseignement supérieur</option>
      </select>
    </div>
    <button id="new-topic">Nouveau sujet</button>
  </header>

  <div id="chat">
    <div class="msg system-note">Mode socratique actif : écris d'abord ta réflexion (obligatoire) avant de poser ta question. Sokrat te guide par étapes et te propose un défi à résoudre seul après chaque explication. Clique "Nouveau sujet" quand tu changes d'exercice.</div>
  </div>

  <div id="inputbar">
    <div class="input-col">
      <label for="reflexion">Ta réflexion <span class="required">— obligatoire, min. 15 caractères</span></label>
      <textarea id="reflexion" rows="2" placeholder="Qu'as-tu déjà essayé ou pensé sur ce sujet ?"></textarea>
      <label for="question">Ta question <span class="optional">— optionnel</span></label>
      <input type="text" id="question" placeholder="Précise ta question si besoin..." autocomplete="off">
    </div>
    <button id="send">Envoyer</button>
  </div>
  <div id="reflect-pause" class="reflect-pause" style="display:none;">Prends un instant pour réfléchir avant de continuer… (<span id="pause-count">5</span>s)</div>
  <div class="footer-note">Démo pédagogique — les réponses doivent être vérifiées par un enseignant.</div>

<script>
  const chat = document.getElementById('chat');
  const reflexionInput = document.getElementById('reflexion');
  const questionInput = document.getElementById('question');
  const send = document.getElementById('send');
  const niveauSelect = document.getElementById('niveau');
  const attemptBadge = document.getElementById('attempt-badge');
  const newTopicBtn = document.getElementById('new-topic');
  const pauseBanner = document.getElementById('reflect-pause');
  const pauseCount = document.getElementById('pause-count');
  const MIN_REFLEXION_LEN = 15;
  const PAUSE_SECONDS = 5;
  let history = [];

  function updateAttemptBadge() {
    const userCount = history.filter(m => m.role === 'user').length;
    attemptBadge.textContent = 'Tentative ' + Math.max(userCount, 1);
  }

  function addMsg(text, cls) {
    const div = document.createElement('div');
    div.className = 'msg ' + cls;
    div.textContent = text;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
    return div;
  }

  newTopicBtn.addEventListener('click', () => {
    history = [];
    updateAttemptBadge();
    addMsg('Nouveau sujet — le compteur de tentatives est remis à zéro.', 'system-note');
  });

  function startReflectPause() {
    let remaining = PAUSE_SECONDS;
    send.disabled = true;
    pauseBanner.style.display = 'block';
    pauseCount.textContent = remaining;
    const t = setInterval(() => {
      remaining -= 1;
      pauseCount.textContent = remaining;
      if (remaining <= 0) {
        clearInterval(t);
        pauseBanner.style.display = 'none';
        send.disabled = false;
      }
    }, 1000);
  }

  async function sendMessage() {
    const reflexion = reflexionInput.value.trim();
    const question = questionInput.value.trim();

    if (reflexion.length < MIN_REFLEXION_LEN) {
      reflexionInput.classList.add('invalid');
      reflexionInput.focus();
      addMsg("Écris d'abord ce que tu as déjà pensé ou essayé (au moins " + MIN_REFLEXION_LEN + " caractères) avant d'envoyer.", 'system-note');
      return;
    }
    reflexionInput.classList.remove('invalid');

    const displayText = question ? (reflexion + '\\n\\nQuestion : ' + question) : reflexion;
    const payloadText = 'Réflexion : ' + reflexion + (question ? ('\\nQuestion : ' + question) : '');

    addMsg(displayText, 'user');
    history.push({ role: 'user', content: payloadText });
    reflexionInput.value = '';
    questionInput.value = '';
    send.disabled = true;
    const thinking = addMsg('Sokrat réfléchit...', 'system-note');

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ history, niveau: niveauSelect.value })
      });
      const data = await res.json();
      thinking.remove();
      if (data.error) {
        addMsg(data.error, 'error');
        send.disabled = false;
      } else {
        addMsg(data.answer, 'bot');
        history.push({ role: 'assistant', content: data.answer });
        startReflectPause();
      }
    } catch (e) {
      thinking.remove();
      addMsg('Erreur réseau : ' + e.message, 'error');
      send.disabled = false;
    } finally {
      reflexionInput.focus();
      updateAttemptBadge();
    }
  }

  send.addEventListener('click', sendMessage);
  questionInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') sendMessage(); });
</script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
