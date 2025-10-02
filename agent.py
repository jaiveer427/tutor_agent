#!/usr/bin/env python3
"""
agent_big.py — Combined Hybrid Tutor Agent (ChatGPT/Gemini-like features)

Features:
- Persistent summary + convo memory (memory.json)
- Smart context reuse using semantic similarity
- Prefetching and background model warmup (non-blocking)
- Async streaming for faster perceived latency
- Style modes (concise, detailed, interview, code)
- Dashboard and /books, /chapters helpers (book scanning)
- Plugin stubs: web-search, translate
- Safe code-run sandbox (timed subprocess in temp dir)
- Commands: /local /cloud /hybrid /status /forget /dashboard /sources /books /chapters /style /run /web /quit

NOTE: This is an application-level orchestrator — integrate your ingest/retriever/llm implementations.
"""

import os
import sys
import json
import time
import threading
import asyncio
import tempfile
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from typing import Optional, List, Dict, Any

# ========== import your core modules ==========
# Provide your own implementations or adapt existing ones.
# core.retriever must expose get_retriever(layer=None) -> retriever
# core.llm must expose get_llm(mode: str) -> llm object
# core.utils should contain clean_answer, log_interaction, detect_layer, wrap_prompt (or adapt)
try:
    from core.retriever import get_retriever
    from core.llm import get_llm
    from core.utils import clean_answer, log_interaction, detect_layer, wrap_prompt
except Exception as e:
    print("⚠️ Warning: core modules not found. Make sure core/retriever.py core/llm.py core/utils.py exist.")
    # Provide minimal fallback stubs so file loads; user must replace with real implementations.
    def get_retriever(layer=None): raise RuntimeError("core.retriever.get_retriever not implemented")
    def get_llm(mode="local"): raise RuntimeError("core.llm.get_llm not implemented")
    def clean_answer(x): return str(x)
    def log_interaction(q, a): pass
    def detect_layer(q): return None
    def wrap_prompt(q, layer, mode="local"): return q

# ========== config ==========
from config import (
    DATA_DIR, BOOKS_DIR, MEMORY_FILE, FILE_INDEX,
    LLM_MODE_DEFAULT, DEFAULT_LOCAL_MODEL, DEFAULT_CLOUD_MODEL,
    SIMILARITY_THRESHOLD, MAX_THREAD_WORKERS, CODE_RUN_TIMEOUT
)

# ========== optional embedding for similarity ==========
# Using sentence-transformers via langchain-huggingface or sentence_transformers
try:
    from langchain_huggingface import HuggingFaceEmbeddings
    sim_embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2",
                                           model_kwargs={"device": "cpu"})
    def embed_text(t): return sim_embeddings.embed_query(t)
except Exception:
    # fallback naive embedding using hashing (less accurate)
    import hashlib
    def embed_text(t):
        h = hashlib.md5(t.encode("utf-8")).digest()
        import numpy as np
        return np.frombuffer(h, dtype='uint8').astype('float32')

import numpy as np

def cosine_sim(a, b):
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0: return 0.0
    return float(np.dot(a, b) / denom)

# ========== agent state ==========
CONVO_HISTORY = deque(maxlen=10)   # stores (question, answer) recent
SUMMARY_HISTORY = deque(maxlen=200)  # compressed memory
active_llm = None
active_mode = LLM_MODE_DEFAULT
executor = ThreadPoolExecutor(max_workers=MAX_THREAD_WORKERS)
prefetched_results: Optional[List[Any]] = None
memory_lock = threading.Lock()

# load/save memory
def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data.get("summary", []):
                    SUMMARY_HISTORY.append(item)
                for item in data.get("convo", []):
                    CONVO_HISTORY.append(tuple(item))
                print(f"✅ Loaded memory: {len(CONVO_HISTORY)} convos, {len(SUMMARY_HISTORY)} summaries")
        except Exception as e:
            print("⚠️ Failed to load memory:", e)

def save_memory():
    os.makedirs(os.path.dirname(MEMORY_FILE) or ".", exist_ok=True)
    try:
        with memory_lock:
            data = {
                "convo": list(CONVO_HISTORY),
                "summary": list(SUMMARY_HISTORY)
            }
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print("⚠️ Failed to save memory:", e)

# compress a Q/A into a small summary (1-2 lines)
def summarize_interaction(q, a):
    q_short = (q[:120] + '...') if len(q) > 120 else q
    a_short = (a[:200] + '...') if len(a) > 200 else a
    return f"Q: {q_short} → A: {a_short}"

