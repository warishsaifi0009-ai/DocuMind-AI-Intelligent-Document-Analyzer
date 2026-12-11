import shutil
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from . import db, llm, rag

app = FastAPI(title="DocuMind AI")
UPLOADS = Path("data/uploads")
UPLOADS.mkdir(parents=True, exist_ok=True)
db.init()


class Ask(BaseModel):
    question: str
    doc_ids: Optional[List[int]] = None  # None = search all documents
    k: int = 5


@app.post("/upload")
def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    path = UPLOADS / file.filename
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    doc_id, pages, chunks = rag.add_document(file.filename, str(path))
    return {"doc_id": doc_id, "pages": pages, "chunks": chunks}


@app.get("/documents")
def documents():
    with db.conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT id, name, pages, uploaded_at FROM documents ORDER BY id DESC")]


@app.delete("/documents/{doc_id}")
def delete(doc_id: int):
    rag.delete_document(doc_id)
    return {"ok": True}


@app.post("/ask")
def ask(body: Ask):
    hits = rag.search(body.question, body.k, body.doc_ids)
    if not hits:
        return {"answer": "No documents indexed yet.", "sources": []}
    context = "\n\n".join(f"[{i+1}] ({h['doc']}, page {h['page']})\n{h['text']}"
                          for i, h in enumerate(hits))
    prompt = (
        "Answer the question using ONLY the sources below. Cite sources like [1], [2]. "
        "If the answer is not in the sources, say you couldn't find it.\n\n"
        f"SOURCES:\n{context}\n\nQUESTION: {body.question}\nANSWER:"
    )
    return {"answer": llm.generate(prompt), "sources": hits}


def _cached(doc_id: int, column: str, prompt_head: str):
    with db.conn() as c:
        row = c.execute(f"SELECT {column} FROM documents WHERE id=?", (doc_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Document not found")
    if row[column]:
        return row[column]
    text = llm.generate(f"{prompt_head}\n\n{rag.doc_text_sample(doc_id)}")
    with db.conn() as c:
        c.execute(f"UPDATE documents SET {column}=? WHERE id=?", (text, doc_id))
    return text


@app.post("/summarize/{doc_id}")
def summarize(doc_id: int):
    return {"summary": _cached(
        doc_id, "summary",
        "Summarize this document: a 3-sentence overview, then key points as bullets. "
        "Mention page numbers where useful.")}


@app.post("/questions/{doc_id}")
def questions(doc_id: int):
    return {"questions": _cached(
        doc_id, "questions",
        "Generate 10 important exam-style questions (mix of short and long answer) "
        "based on this document, each with the page number it comes from.")}
