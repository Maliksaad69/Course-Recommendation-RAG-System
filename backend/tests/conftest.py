import os
import sys
from fastapi.testclient import TestClient

# Add backend directory to sys.path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Set testing environment before importing app or config
os.environ["ENVIRONMENT"] = "testing"

import pytest
from config import settings
from api import app, rag
from providers import FakeVectorStore, FakeEmbeddingProvider, FakeLLMProvider

@pytest.fixture
def test_client():
    # Ensure RAG uses fake providers for isolation
    rag.vector_store = FakeVectorStore()
    rag.embed_provider = FakeEmbeddingProvider()
    rag.llm_providers = {
        "groq": FakeLLMProvider("groq", "Mock Groq recommendation answer"),
        "mistral": FakeLLMProvider("mistral", "Mock Mistral recommendation answer")
    }
    
    with TestClient(app) as client:
        yield client
