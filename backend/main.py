from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import shutil
import os

from ingestion import extract_text_from_pdf, chunk_text
from vector_store import VectorStore
from rag_pipeline import generate_answer
from typing import List

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="GenAI Knowledge Base API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

vector_store = VectorStore()

UPLOAD_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
def read_root():
    return {"message": "GenAI Knowledge Base API is running!"}




    """PDF upload karke usko process karta hai aur FAISS index mein ADD karta hai"""

    # Sirf PDF allow karo
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Sirf PDF files allowed hain abhi.")

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        text = extract_text_from_pdf(file_path)

        if not text.strip():
            raise HTTPException(status_code=400, detail="Is PDF se koi text nahi mil paya (shayad scanned image hai).")

        chunks = chunk_text(text)
        vector_store.add_document(chunks, file.filename)

        return {
            "filename": file.filename,
            "chunks_added": len(chunks),
            "total_documents": vector_store.total_documents(),
            "message": "Document processed and added to knowledge base!"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document process karte waqt error aaya: {str(e)}")


@app.post("/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """Ek ya zyada PDFs upload karke process karta hai aur FAISS index mein ADD karta hai"""

    results = []

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            results.append({"filename": file.filename, "status": "skipped", "reason": "Sirf PDF allowed hai"})
            continue

        file_path = os.path.join(UPLOAD_DIR, file.filename)

        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            text = extract_text_from_pdf(file_path)

            if not text.strip():
                results.append({"filename": file.filename, "status": "failed", "reason": "Text extract nahi hua"})
                continue

            chunks = chunk_text(text)
            vector_store.add_document(chunks, file.filename)

            results.append({"filename": file.filename, "status": "success", "chunks_added": len(chunks)})

        except Exception as e:
            results.append({"filename": file.filename, "status": "failed", "reason": str(e)})

    return {
        "results": results,
        "total_documents": vector_store.total_documents(),
        "message": f"{len([r for r in results if r['status']=='success'])} document(s) processed successfully!"
    }

class QueryRequest(BaseModel):
    question: str


@app.post("/query")
async def query_documents(request: QueryRequest):
    """User ke question ka answer deta hai document context ke basis pe"""

    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question khali nahi ho sakta.")

    if vector_store.index is None:
        raise HTTPException(status_code=400, detail="Pehle koi document upload karo!")

    try:
        relevant_chunks = vector_store.search(request.question, top_k=6)
        chunk_texts = [chunk["text"] for chunk in relevant_chunks]

        answer = generate_answer(request.question, chunk_texts)

        return {
            "question": request.question,
            "answer": answer,
            "sources": relevant_chunks  # ab isme text + filename dono hain
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Answer generate karte waqt error aaya: {str(e)}")