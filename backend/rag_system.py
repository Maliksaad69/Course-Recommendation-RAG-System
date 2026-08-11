import json
import logging
import re
from typing import Any, Dict, List, Optional

from config import settings
from providers import (
    BaseEmbeddingProvider,
    BaseLLMProvider,
    BaseVectorStore,
    FastEmbedProvider,
    GroqLLMProvider,
    MistralLLMProvider,
    QdrantVectorStore,
)

logger = logging.getLogger("rag_system")


class CourseRAGSystem:
    def __init__(
        self,
        vector_store: Optional[BaseVectorStore] = None,
        embed_provider: Optional[BaseEmbeddingProvider] = None,
        llm_providers: Optional[Dict[str, BaseLLMProvider]] = None,
        collection_name: str = settings.COLLECTION_NAME,
        lazy_init: bool = False,
    ):
        self.collection_name = collection_name
        self.lazy_init = lazy_init

        # Injected or default vector store
        self.vector_store: Optional[BaseVectorStore]
        if vector_store:
            self.vector_store = vector_store
        elif not lazy_init:
            self.vector_store = QdrantVectorStore(
                url=settings.QDRANT_URL,
                path=settings.QDRANT_PATH,
                api_key=settings.QDRANT_API_KEY,
            )
        else:
            self.vector_store = None

        self.embed_provider: Optional[BaseEmbeddingProvider]
        if embed_provider:
            self.embed_provider = embed_provider
        elif not lazy_init:
            self.embed_provider = FastEmbedProvider()
        else:
            self.embed_provider = None

        # Injected or default LLM providers
        if llm_providers:
            self.llm_providers = llm_providers
        elif not lazy_init:
            self.llm_providers = {
                "mistral": MistralLLMProvider(api_key=settings.MISTRAL_API_KEY),
                "groq": GroqLLMProvider(api_key=settings.GROQ_API_KEY),
            }
        else:
            self.llm_providers = {}

    def clean_string(self, s: str) -> str:
        if not s:
            return ""
        return re.sub(r"[^a-z0-9]", "", str(s).lower())

    def _match_candidate_key(
        self,
        key: str,
        course_by_code: Dict[str, Dict],
        course_by_name: Dict[str, Dict],
        all_codes_cleaned: List[tuple],
    ) -> Optional[Dict]:
        """Tries exact code, token substring code, exact name, and substring name matching for a single cleaned key."""
        if not key:
            return None
        if key in course_by_code:
            return course_by_code[key]
        for clean_c, _, c_obj in all_codes_cleaned:
            if key in clean_c or clean_c in key:
                return c_obj
        if key in course_by_name:
            return course_by_name[key]
        for course_clean_name, c_obj in course_by_name.items():
            if key in course_clean_name or course_clean_name in key:
                return c_obj
        return None

    def _resolve_single_course(
        self,
        code: Optional[str],
        name: Optional[str],
        aliases: List[str],
        course_by_code: Dict[str, Dict],
        course_by_name: Dict[str, Dict],
        all_codes_cleaned: List[tuple],
    ) -> Optional[Dict]:
        """Helper to resolve a single review to a course object using tiered matching logic."""
        # 1. Code match
        if code:
            res = self._match_candidate_key(
                self.clean_string(code), course_by_code, course_by_name, all_codes_cleaned
            )
            if res:
                return res

        # 2. Name match
        if name:
            res = self._match_candidate_key(
                self.clean_string(name), course_by_code, course_by_name, all_codes_cleaned
            )
            if res:
                return res

        # 3. Aliases match
        for alias in aliases:
            res = self._match_candidate_key(
                self.clean_string(alias), course_by_code, course_by_name, all_codes_cleaned
            )
            if res:
                return res

        return None

    def _match_reviews_to_courses(self, courses: List[Dict], reviews: List[Dict]) -> List[Dict]:
        logger.info("Matching reviews to course catalog...")
        course_by_code = {}
        course_by_name = {}
        all_codes_cleaned = []

        for c in courses:
            info = c.get("course", {})
            code = info.get("code")
            name = info.get("name")

            if code:
                cleaned_code = self.clean_string(code)
                course_by_code[cleaned_code] = c
                all_codes_cleaned.append((cleaned_code, code, c))
            if name:
                cleaned_name = self.clean_string(name)
                course_by_name[cleaned_name] = c

        processed_reviews = []
        resolved_count = 0

        for r in reviews:
            c_info = r.get("course", {}) or {}
            code = c_info.get("code")
            name = c_info.get("name")
            aliases = c_info.get("aliases", []) or []

            resolved_course = self._resolve_single_course(
                code, name, aliases, course_by_code, course_by_name, all_codes_cleaned
            )

            r_copy = r.copy()
            if resolved_course:
                resolved_info = resolved_course.get("course", {})
                r_copy["resolved_course_code"] = resolved_info.get("code")
                r_copy["resolved_course_name"] = resolved_info.get("name")
                resolved_count += 1
            else:
                r_copy["resolved_course_code"] = code or "UNKNOWN"
                r_copy["resolved_course_name"] = name or "UNKNOWN"

            processed_reviews.append(r_copy)

        match_pct = (resolved_count / len(reviews) * 100) if reviews else 0
        logger.info(
            f"Successfully matched {resolved_count}/{len(reviews)} reviews to courses in catalog ({match_pct:.2f}%)"
        )
        return processed_reviews

    def _generate_chunks(self, courses: List[Dict], reviews: List[Dict]) -> List[Dict[str, Any]]:
        logger.info("Generating semantic chunks for courses and reviews...")
        chunks = []

        # Chunk Courses
        for c in courses:
            info = c.get("course", {}) or {}
            code = info.get("code", "N/A")
            name = info.get("name", "N/A")
            instructor = info.get("instructor", "N/A")
            semester = info.get("semester", "N/A")
            year = info.get("year", "N/A")
            credits = info.get("credits", "N/A")

            prereqs = c.get("prerequisites", []) or []
            prereq_str = ", ".join(prereqs) if prereqs else "None"
            desc = c.get("description", "No description available.")
            objs = c.get("objectives", []) or []
            objs_str = "\n".join(f"- {obj}" for obj in objs) if objs else "None"
            outcomes = c.get("learning_outcomes", []) or []
            outcomes_str = "\n".join(f"- {out}" for out in outcomes) if outcomes else "None"

            overview_text = f"""COURSE SYLLABUS OVERVIEW
Course Code: {code}
Course Name: {name}
Instructor: {instructor}
Semester: {semester} {year}
Credits: {credits}
Prerequisites: {prereq_str}

Description:
{desc}

Objectives:
{objs_str}

Learning Outcomes:
{outcomes_str}"""

            chunks.append(
                {
                    "text": overview_text,
                    "payload": {
                        "type": "syllabus",
                        "chunk_type": "overview",
                        "course_code": code,
                        "course_name": name,
                        "instructor": instructor,
                        "semester": semester,
                        "year": year,
                        "credits": credits,
                    },
                }
            )

            grading = c.get("grading", []) or []
            grading_str = (
                "\n".join(f"- {g.get('component')}: {g.get('percentage')}%" for g in grading)
                if grading
                else "None"
            )

            exam = c.get("exam", {}) or {}
            has_final = exam.get("has_final", "N/A")
            duration = exam.get("duration", "N/A")
            fmt = exam.get("format", "N/A")
            closed_book = exam.get("closed_book", "N/A")
            closed_notes = exam.get("closed_notes", "N/A")

            policies = c.get("policies", []) or []
            policies_str = "\n".join(f"- {p}" for p in policies) if policies else "None"

            grading_text = f"""COURSE SYLLABUS GRADING, EXAMS & POLICIES
Course Code: {code}
Course Name: {name}
Instructor: {instructor}

Grading Scheme:
{grading_str}

Exam Details:
- Has Final Exam: {has_final}
- Duration: {duration}
- Format: {fmt}
- Closed Book: {closed_book}
- Closed Notes: {closed_notes}

Policies:
{policies_str}"""

            chunks.append(
                {
                    "text": grading_text,
                    "payload": {
                        "type": "syllabus",
                        "chunk_type": "grading_policies",
                        "course_code": code,
                        "course_name": name,
                        "instructor": instructor,
                        "semester": semester,
                        "year": year,
                        "credits": credits,
                    },
                }
            )

            topics = c.get("topics", []) or []
            topics_list = []
            for t in topics:
                weeks = t.get("weeks")
                week_str = f"Weeks {weeks}" if weeks else "Unscheduled"
                topic_name = t.get("topic", "N/A")
                readings = t.get("readings", []) or []
                readings_str = f" (Readings: {', '.join(readings)})" if readings else ""
                outcomes = t.get("outcomes", []) or []
                outcomes_str = f" - Outcomes: {'; '.join(outcomes)}" if outcomes else ""
                topics_list.append(f"- {week_str}: {topic_name}{readings_str}{outcomes_str}")
            topics_str = "\n".join(topics_list) if topics_list else "None"

            topics_text = f"""COURSE SYLLABUS WEEKLY TOPICS
Course Code: {code}
Course Name: {name}
Instructor: {instructor}

Weekly Schedule & Topics:
{topics_str}"""

            chunks.append(
                {
                    "text": topics_text,
                    "payload": {
                        "type": "syllabus",
                        "chunk_type": "topics",
                        "course_code": code,
                        "course_name": name,
                        "instructor": instructor,
                        "semester": semester,
                        "year": year,
                        "credits": credits,
                    },
                }
            )

            textbooks = c.get("textbooks", []) or []
            tb_list = []
            for tb in textbooks:
                title = tb.get("title", "N/A")
                authors = tb.get("authors", []) or []
                authors_str = ", ".join(authors) if authors else "N/A"
                edition = tb.get("edition")
                edition_str = f" ({edition} Edition)" if edition else ""
                yr = tb.get("year")
                yr_str = f", {yr}" if yr else ""
                tb_list.append(f"- '{title}' by {authors_str}{edition_str}{yr_str}")
            tb_str = "\n".join(tb_list) if tb_list else "None"

            tb_text = f"""COURSE SYLLABUS TEXTBOOKS & RESOURCES
Course Code: {code}
Course Name: {name}
Instructor: {instructor}

Required & Recommended Textbooks:
{tb_str}"""

            chunks.append(
                {
                    "text": tb_text,
                    "payload": {
                        "type": "syllabus",
                        "chunk_type": "textbooks",
                        "course_code": code,
                        "course_name": name,
                        "instructor": instructor,
                        "semester": semester,
                        "year": year,
                        "credits": credits,
                    },
                }
            )

        # Chunk Reviews
        for r in reviews:
            course_code = r.get("resolved_course_code", "UNKNOWN")
            course_name = r.get("resolved_course_name", "UNKNOWN")
            student_info = r.get("student", {}) or {}
            student_year = student_info.get("year_of_study", "N/A")
            semesters = r.get("semesters_offered", []) or []
            semesters_str = ", ".join(semesters) if semesters else "N/A"
            review_text = r.get("review") or ""
            gpa_range = r.get("gpa_range", "N/A")
            source_info = r.get("source", {}) or {}
            source_file = source_info.get("filename", "N/A")

            difficulty = None
            diff_match = re.search(
                r"difficulty\s+(?:was\s+a\s+|is\s+|was\s+)?(\d+)", review_text, re.IGNORECASE
            )
            if diff_match:
                try:
                    difficulty = int(diff_match.group(1))
                except Exception:
                    pass

            formatted_review = f"""STUDENT COURSE REVIEW
Course Code: {course_code}
Course Name: {course_name}
Semesters Offered: {semesters_str}
Reviewer Year of Study: {student_year}
Reviewer GPA Range: {gpa_range}

Student Feedback & Review:
{review_text}"""

            review_payload = {
                "type": "review",
                "course_code": course_code,
                "course_name": course_name,
                "student_year": student_year,
                "semesters_offered": semesters,
                "gpa_range": gpa_range,
                "source_file": source_file,
            }
            if difficulty is not None:
                review_payload["difficulty"] = difficulty

            chunks.append({"text": formatted_review, "payload": review_payload})

        return chunks

    def ingest_all(self, courses_json_path: str, reviews_json_path: str):
        if not self.vector_store or not self.embed_provider:
            raise ValueError("Vector store or Embedding provider not initialized.")

        with open(courses_json_path, "r", encoding="utf-8") as f:
            courses_data = json.load(f)
        with open(reviews_json_path, "r", encoding="utf-8") as f:
            reviews_data = json.load(f)

        courses = courses_data.get("courses", [])
        raw_reviews = reviews_data.get("reviews", [])

        processed_reviews = self._match_reviews_to_courses(courses, raw_reviews)
        chunks = self._generate_chunks(courses, processed_reviews)
        logger.info(f"Total chunks generated: {len(chunks)}")

        if self.vector_store.collection_exists(self.collection_name):
            logger.info(f"Collection '{self.collection_name}' already exists. Recreating...")
            self.vector_store.delete_collection(self.collection_name)

        self.vector_store.create_collection(self.collection_name, self.embed_provider.vector_size)

        texts_to_embed = [chunk["text"] for chunk in chunks]
        embeddings = self.embed_provider.embed(texts_to_embed)

        points = []
        for idx, (chunk, vector) in enumerate(zip(chunks, embeddings)):
            payload = chunk["payload"]
            payload["text"] = chunk["text"]
            points.append({"id": idx, "vector": vector, "payload": payload})

        batch_size = 100
        for i in range(0, len(points), batch_size):
            batch = points[i : i + batch_size]
            self.vector_store.upsert_points(self.collection_name, batch)
            logger.info(f"Uploaded points {i} to {min(i+batch_size, len(points))}...")

        logger.info("Ingestion complete! Vector database is fully seeded.")

    def search(
        self,
        query: str,
        limit: int = 5,
        item_type: Optional[str] = None,
        course_code: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        if not self.vector_store or not self.embed_provider:
            logger.warning("Vector store or embedding provider not initialized.")
            return []

        query_vectors = self.embed_provider.embed([query])
        query_vector = query_vectors[0]

        results = self.vector_store.query(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit * 2,  # Fetch wider candidate pool for hybrid re-ranking
            item_type=item_type,
            course_code=course_code,
        )

        # Hybrid BM25 Keyword Re-ranking boost
        query_terms = set(re.findall(r"\w+", query.lower()))
        for item in results:
            text = item.get("text", "").lower()
            term_matches = sum(1 for term in query_terms if term in text)
            keyword_score = term_matches / (len(query_terms) + 1e-5)
            # Combine vector similarity score with keyword match score
            item["score"] = round(0.7 * item["score"] + 0.3 * keyword_score, 4)

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:limit]

    def answer_question(
        self, query: str, limit: int = 6, provider: str = "auto", model: Optional[str] = None
    ) -> Dict[str, Any]:
        if not query or not query.strip():
            raise ValueError("Query string cannot be empty.")

        retrieved = self.search(query, limit=limit)

        context_str = ""
        for idx, item in enumerate(retrieved):
            payload = item["payload"]
            score = item["score"]
            c_type = str(payload.get("type", "unknown")).upper()
            c_code = payload.get("course_code", "N/A")
            c_name = payload.get("course_name", "N/A")

            context_str += f"\n--- Context Block {idx+1} [Type: {c_type} | Course: {c_code} - {c_name} | Match Score: {score:.4f}] ---\n"
            context_str += item["text"] + "\n"

        # Determine LLM Provider
        selected_provider_name = provider.lower()
        if selected_provider_name == "auto":
            # Prefer mistral if available, else groq, else check all providers
            if "mistral" in self.llm_providers and self.llm_providers["mistral"].is_available():
                selected_provider_name = "mistral"
            elif "groq" in self.llm_providers and self.llm_providers["groq"].is_available():
                selected_provider_name = "groq"
            else:
                # Pick any available provider
                available = [name for name, p in self.llm_providers.items() if p.is_available()]
                if available:
                    selected_provider_name = available[0]
                else:
                    raise ValueError(
                        "No active LLM providers available. Please set GROQ_API_KEY or MISTRAL_API_KEY."
                    )

        if selected_provider_name not in self.llm_providers:
            raise ValueError(f"LLM provider '{selected_provider_name}' is not configured.")

        active_provider = self.llm_providers[selected_provider_name]
        if not active_provider.is_available():
            raise ValueError(
                f"Provider '{selected_provider_name}' is configured but unavailable (missing API keys)."
            )

        system_prompt = (
            "You are Antigravity RAG, an advanced AI Course Advisor. Your job is to answer questions about "
            "university courses and student reviews based ONLY on the provided context blocks. Do not make up facts.\n"
            "If the context does not contain enough information to answer, state that clearly.\n"
            "Organize your answer beautifully using clean markdown, bullet points, and tables if necessary. "
            "Be precise, and mention course codes and instructors when referencing courses."
        )

        user_prompt = f"""User Question: {query}

Use the following retrieved context blocks from the syllabus catalog and student course reviews to formulate your response:
{context_str}

Please generate a comprehensive, accurate, and structured response addressing the user's question:"""

        logger.info(f"Generating LLM response using {active_provider.name}...")
        answer_text = active_provider.generate(system_prompt, user_prompt, model=model)

        return {
            "answer": answer_text,
            "retrieved_chunks": retrieved,
            "provider": active_provider.name,
            "model": model or "default",
        }
