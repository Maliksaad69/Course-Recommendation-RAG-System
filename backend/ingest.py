import os
from rag_system import CourseRAGSystem

def main():
    # Define paths relative to workspace root
    base_dir = os.path.dirname(os.path.abspath(__file__))
    courses_path = os.path.join(base_dir, "courses.json")
    reviews_path = os.path.join(base_dir, "course_reviews.json")
    
    print(f"Courses path: {courses_path}")
    print(f"Reviews path: {reviews_path}")
    
    # Initialize and run the RAG system ingestion with Qdrant server on port 6333
    rag = CourseRAGSystem(qdrant_url="http://localhost:6333")
    rag.ingest_all(courses_path, reviews_path)

if __name__ == "__main__":
    main()
