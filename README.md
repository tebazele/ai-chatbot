# Hammer & Hearth Renovations — QA Demo Chatbot

A minimal Flask chatbot that answers questions about a fictional home renovation
company's sales data. Built for a conference talk on QA for non-deterministic
systems: it ships **two** different chatbot implementations of the same task so
audiences can compare their behavior (and their failure modes).

## Two implementations

1. **Text-to-SQL** — Claude generates a SQLite query from the user's question,
   the app runs it, then Claude turns the results into a natural-language answer.
2. **Tool use** — Claude calls one of four predefined Python functions
   (`get_jobs_by_status`, `get_jobs_by_customer`, `get_revenue_by_period`,
   `get_customer_list`), Python executes it, results go back to Claude.

Toggle between the two in the UI. Each assistant reply has a collapsible
**"Show what the model did"** panel with the SQL or tool calls — that panel is
the whole point of the demo.

## Prerequisites

- **Python 3.11+** (for the chatbot itself).
- **Node.js 18+** (only needed if you want to run the promptfoo test suite — see [tests/README.md](tests/README.md)).

## Setup

```bash
python -m venv .venv
. .venv/Scripts/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then edit .env and add your key
python app.py

# (optional) install the promptfoo test harness
npm install
```

Open http://127.0.0.1:5000.

The SQLite database (`hammer_hearth.db`) is created and seeded automatically on
first run from `seed.sql`. Delete it any time to reset.

## Configuration

| Env var             | Default            | Notes                              |
| ------------------- | ------------------ | ---------------------------------- |
| `ANTHROPIC_API_KEY` | (required)         | Anthropic console key              |
| `ANTHROPIC_MODEL`   | `claude-sonnet-4-5`| Override to try other Claude models|

## Demo questions

Easy:
- "What's our average kitchen remodel cost?"
- "How many jobs are currently in progress?"
- "List all customers in Boise."

Slightly harder (good for showing model differences):
- "Which customers have spent the most with us?"
- "How much revenue did we book on bathroom remodels in 2024?"
- "How many jobs did we complete last quarter?" *(date math — watch each mode handle it differently)*
- "Who hasn't had any work done yet?"
- "What's our biggest job by quoted amount?"

Edge cases worth showing:
- "Show me Sarah's bathroom job." *(name disambiguation)*
- "What's our average kitchen remodel margin?" *(needs quoted vs final — model has to infer)*
- "Did anything get cancelled?" *(status filter)*

## Project layout

```
app.py             Flask routes
db.py              sqlite3 helpers + tool functions
llm.py             ask_text_to_sql / ask_tool_use
prompts/           Editable system prompts (.txt)
templates/index.html  Chat UI
static/style.css   Projector-friendly dark theme
seed.sql           Schema + ~20 rows of seed data
tests/             Promptfoo test suite (Node.js — see tests/README.md)
package.json       Node deps for promptfoo (devDependencies only)
```

## Tests

The promptfoo test harness lives in [`tests/`](tests/README.md) and is the
core teaching artifact for the talk. Quick start:

```bash
npm install                                    # one-time
npx promptfoo eval -c tests/promptfooconfig.yaml
npx promptfoo eval -c tests/promptfooconfig.yaml --repeat 5   # show drift
```

## Out of scope

No auth, no streaming, no multi-turn memory, no Python unit tests
(behavioral coverage is in promptfoo).
