import sys
import os

if getattr(sys, 'frozen', False):
    sys.stdout = open(os.devnull, 'w')
    sys.stderr = open(os.devnull, 'w')

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import config as config_router
from backend.routers import proxy as proxy_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    import webbrowser
    webbrowser.open("http://localhost:8000")
    yield


app = FastAPI(title="freeGateway", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(config_router.router)
app.include_router(proxy_router.router)


@app.get("/api/settings")
async def api_get_settings():
    from backend.services.config import load_config
    return load_config()


@app.post("/api/settings")
async def api_update_settings(config: dict):
    from backend.services.config import save_config
    save_config(config)
    return {"status": "ok", "config": load_config()}


@app.post("/api/shutdown")
async def api_shutdown():
    from backend.services.proxy import stop_proxy
    stop_proxy()
    import threading
    import time
    def _exit():
        time.sleep(0.5)
        os._exit(0)
    threading.Thread(target=_exit, daemon=True).start()
    return {"status": "shutting down"}


if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frontend_dist = os.path.join(base_path, "frontend", "dist")
if os.path.isdir(frontend_dist):
    from fastapi.responses import FileResponse

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.join(frontend_dist, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
