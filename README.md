<div align="center">

# 🔬 RCA Copilot

### AI-assisted root cause analysis for pharmaceutical manufacturing

Drop in a deviation report. Get a structured, evidence-checked investigation draft you can review, edit and save.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langchain&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-F55036)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Redux](https://img.shields.io/badge/Redux_Toolkit-764ABC?logo=redux&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)

</div>

---

## 📖 Overview

When something goes wrong while making an Active Pharmaceutical Ingredient (API), quality teams must work out **why** and stop it from happening again:

**Deviation → Root Cause Analysis → Corrective and Preventive Actions (CAPA)**

This app does the first draft of that work. It reads an incident report, fills in the investigation form and suggests causes and actions. A qualified person stays in control of every conclusion.

## ✨ Features

| | Feature | What you get |
|---|---|---|
| 📥 | **Flexible input** | Upload a PDF, `.eml`, `.txt` or `.md` file, or paste text |
| 📝 | **Auto-filled form** | Title, product, batch, equipment, area, date, severity and problem statement |
| ❓ | **5 Whys** | A step-by-step causal chain |
| 🐟 | **Fishbone (6M)** | Man, Machine, Method, Material, Measurement, Environment |
| 🎯 | **Root causes** | Root and contributing causes with a confidence score and source quote |
| 🔍 | **Missing evidence** | A checklist of what still needs to be collected |
| 🛠️ | **CAPA** | Corrective and preventive actions with rationale, owner role, due days and effectiveness check |
| ✏️ | **Review and edit** | Every AI value is editable and labelled |
| 📡 | **Live progress** | Each analysis step streams to the screen as it finishes |
| 💾 | **Saved investigations** | Save drafts, reopen, update and delete |

## 🛡️ Guardrails

AI output is treated as a **suggestion, never a conclusion**.

- **Quotes are verified.** A root cause quote that does not appear in the source document is removed.
- **Unverified means low confidence.** A cause without a verified quote is capped at 40%.
- **No automatic confirmation.** The AI can mark a cause as *suggested* or *evidence supported*. Only a person can mark it *confirmed*.
- **Gaps are visible.** Missing header fields are listed as warnings.

## 🧠 How it works

```mermaid
flowchart LR
    A[PDF / Email / Text] --> B[Extract fields]
    B --> C[5 Whys]
    B --> D[Fishbone 6M]
    C --> E[Identify causes]
    D --> E
    E --> F[Evidence gaps]
    E --> G[CAPA]
    F --> H[Validate output]
    G --> H
    H --> I[Review and save]
```

Each AI step returns schema-validated output. Failed calls are retried, then sent to a fallback model. The final validation step is plain code with no AI.

## 🏗️ Architecture

```mermaid
flowchart LR
    UI[React + Redux] -- REST and SSE --> API[FastAPI]
    API --> SVC[Services]
    SVC --> REPO[Repositories] --> DB[(PostgreSQL)]
    SVC --> ING[Document parsers]
    SVC --> GRAPH[LangGraph workflow] --> LLM[Groq]
```

## 🚀 Getting started

### Prerequisites

- Python **3.11+**
- Node.js **20.19+** or **22.12+**
- Docker (for PostgreSQL)
- A free [Groq API key](https://console.groq.com/keys)

### 1. Start the database

```bash
docker compose up -d
```

### 2. Run the backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env               # then add your GROQ_API_KEY
alembic upgrade head
uvicorn app.main:app --reload --port 8010
```

### 3. Run the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** 🎉

Interactive API docs are at **http://localhost:8010/docs**.

## ⚙️ Configuration

Set these in `backend/.env`:

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | *(required)* | Your Groq key |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Main model |
| `GROQ_FALLBACK_MODEL` | `openai/gpt-oss-20b` | Used if the main model fails |
| `DATABASE_URL` | `postgresql+psycopg://rca:rca@localhost:5432/rca` | Database connection |
| `CORS_ORIGINS` | `["http://localhost:5173"]` | Allowed browser origins |
| `MAX_UPLOAD_MB` | `10` | Upload size limit |

> The database credentials in `docker-compose.yml` are for local development only.

## 🔌 API

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/ingest` | Extract text from a file or pasted text |
| `POST` | `/api/v1/analyze` | Run the analysis (server-sent events) |
| `POST` | `/api/v1/investigations` | Save an investigation |
| `GET` | `/api/v1/investigations` | List investigations |
| `GET` | `/api/v1/investigations/{id}` | Get one investigation |
| `PUT` | `/api/v1/investigations/{id}` | Update an investigation |
| `DELETE` | `/api/v1/investigations/{id}` | Soft delete |
| `GET` | `/health` | Health check |

## 🧪 Try it

Paste this into the AI panel:

```text
Batch AT-114 assay result was 94.1% against a specification of 98.0-102.0%.
Detected on 3 November 2025 in the QC laboratory using HPLC-07.
The column usage log shows 1,150 injections; the SOP requires review after 800.
The calibration record was not attached.
```

## ✅ Testing

```bash
# Backend (in backend/, with the virtual environment active)
pytest
ruff check app tests
mypy app

# Frontend (in frontend/)
npm test
npm run lint
npm run typecheck
```

Backend tests use an in-memory database and a fake AI client, so they need no API key or running services.

## 📁 Project structure

```text
├── backend/
│   ├── app/
│   │   ├── ai/            # LangGraph workflow, prompts, Groq client
│   │   ├── api/           # Routes and error handling
│   │   ├── ingestion/     # PDF, email and text parsers
│   │   ├── models/        # Database models
│   │   ├── repositories/  # Data access
│   │   ├── schemas/       # Request and response models
│   │   └── services/      # Business logic
│   ├── alembic/           # Database migrations
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── features/      # AI panel, investigations, RCA, CAPA
│   │   ├── services/      # API and streaming clients
│   │   └── store/         # Redux store
│   └── tests/
└── docker-compose.yml
```

## ⚠️ Limitations

- Scanned PDFs without a text layer are not supported.
- Only the first 24,000 characters of a document are analysed.
- 5 Whys evidence references are not verified against the source.
- There is no sign-in, approval workflow or electronic signature.
- This is a demonstration project and is **not validated for GMP use**.

## 🗺️ Roadmap

- [ ] Chat-based refinement of individual sections
- [ ] Audit trail comparing AI values with user edits
- [ ] OCR for scanned documents
- [ ] User accounts and approval workflow
