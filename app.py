"""Flask app for the Hammer & Hearth Renovations chatbot demo."""
from __future__ import annotations

import os
import sys
import traceback

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

import db  # noqa: E402  (load_dotenv must run before importing modules that read env)
import llm  # noqa: E402


app = Flask(__name__)
db.init_db()

EXAMPLE_QUESTIONS = [
    "What's our average kitchen remodel cost?",
    "Which customers have spent the most with us?",
    "How many jobs did we complete in 2024?",
    "What jobs are currently in progress?",
    "Show me all of Priya's jobs.",
    "How much revenue did we book on bathroom remodels last year?",
]


@app.route("/")
def index():
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")
    return render_template("index.html", examples=EXAMPLE_QUESTIONS, model=model)


@app.route("/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get("question") or "").strip()
    mode = payload.get("mode") or "text_to_sql"

    if not question:
        return jsonify({"error": "Empty question."}), 400
    if mode not in ("text_to_sql", "tool_use"):
        return jsonify({"error": f"Unknown mode: {mode}"}), 400

    try:
        if mode == "text_to_sql":
            result = llm.ask_text_to_sql(question)
        else:
            result = llm.ask_tool_use(question)
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 500
    except Exception as exc:  # noqa: BLE001 - demo, surface anything useful
        traceback.print_exc()
        return jsonify({"error": f"{type(exc).__name__}: {exc}"}), 500

    return jsonify({"mode": mode, **result})


if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print(
            "ERROR: ANTHROPIC_API_KEY is not set. "
            "Copy .env.example to .env and add your key.",
            file=sys.stderr,
        )
        sys.exit(1)
    app.run(host="127.0.0.1", port=5000, debug=False)
