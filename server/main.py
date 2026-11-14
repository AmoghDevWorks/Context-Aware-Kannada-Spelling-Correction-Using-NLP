"""
FastAPI Backend Server for Context-Aware Kannada Spelling Correction NLP System.
Loads existing resources & context language model once on startup.
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from spellchecker.pipeline import pipeline

RESOURCES_DIR = Path(__file__).resolve().parent / "resources"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load all resources and context language model once on server startup
    if not pipeline.is_ready:
        print(f"Loading Kannada resources from: {RESOURCES_DIR}")
        pipeline.load_resources(str(RESOURCES_DIR))
        print(f"Resources loaded successfully! Vocabulary size: {len(pipeline.dictionary)} words.")
    yield


def ensure_pipeline_ready():
    """Ensures resources are loaded even if invoked outside lifespan."""
    if not pipeline.is_ready:
        pipeline.load_resources(str(RESOURCES_DIR))


app = FastAPI(
    title="Context-Aware Kannada Spelling Correction API",
    description="NLP-based spelling correction for Kannada with Context-Aware Language Model candidate ranking.",
    version="2.1.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SpellCheckRequest(BaseModel):
    text: str = Field(..., description="Kannada sentence or text to inspect")
    use_context: bool = Field(default=True, description="Enable context-aware candidate ranking")
    weights: Optional[Dict[str, float]] = Field(default=None, description="Weights for context, distance, frequency")
    top_n: int = Field(default=5, description="Number of suggestions to return")


class CompareRequest(BaseModel):
    sentence: str = Field(..., description="Sentence to compare across models")


@app.get("/")
def home():
    return {
        "message": "Kannada Context-Aware Spelling Correction API is running",
        "health": "/api/health",
        "docs": "/docs"
    }


@app.get("/api/health")
def health_check():
    """Basic health check endpoint."""
    ensure_pipeline_ready()
    return {
        "status": "ok",
        "service": "kannada-spellchecker",
        "resources_loaded": pipeline.is_ready,
        "vocabulary_size": len(pipeline.dictionary) if pipeline.is_ready else 0,
        "context_model": pipeline.context_scorer.get_info() if pipeline.is_ready else {"type": "none"}
    }


@app.post("/api/spell-check")
def check_spelling(payload: SpellCheckRequest) -> Dict[str, Any]:
    """
    Main Context-Aware Kannada spelling correction endpoint.
    Tokenizes text, checks against vocabulary, generates candidates using BK-tree,
    and ranks them using sentence context along with edit distance and word frequency.
    """
    ensure_pipeline_ready()
    if not payload.text:
        return {
            "original_text": "",
            "potential_errors_count": 0,
            "ranking_method": "none",
            "errors": []
        }

    try:
        result = pipeline.process(
            text=payload.text,
            top_n=payload.top_n,
            use_context=payload.use_context,
            weights=payload.weights
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/spell/check")
def check_spelling_client_alias(payload: SpellCheckRequest) -> Dict[str, Any]:
    """
    Client compatibility endpoint that formats tokens for interactive highlighting in UI.
    """
    ensure_pipeline_ready()
    result = pipeline.process(
        text=payload.text,
        top_n=payload.top_n,
        use_context=payload.use_context,
        weights=payload.weights
    )

    from spellchecker.preprocessing import tokenize_kannada_words
    all_tokens = tokenize_kannada_words(result["original_text"])
    error_map = {e["position"]["index"]: e for e in result["errors"]}

    tokens = []
    for tok in all_tokens:
        idx = tok["index"]
        if idx in error_map:
            err = error_map[idx]
            top_sugg = err["suggestions"][0]["word"] if err["suggestions"] else tok["word"]
            tokens.append({
                "index": idx,
                "text": tok["word"],
                "clean_text": tok["word"],
                "prefix_punct": "",
                "suffix_punct": "",
                "start": tok["start"],
                "end": tok["end"],
                "is_kannada": True,
                "is_error": True,
                "replacement": top_sugg,
                "candidates": [
                    {
                        "word": s["word"],
                        "edit_distance": s["distance"],
                        "phonetic_distance": float(s["distance"]),
                        "frequency": s["frequency"],
                        "frequency_score": round(s["frequency"] / 1000.0, 4),
                        "context_score": s.get("context_score", 0.0),
                        "final_score": s.get("combined_score", 0.0)
                    }
                    for s in err["suggestions"]
                ]
            })
        else:
            tokens.append({
                "index": idx,
                "text": tok["word"],
                "clean_text": tok["word"],
                "prefix_punct": "",
                "suffix_punct": "",
                "start": tok["start"],
                "end": tok["end"],
                "is_kannada": True,
                "is_error": False,
                "replacement": tok["word"],
                "candidates": []
            })

    # Assemble recommended corrected sentence
    chars = list(result["original_text"])
    for err in sorted(result["errors"], key=lambda e: e["position"]["start"], reverse=True):
        if err["suggestions"]:
            s = err["position"]["start"]
            e = err["position"]["end"]
            chars[s:e] = list(err["suggestions"][0]["word"])
    corrected_text = "".join(chars)

    return {
        **result,
        "error_count": result["potential_errors_count"],
        "corrected_text": corrected_text,
        "tokens": tokens,
        "model_used": f"Context-Aware ({result.get('ranking_method', 'hybrid')})"
    }


@app.post("/api/spell/compare")
def compare_models(payload: CompareRequest) -> Dict[str, Any]:
    """
    Compares baseline (distance + frequency) against context-aware candidate ranking.
    """
    ensure_pipeline_ready()
    sent = payload.sentence
    m_baseline = pipeline.process(sent, use_context=False)
    m_context = pipeline.process(sent, use_context=True)

    def assemble(res):
        chars = list(res["original_text"])
        for err in sorted(res["errors"], key=lambda e: e["position"]["start"], reverse=True):
            if err["suggestions"]:
                s = err["position"]["start"]
                e = err["position"]["end"]
                chars[s:e] = list(err["suggestions"][0]["word"])
        return "".join(chars)

    return {
        "original_text": sent,
        "models": {
            "baseline": {
                "name": "Model 1 & 2: Frequency & Distance Baseline",
                "corrected_text": assemble(m_baseline),
                "error_count": m_baseline["potential_errors_count"],
                "errors": m_baseline["errors"]
            },
            "contextual": {
                "name": "Model 3 & 4: Context-Aware Candidate Ranking",
                "corrected_text": assemble(m_context),
                "error_count": m_context["potential_errors_count"],
                "errors": m_context["errors"]
            }
        }
    }


@app.get("/api/test")
def test_endpoint():
    return health_check()
