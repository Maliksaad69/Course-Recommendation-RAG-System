import json
import os
from typing import Any, Dict, List, Optional

import structlog
from auth import (
    TokenResponse,
    UserLoginRequest,
    UserProfileResponse,
    UserRegisterRequest,
    create_access_token,
    demo_users_db,
    get_current_user,
    require_role,
)
from config import settings
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from providers import (
    FakeEmbeddingProvider,
    FakeLLMProvider,
    FakeVectorStore,
    FastEmbedProvider,
    GroqLLMProvider,
    MistralLLMProvider,
    QdrantVectorStore,
)
from pydantic import BaseModel, Field
from rag_system import CourseRAGSystem

# Configure Structlog JSON Logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_log_level,
        structlog.processors.JSONRenderer(),
    ],
    logger_factory=structlog.PrintLoggerFactory(),
)
logger = structlog.get_logger("rag_api")

# Initialize Sentry Error Tracking if DSN is provided
if settings.SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.fastapi import FastApiIntegration

    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.ENVIRONMENT,
        traces_sample_rate=1.0,
        integrations=[FastApiIntegration()],
    )
    logger.info("Sentry error tracking initialized successfully.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API providing semantic search and LLM-powered recommendations for course syllabi and student reviews at NASTP.",
    version=settings.VERSION,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import time
import uuid

from fastapi import Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total", "Total HTTP requests count", ["method", "endpoint", "status_code"]
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds", "HTTP request duration in seconds", ["method", "endpoint"]
)


@app.middleware("http")
async def add_request_context_and_logging(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start_time = time.time()

    response = await call_next(request)
    duration_s = time.time() - start_time
    duration_ms = round(duration_s * 1000, 2)

    endpoint = request.url.path
    HTTP_REQUESTS_TOTAL.labels(
        method=request.method, endpoint=endpoint, status_code=response.status_code
    ).inc()
    HTTP_REQUEST_DURATION_SECONDS.labels(method=request.method, endpoint=endpoint).observe(
        duration_s
    )

    logger.info(
        "http_request",
        request_id=request_id,
        method=request.method,
        endpoint=endpoint,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


base_dir = os.path.dirname(os.path.abspath(__file__))

# Global RAG Instance initialized according to environment
if settings.ENVIRONMENT == "testing":
    logger.info("Initializing CourseRAGSystem with fake providers for testing environment.")
    rag = CourseRAGSystem(
        vector_store=FakeVectorStore(),
        embed_provider=FakeEmbeddingProvider(),
        llm_providers={
            "groq": FakeLLMProvider("groq", "Mock Groq answer"),
            "mistral": FakeLLMProvider("mistral", "Mock Mistral answer"),
        },
    )
else:
    logger.info("Initializing CourseRAGSystem with production providers.")
    rag = CourseRAGSystem(
        vector_store=QdrantVectorStore(
            url=settings.QDRANT_URL, path=settings.QDRANT_PATH, api_key=settings.QDRANT_API_KEY
        ),
        embed_provider=FastEmbedProvider(),
        llm_providers={
            "groq": GroqLLMProvider(api_key=settings.GROQ_API_KEY),
            "mistral": MistralLLMProvider(api_key=settings.MISTRAL_API_KEY),
        },
    )


# Request & Response Models
class QueryRequest(BaseModel):
    query: str = Field(..., description="User question or recommendation query")
    limit: Optional[int] = Field(6, ge=1, le=20, description="Max context chunks to retrieve")
    provider: Optional[str] = Field(
        "auto", description="LLM provider name: 'auto', 'groq', or 'mistral'"
    )
    model: Optional[str] = Field(None, description="Optional LLM model override")
    filters: Optional[Dict[str, Any]] = Field(
        None,
        description="Optional metadata filters (e.g. {'semester': 'Spring', 'instructor': 'Dr. Smith'})",
    )


class QueryResponse(BaseModel):
    answer: str
    provider: str
    model: str
    retrieved_chunks: List[Dict[str, Any]]
    filters_applied: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str
    services: Dict[str, Any]


@app.get("/health", response_model=HealthResponse)
def get_health():
    qdrant_ok = rag.vector_store.is_available() if rag.vector_store else False
    groq_ok = rag.llm_providers.get("groq").is_available() if "groq" in rag.llm_providers else False
    mistral_ok = (
        rag.llm_providers.get("mistral").is_available() if "mistral" in rag.llm_providers else False
    )

    overall_status = (
        "healthy"
        if qdrant_ok and (groq_ok or mistral_ok or settings.ENVIRONMENT == "testing")
        else "degraded"
    )

    return HealthResponse(
        status=overall_status,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        services={
            "qdrant": "available" if qdrant_ok else "unavailable",
            "groq": "configured" if groq_ok else "unconfigured",
            "mistral": "configured" if mistral_ok else "unconfigured",
        },
    )


@app.get("/metrics")
def get_metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


# --- Authentication & User Management Endpoints ---
@app.post("/auth/register", response_model=TokenResponse)
def register_user(req: UserRegisterRequest):
    if req.email in demo_users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists.",
        )
    role = req.role or "student"
    demo_users_db[req.email] = {
        "email": req.email,
        "password": req.password,
        "full_name": req.full_name,
        "role": role,
        "created_at": "2026-08-22T00:00:00Z",
    }
    access_token = create_access_token(data={"sub": req.email})
    return TokenResponse(access_token=access_token, user_email=req.email, role=role)


@app.post("/auth/login", response_model=TokenResponse)
def login_user(req: UserLoginRequest):
    user = demo_users_db.get(req.email)
    if not user or user["password"] != req.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password credentials.",
        )
    role = user.get("role", "student")
    access_token = create_access_token(data={"sub": req.email})
    return TokenResponse(access_token=access_token, user_email=req.email, role=role)


