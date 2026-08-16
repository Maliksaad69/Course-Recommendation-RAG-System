from providers import FakeEmbeddingProvider, FakeLLMProvider, FakeVectorStore
from rag_system import CourseRAGSystem


def test_match_reviews_to_courses_detailed(sample_catalog_data):
    rag = CourseRAGSystem(
        vector_store=FakeVectorStore(),
        embed_provider=FakeEmbeddingProvider(),
        llm_providers={"groq": FakeLLMProvider("groq", "mock")},
    )
    courses = sample_catalog_data["courses"]
    reviews = sample_catalog_data["reviews"]

    matched = rag._match_reviews_to_courses(courses, reviews)
    assert len(matched) == 3

    # Review 1: Direct match by CS-401 code
    assert matched[0]["resolved_course_code"] == "CS-401"
    assert matched[0]["resolved_course_name"] == "Machine Learning"

    # Review 2: Substring token match CS302 -> CS-302
    assert matched[1]["resolved_course_code"] == "CS-302"
    assert matched[1]["resolved_course_name"] == "Database Systems"

    # Review 3: Unmatched fallback
    assert matched[2]["resolved_course_code"] == "UNKNOWN"
    assert matched[2]["resolved_course_name"] == "Nonexistent Course Title"


def test_match_candidate_key_direct_and_alias():
    rag = CourseRAGSystem(
        vector_store=FakeVectorStore(),
        embed_provider=FakeEmbeddingProvider(),
        llm_providers={"groq": FakeLLMProvider("groq", "mock")},
    )
    course_obj = {"course": {"code": "CS-101", "name": "Programming Fundamentals"}}
    course_by_code = {"cs101": course_obj}
    course_by_name = {"programmingfundamentals": course_obj}
    all_codes = [("cs101", "CS-101", course_obj)]

    # Code match
    res1 = rag._match_candidate_key("cs101", course_by_code, course_by_name, all_codes)
    assert res1 == course_obj

    # Name match
    res2 = rag._match_candidate_key(
        "programmingfundamentals", course_by_code, course_by_name, all_codes
    )
    assert res2 == course_obj

    # Nonexistent key
    res3 = rag._match_candidate_key("nonexistent", course_by_code, course_by_name, all_codes)
    assert res3 is None
