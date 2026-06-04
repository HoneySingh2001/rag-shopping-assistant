from typing import List, Tuple
from app.models.schemas import Product
from app.core.config import settings


class RerankerService:
    """
    Two-stage retrieval:
    Stage 1 (vector_store): fast FAISS search → top 20 candidates
    Stage 2 (reranker):     slow but accurate cross-encoder → top 5

    Cross-encoder reads BOTH query and product together,
    giving much better relevance scores than embedding similarity alone.
    """

    def __init__(self):
        self._model = None              # lazy load

    def _load(self):
        if self._model is None:
            from sentence_transformers import CrossEncoder
            print("Loading reranker model...")
            self._model = CrossEncoder(
                "cross-encoder/ms-marco-MiniLM-L-6-v2"
            )
            print("Reranker loaded!")

    def rerank(
        self,
        query: str,
        candidates: List[Tuple[Product, float]],
        top_k: int = None,
    ) -> List[Tuple[Product, float]]:
        """
        Takes (product, score) pairs from FAISS,
        re-scores them using cross-encoder,
        returns top_k sorted by new score.
        """
        if top_k is None:
            top_k = settings.TOP_K_RERANK

        # If disabled or no candidates, return as-is
        if settings.RERANKER == "none" or not candidates:
            return candidates[:top_k]

        self._load()

        # Build (query, product_text) pairs for cross-encoder
        pairs = [
            (query, f"{p.title}. {p.description[:200]}")
            for p, _ in candidates
        ]

        # Score each pair
        scores = self._model.predict(pairs)

        # Sort by new score (highest first)
        reranked = sorted(
            zip([p for p, _ in candidates], scores),
            key=lambda x: x[1],
            reverse=True,
        )

        return [(p, float(s)) for p, s in reranked[:top_k]]


# Single instance
reranker_service = RerankerService()