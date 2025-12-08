# RAG Q&A Chatbot

A complete Retrieval-Augmented Generation (RAG) application that answers questions based on ingested documents. Built with FastAPI backend, Next.js frontend, and Docker containerization.

## 🎯 Project Overview

This project implements a full RAG pipeline that:
- Ingests documents (PDF, TXT, MD)
- Splits documents into chunks
- Generates embeddings using OpenAI or HuggingFace models
- Stores embeddings in a vector database (ChromaDB)
- Provides a REST API for question answering
- Offers a modern chat interface for interaction

## 📋 Requirements

- Docker and Docker Compose
- Python 3.13.3 (for local development)
- Node.js 20+ (for local frontend development)
- OpenAI API key (optional, for better LLM responses)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd challengeChatbot
```

### 2. Prepare Documents

Place your documents (PDF, TXT, or MD files) in the `backend/data/` directory:

```bash
backend/data/
  ├── document1.pdf
  ├── document2.txt
  └── document3.md
```

### 3. Set Environment Variables (Optional)

Create a `.env` file in the root directory:

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

**Note:** If you don't provide an OpenAI API key, the system will use:
- HuggingFace embeddings (sentence-transformers/all-MiniLM-L6-v2)
- A mock LLM for responses (for testing only)

### 4. Build and Run

All services are managed through `docker.sh` as required by the challenge.

```bash
# Make docker.sh executable (Linux/Mac)
chmod +x docker.sh

# Build Docker images
./docker.sh build

# Start services
./docker.sh up

# Ingest documents into ChromaDB
./docker.sh ingest
```

### 5. Access the Application

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## 📖 Usage

### Docker Commands

The `docker.sh` script provides all necessary commands:

```bash
./docker.sh build      # Build Docker images
./docker.sh up         # Start all services
./docker.sh down       # Stop all services
./docker.sh ingest     # Run document ingestion (ChromaDB)
./docker.sh logs       # Show logs (all services)
./docker.sh logs backend  # Show logs for specific service
./docker.sh restart    # Restart all services
./docker.sh status     # Show service status
./docker.sh shell      # Open shell in backend container
./docker.sh clean      # Remove all containers and volumes
```

### API Usage

#### POST /ask

Ask a question and get an answer with sources.

**Request:**
```json
{
  "question": "What is the main topic of the documents?"
}
```

**Response:**
```json
{
  "answer": "The documents discuss...",
  "sources": ["document1.pdf", "document2.txt"]
}
```

**Example with curl:**
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic?"}'
```

#### GET /health

Check API health status.

```bash
curl http://localhost:8000/health
```

## 🏗️ Architecture

### Project Structure

```
challengeChatbot/
├── backend/
│   ├── app/
│   │   └── main.py          # FastAPI application (POST /ask)
│   ├── scripts/
│   │   └── ingest.py        # Document ingestion script
│   ├── data/                # Documents to ingest (PDF/TXT/MD)
│   ├── vector_store/        # ChromaDB vector database storage
│   ├── rag_pipeline.py      # RAG pipeline implementation
│   ├── requirements.txt     # Python dependencies
│   └── Dockerfile           # Backend Docker image
├── frontend/
│   ├── app/
│   │   ├── page.tsx         # Main chat interface
│   │   ├── layout.tsx       # App layout
│   │   ├── globals.css      # Global styles
│   │   └── page.module.css  # Component styles
│   ├── public/              # Static assets (optional)
│   ├── package.json         # Node.js dependencies
│   └── Dockerfile           # Frontend Docker image
├── docker-compose.yml       # Docker Compose configuration
├── docker.sh                # Docker management script
└── README.md                # This file
```

### Technology Stack

**Backend:**
- FastAPI - Modern Python web framework
- LangChain - RAG framework
- ChromaDB - Vector database
- OpenAI/HuggingFace - Embeddings and LLM
- PyPDF2 - PDF parsing
- Uvicorn - ASGI server

**Frontend:**
- Next.js 14 - React framework
- TypeScript - Type safety
- CSS Modules - Styled components

**Infrastructure:**
- Docker & Docker Compose - Containerization
- Python 3.13.3 - Backend runtime
- Node.js 20 - Frontend runtime

## 🔧 Configuration

### Vector Store