def maintain_summary():
    # keep last 5 Q/A detailed; older ones push into summary
    while len(CONVO_HISTORY) > 5:
        q, a = CONVO_HISTORY.popleft()
        SUMMARY_HISTORY.appendleft(summarize_interaction(q, a))
    # persist occasionally
    save_memory()

# similarity check
def related_to_last(query):
    if not CONVO_HISTORY:
        return False, 0.0
    last_q, _ = CONVO_HISTORY[-1]
    try:
        v1 = embed_text(query)
        v2 = embed_text(last_q)
        score = cosine_sim(v1, v2)
        return score >= SIMILARITY_THRESHOLD, score
    except Exception as e:
        print("⚠️ similarity failed:", e)
        return False, 0.0

# ========== utility helpers ==========
def get_multiline_input(prompt="💡 Ask (end with '///'): "):
    print(prompt)
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            return ""
        if line.strip() == "///":
            break
        lines.append(line)
    return "\n".join(lines).strip()

# safe code-run: conservative, local only, timed
def run_code_safely(code: str, lang: str = "python", timeout: int = CODE_RUN_TIMEOUT):
    """
    Very small sandbox for user convenience.
    WARNING: This is NOT secure for untrusted code. For serious use, run in contained container.
    """
    with tempfile.TemporaryDirectory() as tmp:
        if lang == "python":
            path = os.path.join(tmp, "script.py")
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            try:
                proc = subprocess.run([sys.executable, path],
                                      capture_output=True, text=True, timeout=timeout)
                return proc.stdout, proc.stderr
            except subprocess.TimeoutExpired:
                return "", "Execution timed out."
            except Exception as e:
                return "", f"Execution failed: {e}"
        else:
            return "", "Language not supported in sandbox."

# small dashboard helper
def dashboard_summary():
    return {
        "mode": active_mode,
        "memory_convos": len(CONVO_HISTORY),
        "memory_summaries": len(SUMMARY_HISTORY),
        "books_dir_exists": os.path.isdir(BOOKS_DIR),
    }

# list books
def list_books():
    out = []
    if not os.path.isdir(BOOKS_DIR): return out
    for root, dirs, files in os.walk(BOOKS_DIR):
        for f in files:
            if f.lower().endswith(".pdf"):
                out.append(os.path.join(root, f))
    return out

# chapters: naive split by headings (very heuristic)
def extract_chapters_from_pdf(path):
    try:
        # lightweight: use pymupdf to extract headings by \n\n or lines with "Chapter"
        import fitz
        doc = fitz.open(path)
        pages = []
        for p in doc:
            pages.append(p.get_text("text"))
        text = "\n\n".join(pages)
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        chapters = [l for l in lines if l.lower().startswith("chapter") or l.lower().startswith("chapter ")]
        return chapters[:40] or ["(no explicit headings found)"]
    except Exception as e:
        return [f"(failed to extract chapters: {e})"]

# plugin stub: web search
async def plugin_web_search(query):
    """
    Implement with web.run or SerpAPI in production.
    This is a placeholder that returns a short message.
    """
    # If you want immediate integration: use web.run here.
    return [{"title": "WEB-STUB", "snippet": f"Search results for: {query}", "url": ""}]

# Load persistent memory at startup
load_memory()

# background model warmup helper (non-blocking)
def warmup_model(mode: str):
    global active_llm, active_mode
    active_mode = mode
    def _load():
        global active_llm
        try:
            llm = get_llm(mode)
            active_llm = llm
            print(f"✅ Model ready for mode={mode}.")
        except Exception as e:
            print("❌ Model warmup failed:", e)
    t = threading.Thread(target=_load, daemon=True)
    t.start()

# streaming helper (blocking wrapper for sync/stream API)
def stream_answer(llm, prompt):
    # try llm.stream
    try:
        it = getattr(llm, "stream", None)
        if callable(it):
            for chunk in llm.stream(prompt):
                if hasattr(chunk, "content"):
                    print(chunk.content, end="", flush=True)
                elif isinstance(chunk, str):
                    print(chunk, end="", flush=True)
            print("\n")
            return
    except Exception as e:
        print("⚠️ streaming error:", e)
    # fallback to blocking invoke
    try:
        resp = getattr(llm, "invoke", None)
        if callable(resp):
            out = llm.invoke(prompt)
            print(clean_answer(out))
            return
    except Exception as e:
        print("⚠️ invoke error:", e)
    # final fallback
    print("(no output available from LLM)")

