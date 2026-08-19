# 🛠️ Full-Stack Feature Master Specification
## Course Recommendation & RAG System (Frontend & Backend Integration)

This document provides a comprehensive, synchronized breakdown of full-stack features to be developed across the **React/Vite Frontend** and **FastAPI Backend**. Each feature is designed to be shipped incrementally with corresponding unit and integration tests.

---

## 🎨 1. Interactive Course Pathway Builder & Visualizer

### Backend Requirements (`backend/`)
- **API Endpoint**: `POST /pathway/recommend`
- **Request Body**:
  ```json
  {
    "target_degree": "Artificial Intelligence",
    "completed_courses": ["CS-101", "CS-201"],
    "max_semesters": 4
  }
  ```
- **Logic**: Vector search dependency graph in Qdrant to generate a multi-semester prerequisite-aware learning roadmap.
- **Backend Test**: `backend/tests/test_pathway.py` testing prerequisite topological ordering.

### Frontend Requirements (`frontend/chatbot/`)
- **Component**: `src/components/PathwayVisualizer.jsx`
- **UI Element**: Interactive flowchart node diagram rendering courses semester-by-semester.
- **State & Interactivity**: Drag-and-drop course reordering, node selection displaying course review popups.
- **Frontend Test**: `src/test/PathwayVisualizer.test.jsx` rendering nodes and click handlers.

---

## 💬 2. Real-Time Streaming RAG Chat Assistant

### Backend Requirements (`backend/`)
- **API Endpoint**: `POST /query/stream` (Server-Sent Events) & `WS /ws/chat`
- **Logic**: Asynchronously yield retrieved vector context chunks, followed by real-time LLM token generation from Groq/Mistral.
- **Backend Test**: `backend/tests/test_stream.py` verifying chunk payload and token delimiter streaming.

### Frontend Requirements (`frontend/chatbot/`)
- **Component**: `src/components/ChatStreamWindow.jsx`
- **UI Element**: Markdown-rendered typewriter effect response stream, expandable context accordion showing source course reviews.
- **Frontend Test**: `src/test/ChatStreamWindow.test.jsx` verifying async message appending.

---

## 🔍 3. Multi-Attribute Filter & Course Comparison Matrix

### Backend Requirements (`backend/`)
- **API Endpoint**: `POST /query` (with `filters` dictionary) & `POST /courses/compare`
- **Logic**: Filter vector chunks by difficulty rating, instructor rating, credits, and semester before passing to RAG context.
- **Backend Test**: `backend/tests/test_api.py` (e.g., `test_post_query_metadata_filters`).

### Frontend Requirements (`frontend/chatbot/`)
- **Component**: `src/components/CourseFilterBar.jsx` & `CourseCompareModal.jsx`
- **UI Element**: Multi-select dropdowns, slider controls for rating thresholds, side-by-side course feature comparison matrix.
- **Frontend Test**: `src/test/CourseFilterBar.test.jsx` asserting filter parameter emission.

---

## 📊 4. Admin Analytics & System Health Monitor

### Backend Requirements (`backend/`)
- **API Endpoint**: `GET /admin/analytics` & `GET /metrics`
- **Logic**: Expose Prometheus metrics, average query latency, cache hit ratios, and real-time Qdrant vector count stats.
- **Backend Test**: `backend/tests/test_metrics.py` verifying metrics JSON structure.

### Frontend Requirements (`frontend/chatbot/`)
- **Component**: `src/components/AdminDashboard.jsx` & `AnalyticsChart.jsx`
- **UI Element**: Dark-mode glassmorphic dashboard cards displaying query volume graphs, cache hit meters, and live backend service status indicators.
- **Frontend Test**: `src/test/AdminDashboard.test.jsx` testing API data fetch and chart rendering.

---

## 🔐 5. User Authentication, Profile & Saved Bookmarks

### Backend Requirements (`backend/`)
- **API Endpoints**: `/auth/register`, `/auth/login`, `/auth/me`, `/user/bookmarks`
- **Logic**: JWT bearer token generation, password hashing, and user course bookmark persistence.
- **Backend Test**: `backend/tests/test_auth.py` and `backend/tests/test_rbac.py`.

### Frontend Requirements (`frontend/chatbot/`)
- **Component**: `src/components/AuthModal.jsx` & `UserProfile.jsx`
- **UI Element**: Login/Register modal, JWT token persistence in `localStorage`, bookmark star toggle button on course cards.
- **Frontend Test**: `src/test/AuthModal.test.jsx` verifying form submission and token storage.

---

## 📋 Full-Stack Development Matrix

| Feature Module | Backend Endpoint | Frontend Component | Test Coverage |
| :--- | :--- | :--- | :--- |
| **Course Pathway Builder** | `POST /pathway/recommend` | `PathwayVisualizer.jsx` | `test_pathway.py` & Vitest |
| **Streaming Chat Assistant** | `WS /ws/chat` | `ChatStreamWindow.jsx` | `test_stream.py` & Vitest |
| **Course Comparison Matrix** | `POST /courses/compare` | `CourseCompareModal.jsx` | `test_api.py` & Vitest |
| **Admin Analytics Dashboard** | `GET /admin/analytics` | `AdminDashboard.jsx` | `test_metrics.py` & Vitest |
| **User Profile & Bookmarks** | `/user/bookmarks` | `UserProfile.jsx` | `test_auth.py` & Vitest |
