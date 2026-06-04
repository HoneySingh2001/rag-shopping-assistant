from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# ────────────────────────────────────────────
# PRODUCT MODELS
# ────────────────────────────────────────────

class Product(BaseModel):
    """
    Represents one product in our catalog.
    Maps directly to one line in products.jsonl
    """
    id: str
    title: str
    description: str
    price: float
    category: str
    brand: Optional[str] = None        # Optional = not required
    rating: Optional[float] = None
    review_count: Optional[int] = None
    image_url: Optional[str] = None
    url: Optional[str] = None
    features: List[str] = []           # list of bullet features


class RetrievedProduct(BaseModel):
    """
    A product that came back from our RAG search.
    Wraps Product with a relevance score + LLM explanation.
    """
    product: Product
    score: float                        # similarity score from FAISS
    explanation: Optional[str] = None  # why LLM recommended this


# ────────────────────────────────────────────
# CHAT MODELS
# ────────────────────────────────────────────

class Message(BaseModel):
    """One message in a conversation (user or assistant)."""
    role: str                           # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """
    What the frontend sends us when user types a message.
    Example:
    {
        "session_id": "abc-123",
        "message": "I need headphones under $80"
    }
    """
    session_id: str
    message: str
    filters: Optional[dict] = None     # e.g. {"max_price": 80}


class ChatResponse(BaseModel):
    """
    What we send back to the frontend.
    Contains the answer + matching products + follow-up questions.
    """
    session_id: str
    answer: str
    products: List[RetrievedProduct] = []
    follow_up_questions: List[str] = []
    query_rewrite: Optional[str] = None  # resolved query after context


# ────────────────────────────────────────────
# INGESTION MODELS
# ────────────────────────────────────────────

class IngestRequest(BaseModel):
    """Request to load products into the vector store."""
    catalog_path: Optional[str] = None
    batch_size: int = 256


class IngestResponse(BaseModel):
    """Response after ingestion finishes."""
    total_indexed: int
    duration_seconds: float
    status: str