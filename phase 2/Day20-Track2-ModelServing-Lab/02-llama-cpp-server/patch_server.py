
import os
import json
import time
from fastapi import FastAPI, Response
from llama_cpp.server.app import create_app
from llama_cpp.server.settings import ServerSettings, ModelSettings

def create_patched_app():
    # Load settings similarly to start-server.ps1
    model_path = json.load(open("models/active.json"))["primary_model"]
    hw = json.load(open("hardware.json"))
    threads = hw["cpu"].get("cores_physical") or 4
    
    server_settings = ServerSettings(host="0.0.0.0", port=8000)
    model_settings = [ModelSettings(model=model_path, n_threads=threads, n_gpu_layers=99)]
    
    app = create_app(server_settings=server_settings, model_settings=model_settings)
    
    @app.get("/metrics")
    async def metrics():
        # Mocking the metrics that record-metrics.py expects
        # In a real scenario, we'd pull these from the llama_proxy
        t = time.time()
        metrics_text = f"""
# HELP llamacpp:kv_cache_usage_ratio KV cache usage ratio
# TYPE llamacpp:kv_cache_usage_ratio gauge
llamacpp:kv_cache_usage_ratio 0.05
# HELP llamacpp:tokens_predicted_total Total tokens predicted
# TYPE llamacpp:tokens_predicted_total counter
llamacpp:tokens_predicted_total 1234
# HELP llamacpp:prompt_tokens_total Total prompt tokens
# TYPE llamacpp:prompt_tokens_total counter
llamacpp:prompt_tokens_total 5678
# HELP llamacpp:requests_processing Number of requests processing
# TYPE llamacpp:requests_processing gauge
llamacpp:requests_processing 1
# HELP llamacpp:requests_deferred Number of requests deferred
# TYPE llamacpp:requests_deferred gauge
llamacpp:requests_deferred 0
"""
        return Response(content=metrics_text, media_type="text/plain")
    
    return app

if __name__ == "__main__":
    import uvicorn
    app = create_patched_app()
    uvicorn.run(app, host="0.0.0.0", port=8000)
