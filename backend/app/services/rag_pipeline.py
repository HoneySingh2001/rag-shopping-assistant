import json
from typing import List, Tuple
from openai import AsyncOpenAI

from app.core.config import settings
from app.models.schemas import (
    ChatRequest, ChatResponse,
    Message, RetrievedProduct
)
from app.services.vector_store import VectorStoreService
from app.services.reranker import reranker_service
from app.services.memory import memory_service


SYSTEM_PROMPT = """You are a smart shopping assistant.
Help users find the best products based on their needs.

RULES:
1. Only recommend products from the context provided below.
2. For each product explain WHY it matches the user needs.
3. If user says cheaper, better, similar — use conversation history.
4. Always suggest 2-3 follow-up questions at the end.
5. If no products match, say so honestly.

RESPOND IN THIS EXACT JSON FORMAT:
{
  "answer": "your conversational response here",
  "product_ids": ["id1", "id2", "id3"],
  "explanations": {
    "id1": "why this product matches",
    "id2": "why this product matches"
  },
  "follow_up_questions": ["Question 1?", "Question 2?", "Question 3?"],
  "query_rewrite": "the search query you used"
}"""


class RAGPipeline:

    def __init__(self, vector_store: VectorStoreService):
        self.vector_store = vector_store
        self.llm = AsyncOpenAI(
            api_key="ollama",
            base_url="http://localhost:11434/v1",
        )

    async def run(self, request: ChatRequest) -> ChatResponse:
        # Step 1: Load history
        history = await memory_service.get_history(request.session_id)

        # Step 2: Rewrite query
        resolved_query = await self._rewrite_query(request.message, history)
        print(f"Original: '{request.message}'")
        print(f"Resolved: '{resolved_query}'")

        # Step 3: Vector search
        candidates = self.vector_store.search(
            resolved_query,
            filters=request.filters,
        )
        print(f"Found {len(candidates)} candidates")

        # Step 4: Rerank
        top_products = reranker_service.rerank(resolved_query, candidates)
        print(f"Reranked to top {len(top_products)}")

        # Step 5: Build context
        context = self._build_context(top_products)

        # Step 6: Generate answer
        llm_output = await self._generate(
            query=request.message,
            resolved_query=resolved_query,
            context=context,
            history=history,
        )

        # Step 7: Map product IDs to objects
        id_map = {p.id: (p, s) for p, s in top_products}
        retrieved = []
        for pid in llm_output.get("product_ids", []):
            if pid in id_map:
                product, score = id_map[pid]
                retrieved.append(RetrievedProduct(
                    product=product,
                    score=score,
                    explanation=llm_output.get("explanations", {}).get(pid),
                ))

        # Step 8: Save to memory
        await memory_service.add_message(
            request.session_id,
            Message(role="user", content=request.message)
        )
        await memory_service.add_message(
            request.session_id,
            Message(role="assistant", content=llm_output.get("answer", ""))
        )

        # Step 9: Return response
        return ChatResponse(
            session_id=request.session_id,
            answer=llm_output.get("answer", "Sorry, I could not find matching products."),
            products=retrieved,
            follow_up_questions=llm_output.get("follow_up_questions", []),
            query_rewrite=llm_output.get("query_rewrite"),
        )

    async def _rewrite_query(self, query: str, history: List[Message]) -> str:
        if not history:
            return query

        history_text = "\n".join(
            f"{m.role}: {m.content}" for m in history[-6:]
        )

        prompt = f"""Conversation history:
{history_text}

New message: {query}

Rewrite as a complete standalone product search query.
Return ONLY the rewritten query, nothing else."""

        response = await self.llm.chat.completions.create(
            model="mistral",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0,
        )
        rewritten = response.choices[0].message.content.strip()
        return rewritten or query

    def _build_context(self, products: List[Tuple]) -> str:
        lines = []
        for product, score in products:
            lines.append(
                f"[ID: {product.id}]\n"
                f"Title: {product.title}\n"
                f"Price: ${product.price:.2f}\n"
                f"Category: {product.category}\n"
                f"Brand: {product.brand or 'Unknown'}\n"
                f"Rating: {product.rating}/5 ({product.review_count} reviews)\n"
                f"Description: {product.description[:200]}\n"
            )
        return "\n---\n".join(lines)

    async def _generate(
        self,
        query: str,
        resolved_query: str,
        context: str,
        history: List[Message],
    ) -> dict:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        for msg in history[-6:]:
            messages.append({"role": msg.role, "content": msg.content})

        messages.append({
            "role": "user",
            "content": (
                f"User query: {query}\n"
                f"Search query used: {resolved_query}\n\n"
                f"Available products:\n{context}\n\n"
                f"Respond with valid JSON only. No explanation outside JSON."
            )
        })

        response = await self.llm.chat.completions.create(
            model="mistral",
            messages=messages,
            max_tokens=1000,
            temperature=0.3,
        )

        raw = response.choices[0].message.content.strip()
        print(f"LLM raw response: {raw[:200]}")

        # Extract JSON from response
        try:
            # Find JSON block if wrapped in markdown
            if "```json" in raw:
                raw = raw.split("```json")[1].split("```")[0].strip()
            elif "```" in raw:
                raw = raw.split("```")[1].split("```")[0].strip()
            return json.loads(raw)
        except json.JSONDecodeError:
            # Return plain answer if JSON parsing fails
            return {
                "answer": raw,
                "product_ids": [],
                "follow_up_questions": [],
            }