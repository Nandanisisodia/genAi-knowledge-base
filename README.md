# GenAI Knowledge Base API

A production-grade Retrieval-Augmented Generation (RAG) system that lets you upload PDF documents and ask natural language questions about them. Built with a fully open-source, cost-free AI stack.

## What It Does

Upload one or more PDF documents, and the system builds a searchable knowledge base. Ask questions in plain English, and it retrieves the most relevant information across all uploaded documents and generates an accurate, context-grounded answer — complete with source citations.

## 🏗️ Architecture

Documents → Text Extraction → Chunking → Embeddings → FAISS Index → Retrieval → LLM → API → Response


## Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI (Python) |
| Frontend | React (Vite) |
| LLM | Groq (open-source Llama-based models) |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) — local, free |
| Vector Search | FAISS |
| PDF Parsing | PyPDF |
| API Testing | Postman |

## Key Features

- **Multi-document upload** — Upload multiple PDFs at once; each is chunked and embedded independently.
- **Cross-document retrieval** — Ask comparison questions across multiple documents (e.g., "Compare the skills in these two resumes").
- **Persistent storage** — The FAISS index and metadata are saved to disk, so the knowledge base survives server restarts.
- **Duplicate prevention** — Re-uploading a document replaces its old chunks instead of duplicating them.
- **Source citation** — Every answer includes the source document(s) it was generated from.
- **Zero-cost AI stack** — No paid APIs; uses Groq's free tier and local open-source embeddings.
- **Robust error handling** — Graceful handling of invalid files, empty documents, and empty queries.

## Running Locally

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

Create a `.env` file in `backend/` with:
GROQ_API_KEY=your_groq_api_key_here


Then run:
```bash
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`


## Future Improvements

- Hybrid search (BM25 + semantic) with cross-encoder re-ranking
- User feedback loop for retrieval quality evaluation
- Docker containerization for deployment
- Support for additional file formats (DOCX, TXT)

## Author

Nandani Sisodia