@app.get("/auth/me", response_model=UserProfileResponse)
def get_user_profile(current_email: str = Depends(get_current_user)):
    user = demo_users_db[current_email]
    return UserProfileResponse(
        email=user["email"],
        full_name=user["full_name"],
        role=user.get("role", "student"),
        created_at=user["created_at"],
    )


@app.post("/admin/reingest")
def trigger_admin_reingest(
    bg_tasks: BackgroundTasks, admin_email: str = Depends(require_role("admin"))
):
    logger.info("Triggering admin re-ingestion background task", admin_email=admin_email)
    bg_tasks.add_task(run_ingestion_background)
    return {"message": "Re-ingestion task triggered successfully", "initiated_by": admin_email}


class BoundedLRUCache:
    def __init__(self, maxsize: int = 256):
        self.maxsize = maxsize
        self._cache: Dict[str, QueryResponse] = {}

    def get(self, key: str) -> Optional[QueryResponse]:
        if key in self._cache:
            # Move key to end to mark as recently used
            val = self._cache.pop(key)
            self._cache[key] = val
            return val
        return None

    def set(self, key: str, value: QueryResponse) -> None:
        if key in self._cache:
            self._cache.pop(key)
        elif len(self._cache) >= self.maxsize:
            # Evict oldest item (first inserted)
            oldest_key = next(iter(self._cache))
            self._cache.pop(oldest_key)
        self._cache[key] = value

    def clear(self) -> None:
        self._cache.clear()

    def __len__(self) -> int:
        return len(self._cache)

    def __contains__(self, key: str) -> bool:
        return key in self._cache


query_cache = BoundedLRUCache(maxsize=256)


@app.post("/query", response_model=QueryResponse)
def query_rag(req: QueryRequest):
    if not req.query or not req.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query string cannot be empty or whitespace.",
        )
    cache_key = f"{req.query.strip()}:{req.limit}:{req.provider}:{req.model}"
    cached_val = query_cache.get(cache_key)
    if cached_val:
        logger.info("Serving query response from bounded memory cache", cache_key=cache_key)
        return cached_val

    try:
        res = rag.answer_question(
            query=req.query, limit=req.limit or 6, provider=req.provider or "auto", model=req.model
        )
        chunks = res["retrieved_chunks"]
        if req.filters:
            filtered_chunks = []
            for chunk in chunks:
                match = True
                payload = chunk.get("payload", {})
                for f_key, f_val in req.filters.items():
                    if str(payload.get(f_key, "")).lower() != str(f_val).lower():
                        match = False
                        break
                if match:
                    filtered_chunks.append(chunk)
            chunks = filtered_chunks

        response_data = QueryResponse(
            answer=res["answer"],
            provider=res["provider"],
            model=res["model"],
            retrieved_chunks=chunks,
            filters_applied=req.filters,
        )
        query_cache.set(cache_key, response_data)
        return response_data
    except ValueError as ve:
        logger.warning(f"Bad request in /query: {ve}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.exception(f"Internal error processing query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while processing the RAG query.",
        )


