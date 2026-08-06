# Contributing to NASTP Course Recommendation System

Thank you for considering contributing to the **NASTP Course Recommendation System**!

## 🚀 Quick Setup

1. Fork & clone the repository:
   ```bash
   git clone https://github.com/Maliksaad69/Course-Recommendation-RAG-System.git
   cd Course-Recommendation-RAG-System
   ```
2. Copy environment template:
   ```bash
   cp .env.example .env
   cp backend/.env.example backend/.env
   ```

## 🧪 Testing & Verification

### Backend Tests
```bash
PYTHONPATH=backend python3 -m pytest backend/tests/ --cov=backend --cov-fail-under=70
```

### Frontend Tests & Build
```bash
cd frontend/chatbot
npm test
npm run build
```

## 📝 Commit & PR Guidelines

- Keep commits small, self-contained, and accompanied by their relevant unit tests.
- Follow conventional commit prefix conventions: `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `chore:`.
- Ensure all CI workflow jobs pass before opening a Pull Request.
