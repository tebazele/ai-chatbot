"""Promptfoo Python custom provider for the text-to-SQL chatbot mode.

Promptfoo invokes this script as a subprocess, calls call_api(prompt, options, context),
and reads a JSON dict from the return value. Spec: https://www.promptfoo.dev/docs/providers/python/
"""
from __future__ import annotations

import sys
import traceback
from pathlib import Path

# Make the project root importable so `import llm` works no matter where
# promptfoo is invoked from.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(_PROJECT_ROOT / ".env")

import llm  # noqa: E402


def call_api(prompt: str, options: dict, context: dict) -> dict:
    try:
        result = llm.ask_text_to_sql(prompt)
    except Exception as exc:  # noqa: BLE001 - surface any error in promptfoo's format
        return {
            "output": "",
            "error": f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}",
        }

    return {
        "output": result["answer"],
        "metadata": {
            "sql_executed": result.get("sql_executed"),
            "raw_results": result.get("raw_results"),
            "sql_error": result.get("error"),
        },
    }
