import os
import json
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from rag_system import CourseRAGSystem

app = FastAPI(
    title="NASTP Course Recommendation RAG API",
    description="Backend API providing semantic search and LLM-powered recommendations for course syllabi and student reviews at NASTP.",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG system
base_dir = os.path.dirname(os.path.abspath(__file__))
rag = CourseRAGSystem(qdrant_url="http://localhost:6333")

class QueryRequest(BaseModel):
    query: str
    limit: Optional[int] = 6
    provider: Optional[str] = "auto"
    model: Optional[str] = None

class QueryResponse(BaseModel):
    answer: str
    provider: str
    model: str
    retrieved_chunks: List[Dict[str, Any]]

@app.post("/query", response_model=QueryResponse)
def query_rag(req: QueryRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    try:
        res = rag.answer_question(
            query=req.query,
            limit=req.limit,
            provider=req.provider,
            model=req.model
        )
        return QueryResponse(
            answer=res["answer"],
            provider=res["provider"],
            model=res["model"],
            retrieved_chunks=res["retrieved_chunks"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def run_ingestion_background():
    courses_path = os.path.join(base_dir, "courses.json")
    reviews_path = os.path.join(base_dir, "course_reviews.json")
    rag.ingest_all(courses_path, reviews_path)

@app.post("/ingest")
def trigger_ingest(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_ingestion_background)
    return {"message": "Ingestion started in the background."}

@app.get("/courses")
def get_courses():
    courses_path = os.path.join(base_dir, "courses.json")
    if not os.path.exists(courses_path):
        return []
    with open(courses_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    result = []
    for c in data.get("courses", []):
        info = c.get("course", {})
        result.append({
            "code": info.get("code"),
            "name": info.get("name"),
            "instructor": info.get("instructor"),
            "credits": info.get("credits"),
            "semester": info.get("semester"),
            "year": info.get("year"),
            "prerequisites": c.get("prerequisites", []),
            "description": c.get("description", "")
        })
    return result

@app.get("/courses/{code}")
def get_course_detail(code: str):
    courses_path = os.path.join(base_dir, "courses.json")
    reviews_path = os.path.join(base_dir, "course_reviews.json")
    
    course_detail = None
    if os.path.exists(courses_path):
        with open(courses_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for c in data.get("courses", []):
            if c.get("course", {}).get("code", "").lower() == code.lower():
                course_detail = c
                break
                
    if not course_detail:
        raise HTTPException(status_code=404, detail=f"Course {code} not found")
        
    # Get associated reviews
    associated_reviews = []
    if os.path.exists(reviews_path):
        with open(reviews_path, "r", encoding="utf-8") as f:
            rdata = json.load(f)
        for r in rdata.get("reviews", []):
            r_code = r.get("course", {}).get("code", "")
            if r_code.lower() == code.lower():
                associated_reviews.append(r)
                
    return {
        "course": course_detail,
        "reviews": associated_reviews
    }

@app.get("/stats")
def get_stats():
    courses_path = os.path.join(base_dir, "courses.json")
    reviews_path = os.path.join(base_dir, "course_reviews.json")
    total_courses = 0
    total_reviews = 0
    if os.path.exists(courses_path):
        with open(courses_path, "r", encoding="utf-8") as f:
            total_courses = len(json.load(f).get("courses", []))
    if os.path.exists(reviews_path):
        with open(reviews_path, "r", encoding="utf-8") as f:
            total_reviews = len(json.load(f).get("reviews", []))
    return {
        "status": "online",
        "total_courses": total_courses,
        "total_reviews": total_reviews,
        "qdrant_url": rag.qdrant_url,
        "mistral_available": rag.mistral_client is not None,
        "groq_available": rag.groq_client is not None
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)

