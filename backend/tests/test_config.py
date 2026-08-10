from config import Settings


def test_settings_defaults():
    s = Settings()
    assert s.PROJECT_NAME == "NASTP Course Recommendation RAG API"
    assert s.VERSION == "1.0.0"
    assert s.COLLECTION_NAME == "course_catalog"
    assert s.QDRANT_URL == "http://localhost:6333"


def test_settings_custom_env(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    s = Settings()
    assert s.ENVIRONMENT == "production"
    assert s.LOG_LEVEL == "DEBUG"
