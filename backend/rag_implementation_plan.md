# Course Recommendation RAG System

This document outlines the architecture, ingestion pipeline, and query/LLM generation mechanics of the Course Recommendation Retrieval-Augmented Generation (RAG) system.

---

## 1. System Architecture

```mermaid
graph TD
    A[courses.json] --> C[Ingestion Engine]
    B[course_reviews.json] --> C
    
    C -->|1. Resolve Mappings| D[Matched Records]
    D -->|2. Structured Chunking| E[Semantic Chunks]
    E -->|3. Local Embeddings| F[FastEmbed Model]
    F -->|4. Upsert| G[(Local Qdrant DB)]
    
    H[User Query] --> I[Search & Retrieval]
    G --> I
    I -->|Top K Chunks| J[Prompt Orchestrator]
    J -->|Context-Grounded Prompt| K[LLM: Mistral / Groq]
    K -->|Generated Answer| L[Formatted Markdown Response]
```

The system operates entirely locally for vector database storage and embedding generation, ensuring high speed and zero extra API costs. LLM inference runs against cloud endpoints using **Mistral AI** or **Groq** (using API keys supplied in `.env`).

---

## 2. Ingestion & Matching Pipeline

### A. Advanced Course Matching
Student reviews in `course_reviews.json` often have `null` course codes or loose names/aliases (e.g. `edu319`, `british raj`). To bridge this gap, `rag_system.py` runs a multi-stage matcher:
1. **Direct Code Match**: Cleaned review code matches cleaned course catalog code.
2. **Substring Code Match**: Review code is matched against substrings of compound codes (e.g. `POL 246` matches `HIST 243 & POL 246`).
3. **Direct Name Match**: Matches cleaned review course names with official names.
4. **Alias Match**: Checks if review aliases clean up to match official names or codes.
5. **Substring Name Match**: Checks if review name is a substring of any catalog name.

For the remaining ~20% of reviews which belong to courses not present in the catalog, the system imports them as standalone reviews under their own names/codes, ensuring no review feedback is lost.

### B. Structured Semantic Chunking
To prevent the LLM from losing context, course syllabi are divided into 4 specific concern-based chunks:
* **Overview Chunk**: Course details (instructor, credits, prerequisites), description, objectives, and learning outcomes.
* **Grading & Policies Chunk**: Full grading breakdown (assignments, quizzes, finals) and school/classroom policies.
* **Weekly Topics Chunk**: Week-by-week scheduled topics, readings, and specific weekly outcomes.
* **Textbooks Chunk**: Title, authors, edition, and publication year of course textbooks.

Each review is stored as a single standalone chunk, prefixed with reviewer metadata (GPA range, year of study, semesters offered).

---

## 3. Vector Database & Semantic Search

* **Embedding Model**: `BAAI/bge-small-en-v1.5` via **FastEmbed** (384 dimensions, cosine distance metric).
* **Vector Store**: Local instance of **Qdrant** stored in `./qdrant_db/`.
* **Payload Fields**:
  - `type`: `"syllabus"` or `"review"`
  - `course_code`: Code of the course (e.g. `"AST 104"`)
  - `course_name`: Name of the course
  - `text`: Fully formatted text block
  - `metadata`: Specific metadata (e.g. `instructor`, `gpa_range`, `difficulty`, etc.)

---

## 4. API Endpoints (FastAPI)

The FastAPI server (`api.py`) provides the following endpoints:

| Endpoint | Method | Request Payload | Description |
| :--- | :--- | :--- | :--- |
| `/query` | `POST` | `{ "query": "...", "limit": 6, "provider": "auto" }` | Returns a context-grounded LLM response and retrieved vectors. |
| `/ingest` | `POST` | None | Starts the ingestion pipeline in the background to re-index the database. |
| `/courses` | `GET` | None | Lists all course codes, names, instructors, and credits in the catalog. |

---

## 5. Quickstart Guide

### Running Ingestion
To populate the vector database manually:
```bash
./venv/bin/python ingest.py
```

### Running Queries from CLI
To run quick semantic queries directly from your shell:
```bash
./venv/bin/python query.py "What do reviews say about POL224 difficulty?"
```

### Starting the FastAPI Server
To launch the FastAPI REST API:
```bash
./venv/bin/uvicorn api:app --reload --port 8000
```
Then navigate to `http://127.0.0.1:8000/docs` in your browser.
