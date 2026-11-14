"""
FastAPI Routes for Vocabulary and Dataset Operations.
"""

from fastapi import APIRouter
try:
    from ..controllers.dataset_controller import (
        SynthesizeRequest,
        get_dataset_stats_controller,
        synthesize_error_controller
    )
except (ImportError, ValueError):
    from controllers.dataset_controller import (
        SynthesizeRequest,
        get_dataset_stats_controller,
        synthesize_error_controller
    )

router = APIRouter(prefix="/api/dataset", tags=["Dataset & Vocabulary"])


@router.get("/stats")
def get_dataset_stats():
    """
    Returns statistics about the Kannada vocabulary, token frequencies, and n-gram LM.
    """
    return get_dataset_stats_controller()


@router.post("/synthesize")
def synthesize_error(payload: SynthesizeRequest):
    """
    Injects realistic Kannada phonetic or orthographic errors into a clean sentence.
    """
    return synthesize_error_controller(payload)
