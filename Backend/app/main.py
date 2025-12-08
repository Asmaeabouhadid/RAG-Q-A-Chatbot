from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import os
import sys

# Add parent directory to path to import rag_pipeline
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag_pipeline import RAGPipeline

app = FastAPI(title="RAG Q&A Chatbot API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],  # Next.js default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline (ChromaDB only)
VECTOR_STORE_DIR = os.getenv("VECTOR_STORE_DIR", "./vector_store")

try:
    rag_pipeline = RAGPipeline(persist_directory=VECTOR_STORE_DIR)
    print("✅ RAG Pipeline initialized successfully")
except Exception as e:
    print(f"❌ Error initializing RAG Pipeline: {e}")
    rag_pipeline = None


class QuestionRequest(BaseModel):
    question: str


class AnswerResponse(BaseModel):
    answer: str
    sources: List[str]


@app.get("/")
async def root():
    return {
        "message": "RAG Q&A Chatbot API",
        "status": "running",
        "vector_store": VECTOR_STORE_DIR,
        "vector_backend": "chroma_db"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "pipeline_initialized": rag_pipeline is not None
    }


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question and get an answer with sources
    """
    if not rag_pipeline:
        raise HTTPException(
            status_code=503,
            detail="RAG pipeline not initialized. Please run ingestion first."
        )
    
    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )
    
    try:
        result = rag_pipeline.ask(request.question.strip())
        return AnswerResponse(
            answer=result.get("answer", "No answer found"),
            sources=result.get("sources", [])
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)




