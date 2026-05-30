# api-gateway/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from prometheus_fastapi_instrumentator import Instrumentator
import httpx, os, time, langsmith

app = FastAPI(title="AI Platform API Gateway")
Instrumentator().instrument(app).expose(app)  # Integration 9: Prometheus

class ChatRequest(BaseModel):
    query: str
    embedding: Optional[List[float]] = Field(default_factory=lambda: [0.0] * 384)

VLLM_URL = os.environ.get("VLLM_URL", "")
QDRANT_URL = os.environ.get("QDRANT_URL", "http://qdrant:6333")

@app.post("/api/v1/chat")
async def chat(request_data: ChatRequest):
    query = request_data.query
    embedding = request_data.embedding
    start = time.time()

    context = []
    # 1. Vector search
    try:
        async with httpx.AsyncClient() as client:
            search_resp = await client.post(f"{QDRANT_URL}/collections/documents/points/search", json={
                "vector": embedding,
                "limit": 3
            }, timeout=3)
            if search_resp.status_code == 200:
                context = search_resp.json().get("result", [])
    except Exception as e:
        print(f"Vector search failed: {e}. Proceeding with empty context.")

    # 2. LLM inference
    prompt = f"Context: {context}\n\nQuery: {query}"
    answer = None
    model_name = "Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4-Mock"

    if VLLM_URL:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                llm_resp = await client.post(f"{VLLM_URL}/v1/chat/completions", json={
                    "model": "Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4",
                    "messages": [{"role": "user", "content": prompt}]
                })
                if llm_resp.status_code == 200:
                    result = llm_resp.json()
                    answer = result["choices"][0]["message"]["content"]
                    model_name = result["model"]
        except Exception as e:
            print(f"Failed to contact LLM at {VLLM_URL}: {e}. Fallback to mock.")

    if answer is None:
        answer = f"Mock answer for: '{query}'. LLM service is offline or not configured."

    latency = (time.time() - start) * 1000

    return {
        "answer": answer,
        "latency_ms": round(latency, 2),
        "model": model_name
    }

@app.get("/health")
def health():
    return {"status": "ok"}
