# 🎓 NASTP Course Recommendation & RAG System

An intelligent, full-stack Retrieval-Augmented Generation (RAG) platform that provides personalized academic course recommendations and deep course insights using vector search and cloud LLMs.

---

## 🌟 Overview

The **NASTP Course Recommendation System** indexes university course syllabi and student reviews into a high-performance vector space. Students can query course workloads, grading policies, prerequisite requirements, professor ratings, and authentic student experiences through an aerospace-themed interactive chatbot interface.

### ✨ Key Features

- 🧠 **Context-Grounded RAG**: Combines catalog syllabi with authentic student reviews for accurate, context-aware responses.
- ⚡ **Local Vector Database**: Fast vector similarity search using **Qdrant** and **FastEmbed** (`BAAI/bge-small-en-v1.5`).
- 🤖 **Flexible LLM Backend**: Dynamic orchestration supporting both **Groq (Llama 3)** and **Mistral AI**.
- 🔍 **Course & Review Matcher**: Fuzzy matching pipeline connecting reviews with catalog courses via course codes, names, and aliases.
- 🎨 **Modern React UI**: Responsive glassmorphism interface featuring interactive course catalogs, detailed syllabus modals, and live system status indicators.

---

## 📁 Repository Structure

```
CourseRecommendation/
├── backend/
│   ├── api.py                   # FastAPI application & API endpoints
│   ├── rag_system.py            # RAG pipeline, Qdrant integration & LLM orchestrator
│   ├── ingest.py                # Data processing and vector DB ingestion script
│   ├── query.py                 # CLI interface for local testing
│   ├── courses.json             # Course catalog dataset
│   ├── course_reviews.json      # Student reviews dataset
│   ├── .env.example             # Environment variable template
│   └── rag_implementation_plan.md # Architectural specification
│
└── frontend/chatbot/
    ├── src/
    │   ├── components/          # Chat, Course Catalog, Stats & UI components
    │   ├── App.jsx              # Main React application shell
    │   └── index.css            # Styling tokens & glassmorphism theme
    ├── package.json             # Frontend dependencies
    └── vite.config.js           # Vite development server configuration
```

---

## 🚀 Quickstart Guide

### Prerequisites

- **Python**: 3.10+
- **Node.js**: 18+
- **npm** or **yarn**

---

### 1. Backend Setup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirement.txt
   ```

4. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and add your API key(s):
   ```bash
   cp .env.example .env
   ```
   Edit `.env`:
   ```env
   GROQ_API_KEY=your_groq_api_key
   MISTRAL_API_KEY=your_mistral_api_key
   ```

5. **Run Vector Ingestion**:
   Populate local Qdrant vector database with course syllabi and reviews:
   ```bash
   python ingest.py
   ```

6. **Start FastAPI Server**:
   ```bash
   uvicorn api:app --reload --port 8000
   ```
   The backend API will be available at `http://localhost:8000`. API documentation can be accessed at `http://localhost:8000/docs`.

---

### 2. Frontend Setup

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend/chatbot
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   ```
   Open `http://localhost:5173` in your browser to interact with the application.

---

## 📡 API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/query` | Submits user query to RAG pipeline and returns generated answer + retrieved context chunks. |
| `GET` | `/courses` | Retrieves the full catalog of indexed courses with metadata. |
| `POST` | `/ingest` | Triggers background re-indexing of course and review data. |

---

## 🛠️ Tech Stack

- **Frontend**: React 18, Vite, Lucide Icons, CSS Glassmorphism
- **Backend Framework**: FastAPI, Uvicorn
- **Vector DB & Embeddings**: Qdrant, FastEmbed (`BAAI/bge-small-en-v1.5`)
- **LLM Integrations**: Groq API (`llama-3.3-70b-versatile`), Mistral AI API (`mistral-small-latest`)
