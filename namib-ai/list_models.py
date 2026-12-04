"""Liste les modèles Gemini accessibles avec votre clé gratuite : python list_models.py"""
import json, urllib.request
from services import config
if not config.GEMINI_API_KEY: raise SystemExit("Renseignez GEMINI_API_KEY dans .env")
req = urllib.request.Request(config.GEMINI_URL + "/models?pageSize=100", headers={"x-goog-api-key": config.GEMINI_API_KEY})
for m in json.load(urllib.request.urlopen(req, timeout=20))["models"]:
    if "generateContent" in m.get("supportedGenerationMethods", []): print(m["name"].split("/")[-1])
