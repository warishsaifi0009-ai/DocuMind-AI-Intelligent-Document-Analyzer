"""Core RAG: PDF -> page-aware chunks -> embeddings -> FAISS -> retrieval."""
from pathlib import Path

import faiss
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from . import db

INDEX_PATH = Path("data/index.faiss")
DIM = 384  # all-MiniLM-L6-v2
_model = None
_index = None


def _embedder():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed(texts):
    return _embedder().encode(
        texts, normalize_embeddings=True, convert_to_numpy=True
    ).astype("float32")


def index():
    global _index
    if _index is None:
        if INDEX_PATH.exists():
            _index = faiss.read_index(str(INDEX_PATH))
        else:
            _index = faiss.IndexIDMap(faiss.IndexFlatIP(DIM))
    return _index


def _save():
    INDEX_PATH.parent.mkdir(exist_ok=True)
    faiss.write_index(index(), str(INDEX_PATH))


def extract_pages(path):
    reader = PdfReader(path)
    return [(i + 1, (p.extract_text() or "").strip()) for i, p in enumerate(reader.pages)]


def chunk(text, size=900, overlap=150):
    text = " ".join(text.split())
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + size])
        start += size - overlap
    return out


def add_document(name, path):
    pages = extract_pages(path)
    with db.conn() as c:
        doc_id = c.execute(
            "INSERT INTO documents(name, pages) VALUES(?,?)", (name, len(pages))
        ).lastrowid
        ids, texts = [], []
        for page_no, text in pages:
            for piece in chunk(text):
                cid = c.execute(
                    "INSERT INTO chunks(doc_id, page, text) VALUES(?,?,?)",
                    (doc_id, page_no, piece),
                ).lastrowid
                ids.append(cid)
                texts.append(piece)
    if texts:
        index().add_with_ids(embed(texts), np.array(ids, dtype=np.int64))
        _save()
    return doc_id, len(pages), len(texts)


def delete_document(doc_id):
    with db.conn() as c:
        ids = [r["id"] for r in c.execute("SELECT id FROM chunks WHERE doc_id=?", (doc_id,))]
        c.execute("DELETE FROM chunks WHERE doc_id=?", (doc_id,))
        c.execute("DELETE FROM documents WHERE id=?", (doc_id,))
    if ids:
        index().remove_ids(np.array(ids, dtype=np.int64))
        _save()


def search(query, k=5, doc_ids=None):
    if index().ntotal == 0:
        return []
    fetch = min(index().ntotal, k * 6 if doc_ids else k)
    scores, ids = index().search(embed([query]), fetch)
    results = []
    with db.conn() as c:
        for score, cid in zip(scores[0], ids[0]):
            if cid == -1:
                continue
            row = c.execute(
                "SELECT c.text, c.page, c.doc_id, d.name FROM chunks c "
                "JOIN documents d ON d.id=c.doc_id WHERE c.id=?", (int(cid),)
            ).fetchone()
            if row and (not doc_ids or row["doc_id"] in doc_ids):
                results.append({"doc_id": row["doc_id"], "doc": row["name"],
                                "page": row["page"], "text": row["text"],
                                "score": float(score)})
            if len(results) == k:
                break
    return results


def doc_text_sample(doc_id, max_chars=12000):
    """Evenly sampled text across the whole document, for summaries/questions."""
    with db.conn() as c:
        rows = c.execute(
            "SELECT page, text FROM chunks WHERE doc_id=? ORDER BY id", (doc_id,)
        ).fetchall()
    if not rows:
        return ""
    step = max(1, len(rows) * 900 // max_chars)
    return "\n".join(f"[p.{r['page']}] {r['text']}" for r in rows[::step])[:max_chars]
