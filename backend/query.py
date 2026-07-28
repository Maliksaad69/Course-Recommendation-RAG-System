import sys
import os
from rag_system import CourseRAGSystem

def main():
    rag = CourseRAGSystem(qdrant_url="http://localhost:6333")
    
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        print("Please enter a query about courses or reviews:")
        query = input("> ")
        
    if not query.strip():
        print("Empty query. Exiting.")
        return
        
    print(f"\nRetrieving context and generating answer for: '{query}'...")
    res = rag.answer_question(query)
    
    print("\n" + "="*40 + " ANSWER " + "="*40)
    print(res["answer"])
    print("="*88)
    print(f"Generated using: {res['provider'].upper()} ({res['model']})")
    
    print("\n" + "="*38 + " SOURCES RETRIEVED " + "="*38)
    for idx, item in enumerate(res["retrieved_chunks"]):
        payload = item["payload"]
        c_type = payload.get("type", "unknown").upper()
        c_code = payload.get("course_code", "N/A")
        c_name = payload.get("course_name", "N/A")
        
        info = ""
        if c_type == "SYLLABUS":
            info = f"Chunk: {payload.get('chunk_type')}"
        elif c_type == "REVIEW":
            info = f"GPA: {payload.get('gpa_range')} | Year: {payload.get('student_year')}"
            
        print(f"[{idx+1}] {c_type} | {c_code} - {c_name} (Score: {item['score']:.4f}) | {info}")
    print("="*88)

if __name__ == "__main__":
    main()
