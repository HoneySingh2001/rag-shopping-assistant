from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health")
def health(request: Request):
    """Check if server and vector store are ready."""
    vs = request.app.state.vector_store
    return {
        "status": "ok",
        "products_indexed": len(vs.products),
        "index_ready": vs.index is not None and vs.index.ntotal > 0,
    }