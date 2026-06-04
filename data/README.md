# 🛒 Conversational Shopping Assistant with RAG

> Amazon ML Summer Program Project

A production-grade RAG system for conversational product search.

## Features
- Multi-turn conversations with memory
- Query rewriting (resolves "show me cheaper ones")
- Two-stage retrieval: FAISS + Cross-encoder reranking  
- Explainable recommendations with LLM reasoning
- 2000+ product catalog with 8 categories

## Tech Stack
| Layer | Technology |
|---|---|
| Embeddings | Sentence-BERT (all-MiniLM-L6-v2) |
| Vector Store | FAISS |
| Re-ranker | Cross-Encoder (ms-marco-MiniLM-L-6-v2) |
| LLM | Mistral 7B (via Ollama) |
| Backend | FastAPI + Python |
| Frontend | React + Vite |
| Memory | In-memory session store |

## Quick Start
```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend  
cd frontend
npm install
npm run dev
```

## API Endpoints
- `POST /api/chat/` — main chat endpoint
- `GET /api/products/stats` — catalog stats
- `GET /api/products/search?q=query` — direct search
- `GET /api/health` — health check

## Evaluation
```bash
python eval/ragas_eval.py
```