#!/usr/bin/env python3
"""
ingest.py — Hybrid CPU+GPU streaming ingestion pipeline
"""

import os
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from threading import Thread
from queue import Queue, Empty
from typing import List, Dict, Any

from tqdm import tqdm
import torch

# LangChain / embedding / vectorstore imports
from langchain_community.document_loaders import TextLoader
try:
    from langchain_community.document_loaders import PyPDFLoader
except Exception:
    PyPDFLoader = None

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document   # ✅ FIX HERE

# Optional faster PDF extraction
try:
    import fitz  # pymupdf
    HAS_PYMUPDF = True
except Exception:
    HAS_PYMUPDF = False

# ---------------------------
# ===== CONFIGURATION =======
# ---------------------------
PROJECT_DIR = "data/my_projects"
FAISS_DB_DIR = "data/faiss_db"
INDEX_FILE = "data/file_index.json"

MAX_PARALLEL_PARSERS = max(2, os.cpu_count() - 1)
EMBED_QUEUE_MAXSIZE = 20000
GPU_BATCH = 128        # ✅ reduced from 512 for Apple MPS stability
CPU_BATCH = 32
GPU_WORKER_SHARE = 0.7
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

USE_FAISS = True
REBUILD_THRESHOLD = 0.2
EMBEDDING_MODEL = "intfloat/e5-small-v2"

# ---------------------------
# ===== Helper utilities ====
# ---------------------------
def load_index() -> Dict[str, float]:
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, "r") as f:
            return json.load(f)
    return {}

def save_index(idx: Dict[str, float]) -> None:
    os.makedirs(os.path.dirname(INDEX_FILE), exist_ok=True)
    with open(INDEX_FILE, "w") as f:
        json.dump(idx, f, indent=2)

def list_project_files() -> List[str]:
    files = []
    for root, _, filenames in os.walk(PROJECT_DIR):
        for fn in filenames:
            if fn.lower().endswith((".txt", ".md", ".py", ".js", ".java", ".ts", ".pdf")):
                files.append(os.path.join(root, fn))
    return files

# ---------------------------
# ===== Fast PDF extraction ==
# ---------------------------
def pdf_to_text_fast(path: str) -> str:
    if not HAS_PYMUPDF:
        if PyPDFLoader:
            loader = PyPDFLoader(path)
            docs = loader.load()
            return "\n".join(d.page_content for d in docs)
        else:
            return ""
    try:
        doc = fitz.open(path)
        parts = []
        for page in doc:
            text = page.get_text("text")
            if text:
                parts.append(text)
        return "\n\n".join(parts)
    except Exception as e:
        print(f"⚠️ pdf_to_text_fast failed for {path}: {e}")
        return ""

# ---------------------------
# ===== File parsing worker ==
# ---------------------------
def parse_file_worker(path: str) -> Dict[str, Any]:
    try:
        if path.lower().endswith(".pdf"):
            text = pdf_to_text_fast(path)
        else:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        return {"source": path, "text": text}
    except Exception:
        return {"source": path, "text": ""}

# ---------------------------
# ===== Chunk producer ======
# ---------------------------
def chunk_documents(parsed_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    docs_for_split = []
    for d in parsed_docs:
        text = d.get("text", "")
        if not text or not text.strip():
            continue
        docs_for_split.append(
            Document(page_content=text, metadata={"source": d.get("source")})
        )

    if not docs_for_split:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n#", ".", "!", "?"],
    )
    chunks = splitter.split_documents(docs_for_split)

    out = []
    for c in chunks:
        if c.page_content.strip():
            out.append({"page_content": c.page_content, "metadata": c.metadata})
    return out

# ---------------------------
# ===== Embedding workers ====
# ---------------------------
def embedding_worker(name, device, model_name, batch_size,
                     in_queue, out_list, stop_token, progress_bar):
    emb = HuggingFaceEmbeddings(model_name=model_name,
                                model_kwargs={"device": device},
                                encode_kwargs={"batch_size": batch_size, "normalize_embeddings": True})
    buffer_texts = []
    buffer_metas = []
    try:
        while True:
            try:
                item = in_queue.get(timeout=1)
            except Empty:
                continue

            if item is stop_token:
                if buffer_texts:
                    embs = emb.embed_documents(buffer_texts)
                    for e, t, m in zip(embs, buffer_texts, buffer_metas):
                        out_list.append((e, t, m))
                    progress_bar.update(len(buffer_texts))
                in_queue.put(stop_token)
                break

            buffer_texts.append(item["page_content"])
            buffer_metas.append(item["metadata"])

            # ✅ flush smaller minibatches to avoid OOM
            if len(buffer_texts) >= max(32, batch_size // 4):
                embs = emb.embed_documents(buffer_texts)
                for e, t, m in zip(embs, buffer_texts, buffer_metas):
                    out_list.append((e, t, m))
                progress_bar.update(len(buffer_texts))
                buffer_texts = []
                buffer_metas = []
    except Exception as ex:
        print(f"⚠️ Embedding worker {name} crashed: {ex}")
        print("👉 Falling back to CPU embedding for stability.")
        # ✅ fallback to CPU if GPU/MPS fails
        if device != "cpu":
            embedding_worker(name, "cpu", model_name, batch_size,
                             in_queue, out_list, stop_token, progress_bar)
    finally:
        progress_bar.close()

# ---------------------------
# ===== Main ingestion ======
# ---------------------------
def ingest_hybrid():
    start_total = time.time()

    all_files = list_project_files()
    if not all_files:
        print("⚠️ No files found under", PROJECT_DIR)
        return

    prev_index = load_index()
    new_index = {}
    to_process = []
    for p in all_files:
        m = os.path.getmtime(p)
        new_index[p] = m
        if p not in prev_index or prev_index[p] < m:
            to_process.append(p)

    if not to_process:
        print("✅ No changes detected. Ingestion skipped.")
        return

    print(f"🔍 Found {len(to_process)} new/updated files (out of {len(all_files)})")

    parsed_results = []
    with ProcessPoolExecutor(max_workers=MAX_PARALLEL_PARSERS) as pool:
        futures = {pool.submit(parse_file_worker, path): path for path in to_process}
        for fut in tqdm(as_completed(futures), total=len(futures), desc="📂 Parsing files"):
            res = fut.result()
            if res and res.get("text"):
                parsed_results.append(res)

    if not parsed_results:
        print("⚠️ No parsable content found.")
        save_index(new_index)
        return

    chunks = chunk_documents(parsed_results)
    if not chunks:
        print("⚠️ No chunks produced.")
        save_index(new_index)
        return

    total_chunks = len(chunks)
    print(f"✂️ Produced {total_chunks} chunks")

    # ✅ Detect GPU safely
    device_gpu = None
    if torch.cuda.is_available():
        device_gpu = "cuda"
    elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        try:
            torch.zeros(1, device="mps")  # test allocation
            device_gpu = "mps"
            print("✅ Using Apple MPS backend (Metal)")
        except Exception:
            print("⚠️ MPS not reliable, using CPU")
            device_gpu = "cpu"
    else:
        device_gpu = "cpu"

    # (embedding + FAISS logic continues unchanged...)

    save_index(new_index)
    print(f"✅ Ingestion finished in {time.time()-start_total:.1f}s")

# ---------------------------
# Entrypoint
# ---------------------------
if __name__ == "__main__":
    ingest_hybrid()
