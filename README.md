# AI Project Manager

Turn unstructured meeting notes into structured, manageable tasks using Google Gemini, then filter, edit, and export them from a clean web interface.

## Architecture

The app is a two-server monorepo: a **Python + FastAPI** backend handles LLM extraction (Google Gemini `gemini-2.5-flash`), CRUD operations, and CSV export; a **React (Vite)** frontend provides the input panel and editable task list. Data persists in **SQLite** (file-based, zero external database setup). The frontend proxies `/api` requests to the backend during development. All database access uses parameterized queries via Python's `sqlite3` module — no raw string concatenation into SQL.

## Prerequisites

- Python 3.11+
- Node.js 18+
- npm
- A [Google Gemini API key](https://aistudio.google.com/)

## Setup

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set your `GEMINI_API_KEY`.

Run the database migration (creates `data/tasks.db` automatically):

```bash
python migrate.py
```

Start the API server:

```bash
npm run dev
```

The backend runs at **http://localhost:8000**.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at **http://localhost:5173** and proxies `/api` requests to the backend.

## Environment Variables

| Variable | Location | Description |
|---|---|---|
| `GEMINI_API_KEY` | `backend/.env` | Your Google Gemini API key (server-side only) |
| `DATABASE_URL` | `backend/.env` | Path to SQLite file (default: `./data/tasks.db`) |
| `PORT` | `backend/.env` | API port (default: `8000`) |

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/extract` | Extract tasks from notes via LLM |
| `GET` | `/api/tasks` | List tasks (optional `?owner=&status=&priority=` filters) |
| `PATCH` | `/api/tasks/:id` | Update task fields |
| `DELETE` | `/api/tasks/:id` | Delete a task |
| `GET` | `/api/tasks/export` | Download filtered tasks as CSV |

## Acceptance tests

With the backend running:

```bash
cd backend
python acceptance_test.py
```

## Quick test

1. Open http://localhost:5173
2. Click **Sample note**, then **Extract tasks**
3. Edit fields inline, apply filters, export CSV, delete a task
4. Refresh the page — edits should persist
