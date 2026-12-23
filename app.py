"""Franchise Helpdesk: serves the chat page and calls Gemini. The API key stays on the server."""
import logging
import os
import time
from collections import defaultdict, deque
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from google import genai

load_dotenv()
log = logging.getLogger("helpdesk")
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
PROMPT = (Path(__file__).parent / "prompt.txt").read_text(encoding="utf-8")
# Tried in order, so a busy model does not break the chat.
MODELS = [os.getenv("GEMINI_MODEL", "gemini-3.6-flash"), "gemini-3.5-flash-lite"]
hits: dict[str, deque] = defaultdict(deque)


def limited(who: str, limit: int = 15, window: int = 60) -> bool:
    now, q = time.time(), hits[who]
    while q and now - q[0] > window:
        q.popleft()
    q.append(now)
    return len(q) > limit


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.post("/chat")
def chat():
    if limited(request.remote_addr or "?"):
        return jsonify(error="Too many requests"), 429
    data = request.get_json(silent=True)
    messages = data.get("messages") if isinstance(data, dict) else None
    ok = (isinstance(messages, list) and 0 < len(messages) <= 13 and all(
        isinstance(m, dict) and m.get("role") in ("user", "assistant")
        and isinstance(m.get("content"), str) and len(m["content"]) <= 4000 for m in messages)
        and messages[-1]["role"] == "user")
    if not ok:
        return jsonify(error="Bad request"), 400
    contents = [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]}
                for m in messages]
    for model in MODELS:
        try:
            client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
            reply = client.models.generate_content(
                model=model, contents=contents, config={"system_instruction": PROMPT})
            if reply.text:
                return jsonify(text=reply.text)
            log.warning("Empty reply from %s", model)
        except Exception:
            log.exception("Gemini request failed with %s", model)
    return jsonify(error="AI unavailable"), 502


if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", "5000")))
