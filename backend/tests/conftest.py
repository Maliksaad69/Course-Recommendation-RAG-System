import os
import sys

import pytest
from fastapi.testclient import TestClient

# Ensure backend directory is in sys.path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Force testing environment before importing app
os.environ["ENVIRONMENT"] = "testing"

from api import app, rag
from providers import FakeEmbeddingProvider, FakeLLMProvider, FakeVectorStore


@pytest.fixture
def test_client():
    rag.vector_store = FakeVectorStore()
    rag.embed_provider = FakeEmbeddingProvider()
    rag.llm_providers = {
        "groq": FakeLLMProvider("groq", "Mock Groq recommendation answer"),
        "mistral": FakeLLMProvider("mistral", "Mock Mistral recommendation answer"),
    }

    with TestClient(app) as client:
        yield client


@pytest.fixture
def sample_catalog_data():
    courses = [
        {
            "course": {
                "code": "CS-401",
                "name": "Machine Learning",
                "instructor": "Dr. Sarah Khan",
                "credits": 3,
                "semester": "Fall",
                "year": 2026,
            },
            "prerequisites": ["CS-201"],
            "description": "Introduction to supervised and unsupervised machine learning algorithms.",
        },
        {
            "course": {
                "code": "CS-302",
                "name": "Database Systems",
                "instructor": "Prof. Ali Raza",
                "credits": 4,
                "semester": "Spring",
                "year": 2026,
            },
            "prerequisites": [],
            "description": "Relational databases, SQL, indexing, and transaction processing.",
        },
    ]

    reviews = [
        {
            "course": {"code": "CS-401", "name": "Machine Learning", "aliases": ["ML"]},
            "review_text": "Great course with practical Python assignments.",
            "rating": 5,
        },
        {
            "course": {"code": "CS302", "aliases": ["DBMS"]},
            "review_text": "Challenging exams but very useful SQL skills.",
            "rating": 4,
        },
        {
            "course": {"name": "Nonexistent Course Title", "aliases": ["UNKNOWN_ALIAS"]},
            "review_text": "Unmatched review entry.",
            "rating": 2,
        },
    ]

    return {"courses": courses, "reviews": reviews}
