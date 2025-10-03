import os
from config import LLM_MODE_DEFAULT, DEFAULT_LOCAL_MODEL, DEFAULT_CLOUD_MODEL

def _get_local_llm():
    try:
        from langchain_ollama import OllamaLLM
    except Exception as e:
        raise RuntimeError("Install langchain-ollama and run Ollama locally.") from e
    print(f"⚡ Using local model: {DEFAULT_LOCAL_MODEL}")
    return OllamaLLM(model=DEFAULT_LOCAL_MODEL)

def _get_cloud_llm():
    try:
        from langchain_openai import ChatOpenAI
    except Exception as e:
        raise RuntimeError("Install langchain-openai to use cloud") from e
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Missing OPENAI_API_KEY for cloud mode")
    print(f"☁️ Using cloud model: {DEFAULT_CLOUD_MODEL}")
    return ChatOpenAI(model=DEFAULT_CLOUD_MODEL, temperature=0)

def get_llm(mode: str = None):
    selected = mode or LLM_MODE_DEFAULT
    if selected == "local":
        return _get_local_llm()
    if selected == "cloud":
        return _get_cloud_llm()
    if selected == "hybrid":
        try:
            return _get_local_llm()
        except Exception:
            return _get_cloud_llm()
    raise ValueError("Invalid LLM mode")
