#!/usr/bin/env python3
"""
ingest.py — Build:
 - book-level FAISS index (one vector per book)
 - chunk-level FAISS index (many vectors per book)
Using TF-IDF -> TruncatedSVD (stable on macOS M)
"""
import os, json, time, re
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any
from tqdm import tqdm
import numpy as np
import faiss
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD

from langchain.text_splitter import RecursiveCharacterTextSplitter
from config import (
    BOOKS_DIR, DB_DIR, CHUNK_META, BOOK_META,
    VECTORIZER_PATH, SVD_PATH,
    TFIDF_MAX_FEATURES, SVD_DIM,
    CHUNK_SIZE, CHUNK_OVERLAP, BOOK_SNIPPET_CHARS,BOOK_INDEX_NAME,CHUNK_INDEX_NAME
)

# Optional fast PDF extraction
try:
    import fitz
    HAS_PYMUPDF = True
except Exception:
    HAS_PYMUPDF = False

def slugify(name: str) -> str:
    s = os.path.basename(name)
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^\w\-.]", "", s)
    return s.lower()

def list_books() -> List[str]:
    out = []
    for root, _, files in os.walk(BOOKS_DIR):
        for fn in files:
            if fn.lower().endswith((".pdf", ".txt", ".md")):
                out.append(os.path.join(root, fn))
    return sorted(out)

def pdf_to_text(path: str) -> str:
    if not HAS_PYMUPDF:
        return ""
    try:
        doc = fitz.open(path)
        pages = [p.get_text("text") for p in doc]
        return "\n\n".join(pages)
    except Exception as e:
        print(f"⚠️ pdf_to_text failed: {e}")
        return ""

def read_file(path: str) -> str:
    if path.lower().endswith(".pdf"):
        return pdf_to_text(path)
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""

def chunk_book_text(text: str, source: str) -> List[Dict[str,Any]]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP,
                                              separators=["\n\n", "\n#", ".", "!", "?"])
    docs = splitter.create_documents([text], metadatas=[{"source": source}])
    out = []
    for d in docs:
        if d.page_content and d.page_content.strip():
            out.append({"page_content": d.page_content, "metadata": d.metadata})
    return out

def ingest():
    start = time.time()
    books = list_books()
    if not books:
        print("⚠️ No books found in", BOOKS_DIR)
        return

    print(f"🔍 Found {len(books)} books. Parsing...")
    # 1) parse books in parallel (extract raw text)
    parsed = []
    with ThreadPoolExecutor(max_workers= min(8, len(books))) as pool:
        futures = {pool.submit(read_file, b): b for b in books}
        for fut in tqdm(as_completed(futures), total=len(futures), desc="Parsing books"):
            path = futures[fut]
            text = fut.result()
            if text and text.strip():
                parsed.append({"path": path, "text": text})

    # 2) create book-level docs (snippet)
    book_texts = []
    book_metas = []
    for p in parsed:
        book_name = slugify(p["path"])
        snippet = p["text"][:BOOK_SNIPPET_CHARS]
        book_texts.append(snippet)
        book_metas.append({"book": book_name, "source": p["path"]})

    # 3) create chunk-level docs
    print("✂️ Chunking books into passages...")
    chunks = []
    for p in parsed:
        book_name = slugify(p["path"])
        cs = chunk_book_text(p["text"], p["path"])
        # add book metadata
        for c in cs:
            c["metadata"]["book"] = book_name
            chunks.append(c)
    if not chunks:
        print("⚠️ No chunks produced")
        return
    texts = [c["page_content"] for c in chunks]
    metas = [c["metadata"] for c in chunks]
    print(f"Produced {len(texts)} chunks")

    # 4) Fit TF-IDF on chunk texts (use chunks for better vocab)
    print("🧮 Fitting TF-IDF vectorizer...")
    tfidf = TfidfVectorizer(max_features=TFIDF_MAX_FEATURES, ngram_range=(1,2), stop_words="english")
    X_tfidf = tfidf.fit_transform(tqdm(texts, desc="TF-IDF"))

    joblib.dump(tfidf, VECTORIZER_PATH)
    print("✅ Saved vectorizer:", VECTORIZER_PATH)

    # 5) TruncatedSVD to dense vectors
    print(f"📉 Fitting SVD -> {SVD_DIM} dims")
    svd = TruncatedSVD(n_components=SVD_DIM, random_state=42)
    X_dense = svd.fit_transform(X_tfidf)
    joblib.dump(svd, SVD_PATH)
    print("✅ Saved SVD:", SVD_PATH)

    # 6) Normalize
    norms = np.linalg.norm(X_dense, axis=1, keepdims=True)
    X_norm = X_dense / np.maximum(norms, 1e-12)
    X_norm = X_norm.astype("float32")

    # 7) Build chunk FAISS index
    dim = X_norm.shape[1]
    print(f"💾 Building chunk FAISS index (dim={dim})")
    chunk_index = faiss.IndexFlatIP(dim)
    chunk_index.add(X_norm)
    chunk_idx_path = os.path.join(DB_DIR, CHUNK_INDEX_NAME)
    faiss.write_index(chunk_index, chunk_idx_path)
    print("✅ Saved chunk index:", chunk_idx_path)

    # 8) Save chunk metadata
    with open(CHUNK_META, "w", encoding="utf-8") as f:
        for md, txt in zip(metas, texts):
            f.write(json.dumps({"metadata": md, "text": txt}, ensure_ascii=False) + "\n")
    print("✅ Saved chunk metadata:", CHUNK_META)

    # 9) Book-level vectors: transform book_texts using the same tfidf+svd pipeline
    print("📚 Building book-level index")
    Xb_tfidf = tfidf.transform(tqdm(book_texts, desc="Book TF-IDF"))
    Xb_dense = svd.transform(Xb_tfidf)
    Xb_norm = Xb_dense / (np.linalg.norm(Xb_dense, axis=1, keepdims=True) + 1e-12)
    Xb_norm = Xb_norm.astype("float32")
    book_index = faiss.IndexFlatIP(Xb_norm.shape[1])
    book_index.add(Xb_norm)
    book_idx_path = os.path.join(DB_DIR, BOOK_INDEX_NAME)
    faiss.write_index(book_index, book_idx_path)
    print("✅ Saved book index:", book_idx_path)

    # 10) Save book metadata
    with open(BOOK_META, "w", encoding="utf-8") as f:
        for md, txt in zip(book_metas, book_texts):
            f.write(json.dumps({"metadata": md, "text": txt}, ensure_ascii=False) + "\n")
    print("✅ Saved book metadata:", BOOK_META)

    elapsed = time.time() - start
    print(f"🎉 Ingest complete: {len(parsed)} books, {len(texts)} chunks in {elapsed:.1f}s")

if __name__ == "__main__":
    ingest()
