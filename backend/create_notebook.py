import json
import os

def create_notebook():
    notebook = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Course Recommendation RAG System\n",
                    "\n",
                    "This notebook guides you through the ingestion pipeline and interactive testing of the Retrieval-Augmented Generation (RAG) system for university courses and student reviews.\n",
                    "\n",
                    "### Architecture Overview\n",
                    "1. **Ingestion & Matching**: Reviews in `course_reviews.json` are linked to official courses in `courses.json` using codes, aliases, and names.\n",
                    "2. **Semantic Chunking**: Course syllabi are divided into structured chunks (Overview, Grading/Exams, Topics, Textbooks) to preserve dense information. Reviews are indexed as standalone opinion documents.\n",
                    "3. **Local Embeddings**: Chunks are embedded locally using `FastEmbed` (`BAAI/bge-small-en-v1.5`).\n",
                    "4. **Vector Storage**: Vectors are stored in a Qdrant server running on port 6333.\n",
                    "5. **LLM Orchestration**: Queries retrieve the top contexts from Qdrant and pass them to **Mistral** or **Groq** to generate context-grounded answers."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Initialize the RAG system\n",
                    "import os\n",
                    "from rag_system import CourseRAGSystem\n",
                    "\n",
                    "rag = CourseRAGSystem(qdrant_url=\"http://localhost:6333\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 1. Trigger Ingestion (Only required once)\n",
                    "\n",
                    "Run the cell below to parse the json files, generate semantic chunks, generate local embeddings, and populate your local Qdrant database."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Run full ingestion pipeline\n",
                    "courses_path = \"./courses.json\"\n",
                    "reviews_path = \"./course_reviews.json\"\n",
                    "\n",
                    "rag.ingest_all(courses_path, reviews_path)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 2. Testing Semantic Search\n",
                    "\n",
                    "Let's test retrieving the most relevant syllabus blocks and reviews for a query. This searches the vector database directly without calling the LLM."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "query = \"Is AST 104 graded heavily on exams? What is the grading breakdown?\"\n",
                    "results = rag.search(query, limit=3)\n",
                    "\n",
                    "for idx, res in enumerate(results):\n",
                    "    payload = res['payload']\n",
                    "    print(f\"=== Result {idx+1} [Score: {res['score']:.4f} | Type: {payload['type'].upper()}] ===\")\n",
                    "    print(res['text'])\n",
                    "    print(\"-\" * 80 + \"\\n\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 3. Querying the LLM (RAG)\n",
                    "\n",
                    "Now let's ask a complex question that requires retrieving context and answering using Mistral or Groq.\n",
                    "\n",
                    "> Note: You can select the LLM provider using `provider='mistral'` or `provider='groq'`. Passing `'auto'` will automatically choose whichever key is available in your `.env` file."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "from IPython.display import display, Markdown\n",
                    "\n",
                    "query = \"Recommend me some finance or accounting courses. What do student reviews say about their instructors and difficulty?\"\n",
                    "res = rag.answer_question(query, provider=\"auto\")\n",
                    "\n",
                    "print(f\"Answer generated using: {res['provider'].upper()} ({res['model']})\\n\")\n",
                    "display(Markdown(res[\"answer\"]))"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 4. Run the REST API Server\n",
                    "\n",
                    "To launch the FastAPI backend server:\n",
                    "1. Open a terminal.\n",
                    "2. Run the command: `./venv/bin/uvicorn api:app --reload`\n",
                    "3. Open your browser and navigate to http://127.0.0.1:8000/docs to test the interactive OpenAPI endpoints."
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    
    target_path = "/home/saad/Desktop/NASTP Internship/CourseRecommendation/backend/injestion.ipynb"
    with open(target_path, "w", encoding="utf-8") as f:
        json.dump(notebook, f, indent=1)
        
    print(f"Successfully created notebook at: {target_path}")

if __name__ == "__main__":
    create_notebook()
