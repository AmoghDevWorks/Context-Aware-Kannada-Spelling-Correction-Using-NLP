"""
Dataset Controller for Kannada NLP API.
Handles vocabulary statistics, corpus summary, and on-demand synthetic error injection.
"""

from typing import Dict, Any, List
from pydantic import BaseModel, Field
try:
    from ..services.spell_service import spell_service
except (ImportError, ValueError):
    from services.spell_service import spell_service


class SynthesizeRequest(BaseModel):
    sentence: str = Field(..., description="Clean Kannada sentence to corrupt")
    seed: int = Field(default=42, description="Random seed")


def get_dataset_stats_controller() -> Dict[str, Any]:
    spell_service.initialize()
    vocab = spell_service.lexicon.vocab
    freqs = spell_service.lexicon.frequencies
    
    # Top 20 most frequent words
    sorted_words = sorted(freqs.items(), key=lambda item: item[1], reverse=True)[:25]

    return {
        "vocabulary_size": len(vocab),
        "total_tokens_indexed": spell_service.lexicon.total_tokens,
        "max_word_frequency": spell_service.lexicon.max_frequency,
        "language_model_unigrams": len(spell_service.lm.unigrams),
        "language_model_bigrams": len(spell_service.lm.bigrams),
        "language_model_trigrams": len(spell_service.lm.trigrams),
        "top_frequent_words": [{"word": w, "count": c} for w, c in sorted_words]
    }


def synthesize_error_controller(payload: SynthesizeRequest) -> Dict[str, Any]:
    spell_service.initialize()
    corrupted = spell_service.synthesizer.corrupt_sentence(
        sentence=payload.sentence,
        vocab=spell_service.lexicon.vocab,
        instance_id="user-synth-1"
    )
    if not corrupted:
        return {
            "success": False,
            "message": "Could not synthesize error: sentence may have too few Kannada words or characters."
        }

    return {
        "success": True,
        "instance": corrupted.model_dump()
    }
