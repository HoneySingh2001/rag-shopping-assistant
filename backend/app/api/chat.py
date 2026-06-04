from fastapi import APIRouter, Request, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_pipeline import RAGPipeline
from app.services.memory import memory_service

router = APIRouter()


@router.post("/", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest):
    """
    Main chat endpoint.
    Runs the full RAG pipeline:
    query rewrite → vector search → rerank → LLM generate
    """
    vs = request.app.state.vector_store

    if vs.index.ntotal == 0:
        raise HTTPException(
            status_code=503,
            detail="No products indexed yet. POST /api/products/ingest first."
        )

    pipeline = RAGPipeline(vs)
    return await pipeline.run(body)


@router.delete("/{session_id}")
async def clear_session(session_id: str):
    """Clear conversation history for a session."""
    await memory_service.clear(session_id)
    return {"status": "cleared", "session_id": session_id}


@router.get("/history/{session_id}")
async def get_history(session_id: str):
    """Get conversation history for a session."""
    history = await memory_service.get_history(session_id)
    return {
        "session_id": session_id,
        "message_count": len(history),
        "messages": [
            {"role": m.role, "content": m.content}
            for m in history
        ]
    }