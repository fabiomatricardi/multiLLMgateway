import asyncio
import json
import threading
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse
import httpx

from backend.services.config import load_config

proxy_app = FastAPI(title="freeGateway Proxy", version="1.0.0")

_server_ref = {"server": None, "thread": None}

@proxy_app.post("/v1/chat/completions")
async def proxy_chat(request: Request):
    config = load_config()
    active = config.get("active_connection")
    if not active:
        return JSONResponse({"error": "No active connection configured"}, status_code=503)

    conn = _find_connection(config, active)
    if not conn:
        return JSONResponse({"error": f"Connection '{active}' not found in config"}, status_code=503)

    body = await request.json()
    selected_model = conn.get("selected_model") or conn["models"][0]
    body["model"] = selected_model

    upstream_url = conn["base_url"].rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {conn['api_key']}",
        "Content-Type": "application/json",
    }

    is_stream = body.get("stream", False)

    async with httpx.AsyncClient(timeout=300) as client:
        if is_stream:
            async def stream():
                async with client.stream("POST", upstream_url, json=body, headers=headers) as resp:
                    async for chunk in resp.aiter_bytes():
                        yield chunk
            return StreamingResponse(stream(), media_type="text/event-stream")
        else:
            try:
                resp = await client.post(upstream_url, json=body, headers=headers)
                return JSONResponse(resp.json(), status_code=resp.status_code)
            except httpx.TimeoutException:
                return JSONResponse({"error": "Upstream request timed out"}, status_code=504)
            except httpx.RequestError as e:
                return JSONResponse({"error": f"Upstream request failed: {str(e)}"}, status_code=502)

@proxy_app.post("/v1/completions")
async def proxy_completions(request: Request):
    return await proxy_chat(request)

@proxy_app.get("/v1/models")
async def proxy_models():
    config = load_config()
    active = config.get("active_connection")
    if not active:
        return JSONResponse({"error": "No active connection configured"}, status_code=503)

    conn = _find_connection(config, active)
    if not conn:
        return JSONResponse({"error": f"Connection '{active}' not found"}, status_code=503)

    return {
        "object": "list",
        "data": [
            {"id": m, "object": "model", "created": 1700000000, "owned_by": conn["name"]}
            for m in conn["models"]
        ],
    }

def _find_connection(config: dict, name: str) -> dict | None:
    for c in config.get("connections", []):
        if c["name"] == name:
            return c
    return None

def run_proxy(host: str = "0.0.0.0", port: int = 11434):
    config = uvicorn.Config(proxy_app, host=host, port=port, log_level="warning")
    server = uvicorn.Server(config)
    _server_ref["server"] = server
    server.run()

def start_proxy(host: str = "0.0.0.0", port: int = 11434):
    if _server_ref["server"] is not None and _server_ref["thread"] is not None and _server_ref["thread"].is_alive():
        return {"status": "already_running"}
    thread = threading.Thread(target=run_proxy, args=(host, port), daemon=True)
    thread.start()
    _server_ref["thread"] = thread
    return {"status": "started"}

def stop_proxy():
    server = _server_ref.get("server")
    if server:
        server.should_exit = True
        _server_ref["server"] = None
        _server_ref["thread"] = None
        return {"status": "stopped"}
    return {"status": "not_running"}

def proxy_status() -> dict:
    server = _server_ref.get("server")
    thread = _server_ref.get("thread")
    running = server is not None and thread is not None and thread.is_alive()
    return {"running": running}