from fastapi.responses import StreamingResponse


@app.post("/query/stream")
def query_rag_stream(req: QueryRequest):
    if not req.query or not req.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query string cannot be empty or whitespace.",
        )

    def event_generator():
        res = rag.answer_question(
            query=req.query, limit=req.limit or 6, provider=req.provider or "auto", model=req.model
        )
        answer = res["answer"]
        chunk_size = 20
        for i in range(0, len(answer), chunk_size):
            token = answer[i : i + chunk_size]
            yield f"data: {json.dumps({'token': token})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


def run_ingestion_background():
    courses_path = os.path.join(base_dir, "courses.json")
    reviews_path = os.path.join(base_dir, "course_reviews.json")
    try:
        rag.ingest_all(courses_path, reviews_path)
        query_cache.clear()
        logger.info("Cleared RAG query cache post-ingestion.")
    except Exception as e:
        logger.exception(f"Background ingestion failed: {e}")


@app.post("/ingest")
def trigger_ingest(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_ingestion_background)
    return {"message": "Ingestion started in the background."}


@app.get("/courses")
def get_courses():
    courses_path = os.path.join(base_dir, "courses.json")
    if not os.path.exists(courses_path):
        return []
    try:
        with open(courses_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        result = []
        for c in data.get("courses", []):
            info = c.get("course", {})
            result.append(
                {
                    "code": info.get("code"),
                    "name": info.get("name"),
                    "instructor": info.get("instructor"),
                    "credits": info.get("credits"),
                    "semester": info.get("semester"),
                    "year": info.get("year"),
                    "prerequisites": c.get("prerequisites", []),
                    "description": c.get("description", ""),
                }
            )
        return result
    except Exception as e:
        logger.exception(f"Failed to read courses: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error loading courses catalog.",
        )


@app.get("/courses/{code}")
def get_course_detail(code: str):
    courses_path = os.path.join(base_dir, "courses.json")
    reviews_path = os.path.join(base_dir, "course_reviews.json")

    course_detail = None
    if os.path.exists(courses_path):
        try:
            with open(courses_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for c in data.get("courses", []):
                if c.get("course", {}).get("code", "").lower() == code.lower():
                    course_detail = c
                    break
        except Exception as e:
            logger.exception(f"Error reading course detail for {code}: {e}")

    if not course_detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Course '{code}' not found"
        )

    associated_reviews = []
    if os.path.exists(reviews_path):
        try:
            with open(reviews_path, "r", encoding="utf-8") as f:
                rdata = json.load(f)
            for r in rdata.get("reviews", []):
                r_code = r.get("course", {}).get("code", "")
                if r_code.lower() == code.lower():
                    associated_reviews.append(r)
        except Exception as e:
            logger.exception(f"Error loading course reviews for {code}: {e}")

    return {"course": course_detail, "reviews": associated_reviews}


@app.get("/stats")
def get_stats():
    courses_path = os.path.join(base_dir, "courses.json")
    reviews_path = os.path.join(base_dir, "course_reviews.json")
    total_courses = 0
    total_reviews = 0
    if os.path.exists(courses_path):
        try:
            with open(courses_path, "r", encoding="utf-8") as f:
                total_courses = len(json.load(f).get("courses", []))
        except Exception:
            pass
    if os.path.exists(reviews_path):
        try:
            with open(reviews_path, "r", encoding="utf-8") as f:
                total_reviews = len(json.load(f).get("reviews", []))
        except Exception:
            pass

    qdrant_avail = rag.vector_store.is_available() if rag.vector_store else False
    mistral_avail = (
        rag.llm_providers.get("mistral").is_available() if "mistral" in rag.llm_providers else False
    )
    groq_avail = (
        rag.llm_providers.get("groq").is_available() if "groq" in rag.llm_providers else False
    )

    return {
        "status": "online",
        "total_courses": total_courses,
        "total_reviews": total_reviews,
        "qdrant_url": settings.QDRANT_URL or "http://localhost:6333",
        "qdrant_available": qdrant_avail,
        "mistral_available": mistral_avail,
        "groq_available": groq_avail,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
