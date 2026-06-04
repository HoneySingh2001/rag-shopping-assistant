import json
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.services.vector_store import VectorStoreService
from app.models.schemas import Product
from app.api import chat, products, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize vector store on startup
    app.state.vector_store = VectorStoreService()
    await app.state.vector_store.initialize()

    # Auto-load products if index is empty
    if app.state.vector_store.index.ntotal == 0:
        data_path = Path("../data/products.jsonl")
        if data_path.exists():
            loaded = []
            with open(data_path, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        loaded.append(Product(**json.loads(line)))
            app.state.vector_store.add_products(loaded)
            print(f"Auto-loaded {len(loaded)} products")
    yield


app = FastAPI(
    title="RAG Shopping Assistant",
    description="Conversational product search powered by RAG",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# Register all routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(products.router, prefix="/api/products", tags=["Products"])


@app.get("/")
def root():
    return {
        "status": "running",
        "docs": "http://localhost:8000/docs",
        "version": "1.0.0"
    }