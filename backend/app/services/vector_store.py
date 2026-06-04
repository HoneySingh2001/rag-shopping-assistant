import os
import json
import faiss
import numpy as np
from typing import List, Tuple, Optional
from pathlib import Path

from app.core.config import settings
from app.models.schemas import Product
from app.services.embeddings import embedding_service


class VectorStoreService:
    """
    Manages the FAISS index + product metadata.

    How it works:
    - Products are stored as vectors in FAISS index
    - Metadata (title, price, etc.) stored in a parallel list
    - Index position 0 in FAISS = position 0 in self.products list
    """

    def __init__(self):
        self.index = None           # FAISS index
        self.products: List[Product] = []   # metadata list
        self._index_path = Path(settings.FAISS_INDEX_PATH)

    async def initialize(self):
        """
        Called on app startup.
        Load existing index from disk if available,
        otherwise create a fresh empty index.
        """
        idx_file = self._index_path / "index.faiss"
        meta_file = self._index_path / "metadata.jsonl"

        if idx_file.exists() and meta_file.exists():
            # Load from disk
            self.index = faiss.read_index(str(idx_file))
            with open(meta_file, encoding="utf-8") as f:
                self.products = [
                    Product(**json.loads(line))
                    for line in f if line.strip()
                ]
            print(f"Loaded {len(self.products):,} products from disk")
        else:
            # Create empty index
            # IndexFlatIP = Inner Product (cosine similarity on normalized vectors)
            self.index = faiss.IndexFlatIP(settings.EMBEDDING_DIM)
            print("Empty index created — run /api/products/ingest to add products")

    # ── INGESTION ──────────────────────────────────────────

    def add_products(self, products: List[Product]):
        """
        Embed a batch of products and add them to the FAISS index.
        Called repeatedly during ingestion with batches of 256.
        """
        # Build text for each product
        texts = [
            f"{p.title} | {p.category} | {p.description[:400]}"
            for p in products
        ]

        # Convert to vectors
        embeddings = embedding_service.embed(texts)

        # Add to FAISS
        self.index.add(embeddings)

        # Add metadata to our list
        self.products.extend(products)

        print(f"  Added {len(products)} products. Total: {len(self.products):,}")

    def save(self):
        """
        Save index + metadata to disk so we don't re-index every restart.
        """
        self._index_path.mkdir(parents=True, exist_ok=True)

        # Save FAISS index
        faiss.write_index(
            self.index,
            str(self._index_path / "index.faiss")
        )

        # Save metadata
        with open(self._index_path / "metadata.jsonl", "w", encoding="utf-8") as f:
            for p in self.products:
                f.write(p.model_dump_json() + "\n")

        print(f"Saved {len(self.products):,} products to disk")

    # ── SEARCH ─────────────────────────────────────────────

    def search(
        self,
        query: str,
        top_k: int = None,
        filters: Optional[dict] = None,
    ) -> List[Tuple[Product, float]]:
        """
        Find the most relevant products for a query.

        Steps:
        1. Embed the query into a vector
        2. FAISS finds the closest product vectors
        3. Apply optional filters (price, category)
        4. Return (product, score) pairs

        Returns empty list if index has no products yet.
        """
        if top_k is None:
            top_k = settings.TOP_K_RETRIEVAL

        # Nothing indexed yet
        if self.index is None or self.index.ntotal == 0:
            return []

        # Embed the query
        query_vec = embedding_service.embed(query)   # shape: (1, 384)

        # Search — fetch more than needed to allow for filtering
        fetch_k = min(top_k * 3, self.index.ntotal)
        scores, indices = self.index.search(query_vec, fetch_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:     # FAISS returns -1 for empty slots
                continue

            product = self.products[idx]

            # Apply filters if provided
            if filters:
                if "max_price" in filters:
                    if product.price > filters["max_price"]:
                        continue
                if "min_price" in filters:
                    if product.price < filters["min_price"]:
                        continue
                if "category" in filters:
                    if filters["category"].lower() not in product.category.lower():
                        continue

            results.append((product, float(score)))

            # Stop once we have enough
            if len(results) >= top_k:
                break

        return results