import json
import os
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs", "agent_logs.txt")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

def clean_answer(raw):
    """Normalize LLM output."""
    if isinstance(raw, dict):
        return raw.get("result") or raw.get("answer") or str(raw)
    return str(raw)

def log_interaction(prompt, answer):
    ts = datetime.utcnow().isoformat()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": ts, "q": prompt, "a": answer}) + "\n")

def detect_layer(query):
    q = query.lower()
    if "postgres" in q or "chapter" in q or q.endswith(".pdf"):
        return "book"
    if "frontend" in q or "react" in q:
        return "frontend"
    if "backend" in q or "spring" in q or "java" in q:
        return "backend"
    return None

def wrap_prompt(query, layer=None, mode="normal"):
    header = f"Mode: {mode}\n"
    if layer:
        header += f"Layer: {layer}\n"
    return header + query
