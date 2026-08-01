# AI Content Agent 🚀

A production-grade, AI-powered content discovery, transformation, and approval platform built with Clean Architecture, FastAPI, Next.js 15, PostgreSQL, and Google Gemini AI.

---

## 📌 Architecture & Design Principles

The application strictly enforces **Clean Architecture** and **SOLID Principles**:

- **Separation of Concerns**: Decoupled presentation (FastAPI/Next.js), business logic (Services/Agents), data access (Repositories), and infrastructure (Database/Config).
- **Extensibility**: Multi-platform publishing architecture (Instagram & WhatsApp Channel in v1; Telegram, LinkedIn, X, Discord extensible via agent interfaces).
- **Human-in-the-Loop Workflow**: Zero automated posting without multi-admin approval (`Pending` → `Review` → `Edit` → `Approve` → `Publish`).
- **Fact Preservation**: AI pipeline enforces strict factual grounding and source attribution.

```
ai-content-agent/
├── backend/                  # FastAPI Clean Architecture Subsystem
│   ├── app/
│   │   ├── api/              # API Endpoints & Routers (v1)
│   │   ├── core/             # Central Config, Security (JWT/RBAC), Logging
│   │   ├── database/         # Async Engine (SQLAlchemy 2.0 + asyncpg), Sessions
│   │   ├── models/           # Declarative ORM Database Models
│   │   ├── schemas/          # Pydantic v2 Request/Response Schemas
│   │   ├── repositories/     # Repository Pattern Abstractions
│   │   ├── services/         # Service Layer Business Logic
│   │   ├── agents/           # Modular Agent Subsystems (News, Content, Publisher)
│   │   ├── utils/            # Shared Utilities
│   │   └── prompts/          # Structured AI System & User Prompts
│   ├── alembic/              # Async Database Migrations
│   └── tests/                # Async Unit & Integration Tests
├── frontend/                 # Next.js 15 App Router Frontend
│   ├── app/                  # App Router Layouts & Pages
│   ├── components/           # UI Components & Context Providers
│   ├── lib/                  # API Clients (Axios) & Utilities
│   └── hooks/                # Custom React Hooks
└── docker/                   # Deployment & Container Configurations
```

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/) |
| **ORM / Database** | [SQLAlchemy 2.0](https://www.sqlalchemy.org/) (Async), [PostgreSQL 16](https://www.postgresql.org/), [Alembic](https://alembic.sqlalchemy.org/) |
| **Data Validation** | [Pydantic v2](https://docs.pydantic.dev/), `pydantic-settings` |
| **AI Integration** | Google GenAI SDK (`google-genai`), `httpx`, `feedparser` |
| **Frontend Framework** | [Next.js 15](https://nextjs.org/) (App Router), TypeScript |
| **Styling & State** | Tailwind CSS, React Query (`@tanstack/react-query`), Axios |
| **Authentication** | JWT (JSON Web Tokens), Role-Based Access Control (RBAC) |
| **Containerization** | Docker, Docker Compose |

---

## 🗄️ Database Schema & Entities

- **`Users`**: Authentication, profile, and role-based access control (`ADMIN`, `EDITOR`, `REVIEWER`).
- **`NewsSources`**: Monitored news feeds (RSS feeds & REST APIs).
- **`News`**: Ingested articles, metadata, raw content, and importance ratings.
- **`GeneratedContent`**: AI-generated multi-platform content assets (Instagram captions, WhatsApp messages, carousel slide copy, image generation prompts).
- **`Approval`**: Audit trail of review actions, edits, and admin approvals.
- **`PublishHistory`**: Execution logs for published social media posts across target platforms.

---

## 🚦 Quickstart Guide

### Option 1: Running with Docker Compose (Recommended)

1. Copy the environment template:
   ```bash
   cp .env.example .env
   ```

2. Spin up PostgreSQL, FastAPI Backend, and Next.js Frontend:
   ```bash
   docker-compose up --build
   ```

3. Access the services:
   - **Frontend App**: `http://localhost:3000`
   - **FastAPI Documentation**: `http://localhost:8000/docs`
   - **Health Endpoint**: `http://localhost:8000/api/v1/health`

### Option 2: Local Development Setup

#### Backend Setup

```bash
cd backend
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start FastAPI development server
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

---

## 🛡️ License

Private & Proprietary - AI Content Agent Platform.