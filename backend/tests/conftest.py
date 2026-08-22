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
