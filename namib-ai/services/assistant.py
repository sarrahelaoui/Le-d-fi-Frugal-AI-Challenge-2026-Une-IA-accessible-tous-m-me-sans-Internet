"""Assistant frugal : local par défaut, LLM gratuit (Gemini free tier ou Ollama) en option.
1) petites réponses de conversation (_talk) + classifieur TF-IDF local + mots-clés multilingues
2) option : SLM open source local (Ollama, gratuit, sans clé) utilisé seulement si le classifieur est incertain,
   contraint à répondre à partir du contexte (FAQ + état des capteurs). Sinon : refus honnête de deviner."""
import json, logging, re, unicodedata, pathlib, joblib, urllib.request
from services import config
B = pathlib.Path(__file__).resolve().parent.parent
RAW = json.loads((B / "data/faq.json").read_text(encoding="utf-8"))
FAQ = {k: v for k, v in RAW.items() if not k.startswith("_")}
TALK = RAW.get("_talk", {})
try: MODEL = joblib.load(B / "models/namib_model.joblib")
except Exception: MODEL = None
UNSURE = {"en": "I am not sure. I prefer not to guess: call HQ or rephrase.",
          "fr": "Je ne suis pas sûr. Je préfère ne pas inventer : appelez le QG ou reformulez.",
          "ar": "لست متأكداً ولا أريد التخمين: اتصل بالمقر أو أعد الصياغة."}
LANGS = {"en": "English", "fr": "French", "ar": "Arabic"}

def llm_enabled(): return config.LLM_ENABLED

def tokens(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = re.sub(r"[\u0300-\u036f\u064b-\u065f]", "", t)
    return re.findall(r"\w+", t)

def kw_intent(q):
    tk, best, bs = tokens(q), None, 0
    for i, f in FAQ.items():
        ks = set(tokens(f["kw"]))
        s = sum(1 for w in tk if w in ks)
        if s > bs: best, bs = i, s
    return best

def talk(q, lang):
    qn = " " + " ".join(tokens(q)) + " "
    for t in TALK.values():
        if any(" " + " ".join(tokens(p)) + " " in qn for p in t["kw"]): return t[lang]
    return None

def _post(url, body, headers):
    req = urllib.request.Request(url, json.dumps(body).encode(), dict(headers, **{"Content-Type": "application/json"}))
    with urllib.request.urlopen(req, timeout=config.LLM_TIMEOUT) as r:
        return json.load(r)

def llm_answer(q, lang, state, history):
    """Gemini, OpenRouter, or Ollama. On failure, the local fallback remains available."""
    ctx = "\n".join("- " + f[lang].format_map(state) for i, f in FAQ.items() if i != "snake_alert")
    ctx += "\n- " + FAQ["snake_alert"][lang if state["snake"] else lang + "_no"].format_map(state)
    system = ("You are Namib AI, the assistant of a desert explorer. Use the CONTEXT below for facts about the mission. "
              "If the answer is not in the context, say you are not sure and advise to contact HQ. "
              "Never invent medical advice. Reply in %s, in at most 3 short sentences.\nCONTEXT:\n%s" % (LANGS[lang], ctx))
    hist = [(m["role"], str(m["content"])[:300]) for m in (history or [])[-6:]
            if isinstance(m, dict) and m.get("role") in ("user", "assistant") and "content" in m]
    try:
        if config.LLM_PROVIDER == "gemini":
            if not config.GEMINI_API_KEY: return None
            turns = [{"role": "user" if r == "user" else "model", "parts": [{"text": c}]} for r, c in hist]
            turns.append({"role": "user", "parts": [{"text": q}]})
            d = _post("%s/models/%s:generateContent" % (config.GEMINI_URL, config.GEMINI_MODEL),
                      {"system_instruction": {"parts": [{"text": system}]}, "contents": turns,
                       "generationConfig": {"temperature": 0.2, "maxOutputTokens": 250}},
                      {"x-goog-api-key": config.GEMINI_API_KEY})
            return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"]).strip() or None
        if config.LLM_PROVIDER == "openrouter":
            if not config.OPENROUTER_API_KEY: return None
            msgs = [{"role": "system", "content": system}] + [{"role": r, "content": c} for r, c in hist] + [{"role": "user", "content": q}]
            d = _post(config.OPENROUTER_URL + "/chat/completions",
                      {"model": config.OPENROUTER_MODEL, "messages": msgs,
                       "temperature": 0.2, "max_tokens": 800,
                       "reasoning": {"effort": "low"}},
                      {"Authorization": "Bearer " + config.OPENROUTER_API_KEY})
            choices = d.get("choices") or []
            message = choices[0].get("message") if choices else None
            content = message.get("content") if isinstance(message, dict) else None
            if isinstance(content, str): return content.strip() or None
            if isinstance(content, list):
                text = "".join(part.get("text", "") for part in content
                               if isinstance(part, dict) and isinstance(part.get("text"), str))
                return text.strip() or None
            logging.warning("OpenRouter returned no text content for model %s", config.OPENROUTER_MODEL)
            return None
        msgs = [{"role": "system", "content": system}] + [{"role": r, "content": c} for r, c in hist] + [{"role": "user", "content": q}]
        d = _post(config.OLLAMA_URL + "/api/chat", {"model": config.OLLAMA_MODEL, "stream": False,
                  "options": {"temperature": 0.2, "num_predict": 150}, "messages": msgs}, {})
        return d["message"]["content"].strip() or None
    except Exception as exc:
        logging.warning("LLM request failed for provider %s: %s", config.LLM_PROVIDER, exc)
        return None

def answer(q, lang, state, history=None):
    global MODEL
    lang = lang if lang in UNSURE else "en"
    if config.LLM_ENABLED and config.LLM_MODE == "always":
        a = llm_answer(q, lang, state, history)
        if a: return {"answer": a, "intent": "llm", "confidence": 0.5, "source": "llm:" + config.LLM_MODEL}
    t = talk(q, lang)
    if t: return {"answer": t, "intent": "talk", "confidence": 1.0}
    intent, conf = None, 0.0
    if MODEL is not None:
        try:
            p = MODEL.predict_proba([q])[0]; k = p.argmax(); intent, conf = MODEL.classes_[k], float(p[k])
        except (AttributeError, TypeError, ValueError) as exc:
            logging.warning("Local intent model failed; using keyword/LLM fallback: %s", exc)
            MODEL = None
    k2 = kw_intent(q)
    if k2 and (lang != "en" or conf < 0.45): intent, conf = k2, max(conf, 0.6)
    if not intent or conf < 0.3:
        if config.LLM_ENABLED:
            a = llm_answer(q, lang, state, history)
            if a: return {"answer": a, "intent": "llm", "confidence": 0.5, "source": "llm:" + config.LLM_MODEL}
        return {"answer": UNSURE[lang], "intent": None, "confidence": round(conf, 2)}
    f = FAQ[intent]
    key = lang + "_no" if intent == "snake_alert" and not state["snake"] and (lang + "_no") in f else lang
    return {"answer": f[key].format_map(state), "intent": intent, "confidence": round(conf, 2)}
