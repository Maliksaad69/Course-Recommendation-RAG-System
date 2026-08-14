def test_get_courses(test_client):
    response = test_client.get("/courses")
    assert response.status_code == 200
    courses = response.json()
    assert isinstance(courses, list)
    if len(courses) > 0:
        c = courses[0]
        assert "code" in c
        assert "name" in c


def test_get_course_detail_valid(test_client):
    response = test_client.get("/courses")
    courses = response.json()
    if courses:
        code = courses[0]["code"]
        detail_res = test_client.get(f"/courses/{code}")
        assert detail_res.status_code == 200
        detail = detail_res.json()
        assert "course" in detail
        assert "reviews" in detail


def test_get_course_detail_invalid(test_client):
    response = test_client.get("/courses/INVALID_CODE_999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_post_query_success(test_client):
    payload = {
        "query": "What are the prerequisites for machine learning?",
        "limit": 3,
        "provider": "auto",
    }
    response = test_client.post("/query", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "retrieved_chunks" in data
    assert data["provider"] in ["groq", "mistral"]


def test_post_query_empty_string(test_client):
    payload = {"query": "   "}
    response = test_client.post("/query", json=payload)
    assert response.status_code == 400


def test_post_query_invalid_provider(test_client):
    payload = {"query": "Tell me about CS101", "provider": "nonexistent_llm"}
    response = test_client.post("/query", json=payload)
    assert response.status_code == 400


def test_get_stats(test_client):
    response = test_client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "total_courses" in data
    assert "total_reviews" in data


def test_post_query_caching(test_client):
    payload = {"query": "Tell me about course workload", "limit": 2, "provider": "groq"}
    res1 = test_client.post("/query", json=payload)
    assert res1.status_code == 200

    res2 = test_client.post("/query", json=payload)
    assert res2.status_code == 200
    assert res1.json() == res2.json()


def test_internal_error_handling(test_client):
    payload = {"query": "trigger_500_error_test"}
    from unittest.mock import patch

    with patch("api.rag.answer_question", side_effect=Exception("Database connection timeout")):
        response = test_client.post("/query", json=payload)
        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
        assert data["detail"] == "An internal error occurred while processing the RAG query."


def test_post_query_metadata_filters(test_client):
    payload = {
        "query": "Machine learning prerequisites",
        "limit": 5,
        "filters": {"course_code": "CS-401"},
    }
    response = test_client.post("/query", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "filters_applied" in data
    assert data["filters_applied"] == {"course_code": "CS-401"}


def test_bounded_lru_cache_eviction():
    from api import BoundedLRUCache, QueryResponse

    cache = BoundedLRUCache(maxsize=2)
    resp1 = QueryResponse(answer="A1", provider="groq", model="m1", retrieved_chunks=[])
    resp2 = QueryResponse(answer="A2", provider="groq", model="m1", retrieved_chunks=[])
    resp3 = QueryResponse(answer="A3", provider="groq", model="m1", retrieved_chunks=[])

    cache.set("k1", resp1)
    cache.set("k2", resp2)
    assert len(cache) == 2
    assert "k1" in cache

    # Adding 3rd item should evict k1 (oldest)
    cache.set("k3", resp3)
    assert len(cache) == 2
    assert "k1" not in cache
    assert cache.get("k2") == resp2
    assert cache.get("k3") == resp3
