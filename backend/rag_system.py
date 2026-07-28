import os
import json
import re
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from fastembed import TextEmbedding
from mistralai.client import Mistral
from groq import Groq

# Load environment variables
load_dotenv()

class CourseRAGSystem:
    def __init__(self, qdrant_path: Optional[str] = None, qdrant_url: Optional[str] = None, collection_name: str = "course_catalog"):
        # Default to port 6333 server if neither path nor URL is specified
        if qdrant_path is None and qdrant_url is None:
            qdrant_url = "http://localhost:6333"
            
        self.qdrant_path = qdrant_path
        self.qdrant_url = qdrant_url
        self.collection_name = collection_name
        
        # Initialize clients
        print("Initializing Qdrant Client...")
        if qdrant_url:
            qdrant_api_key = os.getenv("QDRANT_API_KEY")
            if qdrant_api_key:
                print(f"Connecting to Qdrant server at {qdrant_url} with API key...")
            else:
                print(f"Connecting to Qdrant server at {qdrant_url}...")
            self.qdrant_client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        else:
            print(f"Using local Qdrant database storage at {qdrant_path}...")
            self.qdrant_client = QdrantClient(path=qdrant_path)
        
        print("Initializing FastEmbed TextEmbedding Model (BAAI/bge-small-en-v1.5)...")
        self.embed_model = TextEmbedding()
        self.vector_size = 384  # bge-small-en-v1.5 embedding size
        
        # Initialize LLM keys/clients
        self.mistral_key = os.getenv("MISTRAL_API_KEY")
        self.groq_key = os.getenv("GROQ_API_KEY")
        
        self.mistral_client = Mistral(api_key=self.mistral_key) if self.mistral_key else None
        self.groq_client = Groq(api_key=self.groq_key) if self.groq_key else None

    def clean_string(self, s: str) -> str:
        if not s:
            return ""
        return re.sub(r'[^a-z0-9]', '', str(s).lower())

    def _match_reviews_to_courses(self, courses: List[Dict], reviews: List[Dict]) -> List[Dict]:
        """
        Matches reviews to official courses from courses.json.
        Returns reviews with an updated/resolved course code and official course name.
        """
        print("Matching reviews to course catalog...")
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
            
            resolved_course = None
            
            # 1. Direct code match
            if code:
                ccode = self.clean_string(code)
                if ccode in course_by_code:
                    resolved_course = course_by_code[ccode]
                    
            # 2. Substring/token match for codes (e.g. "pol246" inside "hist243&pol246")
            if not resolved_course and code:
                ccode = self.clean_string(code)
                for clean_c, orig_c, c_obj in all_codes_cleaned:
                    if ccode in clean_c or clean_c in ccode:
                        resolved_course = c_obj
                        break
                        
            # 3. Direct name match
            if not resolved_course and name:
                cname = self.clean_string(name)
                if cname in course_by_name:
                    resolved_course = course_by_name[cname]
                    
            # 4. Alias match
            if not resolved_course:
                for alias in aliases:
                    calias = self.clean_string(alias)
                    if calias in course_by_code:
                        resolved_course = course_by_code[calias]
                        break
                    for clean_c, orig_c, c_obj in all_codes_cleaned:
                        if calias in clean_c or clean_c in calias:
                            resolved_course = c_obj
                            break
                    if calias in course_by_name:
                        resolved_course = course_by_name[calias]
                        break
                        
            # 5. Fuzzy/substring name match
            if not resolved_course and name:
                cname = self.clean_string(name)
                for course_clean_name, c_obj in course_by_name.items():
                    if cname in course_clean_name or course_clean_name in cname:
                        resolved_course = c_obj
                        break

            # Create a copy and enrich it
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

        print(f"Successfully matched {resolved_count}/{len(reviews)} reviews to courses in catalog ({resolved_count/len(reviews)*100:.2f}%)")
        return processed_reviews

    def _generate_chunks(self, courses: List[Dict], reviews: List[Dict]) -> List[Dict[str, Any]]:
        """
        Creates semantic chunks with structured text layouts and builds point payloads.
        """
        print("Generating chunks for course catalog and reviews...")
        chunks = []

        # 1. Chunk Courses
        for c in courses:
            info = c.get("course", {}) or {}
            code = info.get("code", "N/A")
            name = info.get("name", "N/A")
            instructor = info.get("instructor", "N/A")
            semester = info.get("semester", "N/A")
            year = info.get("year", "N/A")
            credits = info.get("credits", "N/A")

            # Overview Chunk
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

            chunks.append({
                "text": overview_text,
                "payload": {
                    "type": "syllabus",
                    "chunk_type": "overview",
                    "course_code": code,
                    "course_name": name,
                    "instructor": instructor,
                    "semester": semester,
                    "year": year,
                    "credits": credits
                }
            })

            # Grading & Policies Chunk
            grading = c.get("grading", []) or []
            grading_str = "\n".join(f"- {g.get('component')}: {g.get('percentage')}%" for g in grading) if grading else "None"
            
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

            chunks.append({
                "text": grading_text,
                "payload": {
                    "type": "syllabus",
                    "chunk_type": "grading_policies",
                    "course_code": code,
                    "course_name": name,
                    "instructor": instructor,
                    "semester": semester,
                    "year": year,
                    "credits": credits
                }
            })

            # Topics Chunk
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

            chunks.append({
                "text": topics_text,
                "payload": {
                    "type": "syllabus",
                    "chunk_type": "topics",
                    "course_code": code,
                    "course_name": name,
                    "instructor": instructor,
                    "semester": semester,
                    "year": year,
                    "credits": credits
                }
            })

            # Textbooks Chunk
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

            chunks.append({
                "text": tb_text,
                "payload": {
                    "type": "syllabus",
                    "chunk_type": "textbooks",
                    "course_code": code,
                    "course_name": name,
                    "instructor": instructor,
                    "semester": semester,
                    "year": year,
                    "credits": credits
                }
            })

        # 2. Chunk Reviews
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
            
            # Try to extract difficulty rating if present in review text (e.g. "Course difficulty was a 3")
            difficulty = None
            diff_match = re.search(r'difficulty\s+(?:was\s+a\s+|is\s+|was\s+)?(\d+)', review_text, re.IGNORECASE)
            if diff_match:
                try:
                    difficulty = int(diff_match.group(1))
                except:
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
                "source_file": source_file
            }
            if difficulty is not None:
                review_payload["difficulty"] = difficulty

            chunks.append({
                "text": formatted_review,
                "payload": review_payload
            })

        return chunks

    def ingest_all(self, courses_json_path: str, reviews_json_path: str):
        """
        Full ingestion pipeline: match, chunk, embed, and index.
        """
        # Load JSON datasets
        with open(courses_json_path, 'r', encoding='utf-8') as f:
            courses_data = json.load(f)
        with open(reviews_json_path, 'r', encoding='utf-8') as f:
            reviews_data = json.load(f)

        courses = courses_data.get("courses", [])
        raw_reviews = reviews_data.get("reviews", [])

        # Match reviews to courses
        processed_reviews = self._match_reviews_to_courses(courses, raw_reviews)

        # Generate chunks
        chunks = self._generate_chunks(courses, processed_reviews)
        print(f"Total chunks generated: {len(chunks)}")

        # Initialize Qdrant collection
        print(f"Initializing Qdrant collection: '{self.collection_name}'...")
        if self.qdrant_client.collection_exists(self.collection_name):
            print(f"Collection '{self.collection_name}' already exists. Deleting and recreating...")
            self.qdrant_client.delete_collection(self.collection_name)

        self.qdrant_client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=self.vector_size, distance=Distance.COSINE)
        )

        # Generate embeddings and upload in batches
        print("Generating embeddings & uploading to Qdrant (in batches)...")
        texts_to_embed = [chunk["text"] for chunk in chunks]
        
        # FastEmbed embed returns an iterator of np.ndarrays
        embeddings_iter = self.embed_model.embed(texts_to_embed)
        embeddings = list(embeddings_iter)

        points = []
        for idx, (chunk, vector) in enumerate(zip(chunks, embeddings)):
            payload = chunk["payload"]
            payload["text"] = chunk["text"] # Store text inside payload for retrieval
            
            point = PointStruct(
                id=idx,
                vector=vector.tolist(),
                payload=payload
            )
            points.append(point)

        # Batch upload to Qdrant
        batch_size = 100
        for i in range(0, len(points), batch_size):
            batch = points[i:i+batch_size]
            self.qdrant_client.upsert(
                collection_name=self.collection_name,
                points=batch
            )
            print(f"Uploaded points {i} to {min(i+batch_size, len(points))}...")

        print("Ingestion complete! Vector database is fully seeded.")

    def search(self, query: str, limit: int = 5, item_type: Optional[str] = None, course_code: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Performs semantic vector search with optional payload filters.
        """
        # Embed the query
        query_vector = list(self.embed_model.embed([query]))[0].tolist()

        # Build Qdrant filter if filters are provided
        qdrant_filter = None
        filter_conditions = []

        if item_type:
            filter_conditions.append(
                FieldCondition(
                    key="type",
                    match=MatchValue(value=item_type)
                )
            )
        
        if course_code:
            # Match course code case-insensitively/cleaned or direct
            filter_conditions.append(
                FieldCondition(
                    key="course_code",
                    match=MatchValue(value=course_code)
                )
            )

        if filter_conditions:
            qdrant_filter = Filter(must=filter_conditions)

        # Execute Search
        search_results = self.qdrant_client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            query_filter=qdrant_filter,
            limit=limit
        )

        # Format results
        formatted_results = []
        for res in search_results.points:
            formatted_results.append({
                "score": res.score,
                "payload": res.payload,
                "text": res.payload.get("text", "")
            })
        return formatted_results

    def answer_question(self, query: str, limit: int = 6, provider: str = "auto", model: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieves context and generates an LLM completion using Mistral or Groq.
        """
        # 1. Search vector DB for context
        # Check if the query specifically mentions course codes to apply heuristic booster or filter,
        # otherwise do a standard dense vector search.
        retrieved = self.search(query, limit=limit)
        
        # 2. Prepare Context
        context_str = ""
        for idx, item in enumerate(retrieved):
            payload = item["payload"]
            score = item["score"]
            c_type = payload.get("type", "unknown").upper()
            c_code = payload.get("course_code", "N/A")
            c_name = payload.get("course_name", "N/A")
            
            context_str += f"\n--- Context Block {idx+1} [Type: {c_type} | Course: {c_code} - {c_name} | Match Score: {score:.4f}] ---\n"
            context_str += item["text"] + "\n"

        # 3. Determine LLM client to use
        selected_provider = provider.lower()
        if selected_provider == "auto":
            if self.mistral_client:
                selected_provider = "mistral"
            elif self.groq_client:
                selected_provider = "groq"
            else:
                raise ValueError("No LLM API keys found. Please set MISTRAL_API_KEY or GROQ_API_KEY in .env")

        # Set default models
        if not model:
            if selected_provider == "mistral":
                model = "codestral-2508"  # or open-mixtral-8x22b
            else: # groq
                model = "llama3-70b-8192" # or mixtral-8x7b-32768, llama3-8b-8192

        # 4. Construct LLM Prompts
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

        # 5. Call LLM
        print(f"Generating answer using {selected_provider.upper()} (Model: {model})...")
        answer_text = ""
        
        try:
            if selected_provider == "mistral":
                if not self.mistral_client:
                    raise ValueError("Mistral Client is not initialized. Make sure MISTRAL_API_KEY is in .env")
                
                chat_completion = self.mistral_client.chat.complete(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    model=model,
                    temperature=0.2,
                    max_tokens=2048,
                )
                answer_text = chat_completion.choices[0].message.content
                
            elif selected_provider == "groq":
                if not self.groq_client:
                    raise ValueError("Groq Client is not initialized. Make sure GROQ_API_KEY is in .env")
                
                chat_completion = self.groq_client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    model=model,
                    temperature=0.2,
                    max_tokens=2048,
                )
                answer_text = chat_completion.choices[0].message.content
            else:
                raise ValueError(f"Unsupported LLM provider: {selected_provider}")
                
        except Exception as e:
            print(f"Error during LLM generation: {e}")
            answer_text = f"An error occurred while generating the response: {str(e)}\n\nHere is the retrieved context:\n{context_str}"

        return {
            "answer": answer_text,
            "retrieved_chunks": retrieved,
            "provider": selected_provider,
            "model": model
        }