This implementation uses **ChromaDB only** as the vector store. No FAISS is used.

### Embedding Models

- **OpenAI** (if API key provided): Uses `text-embedding-ada-002`
- **HuggingFace** (fallback): Uses `sentence-transformers/all-MiniLM-L6-v2`

### LLM Models

- **OpenAI** (if API key provided): Uses `gpt-3.5-turbo`
- **Mock LLM** (fallback): Returns placeholder responses

## 🧪 Testing

### Manual Testing

1. **Test Ingestion:**
   ```bash
   ./docker.sh ingest
   ```

2. **Test API:**
   ```bash
   curl -X POST http://localhost:8000/ask \
     -H "Content-Type: application/json" \
     -d '{"question": "Test question"}'
   ```

3. **Test Frontend:**
   - Open http://localhost:3000
   - Type a question and verify response

### Validation Checklist

- [ ] Documents are successfully ingested
- [ ] Vector store is created in `backend/vector_store/`
- [ ] Backend API responds to `/health`
- [ ] Backend API responds to `/ask` with answers
- [ ] Frontend displays chat interface
- [ ] Frontend can send questions and receive answers
- [ ] Sources are displayed correctly

## 📝 Decisions & Tradeoffs

### Why FAISS by Default?

- **Windows Compatibility:** FAISS works better on Windows than ChromaDB
- **Performance:** FAISS is faster for similarity search
- **Simplicity:** Easier to set up and use

**Tradeoff:** FAISS requires manual persistence management, while ChromaDB handles it automatically.

### Why HuggingFace Embeddings as Fallback?

- **Offline Capability:** Works without API keys
- **Cost:** Free to use
- **Privacy:** Data stays local

**Tradeoff:** Slightly lower quality than OpenAI embeddings, but sufficient for many use cases.

### Why FastAPI?

- **Performance:** Fast, async support
- **Documentation:** Auto-generated API docs
- **Type Safety:** Pydantic models
- **Modern:** Python 3.13+ compatible

### Why Next.js?

- **React Framework:** Modern, component-based
- **TypeScript:** Type safety
- **SSR/SSG:** Better performance
- **Developer Experience:** Great tooling

## 🐛 Troubleshooting

### Issue: Ingestion fails

**Solution:**
- Check that documents exist in `backend/data/`
- Verify file formats are supported (PDF, TXT, MD)
- Check logs: `./docker.sh logs backend`

### Issue: No answers returned

**Solution:**
- Ensure ingestion completed successfully
- Check if vector store exists: `ls backend/vector_store/`
- Verify OPENAI_API_KEY is set (if using OpenAI)
- Check backend logs: `./docker.sh logs backend`

- ### Issue: Frontend can't connect to backend

**Solution:**
- Verify both services are running: `./docker.sh status`
- Check CORS settings in `backend/app/main.py`
- Verify API URL in frontend: `NEXT_PUBLIC_API_URL`

### Issue: Docker build fails

**Solution:**
- Ensure Docker is running
- Check disk space: `docker system df`
- Try rebuilding: `./docker.sh clean && ./docker.sh build`

## 🚧 Next Steps

### Potential Improvements

1. **Enhanced Chunking:**
   - Implement semantic chunking
   - Add overlap optimization
   - Support for different chunk sizes per document type

2. **Better Retrieval:**
   - Implement hybrid search (keyword + semantic)
   - Add reranking for better results
   - Support for metadata filtering

3. **UI Enhancements:**
   - Add conversation history
   - Implement streaming responses
   - Add document upload interface
   - Show confidence scores

4. **Production Readiness:**
   - Add authentication
   - Implement rate limiting
   - Add monitoring and logging
   - Set up CI/CD pipeline

5. **Advanced Features:**
   - Multi-document comparison
   - Citation highlighting
   - Export conversations
   - Admin dashboard

## 📄 License

This project is created for the AI Engineer Trainee coding challenge.

## 👤 Author

Built as part of the AI Engineer Trainee role application.

## 📧 Submission

- **Repository:** [Your GitHub Link]
- **Branch:** `challenge/<your-name>`
- **Ready for:** Live demo and code review

---

**Note:** This project is designed to be evaluated on code quality, RAG accuracy, architecture, Docker reliability, Git usage, and ability to debug live.

