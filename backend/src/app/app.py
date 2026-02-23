from __future__ import annotations
import os

# PHẢI đứng trước torch/transformers
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "1"

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.app.api.pronunciation import router as pronunciation_router
from src.app.api.words import router as words_router
from src.pronunciation.model_manager import model_manager
from src.app.ai_pronunciation.pronunciationTrainer import getTrainer


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Load AI models exactly once when the server process starts.
    This is where Whisper + phoneme model are initialized.
    """

    print("\n🔵 Starting server...")
    print("🔵 Loading Whisper ASR + Phoneme model...")

    # LOAD 1 LẦN DUY NHẤT (trong server process thật)
    model_manager.trainer = getTrainer("en")

    print("🟢 Model ready! API can receive requests.\n")
    yield

    print("🔴 Server shutting down...")


app = FastAPI(
    title="AI Pronunciation Trainer API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(words_router)
app.include_router(pronunciation_router)


@app.get("/")
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}