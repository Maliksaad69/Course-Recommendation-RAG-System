from providers import FakeEmbeddingProvider, FakeLLMProvider, FakeVectorStore
from rag_system import CourseRAGSystem


def test_clean_string():
    rag = CourseRAGSystem(lazy_init=True)
    assert rag.clean_string("CS-101: Intro!") == "cs101intro"
    assert rag.clean_string("") == ""
    assert rag.clean_string(None) == ""


def test_match_reviews_to_courses():
    rag = CourseRAGSystem(lazy_init=True)
    courses = [
        {"course": {"code": "CS101", "name": "Intro to Computer Science"}},
        {"course": {"code": "MATH201", "name": "Linear Algebra"}},
    ]
    reviews = [
        {"course": {"code": "cs 101"}, "review": "Great introductory class"},
        {"course": {"name": "linear algebra"}, "review": "Hard math course"},
        {"course": {"code": "UNKNOWN999"}, "review": "Mystery course"},
    ]

    matched = rag._match_reviews_to_courses(courses, reviews)
    assert len(matched) == 3
    assert matched[0]["resolved_course_code"] == "CS101"
    assert matched[1]["resolved_course_code"] == "MATH201"
    assert matched[2]["resolved_course_code"] == "UNKNOWN999"


def test_generate_chunks():
    rag = CourseRAGSystem(lazy_init=True)
    courses = [
        {
            "course": {"code": "CS101", "name": "Intro to CS", "instructor": "Dr. Smith"},
            "prerequisites": ["None"],
            "description": "Basics of programming",
            "grading": [{"component": "Exams", "percentage": 100}],
        }
    ]
    reviews = [
        {
            "resolved_course_code": "CS101",
            "resolved_course_name": "Intro to CS",
            "review": "Course difficulty was a 4. Lots of coding.",
            "student": {"year_of_study": "Freshman"},
        }
    ]

    chunks = rag._generate_chunks(courses, reviews)
    assert len(chunks) == 5  # 4 syllabus chunks + 1 review chunk
    review_chunk = [c for c in chunks if c["payload"]["type"] == "review"][0]
    assert review_chunk["payload"]["difficulty"] == 4


def test_answer_question_with_fake_providers():
    vector_store = FakeVectorStore()
    embed_provider = FakeEmbeddingProvider()
    llm_providers = {"fake": FakeLLMProvider("fake", "Mock answer from fake provider")}

    rag = CourseRAGSystem(
        vector_store=vector_store,
        embed_provider=embed_provider,
        llm_providers=llm_providers,
        collection_name="test_collection",
    )

    vector_store.upsert_points(
        "test_collection",
        [
            {
                "id": 1,
                "vector": [0.1] * 384,
                "payload": {
                    "type": "syllabus",
                    "course_code": "CS101",
                    "text": "CS101 Intro Syllabus",
                },
            }
        ],
    )

    res = rag.answer_question("Tell me about CS101", provider="fake")
    assert res["answer"] == "Mock answer from fake provider"
    assert res["provider"] == "fake"
    assert len(res["retrieved_chunks"]) == 1
