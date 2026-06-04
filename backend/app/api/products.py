import json
import time
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from app.models.schemas import Product, IngestRequest, IngestResponse

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
async def ingest_catalog(
    request: Request,
    body: IngestRequest,
    background_tasks: BackgroundTasks,
):
    """
    Load products from a JSONL file into the vector store.
    Saves index to disk in background after loading.
    """
    catalog_path = Path(body.catalog_path or "../data/products.jsonl")

    if not catalog_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Catalog not found at: {catalog_path}"
        )

    vs = request.app.state.vector_store
    start = time.time()
    batch = []
    total = 0

    with open(catalog_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                product = Product(**json.loads(line))
                batch.append(product)
                if len(batch) >= body.batch_size:
                    vs.add_products(batch)
                    total += len(batch)
                    batch = []
            except Exception as e:
                print(f"Skipping bad line: {e}")

    # Add remaining
    if batch:
        vs.add_products(batch)
        total += len(batch)

    # Save index to disk in background
    background_tasks.add_task(vs.save)

    return IngestResponse(
        total_indexed=total,
        duration_seconds=round(time.time() - start, 2),
        status="success",
    )


@router.get("/stats")
def catalog_stats(request: Request):
    """Show how many products are indexed."""
    vs = request.app.state.vector_store
    return {
        "total_products": len(vs.products),
        "index_size": vs.index.ntotal if vs.index else 0,
        "categories": list(set(p.category for p in vs.products)),
    }


@router.get("/search")
def search_products(request: Request, q: str, top_k: int = 5):
    """
    Direct vector search without LLM.
    Useful for testing retrieval quality.
    """
    vs = request.app.state.vector_store
    results = vs.search(q, top_k=top_k)
    return {
        "query": q,
        "results": [
            {
                "title": p.title,
                "price": p.price,
                "category": p.category,
                "brand": p.brand,
                "rating": p.rating,
                "score": round(s, 4),
            }
            for p, s in results
        ]
    }