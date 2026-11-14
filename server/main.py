"""
FastAPI Server Entry Point for Context-Aware Kannada Spelling Correction NLP System.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import sys
from pathlib import Path

# Ensure server directory is in sys.path
SERVER_DIR = Path(__file__).resolve().parent
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

try:
    from routes.spell_routes import router as spell_router
    from routes.eval_routes import router as eval_router
    from routes.dataset_routes import router as dataset_router
    from services.spell_service import spell_service
except (ImportError, ValueError):
    from .routes.spell_routes import router as spell_router
    from .routes.eval_routes import router as eval_router
    from .routes.dataset_routes import router as dataset_router
    from .services.spell_service import spell_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize vocabulary and n-gram LM on server startup
    print("Initializing Kannada NLP Lexicon and Language Model...")
    spell_service.initialize()
    print("Kannada NLP Pipeline ready.")
    yield


app = FastAPI(
    title="Context-Aware Kannada Spelling Correction API",
    description=(
        "Applied NLP research system for Kannada spelling correction comparing "
        "Dictionary Baseline, Frequency-based ranking, Contextual LM scoring, "
        "and Combined Hybrid ranking."
    ),
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(spell_router)
app.include_router(eval_router)
app.include_router(dataset_router)


@app.get("/")
def home():
    return {
        "project": "Context-Aware Kannada Spelling Correction Using NLP",
        "status": "online",
        "docs": "/docs",
        "endpoints": {
            "check": "/api/spell/check",
            "compare": "/api/spell/compare",
            "candidates": "/api/spell/candidates",
            "benchmark": "/api/eval/benchmark",
            "datasets": "/api/eval/datasets",
            "stats": "/api/dataset/stats",
            "synthesize": "/api/dataset/synthesize"
        }
    }


@app.get("/api/test")
def test():
    return {
        "status": "success",
        "system": "Kannada NLP Spelling Corrector",
        "vocab_size": len(spell_service.lexicon.vocab) if spell_service.is_initialized else 0
    }
