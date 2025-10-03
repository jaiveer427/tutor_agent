#!/usr/bin/env python3
"""
agent_big.py — Smart Hybrid Tutor Agent
- Retrieval-first (book context)
- Cloud fallback when no relevant book answer is found
- Multiline input with "///"
- Persistent memory (convo + summaries)
"""

import os, sys, json, asyncio, threading, tempfile, subprocess
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, List

from config import (
    MEMORY_FILE, LLM_MODE_DEFAULT, SIMILARITY_THRESHOLD,
    MAX_THREAD_WORKERS, CODE_RUN_TIMEOUT
)

from core.retriever import FaissRetriever
from core.llm import get_llm

# ==========================
# Agent State
# ==========================
CONVO_HISTORY = deque(maxlen=10)
SUMMARY_HISTORY = deque(maxlen=200)
active_llm = None
active_mode = LLM_MODE_DEFAULT
executor = ThreadPoolExecutor(max_workers=MAX_THREAD_WORKERS)
memory_lock = threading.Lock()

# ==========================
# Memory Handling
# ==========================
def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            for q, a in data.get("convo", []): CONVO_HISTORY.append((q, a))
            for s in data.get("summary", []): SUMMARY_HISTORY.append(s)
            print(f"✅ Loaded memory ({len(CONVO_HISTORY)} convos, {len(SUMMARY_HISTORY)} summaries)")
        except Exception as e:
            print("⚠️ Failed to load memory:", e)

def save_memory():
    os.makedirs(os.path.dirname(MEMORY_FILE) or ".", exist_ok=True)
    with memory_lock:
        data = {"convo": list(CONVO_HISTORY), "summary": list(SUMMARY_HISTORY)}
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# ==========================
# Input Helper (multiline)
# ==========================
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

# ==========================
# LLM Loading
# ==========================
def warmup_model(mode: str):
    global active_llm, active_mode
    active_mode = mode
    def _load():
        global active_llm
        try:
            active_llm = get_llm(mode)
            print(f"✅ Loaded LLM ({mode})")
        except Exception as e:
            print("❌ LLM load failed:", e)
    threading.Thread(target=_load, daemon=True).start()

def stream_answer(llm, prompt):
    if hasattr(llm, "stream"):
        for chunk in llm.stream(prompt):
            if isinstance(chunk, str): print(chunk, end="", flush=True)
            elif hasattr(chunk, "content"): print(chunk.content, end="", flush=True)
        print(); return
    if hasattr(llm, "invoke"):
        out = llm.invoke(prompt)
        print(out); return
    print("⚠️ LLM provides no usable API")

# ==========================
# Main Loop
# ==========================
async def main_loop():
    global active_llm
    print("🤖 Hybrid Tutor Agent — type /help, /quit to exit")
    warmup_model(active_mode)
    retriever = None
    try:
        retriever = FaissRetriever()
    except Exception as e:
        print("⚠️ Retriever not ready:", e)

    while True:
        q = get_multiline_input("💡 Ask (end with '///'): ")
        if not q: continue
        if q in ("/quit","/exit"): save_memory(); print("👋 Bye"); return

        # Commands
        if q.startswith("/help"):
            print("/status /sources /forget /history /local /cloud /hybrid /run /quit"); continue
        if q.startswith("/status"):
            print("Mode:", active_mode); continue
        if q.startswith("/local"): warmup_model("local"); continue
        if q.startswith("/cloud"): warmup_model("cloud"); continue
        if q.startswith("/hybrid"): warmup_model("hybrid"); continue
        if q.startswith("/sources"):
            if retriever: print("Sources:", *retriever.list_sources(), sep="\n- ")
            else: print("No retriever loaded"); continue
        if q.startswith("/forget"):
            CONVO_HISTORY.clear(); SUMMARY_HISTORY.clear(); save_memory(); print("✅ Memory cleared"); continue
        if q.startswith("/history"):
            for a,b in CONVO_HISTORY: print("Q:",a,"\nA:",b[:200],"\n"); continue
        if q.startswith("/run"):
            try:
                _, lang = q.split(maxsplit=1)
                print("Enter code (end with '///'):")
                code = get_multiline_input()
                out, err = run_code_safely(code, lang=lang)
                print("OUT:\n", out); print("ERR:\n", err)
            except Exception as e:
                print("Usage: /run <lang>"); print(e)
            continue

        # ==========================
        # Retrieval First
        # ==========================
        docs = []
        if retriever:
            try:
                docs = retriever.get_relevant_documents(q, k=5)
            except Exception as e:
                print("⚠️ Retrieval failed:", e)

        if docs:
            print("🔎 Retrieved from sources:")
            for d in docs:
                print(" -", d.metadata.get("source", "unknown"))
            docs_text = "\n\n".join([d.page_content for d in docs])
            final_prompt = f"{q}\n\nRelevant docs:\n{docs_text}"
            print("🤖 Answer (from books):")
            stream_answer(active_llm, final_prompt)
        else:
            # ==========================
            # Cloud Fallback
            # ==========================
            print("⚠️ No relevant sources found in books.")
            print("☁️ Falling back to cloud model...")
            cloud_llm = get_llm("cloud")
            stream_answer(cloud_llm, q)

        # Save convo
        CONVO_HISTORY.append((q, "(see output)"))
        while len(CONVO_HISTORY) > 5:
            qq, aa = CONVO_HISTORY.popleft()
            SUMMARY_HISTORY.appendleft(f"Q:{qq[:80]} -> A:{aa[:120]}")
        save_memory()

# ==========================
# Run
# ==========================
if __name__ == "__main__":
    load_memory()
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        save_memory()
        print("Interrupted")
