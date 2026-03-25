"""
FastAPI application — web adapter over the existing api/ layer.
"""
import traceback
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from server.dependencies import init_dependencies
from server.routers import config, folders, jobs, transactions, failed_transactions, triggers, machines, debug


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Authenticate once on startup; nothing to clean up on shutdown."""
    init_dependencies()
    yield


app = FastAPI(
    title="UiPath BOM API",
    description="Backend adapter for the UiPath Better Orchestrator Monitor web UI.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Return the full traceback in development so errors are visible."""
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "detail": traceback.format_exc()},
    )


# API routes
for _router in [config.router, folders.router, jobs.router,
                transactions.router, failed_transactions.router,
                triggers.router, machines.router, debug.router]:
    app.include_router(_router, prefix="/api")

# Serve the production React build when it exists.
# Mount /assets explicitly so API routes are never intercepted, then serve
# index.html for every other non-API path to support client-side routing.
_dist = Path(__file__).parent.parent / "web" / "dist"
if (_dist / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(_dist / "assets")), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
async def serve_spa(full_path: str):
    # Serve static files that exist in dist root (favicon, etc.)
    candidate = _dist / full_path
    if candidate.exists() and candidate.is_file():
        return FileResponse(str(candidate))
    index = _dist / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return JSONResponse(
        {"error": "Frontend not built. Run: cd web && npm run build"},
        status_code=404,
    )
