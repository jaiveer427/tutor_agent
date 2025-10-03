import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
BOOKS_DIR = os.path.join(DATA_DIR, "my_projects", "books")

# Memory & index files
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
FILE_INDEX = os.path.join(DATA_DIR, "file_index.json")

# LLM Settings
LLM_MODE_DEFAULT = "local"   # "local" | "cloud" | "hybrid"
DEFAULT_LOCAL_MODEL = "deepseek-r1:14b" # slower but deeper reasoning
#DEFAULT_LOCAL_MODEL = "mistral:7b"    # adjust to model you pulled in Ollama
DEFAULT_CLOUD_MODEL = "gpt-4o-mini"    # if using cloud

# Retrieval DB
DB_DIR = os.path.join(DATA_DIR, "faiss_db")
CHUNK_INDEX_NAME = "chunks.index"
BOOK_INDEX_NAME = "books.index"
CHUNK_META = os.path.join(DB_DIR, "chunks_meta.jsonl")
BOOK_META = os.path.join(DB_DIR, "books_meta.jsonl")
VECTORIZER_PATH = os.path.join(DB_DIR, "tfidf_vectorizer.joblib")
SVD_PATH = os.path.join(DB_DIR, "svd_model.joblib")

# Embedding backend (we use tfidf+svd by default)
EMBEDDING_BACKEND = "tfidf"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # only for optional HF path

# TF-IDF / SVD settings
TFIDF_MAX_FEATURES = 32768
SVD_DIM = 384

# Ingest chunking
CHUNK_SIZE = 2000
CHUNK_OVERLAP = 200

# Retriever settings
BOOK_SNIPPET_CHARS = 50000   # how much of a book to use for the book-level vector

# Similarity threshold for routing
BOOK_ROUTER_THRESHOLD = 0.55

# Agent settings
SIMILARITY_THRESHOLD = 0.65
MAX_THREAD_WORKERS = 8
CODE_RUN_TIMEOUT = 10

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(DB_DIR, exist_ok=True)
os.makedirs(BOOKS_DIR, exist_ok=True)
