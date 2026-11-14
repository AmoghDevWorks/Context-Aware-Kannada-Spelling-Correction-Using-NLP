"""
FastAPI Routes for Kannada Spelling Correction.
"""

from fastapi import APIRouter
try:
    from ..controllers.spell_controller import (
        CheckTextRequest,
        CompareRequest,
        CandidateRequest,
        check_text_controller,
        compare_models_controller,
        inspect_candidates_controller
    )
except (ImportError, ValueError):
    from controllers.spell_controller import (
        CheckTextRequest,
        CompareRequest,
        CandidateRequest,
        check_text_controller,
        compare_models_controller,
        inspect_candidates_controller
    )

router = APIRouter(prefix="/api/spell", tags=["Spell Checking"])


@router.post("/check")
def check_spelling(payload: CheckTextRequest):
    """
    Detects and corrects spelling errors in Kannada text using the specified model.
    """
    return check_text_controller(payload)


@router.post("/compare")
def compare_models(payload: CompareRequest):
    """
    Runs all 4 models (Baseline, Frequency, Contextual, Combined) simultaneously
    on the provided sentence to compare their corrections and confidence scores.
    """
    return compare_models_controller(payload)


@router.post("/candidates")
def inspect_candidates(payload: CandidateRequest):
    """
    Returns candidate words and their phonetic distances for a suspected word.
    """
    return inspect_candidates_controller(payload)
