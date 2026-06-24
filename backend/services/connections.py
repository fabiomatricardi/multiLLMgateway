import httpx

async def test_connection(base_url: str, api_key: str) -> dict:
    url = base_url.rstrip("/") + "/models"
    headers = {"Authorization": f"Bearer {api_key}"}
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(url, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            models = [m["id"] for m in data.get("data", [])]
            return {"success": True, "models": models, "status": resp.status_code}
        elif resp.status_code == 401:
            return {"success": False, "error": "Invalid API key (401)", "status": resp.status_code}
        elif resp.status_code == 404:
            return {"success": False, "error": "Endpoint not found (404) — check base URL", "status": resp.status_code}
        else:
            return {"success": False, "error": f"HTTP {resp.status_code}: {resp.text[:200]}", "status": resp.status_code}
