#!/usr/bin/env python3
"""
retriever.py — Hierarchical retriever + FaissRetriever wrapper
 - list_books()
 - find_best_book(query) -> (book_slug, score)
 - get_relevant_chunks_for_book(book, query, k=8)
 - get_relevant_chunks_crossbook(query, k=8)
 - FaissRetriever class (wrapper for agent.py compatibility)
"""

import os, json, glob, numpy as np, faiss, joblib
from typing import List, Tuple, Optional
from langchain.docstore.document import Document
from config import (
    DB_DIR, BOOK_INDEX_NAME, CHUNK_INDEX_NAME,
    BOOK_META, CHUNK_META, VECTORIZER_PATH, SVD_PATH,
    BOOK_ROUTER_THRESHOLD
)

# ==========================
# Load vectorizer + SVD
# ==========================
if not os.path.exists(VECTORIZER_PATH) or not os.path.exists(SVD_PATH):
    raise FileNotFoundError("❌ Run ingest.py to create vectorizer and SVD models.")

tfidf = joblib.load(VECTORIZER_PATH)
svd = joblib.load(SVD_PATH)

# ==========================
# Load FAISS indexes
# ==========================
book_index = faiss.read_index(os.path.join(DB_DIR, BOOK_INDEX_NAME))
chunk_index = faiss.read_index(os.path.join(DB_DIR, CHUNK_INDEX_NAME))

# ==========================
# Load metadata
# ==========================
with open(BOOK_META, "r", encoding="utf-8") as f:
    books_meta = [json.loads(l) for l in f]
with open(CHUNK_META, "r", encoding="utf-8") as f:
    chunks_meta = [json.loads(l) for l in f]

# ==========================
# Embedding helper
# ==========================
def _embed_text(text: str):
    v = tfidf.transform([text])
    d = svd.transform(v)
    d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-12)
    return d.astype("float32")

# ==========================
# Core functions
# ==========================
def list_books() -> List[str]:
    return [bm["metadata"]["book"] for bm in books_meta]

def find_best_book(query: str) -> Tuple[Optional[str], float]:
    vec = _embed_text(query)
    D, I = book_index.search(vec, 5)
    if D.size == 0: 
        return None, 0.0
    idx = I[0][0]
    score = float(D[0][0])
    if idx < 0 or idx >= len(books_meta):
        return None, 0.0
    book = books_meta[idx]["metadata"]["book"]
    return book, score

def get_relevant_chunks_for_book(book: str, query: str, k: int = 8) -> List[Document]:
    vec = _embed_text(query)
    search_k = max(k * 4, 64)  # broaden search before filtering
    D, I = chunk_index.search(vec, search_k)
    results = []
    for idx in I[0]:
        if idx < 0 or idx >= len(chunks_meta):
            continue
        entry = chunks_meta[idx]
        md = entry.get("metadata", {})
        if md.get("book") == book:
            results.append(Document(page_content=entry.get("text", ""), metadata=md))
            if len(results) >= k:
                break
    return results

def get_relevant_chunks_crossbook(query: str, k: int = 8) -> List[Document]:
    vec = _embed_text(query)
    D, I = chunk_index.search(vec, max(k, 64))
    results = []
    for idx in I[0][:k]:
        entry = chunks_meta[idx]
        md = entry.get("metadata", {})
        results.append(Document(page_content=entry.get("text", ""), metadata=md))
    return results

# ==========================
# Wrapper class for agent.py
# ==========================
class FaissRetriever:
    """Wrapper retriever for agent.py compatibility."""

    def __init__(self, top_k: int = 5):
        self.top_k = top_k

    def get_relevant_documents(self, query: str, k: Optional[int] = None) -> List[Document]:
        k = k or self.top_k
        book, score = find_best_book(query)
        if book and score >= BOOK_ROUTER_THRESHOLD:
            return get_relevant_chunks_for_book(book, query, k=k)
        else:
            return get_relevant_chunks_crossbook(query, k=k)

    def list_sources(self) -> List[str]:
        return list_books()
