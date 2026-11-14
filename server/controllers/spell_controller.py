"""
Spell Check Controller for Kannada NLP API.
Handles requests for single-sentence and multi-sentence correction,
model comparisons, and candidate inspection.
"""

from typing import Dict, Any
from pydantic import BaseModel, Field
try:
    from ..services.spell_service import spell_service
except (ImportError, ValueError):
    from services.spell_service import spell_service


class CheckTextRequest(BaseModel):
    text: str = Field(..., description="Kannada text to check and correct")
    model_type: str = Field(
        default="combined",
        description="Model to use: 'baseline', 'frequency', 'contextual', 'combined'"
    )
    alpha: float = Field(default=0.50, description="Context score weight (0.0 to 1.0)")
    beta: float = Field(default=0.25, description="Frequency score weight (0.0 to 1.0)")
    gamma: float = Field(default=0.25, description="Spelling distance penalty weight (0.0 to 1.0)")
    max_candidates: int = Field(default=10, description="Max candidates to return per error")


class CompareRequest(BaseModel):
    sentence: str = Field(..., description="Kannada sentence to compare across all 4 models")


class CandidateRequest(BaseModel):
    word: str = Field(..., description="Suspected misspelled word")
    sentence_context: str = Field(default="", description="Surrounding sentence context")
    max_distance: int = Field(default=2, description="Max edit distance")


def check_text_controller(payload: CheckTextRequest) -> Dict[str, Any]:
    return spell_service.check_text(
        text=payload.text,
        model_type=payload.model_type,
        alpha=payload.alpha,
        beta=payload.beta,
        gamma=payload.gamma,
        max_candidates=payload.max_candidates
    )


def compare_models_controller(payload: CompareRequest) -> Dict[str, Any]:
    return spell_service.compare_models(sentence=payload.sentence)


def inspect_candidates_controller(payload: CandidateRequest) -> Dict[str, Any]:
    spell_service.initialize()
    word = payload.word.strip()
    cands = spell_service.lexicon.get_candidates(
        word=word,
        max_distance=payload.max_distance,
        max_candidates=15,
        use_phonetic_weighting=True
    )
    return {
        "word": word,
        "is_known": spell_service.lexicon.is_known(word),
        "frequency": spell_service.lexicon.get_frequency(word),
        "candidates": cands
    }
