from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.api.v1.routes import router as v1_router
from src.core.config import FRONTEND_WEB_DIR, OUTPUT_DIR


def create_app() -> FastAPI:
    """Create and configure the CineRate FastAPI application."""
    app = FastAPI(
        title="CineRate — Movie Rating Prediction & Recommendation Platform",
        version="2.0.0",
        description="MovieLens ML rating prediction, Matrix Factorization recommendations, and evaluation API.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def no_stale_ui_cache(request: Request, call_next):
        response = await call_next(request)
        if request.url.path == "/" or request.url.path.startswith("/static/"):
            if not request.url.path.startswith("/static/vendor/"):
                response.headers["Cache-Control"] = "no-store, max-age=0"
        return response

    app.include_router(v1_router)

    assets_dir = FRONTEND_WEB_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
    if OUTPUT_DIR.exists():
        app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")
    if FRONTEND_WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(FRONTEND_WEB_DIR)), name="static")

    @app.get("/healthz", tags=["health"])
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/", include_in_schema=False)
    def serve_index() -> FileResponse:
        return FileResponse(str(FRONTEND_WEB_DIR / "index.html"))

    return app


app = create_app()
