import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Union
from app.core.config import settings


class EmbeddingService:
    """
    Loads Sentence-BERT once and reuses it for all requests.
    First call downloads the model (~90MB), then it's cached locally.
    """

    def __init__(self):
        self._model = None          # lazy load — don't load until first use

    def _load(self):
        """Load model only when first needed."""
        if self._model is None:
            print(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            print("Embedding model loaded!")

    def embed(self, texts: Union[str, List[str]]) -> np.ndarray:
        """
        Convert text(s) into vectors.
        Returns array of shape (N, 384)
        """
        self._load()

        # If single string, wrap in list
        if isinstance(texts, str):
            texts = [texts]

        embeddings = self._model.encode(
            texts,
            normalize_embeddings=True,   # normalize so cosine = dot product
            show_progress_bar=False,
            batch_size=64,
        )
        return embeddings.astype("float32")

    def embed_product(self, product: dict) -> np.ndarray:
        """
        Build a rich text from product fields before embedding.
        Combining title + category + description gives much better results
        than embedding just the title.
        """
        text = " | ".join([
            product.get("title", ""),
            product.get("category", ""),
            product.get("description", "")[:400],
            " ".join(product.get("features", [])[:5]),
        ])
        return self.embed(text)


# Single instance shared across the whole app
embedding_service = EmbeddingService()