from fastapi import APIRouter, HTTPException
from backend.models import AppConfig, TestConnectionRequest, TestConnectionResponse
from backend.services.config import load_config, save_config, reset_defaults
from backend.services.connections import test_connection

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("", response_model=AppConfig)
async def api_get_config():
    return load_config()


@router.post("", response_model=AppConfig)
async def api_update_config(config: AppConfig):
    save_config(config.model_dump())
    return load_config()


@router.post("/reset", response_model=AppConfig)
async def api_reset_config():
    return reset_defaults()


@router.post("/test-connection", response_model=TestConnectionResponse)
async def api_test_connection(req: TestConnectionRequest):
    try:
        result = await test_connection(req.base_url, req.api_key)
        return TestConnectionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
