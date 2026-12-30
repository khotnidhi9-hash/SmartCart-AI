from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.config import settings
from backend.routes.chat import router as chat_router
from backend.routes.products import router as products_router
from backend.services.product_service import product_service

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    settings.validate_startup()
    product_service.all()
    yield


app = FastAPI(title="SmartCart AI", version="1.0.0", lifespan=lifespan)
app.include_router(products_router)
app.include_router(chat_router)
app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")


@app.exception_handler(RequestValidationError)
async def invalid_request_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": "Invalid request."})


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def homepage() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/products.html", include_in_schema=False)
def products_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "products.html")


@app.get("/cart.html", include_in_schema=False)
def cart_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "cart.html")
