import pytest
from providers import (
    FakeEmbeddingProvider,
    FakeLLMProvider,
    FakeVectorStore,
    GroqLLMProvider,
    MistralLLMProvider,
)


def test_fake_vector_store():
    store = FakeVectorStore()
    assert store.is_available() is True
    assert store.collection_exists("test") is False

    store.create_collection("test", 384)
    assert store.collection_exists("test") is True

    store.upsert_points(
        "test",
        [{"id": 1, "payload": {"type": "syllabus", "course_code": "CS101", "text": "CS Intro"}}],
    )
    res = store.query("test", [0.1] * 384, limit=5, item_type="syllabus", course_code="CS101")
    assert len(res) == 1
    assert res[0]["payload"]["course_code"] == "CS101"

    store.delete_collection("test")
    assert store.collection_exists("test") is False


def test_fake_embedding_provider():
    embedder = FakeEmbeddingProvider(size=128)
    assert embedder.vector_size == 128
    vecs = embedder.embed(["hello", "world"])
    assert len(vecs) == 2
    assert len(vecs[0]) == 128


def test_fake_llm_provider():
    llm = FakeLLMProvider("fake", "Custom answer")
    assert llm.name == "fake"
    assert llm.is_available() is True
    res = llm.generate("sys", "user")
    assert res == "Custom answer"


def test_groq_llm_provider_unconfigured():
    groq = GroqLLMProvider(api_key=None)
    assert groq.name == "groq"
    assert groq.is_available() is False
    with pytest.raises(ValueError, match="missing or invalid"):
        groq.generate("sys", "user")


def test_mistral_llm_provider_unconfigured():
    mistral = MistralLLMProvider(api_key=None)
    assert mistral.name == "mistral"
    assert mistral.is_available() is False
    with pytest.raises(ValueError, match="missing or invalid"):
        mistral.generate("sys", "user")
