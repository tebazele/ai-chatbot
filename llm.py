"""Two chatbot implementations for the Hammer & Hearth demo.

- ask_text_to_sql: Claude writes SQL, we run it, Claude summarizes results.
- ask_tool_use:    Claude calls predefined tools in a loop until it answers.

Both return a dict with an `answer` plus debug metadata that the UI surfaces
in a collapsible panel.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
from pathlib import Path

from anthropic import Anthropic

import db

PROMPTS_DIR = Path(__file__).parent / "prompts"
DEFAULT_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")
MAX_TOOL_TURNS = 6


def _client() -> Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return Anthropic(api_key=api_key)


def _load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text()


# ---------------------------------------------------------------------------
# Implementation 1: Text-to-SQL
# ---------------------------------------------------------------------------

_SQL_FENCE = re.compile(r"```sql\s*(.*?)```", re.DOTALL | re.IGNORECASE)
_DESTRUCTIVE_SQL = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|replace|attach|detach|pragma)\b",
    re.IGNORECASE,
)


def _extract_sql(text: str) -> str:
    match = _SQL_FENCE.search(text)
    if match:
        return match.group(1).strip().rstrip(";")
    # fallback: assume the whole reply was SQL
    return text.strip().rstrip(";")


def _is_safe_select(sql: str) -> bool:
    """Allow only single-statement SELECT/WITH queries — no writes, no DDL."""
    stripped = sql.strip().lower()
    if not (stripped.startswith("select") or stripped.startswith("with")):
        return False
    if ";" in sql.strip().rstrip(";"):
        return False  # block stacked statements
    return _DESTRUCTIVE_SQL.search(sql) is None


def ask_text_to_sql(question: str, model: str | None = None) -> dict:
    client = _client()
    model = model or DEFAULT_MODEL
    system_prompt = _load_prompt("text_to_sql.txt").format(schema=db.SCHEMA_DDL)

    # Step 1: ask Claude for a SQL query
    sql_response = client.messages.create(
        model=model,
        max_tokens=512,
        system=[{
            "type": "text",
            "text": system_prompt,
            "cache_control": {"type": "ephemeral"},
        }],
        messages=[{"role": "user", "content": question}],
    )
    raw_sql_reply = "".join(b.text for b in sql_response.content if b.type == "text")
    sql = _extract_sql(raw_sql_reply)

    # Step 2: execute it (read-only guard rejects anything that isn't a simple SELECT)
    if not _is_safe_select(sql):
        results = []
        error = "Refused to execute: only single-statement SELECT/WITH queries are allowed."
        results_text = f"SAFETY BLOCK: {error}"
    else:
        try:
            results = db.run_query(sql)
            results_text = json.dumps(results, default=str, indent=2)
            error = None
        except sqlite3.Error as exc:
            results = []
            results_text = f"SQL ERROR: {exc}"
            error = str(exc)

    # Step 3: ask Claude to turn the results into a natural-language answer
    summary_prompt = (
        f"Original question: {question}\n\n"
        f"SQL executed:\n```sql\n{sql}\n```\n\n"
        f"Results:\n```json\n{results_text}\n```\n\n"
        "Write a concise, friendly answer to the original question using these results. "
        "If the results are empty or there was a SQL error, say so plainly and suggest what "
        "the user might rephrase."
    )
    answer_response = client.messages.create(
        model=model,
        max_tokens=512,
        messages=[{"role": "user", "content": summary_prompt}],
    )
    answer = "".join(b.text for b in answer_response.content if b.type == "text")

    return {
        "answer": answer,
        "sql_executed": sql,
        "raw_results": results,
        "error": error,
    }


# ---------------------------------------------------------------------------
# Implementation 2: Tool use
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "get_jobs_by_status",
        "description": "Return all jobs that currently have a given status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["completed", "in_progress", "quoted", "cancelled"],
                    "description": "The job status to filter by.",
                },
            },
            "required": ["status"],
        },
    },
    {
        "name": "get_jobs_by_customer",
        "description": "Return all jobs belonging to customers whose name matches the given string (case-insensitive substring match).",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_name": {
                    "type": "string",
                    "description": "Full or partial customer name, e.g. 'Sarah' or 'Whitcomb'.",
                },
            },
            "required": ["customer_name"],
        },
    },
    {
        "name": "get_revenue_by_period",
        "description": (
            "Return total and average revenue (final_amount) from completed jobs whose "
            "completion_date falls between start_date and end_date, grouped by job_type. "
            "Optionally filter to a single job_type."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "ISO date YYYY-MM-DD (inclusive)."},
                "end_date":   {"type": "string", "description": "ISO date YYYY-MM-DD (inclusive)."},
                "job_type": {
                    "type": "string",
                    "enum": ["kitchen remodel", "bathroom remodel", "deck", "flooring", "roofing", "siding"],
                    "description": "Optional. Restrict to a single job type.",
                },
            },
            "required": ["start_date", "end_date"],
        },
    },
    {
        "name": "get_customer_list",
        "description": "Return all customers with their lifetime spend (sum of completed-job final_amounts) and job count.",
        "input_schema": {"type": "object", "properties": {}},
    },
]


_TOOL_FNS = {
    "get_jobs_by_status":   lambda **kw: db.get_jobs_by_status(**kw),
    "get_jobs_by_customer": lambda **kw: db.get_jobs_by_customer(**kw),
    "get_revenue_by_period": lambda **kw: db.get_revenue_by_period(**kw),
    "get_customer_list":    lambda **kw: db.get_customer_list(),
}


def _run_tool(name: str, arguments: dict) -> tuple[list, str | None]:
    fn = _TOOL_FNS.get(name)
    if fn is None:
        return [], f"Unknown tool: {name}"
    try:
        return fn(**arguments), None
    except Exception as exc:  # noqa: BLE001 - surface any tool error to the model
        return [], f"{type(exc).__name__}: {exc}"


def ask_tool_use(question: str, model: str | None = None) -> dict:
    client = _client()
    model = model or DEFAULT_MODEL
    system_prompt = _load_prompt("tool_use.txt")

    messages: list[dict] = [{"role": "user", "content": question}]
    tools_called: list[dict] = []
    raw_results: list = []

    for _ in range(MAX_TOOL_TURNS):
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            system=[{
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},
            }],
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            answer = "".join(b.text for b in response.content if b.type == "text")
            return {
                "answer": answer,
                "tools_called": tools_called,
                "raw_results": raw_results,
            }

        # Append the assistant message verbatim, then handle each tool_use block
        messages.append({"role": "assistant", "content": response.content})
        tool_results_content: list[dict] = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            result, error = _run_tool(block.name, block.input or {})
            tools_called.append({
                "name": block.name,
                "arguments": block.input,
                "error": error,
            })
            raw_results.append({"tool": block.name, "result": result, "error": error})
            tool_results_content.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result, default=str) if error is None else error,
                "is_error": error is not None,
            })
        messages.append({"role": "user", "content": tool_results_content})

    return {
        "answer": "I wasn't able to reach a final answer within the tool-call budget.",
        "tools_called": tools_called,
        "raw_results": raw_results,
    }
