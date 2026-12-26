"""FastAPI entry point. In production it also serves the built React app and the source PDFs."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import config
from app.routes.chat import router
from app.services import llm_service
from app.services.retriever import get_retriever

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_retriever()          # load model and index once, at start-up
    yield


app = FastAPI(title="FinBase Customer Support Assistant", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[config.FRONTEND_URL],
                   allow_methods=["GET", "POST", "DELETE"], allow_headers=["Content-Type"])
app.include_router(router)


@app.get("/api/health")
def health():
    return {"status": "ok", "chunks": len(get_retriever().ids),
            "answer_mode": "llm" if llm_service.enabled() else "extractive"}


app.mount("/documents", StaticFiles(directory=config.DATA_DIR), name="documents")
if config.FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=config.FRONTEND_DIST, html=True), name="frontend")
