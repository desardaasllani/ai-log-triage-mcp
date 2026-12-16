# ai-log-triage-mcp

![CI](https://github.com/desardaasllani/ai-log-triage-mcp/actions/workflows/ci.yml/badge.svg)

An AI Ops log-triage assistant that combines a **FastAPI** mock service, **SQLite** log persistence, and a custom **Model Context Protocol (MCP)** server so **VS Code Copilot Agent Mode** can query live error logs, detect spikes, and draft incident summaries.

## Demo
<img width="1512" height="949" alt="AI Log Triage" src="https://github.com/user-attachments/assets/8ca4de5c-c406-4b7a-8e50-11d658fc62a6" />

## Architecture

FastAPI Service (app/main.py) -> SQLite (logs.db) <- MCP Server (mcp_server.py) <- VS Code Copilot (Agent Mode)

- **`app/db.py`** — SQLite schema initialization, log insertion, and error-query helpers.
- **`app/main.py`** — Mock API service (`/health`, `/checkout?fail=true`, `/logs/errors`) that persists structured request logs.
- **`app/seed_logs.py`** — Generates realistic baseline traffic alongside simulated `500` (`/checkout`) and `401` (`/login`) error spikes.
- **`mcp_server.py`** — Custom stdio MCP server exposing incident-triage tools to Copilot.
- **`tests/test_api.py`** — `pytest` suite validating API endpoints and database isolation using a temporary SQLite DB.
- **`.github/workflows/ci.yml`** — GitHub Actions workflow running `python -m pytest -v` on every push and pull request to `main`.

## MCP Tools

| Tool | Description |
| :--- | :--- |
| `get_recent_errors(limit=10)` | Returns the most recent error logs (`status_code >= 400` or `level = 'ERROR'`). |
| `detect_error_spikes(window_minutes=15)` | Groups errors within the last `N` minutes by endpoint, status code, and message to surface active spikes. |
| `search_logs(keyword, limit=20)` | Searches log messages and endpoints for a given term (e.g., `"timeout"`, `"/login"`). |

## Quick Start

1. Install dependencies: `pip install -r requirements.txt`
2. Seed sample logs: `python -m app.seed_logs`
3. Run the FastAPI service (optional): `uvicorn app.main:app --reload`
4. Open **Copilot Chat** in **Agent** mode with `.vscode/mcp.json` configured and ask:
   > *"Check for any error spikes in the last 15 minutes and draft a short incident summary."*

## Running Tests

Run: `python -m pytest -v`

## License

MIT License
