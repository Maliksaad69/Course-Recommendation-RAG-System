# 🎓 NASTP Course Recommendation & RAG System

An intelligent, full-stack Retrieval-Augmented Generation (RAG) platform that provides personalized academic course recommendations and deep course insights using vector search and cloud LLMs.

[![CI Workflow](https://github.com/Maliksaad69/Course-Recommendation-RAG-System/actions/workflows/ci.yml/badge.svg)](https://github.com/Maliksaad69/Course-Recommendation-RAG-System/actions/workflows/ci.yml)

---

## 🌟 Overview

The **NASTP Course Recommendation System** indexes university course syllabi and authentic student reviews into a high-performance vector space (`Qdrant`). Students and advisors can query course workloads, grading policies, prerequisite chains, textbook requirements, instructor performance, and student feedback through an aerospace-themed glassmorphism interface.

### 🏗️ Architecture

```
                               ┌────────────────────────────────┐
                               │  React 18 + Vite Web Client   │
                               └───────────────┬────────────────┘
                                               │ HTTP / REST API
                                               ▼
                               ┌────────────────────────────────┐
                               │      FastAPI Backend Server    │
                               └───────────────┬────────────────┘
                                               │
                       ┌───────────────────────┴───────────────────────┐
                       ▼                                               ▼
         ┌───────────────────────────┐                   ┌───────────────────────────┐
         │     Qdrant Vector DB      │                   │   LLM Orchestration Layer │
         │ (FastEmbed BAAI/bge-small)│                   │   (Groq / Mistral AI API) │
         └───────────────────────────┘                   └───────────────────────────┘
```

---

## ✨ Key Features

- 🧠 **Context-Grounded RAG Pipeline**: Blends official catalog syllabi with student review feedback for context-rich recommendations.
- ⚡ **Vector Search & FastEmbed**: Uses **Qdrant** and local `BAAI/bge-small-en-v1.5` embeddings for sub-millisecond retrieval.
- 🤖 **Multi-LLM Orchestration**: Pluggable provider architecture supporting **Groq (Llama 3)** and **Mistral AI**.
- 🧪 **Offline-Testable Dependency Injection**: Fully abstracted provider interfaces allowing unit tests to run fast without active API keys or external services.
- 🎨 **Responsive Glassmorphism UI**: Live system health metrics, course search, syllabus details modal, and chat drawer inspection.
- 🐳 **Docker Reproducibility**: Production-ready `Dockerfile` and `docker-compose.yml` stack.

---

## 🛠️ Tech Stack

- **Frontend**: React 18, Vite, Lucide Icons, Marked, Vitest, React Testing Library
- **Backend Framework**: FastAPI, Pydantic v2, Pydantic Settings, Uvicorn
- **Vector DB & Embeddings**: Qdrant Vector DB, FastEmbed (`BAAI/bge-small-en-v1.5`)
- **LLM Providers**: Groq API (`llama3-70b-8192`), Mistral AI API (`codestral-2508`)
- **Testing & Quality**: Pytest, Pytest-Cov, Vitest, JSDOM, Ruff, Black

---

## 📋 Requirements

- **Python**: 3.10+
- **Node.js**: 18+
- **Docker & Docker Compose**: (Optional, for containerized run)

---

## 🚀 Quick Start (Local Setup)

### 1. Backend Setup

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Create virtual environment and activate:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment:
   ```bash
   cp .env.example .env
   ```
   Add your API keys to `backend/.env`:
   ```env
   GROQ_API_KEY=your_groq_key
   MISTRAL_API_KEY=your_mistral_key
   QDRANT_URL=http://localhost:6333
   ```

5. Seed / Ingest Vector Database (Optional if Qdrant running locally):
   ```bash
   python ingest.py
   ```

6. Start API server:
   ```bash
   uvicorn api:app --reload --port 8000
   ```
   API Docs available at `http://localhost:8000/docs`.

---

### 2. Frontend Setup

1. Open a new terminal and navigate to frontend:
   ```bash
   cd frontend/chatbot
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run development server:
   ```bash
   npm run dev
   ```
   Open `http://localhost:5173` in your browser.

---

## 🐳 Running with Docker Compose

Run the entire full-stack application (Qdrant + FastAPI + React Frontend) with a single command:

```bash
docker compose up --build
```

Access the application:
- **Frontend App**: `http://localhost`
- **Backend API**: `http://localhost:8000`
- **Qdrant Dashboard**: `http://localhost:6333/dashboard`

Stop stack:
```bash
docker compose down
```

---

## 🧪 Testing & Linting

### Backend Tests (pytest)
Runs completely offline using fake provider mocks:
```bash
python -m pytest backend/tests/
```

### Backend Coverage
```bash
PYTHONPATH=backend pytest backend/tests/ --cov=backend
```

### Frontend Tests (Vitest)
```bash
cd frontend/chatbot
npm test
```

### Frontend Lint & Build
```bash
cd frontend/chatbot
npm run lint
npm run build
```

---

## 📡 API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Application health and component availability status |
| `POST` | `/query` | Submits prompt to RAG pipeline, returns completion + Qdrant evidence |
| `GET` | `/courses` | Retrieves full course catalog |
| `GET` | `/courses/{code}` | Detailed course syllabus + associated student reviews |
| `GET` | `/stats` | Operational system stats & vector database size |
| `POST` | `/ingest` | Triggers background re-indexing of course and review datasets |

---

## 📁 Project Structure

```
CourseRecommendation/
├── .github/
│   └── workflows/
│       └── ci.yml                 # Automated CI/CD pipeline
├── backend/
│   ├── api.py                     # FastAPI routes & endpoints
│   ├── config.py                  # Typed Pydantic configuration settings
│   ├── providers.py               # VectorStore, Embedding & LLM provider abstractions
│   ├── rag_system.py              # Main CourseRAGSystem engine
│   ├── ingest.py                  # Ingestion script
│   ├── requirements.txt           # Python dependencies
│   ├── .env.example               # Environment template
│   └── tests/                     # Unit test suite
│       ├── conftest.py
│       ├── test_api.py
│       ├── test_health.py
│       └── test_rag_system.py
├── frontend/chatbot/
│   ├── src/
│   │   ├── components/            # React UI components
│   │   ├── test/                  # Vitest component tests
│   │   └── config.js              # Configurable API URL
│   ├── package.json               # Node dependencies & scripts
│   └── Dockerfile                 # Frontend Docker setup
├── docker-compose.yml             # Docker multi-container stack
├── pyproject.toml                 # Tool configuration (pytest, ruff, black)
└── README.md                      # Documentation
```

---

## ❓ Troubleshooting

1. **Qdrant Connection Warning**:
   If Qdrant is not running locally on port 6333, the `/health` endpoint will report `"qdrant": "unavailable"`. Use `docker compose up qdrant` or provide a `QDRANT_URL` in `.env`.
2. **Missing LLM Keys**:
   If no API key is provided, unit tests will still pass using `FakeLLMProvider`. For live queries, provide `GROQ_API_KEY` or `MISTRAL_API_KEY`.
