import os
from config import LLM_MODE_DEFAULT, DEFAULT_LOCAL_MODEL, DEFAULT_CLOUD_MODEL

def _get_local_llm():
    """Return Ollama local model."""
    try:
        from langchain_ollama import OllamaLLM
    except ImportError as e:
        raise ImportError("⚠️ Install with: pip install langchain-ollama") from e
    print(f"⚡ Using local model: {DEFAULT_LOCAL_MODEL}")
    return OllamaLLM(model=DEFAULT_LOCAL_MODEL)

def _get_cloud_llm():
    """Return OpenAI cloud model."""
    try:
        from langchain_openai import ChatOpenAI
    except ImportError as e:
        raise ImportError("⚠️ Install with: pip install langchain-openai openai") from e
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("❌ Missing OPENAI_API_KEY for cloud mode.")
    print(f"☁️ Using cloud model: {DEFAULT_CLOUD_MODEL}")
    return ChatOpenAI(model=DEFAULT_CLOUD_MODEL, temperature=0)

def get_llm(mode: str = None):
    """
    Returns appropriate LLM instance.
    - "local" → Ollama
    - "cloud" → OpenAI
    - "hybrid" → try local, fallback to cloud
    """
    selected = mode or LLM_MODE_DEFAULT
    if selected == "local":
        return _get_local_llm()
    if selected == "cloud":
        return _get_cloud_llm()
    if selected == "hybrid":
        try:
            return _get_local_llm()
        except Exception as e:
            print(f"⚠️ Local failed ({e}), falling back to cloud.")
            return _get_cloud_llm()
    raise ValueError(f"Invalid LLM mode: {selected}")