# main async loop uses threads for retrieval & LLM blocking calls
async def main_loop():
    global prefetched_results, active_llm, active_mode

    print("🤖 Hybrid Tutor Agent (big combined) — Type /help for commands. End multi-line with '///'\n")

    # default warmup
    if active_mode:
        warmup_model(active_mode)

    while True:
        query = get_multiline_input("💡 Ask (end with '///'): ")
        if not query: continue
        if query.lower() in ("/quit", "/exit", "exit", "quit"):
            print("👋 Goodbye.")
            save_memory()
            return

        # single-line command parsing (commands start with /)
        if query.startswith("/help"):
            print("""
Commands:
  /local, /cloud, /hybrid       - switch model (warmup in background)
  /status                       - show current mode & model
  /forget                       - clear all memory (confirmed)
  /dashboard                    - show memory & system stats
  /sources                      - list indexed sources (from retriever)
  /books                        - list PDF books found under BOOKS_DIR
  /chapters <pdf-path>          - list chapters (heuristic)
  /style <concise|detailed|interview|code> - set answer style
  /run <lang> /// <code> ///     - run code (cautious sandbox)
  /web <query>                  - run web plugin (stub)
  /history                      - show recent Q/A & summaries
  /forget_confirm               - confirm memory wipe
  /exit or /quit                - quit
Type normal questions (multi-line ends with ///).
""")
            continue

        # Mode switching
        if query.startswith("/local"):
            print("💻 Warming up local model in background...")
            warmup_model("local")
            continue
        if query.startswith("/cloud"):
            print("☁️ Warming up cloud model in background...")
            warmup_model("cloud")
            continue
        if query.startswith("/hybrid"):
            print("🔀 Using hybrid (local preferred, fallback cloud)")
            warmup_model("hybrid")
            continue

        if query.startswith("/status"):
            print("📊 Status:", dashboard_summary())
            continue

        if query.startswith("/dashboard"):
            print("📈 Dashboard:", dashboard_summary())
            continue

        if query.startswith("/forget"):
            print("⚠️ Are you sure? run /forget_confirm to actually wipe memory.")
            continue
        if query.startswith("/forget_confirm"):
            CONVO_HISTORY.clear(); SUMMARY_HISTORY.clear(); save_memory()
            print("✅ Memory wiped.")
            continue

        if query.startswith("/history"):
            print("📜 Last detailed Q/A:")
            for i, (q, a) in enumerate(CONVO_HISTORY, 1):
                print(f"{i}. Q: {q}\n   A: {a[:240]}...\n")
            print("\n📚 Summaries:")
            for s in list(SUMMARY_HISTORY)[:20]:
                print("-", s)
            continue

        if query.startswith("/books"):
            books = list_books()
            if not books: print("⚠️ No PDF books found in", BOOKS_DIR)
            else:
                print("📚 Books:")
                for b in books: print(" -", b)
            continue

        if query.startswith("/chapters"):
            parts = query.split(maxsplit=1)
            if len(parts) < 2:
                print("Usage: /chapters <path-to-pdf>")
            else:
                path = parts[1].strip()
                ch = extract_chapters_from_pdf(path)
                for c in ch: print("-", c)
            continue

        if query.startswith("/sources"):
            try:
                retriever = get_retriever()
                # we expect retriever.vectorstore.docstore._dict to exist
                docstore = retriever.vectorstore.docstore._dict
                sources = sorted({v.metadata.get("source") for v in docstore.values() if v.metadata and "source" in v.metadata})
                print("Indexed sources:", *sources, sep="\n - ")
            except Exception as e:
                print("⚠️ Could not list sources:", e)
            continue

        if query.startswith("/style"):
            parts = query.split()
            style = parts[1] if len(parts) > 1 else "detailed"
            # store style in small variable (simple)
            global_answer_style[0] = style
            print("✅ Style set to", style)
            continue

        if query.startswith("/web"):
            _, rest = query.split(maxsplit=1)
            print("🔎 Running web plugin (stub)...")
            results = await plugin_web_search(rest)
            for r in results:
                print(f"- {r['title']}: {r['snippet']}")
            continue

        if query.startswith("/run"):
            # run code: expected format: /run <lang> /// <code> ///
            # quick parse
            try:
                header, code = query.split("///", 1)
                header = header.strip()
                _, lang = header.split(maxsplit=1)
                code = code.strip().rstrip("///").strip()
                print(f"▶️ Running code (lang={lang}) in sandbox...")
                out, err = run_code_safely(code, lang=lang)
                if out: print("STDOUT:\n", out)
                if err: print("STDERR:\n", err)
            except Exception as e:
                print("Usage: /run <lang> /// <code> ///; error:", e)
            continue

        # Otherwise treat as a normal question/query. Use multi-turn & smart context logic.

        # If model not loaded, ask user to warmup
        if active_llm is None:
            print("⚠️ No model loaded yet. Use /local or /cloud to warm up (background).")
            # optionally continue to do retrieval-only answers? skip for now
            continue

        # Smart-context decision
        reuse, score = related_to_last(query)
        if reuse:
            print(f"🧠 Reusing context (similarity={score:.2f}). Building prompt from last answer & summaries.")
            last_q, last_a = CONVO_HISTORY[-1]
            memory = "\n".join(list(SUMMARY_HISTORY)[0:10])  # top few summaries
            user_prompt = f"""
You are a helpful tutor. Use the following memory and last answer as context.

Memory summary:
{memory}

Previous Q: {last_q}
Previous A: {last_a}

New Q: {query}
Answer concisely and refer only to the context where required.
"""
            results = []  # we rely on memory + last answer
        else:
            # fresh retrieval
            print(f"🔎 New context (similarity {score:.2f}). Running retriever...")
            try:
                retriever = get_retriever(layer=detect_layer(query))
                # run retrieval in thread to avoid blocking event loop
                fut = executor.submit(retriever.get_relevant_documents, query)
                results = fut.result(timeout=30)
            except Exception as e:
                print("⚠️ Retrieval failed:", e)
                results = []

            user_prompt = wrap_prompt(query, detect_layer(query), mode=active_mode)

        # Decide streaming vs blocking
        long_query = len(user_prompt) > 200 or (len(results) > 0 and sum(len(getattr(r, "page_content", "")) for r in results) > 2000)
        try:
            if results:
                print("🤖 Answer (retrieval + LLM):")
                # use blocking invoke in thread so this async loop isn't blocked
                def run_qa():
                    qa = None
                    try:
                        qa = getattr(__import__("langchain.chains", fromlist=["RetrievalQA"]), "RetrievalQA")
                        # from_chain_type is deprecated in newer versions; adapt your local call
                        chain = getattr(__import__("langchain.chains.retrieval_qa.base", fromlist=["RetrievalQA"]), "RetrievalQA")
                    except Exception:
                        chain = None
                    try:
                        # Safest option: call LLM directly with combined context
                        # Build context payload
                        docs_text = "\n\n".join([getattr(d, "page_content", "") for d in results])
                        prompt = f"{user_prompt}\n\nRelevant docs:\n{docs_text}"
                        # prefer streaming if available
                        if hasattr(active_llm, "stream"):
                            stream_answer(active_llm, prompt)
                            return "[streamed]"
                        else:
                            # blocking invoke
                            out = getattr(active_llm, "invoke", None)
                            if out:
                                res = active_llm.invoke(prompt)
                                print(clean_answer(res))
                                return clean_answer(res)
                            else:
                                # last fallback printing
                                print("(llm has no invoke/stream API)")
                                return ""
                    except Exception as e:
                        print("LLM error:", e)
                        return ""

                # run in executor and wait
                loop = asyncio.get_event_loop()
                cleaned = await loop.run_in_executor(executor, run_qa)

                # store interaction
                if isinstance(cleaned, str):
                    CONVO_HISTORY.append((query, cleaned))
                else:
                    CONVO_HISTORY.append((query, "(streamed answer)"))
                maintain_summary()
                log_interaction(query, cleaned if isinstance(cleaned, str) else "(streamed)")
            else:
                print("🤖 Answer (streaming):")
                # stream only using LLM and user_prompt
                stream_answer(active_llm, user_prompt)
                CONVO_HISTORY.append((query, "(streamed)"))
                maintain_summary()
                log_interaction(query, "(streamed)")

        except Exception as e:
            print("⚠️ Error during answer generation:", e)

# global style variable
global_answer_style = ["detailed"]

if __name__ == "__main__":
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("Interrupted. Saving memory.")
        save_memory()
