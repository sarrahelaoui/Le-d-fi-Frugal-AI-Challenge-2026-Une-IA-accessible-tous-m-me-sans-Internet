"""Configuration loaded from environment variables and the project .env file."""
import os, pathlib

try:
    from dotenv import load_dotenv
except ModuleNotFoundError as exc:
    if exc.name != "dotenv":
        raise
    load_dotenv = None

_p = pathlib.Path(__file__).resolve().parent.parent / ".env"
if load_dotenv is not None:
    load_dotenv(dotenv_path=_p, encoding="utf-8-sig")
elif _p.exists():
    for _l in _p.read_text(encoding="utf-8-sig").splitlines():
        _l = _l.strip()
        if _l and not _l.startswith("#") and "=" in _l:
            _k, _v = _l.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"'))
E = os.environ.get
LLM_PROVIDER = E("LLM_PROVIDER", "gemini").strip().lower()  # gemini | openrouter | ollama
GEMINI_API_KEY = E("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = E("GEMINI_MODEL", "gemini-flash-lite-latest")
GEMINI_URL = E("GEMINI_URL", "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
OPENROUTER_API_KEY = E("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = E("OPENROUTER_MODEL", "google/gemini-2.5-flash").strip()
OPENROUTER_URL = E("OPENROUTER_URL", "https://openrouter.ai/api/v1").rstrip("/")
OLLAMA_URL = E("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = E("OLLAMA_MODEL", E("LLM_MODEL", "qwen2.5:0.5b"))
LLM_MODEL = {
    "gemini": GEMINI_MODEL,
    "openrouter": OPENROUTER_MODEL,
    "ollama": OLLAMA_MODEL,
}.get(LLM_PROVIDER, GEMINI_MODEL)
LLM_MODE = E("LLM_MODE", "fallback").lower()               # fallback (si incertain) | always
LLM_TIMEOUT = float(E("LLM_TIMEOUT", "25"))
_e = E("LLM_ENABLED", "").strip().lower()
_provider_key = {
    "gemini": GEMINI_API_KEY,
    "openrouter": OPENROUTER_API_KEY,
}.get(LLM_PROVIDER, "")
LLM_ENABLED = (_e == "true") if _e else bool(_provider_key)
