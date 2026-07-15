# AI-First CRM HCP Module

A demonstration project for an AI-first healthcare CRM interaction logger. The app is built with:

- React + Redux for a structured interaction log and conversational chat interface
- FastAPI backend for interaction persistence and AI orchestration
- LangGraph as the agent framework
- Groq gemma2-9b-it for LLM summarization and assistant responses
- SQLAlchemy-backed SQL persistence with SQLite by default and PostgreSQL/MySQL support via `DATABASE_URL`
- Google Inter font for UI styling

## Project structure

- `src/` – React UI, Redux state, components
- `backend/` – FastAPI backend, LangGraph agent, SQLAlchemy database
- `backend/app/agent.py` – LangGraph workflow and Groq-based summarization
- `backend/app/database.py` – SQL model and persistence layer

## Setup

1. Open a terminal in `C:\Users\PADDU\Desktop\hcp-crm-ai-first`
2. Install frontend dependencies:

```bash
npm install
```

3. Install backend dependencies:

```bash
python -m pip install -r backend/requirements.txt
```

4. Create `.env` from `.env.example` and add your Groq API key. Optional: set `DATABASE_URL` for Postgres/MySQL.

## Run

Start the backend:

```bash
python backend/main.py
```

Start the frontend:

```bash
npm run dev
```

The frontend is configured to proxy `/api` requests to `http://127.0.0.1:8000`.

## Notes

- The app currently supports interaction logging through a structured form and a conversational chat interface.
- `backend/app/agent.py` routes chat requests through LangGraph and can call tools to log interactions, recommend follow-up actions, or search HCP data.
- Use `GROQ_API_KEY` for the `gemma2-9b-it` model in the Groq API.
