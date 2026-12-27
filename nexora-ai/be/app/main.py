from pathlib import Path
import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import auth, workspaces, agents
from .core.config import settings

app = FastAPI(title="NEXORA AI", version="0.1")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"], allow_headers=["*"])
for module in (auth, workspaces, agents):
    app.include_router(module.router, prefix="/api/v1")

@app.get("/health")
def health():
    try:
        ok = redis.from_url(settings.redis_url, socket_connect_timeout=1).ping()
    except redis.RedisError:
        ok = False
    return {"api": True, "redis": ok}

if settings.static_dir:  # production: serve the built frontend from the same address
    root = Path(settings.static_dir).resolve()

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str):
        if path.startswith("api/"):
            raise HTTPException(404)
        file = (root / path).resolve()
        return FileResponse(file if file.is_relative_to(root) and file.is_file() else root / "index.html")
