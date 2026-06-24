from fastapi import APIRouter, HTTPException
from backend.models import ProxyStatusResponse, ProxyActionResponse
from backend.services import proxy
from backend.services.config import load_config, save_config

router = APIRouter(prefix="/api/proxy", tags=["proxy"])


@router.get("/status", response_model=ProxyStatusResponse)
async def api_proxy_status():
    return proxy.proxy_status()


@router.post("/start", response_model=ProxyActionResponse)
async def api_proxy_start():
    config = load_config()
    active = config.get("active_connection")
    if not active:
        raise HTTPException(status_code=400, detail="No active connection selected. Select a connection first.")
    conn = next((c for c in config["connections"] if c["name"] == active), None)
    if not conn:
        raise HTTPException(status_code=400, detail=f"Connection '{active}' not found in config.")
    if not conn["api_key"]:
        raise HTTPException(status_code=400, detail=f"API key for '{active}' is empty. Set it before starting.")
    return proxy.start_proxy()


@router.post("/stop", response_model=ProxyActionResponse)
async def api_proxy_stop():
    return proxy.stop_proxy()


@router.post("/select", response_model=ProxyActionResponse)
async def api_proxy_select(data: dict):
    connection_name = data.get("connection")
    config = load_config()
    if connection_name:
        conn = next((c for c in config["connections"] if c["name"] == connection_name), None)
        if not conn:
            raise HTTPException(status_code=400, detail=f"Connection '{connection_name}' not found.")
        if not conn.get("selected_model"):
            conn["selected_model"] = conn["models"][0]
        config["active_connection"] = connection_name
    else:
        config["active_connection"] = None
    save_config(config)
    return ProxyActionResponse(status="selected")
