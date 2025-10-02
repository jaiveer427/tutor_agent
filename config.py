import os

# ========= Paths =========
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
BOOKS_DIR = os.path.join(DATA_DIR, "my_projects", "books")

# persistent memory + file index
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
FILE_INDEX = os.path.join(DATA_DIR, "file_index.json")

# ========= LLM Settings =========
LLM_MODE_DEFAULT = "local"   # "local" | "cloud" | "hybrid"
DEFAULT_LOCAL_MODEL = "deepseek-r1:14b"  # change to your Ollama model
DEFAULT_CLOUD_MODEL = "gpt-4o-mini"         # change to your OpenAI model

# ========= Retrieval DB =========
DB_TYPE = "faiss"  # "faiss" or "chroma"
FAISS_DB_DIR = os.path.join(DATA_DIR, "faiss_db")
CHROMA_DB_DIR = os.path.join(DATA_DIR, "chroma_db")
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ========= Similarity =========
SIMILARITY_THRESHOLD = 0.65   # threshold for context reuse

# ========= Performance =========
MAX_THREAD_WORKERS = 8        # concurrency for retrieval/LLM
CODE_RUN_TIMEOUT = 10         # seconds for code sandbox
