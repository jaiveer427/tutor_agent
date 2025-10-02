# core/retriever.py

import os
from config import DB_TYPE, FAISS_DB_DIR, CHROMA_DB_DIR, EMBEDDING_MODEL
from langchain_huggingface import HuggingFaceEmbeddings


def get_vectorstore():
    """Return the vectorstore (FAISS or Chroma) depending on DB_TYPE in config."""
    dtype = DB_TYPE.lower()
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"}  # ✅ avoid GPU OOM
    )

    if dtype == "faiss":
        try:
            from langchain_community.vectorstores import FAISS
        except ImportError:
            raise RuntimeError("❌ Install langchain_community to use FAISS (pip install langchain-community)")
        if not os.path.exists(FAISS_DB_DIR):
            raise FileNotFoundError(f"❌ No FAISS DB found at {FAISS_DB_DIR}. Run ingest.py first.")
        
        # ✅ Allow safe pickle loading (since index is locally created)
        db = FAISS.load_local(
            FAISS_DB_DIR,
            embeddings,
            allow_dangerous_deserialization=True
        )
        return db

    elif dtype == "chroma":
        try:
            from langchain_chroma import Chroma
        except ImportError:
            raise RuntimeError("❌ Install langchain-chroma to use Chroma (pip install langchain-chroma)")
        db = Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)
        return db

    else:
        raise ValueError(f"❌ Unsupported DB_TYPE={DB_TYPE}. Use 'faiss' or 'chroma'.")


def get_retriever(layer=None):
    """Return retriever; optionally filter by layer (backend, frontend, book)."""
    db = get_vectorstore()
    if layer:
        return db.as_retriever(search_kwargs={"filter": {"layer": layer}})
    return db.as_retriever()


def list_sources():
    """Return set of source file paths from the underlying store if available."""
    db = get_vectorstore()
    sources = set()

    # Try FAISS docstore
    try:
        docstore = db.docstore._dict
        for v in docstore.values():
            md = getattr(v, "metadata", None) or (v.get("metadata") if isinstance(v, dict) else None)
            if md and "source" in md:
                sources.add(md["source"])
    except Exception:
        # Try Chroma fallback
        try:
            docs = db.get()
            for d in docs:
                md = getattr(d, "metadata", None) or {}
                if md and "source" in md:
                    sources.add(md["source"])
        except Exception:
            pass

    return sorted(sources)
