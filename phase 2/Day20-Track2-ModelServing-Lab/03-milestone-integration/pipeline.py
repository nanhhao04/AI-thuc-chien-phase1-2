#!/usr/bin/env python3
"""Skeleton RAG pipeline gluing N19 retrieval + N20 llama-server.

Replace the STUB markers with your actual N18/N19 code. Runs as-is using
in-memory toy data so you can confirm the OpenAI-compat call before wiring
in your real lakehouse + vector store.
"""
from __future__ import annotations
import time
import httpx
from typing import List, Dict

# --- CONFIG BLOCK ---
VECTOR_STORE_URL = "http://localhost:6333"  # Example (N19 Qdrant/Milvus)
FEAST_REPO_PATH = "./feature_repo"           # Example (N19 Feast)
LLAMA_SERVER_URL = "http://localhost:8000/v1" # N20 Serving (Port 8000 as configured)

SYSTEM_PROMPT = (
    "You are a serving-engineering tutor. Answer using only the documents provided. "
    "If the documents don't contain the answer, say so."
)

# --- RETRIEVAL ---
TOY_DOCS = [
    {"id": "n20-paged", "text": "PagedAttention treats KV cache like virtual memory pages, eliminating 60-80% fragmentation."},
    {"id": "n20-radix", "text": "RadixAttention stores KV in a prefix trie; cache hit on shared prefix lets the engine skip prefill."},
    {"id": "n20-disagg", "text": "Disaggregated serving (Mooncake, llm-d, Dynamo) splits prefill and decode onto separate GPU pools."},
    {"id": "n20-goodput", "text": "Goodput@SLO = req/s satisfying TTFT and TPOT SLOs. Throughput at saturation ignores SLO."},
    {"id": "n20-quant", "text": "GGUF Q4_K_M is the production-quality default for laptop/edge serving via llama.cpp."},
]

def retrieve(query: str, k: int = 3) -> List[Dict]:
    """Retrieve top-K relevant rows from the vector index (Mocked with toy data)."""
    # Simple keyword overlap for demo
    q_terms = {w.lower() for w in query.split() if len(w) > 3}
    scored = []
    for d in TOY_DOCS:
        score = len(q_terms & {w.lower() for w in d["text"].split()})
        scored.append({"id": d["id"], "text": d["text"], "score": float(score)})
    
    return sorted(scored, key=lambda d: d["score"], reverse=True)[:k]

# --- PROMPT BUILDING ---
def build_prompt(query: str, contexts: List[Dict]) -> List[Dict]:
    """Build OpenAI-style messages list."""
    ctx_block = "\n".join([f"[{c['id']}] {c['text']}" for c in contexts])
    user_content = f"Context:\n{ctx_block}\n\nQuestion: {query}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]

# --- LLM CALL & ANSWER ---
def answer(query: str) -> str:
    """Ties retrieval, prompt building, and LLM call together."""
    t_start = time.perf_counter()
    
    # 1. Retrieve
    t_ret = time.perf_counter()
    docs = retrieve(query, k=3)
    dt_ret = (time.perf_counter() - t_ret) * 1000
    
    # 2. Build Prompt
    messages = build_prompt(query, docs)
    
    # 3. Call llama-server
    t_llm = time.perf_counter()
    try:
        r = httpx.post(
            f"{LLAMA_SERVER_URL}/chat/completions",
            json={
                "model": "local",
                "messages": messages,
                "max_tokens": 200,
                "temperature": 0.3
            },
            timeout=120.0
        )
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        text = f"Error calling llama-server: {e}"
    
    dt_llm = (time.perf_counter() - t_llm) * 1000
    dt_total = (time.perf_counter() - t_start) * 1000
    
    # Print provenance & timings to console for demo
    print(f"  [Contexts]: {[d['id'] for d in docs]}")
    print(f"  [Timings ]: Retrieve: {dt_ret:.1f}ms | LLM: {dt_llm:.1f}ms | Total: {dt_total:.1f}ms")
    
    return text.strip()

# --- MAIN ---
if __name__ == "__main__":
    example_queries = [
        "Why is goodput more useful than throughput?",
        "What problem does PagedAttention actually solve?",
        "When should I think about disaggregated serving?",
    ]
    
    print(f"==> Running Integration Pipeline (Server: {LLAMA_SERVER_URL})")
    for q in example_queries:
        print(f"\nQUERY: {q}")
        response = answer(q)
        print(f"ANSWER: {response[:300]}...")
