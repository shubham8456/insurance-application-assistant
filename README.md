# Insurance Application Smart Assistant (Monorepo)

This monorepo contains two FastAPI services:

- `user-client`: user auth, insurance applications, SQLite DB, and static HTML/CSS/JS UI.
- `smart-assistant`: LangGraph + Ollama-powered AI form-filling assistant for insurance applications.

## Quick start

1. Copy `.env.example` to `.env` and adjust if needed.
2. From repo root:
```bash
docker compose build
docker compose up -d
```

3. Pull model inside `ollama` container (once):
```bash
docker exec -it <ollama-container-id> ollama pull gemma2:2b
```

4. Open `http://localhost:8000` for the UI.

- `user-client` API: `http://localhost:8000/docs`
- `smart-assistant` API: `http://localhost:8100/docs`

DB is SQLite for POC; ORM is structured to allow later move to Postgres/MySQL.
Ollama model name is configured via `.env` (`OLLAMA_MODEL_NAME`).

