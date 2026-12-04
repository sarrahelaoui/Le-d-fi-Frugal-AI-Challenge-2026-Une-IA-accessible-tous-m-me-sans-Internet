import os, pathlib
def load_env():  # lit .env sans dépendance externe
    p = pathlib.Path(__file__).parent / ".env"
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            if "=" in l and not l.strip().startswith("#"):
                k, v = l.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"'))
load_env()
from flask import Flask, jsonify, request, render_template, send_from_directory
from services import assistant, mission, alerts
app = Flask(__name__)

@app.get("/")
def index(): return render_template("index.html")

@app.get("/service-worker.js")
def sw():
    r = send_from_directory("static", "service-worker.js"); r.headers["Service-Worker-Allowed"] = "/"; return r

@app.get("/api/faq")
def faq(): return jsonify(assistant.RAW)

@app.get("/api/status")
def status():
    s = mission.get_state(); return jsonify({"state": s, "alerts": alerts.get_alerts(s), "llm": assistant.llm_enabled()})

@app.post("/api/state")
def state():
    mission.set_state(request.get_json(silent=True) or {}); return status()

@app.post("/api/chat")
def chat():
    d = request.get_json(silent=True) or {}
    q = str(d.get("q", ""))[:300].strip()
    if not q: return jsonify({"error": "empty"}), 400
    h = d.get("history") if isinstance(d.get("history"), list) else []
    return jsonify(assistant.answer(q, d.get("lang", "en"), mission.get_state(), h))

if __name__ == "__main__": app.run(debug=True)
