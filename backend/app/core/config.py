from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    APP_NAME: str = "RAG Shopping Assistant"
    DEBUG: bool = False
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384

    VECTOR_STORE: str = "faiss"
    FAISS_INDEX_PATH: str = "data/faiss_index"

    REDIS_URL: str = "redis://localhost:6379"
    SESSION_TTL_SECONDS: int = 3600

    TOP_K_RETRIEVAL: int = 20
    TOP_K_RERANK: int = 5
    RERANKER: str = "cross-encoder"

    CATALOG_PATH: str = "data/products.jsonl"

    class Config:
        env_file = ".env"

settings = Settings()