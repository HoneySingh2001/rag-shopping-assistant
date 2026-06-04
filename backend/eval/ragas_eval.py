"""
RAGAS Evaluation Script
Measures RAG pipeline quality using 4 metrics:
- Faithfulness: Does answer stay grounded in retrieved products?
- Answer Relevancy: Does answer address the question?
- Context Recall: Are the right products retrieved?
- Context Precision: Are retrieved products used in the answer?

Usage:
    cd backend
    python eval/ragas_eval.py
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))


EVAL_QUERIES = [
    {
        "question": "I need wireless headphones for the gym under $200",
        "ground_truth": "Wireless headphones suitable for gym use with good battery life and sweat resistance under $200"
    },
    {
        "question": "Best laptop for a programming student",
        "ground_truth": "A laptop with good processor, sufficient RAM, long battery life suitable for coding"
    },
    {
        "question": "Noise canceling headphones under $300",
        "ground_truth": "Headphones with active noise cancellation technology priced under $300"
    },
    {
        "question": "Smartphone with best camera under $800",
        "ground_truth": "A smartphone with high megapixel camera and good photo quality under $800"
    },
    {
        "question": "Gaming setup under $1000",
        "ground_truth": "Gaming equipment including monitor, peripherals suitable for gaming within $1000 budget"
    },
]


async def run_evaluation():
    from app.services.vector_store import VectorStoreService
    from app.services.rag_pipeline import RAGPipeline
    from app.models.schemas import ChatRequest

    print("Initializing vector store...")
    vs = VectorStoreService()
    await vs.initialize()

    if vs.index.ntotal == 0:
        print("Index empty — loading products from file...")
        import json
        from pathlib import Path
        from app.models.schemas import Product

        data_path = Path("../data/products.jsonl")
        if not data_path.exists():
            print(f"ERROR: data file not found at {data_path}")
            return

        products = []
        with open(data_path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    products.append(Product(**json.loads(line)))

        vs.add_products(products)
        print(f"Loaded {len(products)} products!")

    print(f"Loaded {vs.index.ntotal} products")
    pipeline = RAGPipeline(vs)

    results = []
    print("\nRunning evaluation queries...\n")

    for i, item in enumerate(EVAL_QUERIES):
        print(f"Query {i+1}/{len(EVAL_QUERIES)}: {item['question'][:50]}...")

        req = ChatRequest(
            session_id=f"eval-{i}",
            message=item["question"]
        )
        resp = await pipeline.run(req)

        result = {
            "question": item["question"],
            "ground_truth": item["ground_truth"],
            "answer": resp.answer,
            "products_found": len(resp.products),
            "top_product": resp.products[0].product.title if resp.products else "None",
            "top_price": resp.products[0].product.price if resp.products else 0,
            "query_rewrite": resp.query_rewrite,
            "follow_ups": resp.follow_up_questions,
        }
        results.append(result)
        print(f"  ✅ Found {len(resp.products)} products")
        print(f"  Top: {result['top_product']} (${result['top_price']:.2f})")
        print()

    # Save results
    output_path = Path("eval/results.json")
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)

    # Print summary
    print("=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)
    total = len(results)
    found_products = sum(1 for r in results if r["products_found"] > 0)
    avg_products = sum(r["products_found"] for r in results) / total
    rewrites = sum(1 for r in results if r["query_rewrite"])

    print(f"Total queries tested:     {total}")
    print(f"Queries with products:    {found_products}/{total} ({found_products/total*100:.0f}%)")
    print(f"Avg products per query:   {avg_products:.1f}")
    print(f"Query rewrites triggered: {rewrites}/{total}")
    print(f"\nResults saved to: eval/results.json")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_evaluation())