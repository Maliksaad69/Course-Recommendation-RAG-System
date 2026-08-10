def test_hybrid_search_reranking():
    from providers import FakeEmbeddingProvider, FakeLLMProvider, FakeVectorStore
    from rag_system import CourseRAGSystem

    store = FakeVectorStore()
    store.create_collection("course_catalog", 128)
    store.upsert_points(
        "course_catalog",
        [
            {
                "id": 1,
                "payload": {
                    "type": "syllabus",
                    "course_code": "CS101",
                    "text": "Basic Python and Algorithms intro",
                },
            },
            {
                "id": 2,
                "payload": {
                    "type": "syllabus",
                    "course_code": "POL246",
                    "text": "Political ethics and statecraft",
                },
            },
        ],
    )

    rag = CourseRAGSystem(
        vector_store=store,
        embed_provider=FakeEmbeddingProvider(size=128),
        llm_providers={"groq": FakeLLMProvider("groq", "mock")},
        collection_name="course_catalog",
    )

    results = rag.search("Python Algorithms", limit=1)
    assert len(results) == 1
    assert results[0]["payload"]["course_code"] == "CS101"
