"""
Candidate Ranking Models for Kannada Spelling Correction.
Implements the 4 experimental models defined in IDEA.md:
- Model 1: Baseline (Dictionary + Edit Distance)
- Model 2: Candidate Generation + Word Frequency
- Model 3: Candidate Generation + Contextual LM Scoring
- Model 4: Combined Hybrid Scoring (Spelling + Frequency + Context)
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from .language_model import ContextScorer


class RankedCandidate(BaseModel):
    word: str
    edit_distance: int
    phonetic_distance: float
    frequency: int
    frequency_score: float
    context_score: float
    final_score: float
    rank: int


def rank_model_1_baseline(candidates: List[Dict[str, Any]]) -> List[RankedCandidate]:
    """
    Model 1 (Traditional Baseline):
    Ranks candidates purely by edit distance (smaller distance first).
    Ties broken arbitrarily by dictionary order or candidate order.
    """
    sorted_cands = sorted(candidates, key=lambda c: (c["edit_distance"], c["phonetic_distance"]))

    results: List[RankedCandidate] = []
    for rank, c in enumerate(sorted_cands, start=1):
        ed = c["edit_distance"]
        # Score normalized: 1 / (1 + ed)
        dist_score = 1.0 / (1.0 + ed)

        results.append(RankedCandidate(
            word=c["word"],
            edit_distance=c["edit_distance"],
            phonetic_distance=c["phonetic_distance"],
            frequency=c["frequency"],
            frequency_score=c["frequency_score"],
            context_score=0.0,
            final_score=round(dist_score, 4),
            rank=rank
        ))
    return results


def rank_model_2_frequency(candidates: List[Dict[str, Any]]) -> List[RankedCandidate]:
    """
    Model 2 (Frequency-based Ranking):
    Ranks candidates combining spelling distance and unigram corpus frequency.
    Frequent Kannada words are preferred over obscure words with the same edit distance.
    """
    def score_item(c):
        dist_sim = 1.0 / (1.0 + c["phonetic_distance"])
        freq_s = c["frequency_score"]
        # 60% distance similarity + 40% frequency
        return (dist_sim * 0.60) + (freq_s * 0.40)

    sorted_cands = sorted(candidates, key=score_item, reverse=True)

    results: List[RankedCandidate] = []
    for rank, c in enumerate(sorted_cands, start=1):
        score = score_item(c)
        results.append(RankedCandidate(
            word=c["word"],
            edit_distance=c["edit_distance"],
            phonetic_distance=c["phonetic_distance"],
            frequency=c["frequency"],
            frequency_score=c["frequency_score"],
            context_score=0.0,
            final_score=round(score, 4),
            rank=rank
        ))
    return results


def rank_model_3_contextual(
    candidates: List[Dict[str, Any]],
    sentence_tokens: List[str],
    target_index: int,
    context_scorer: ContextScorer
) -> List[RankedCandidate]:
    """
    Model 3 (Contextual LM Ranking):
    Ranks candidates primarily by sentence context likelihood,
    constrained by edit distance compatibility.
    """
    evaluated = []
    for c in candidates:
        ctx_score = context_scorer.score_candidate(c["word"], sentence_tokens, target_index)
        dist_sim = 1.0 / (1.0 + c["phonetic_distance"])
        # 75% Context + 25% Distance
        final = (ctx_score * 0.75) + (dist_sim * 0.25)
        evaluated.append((c, ctx_score, final))

    evaluated.sort(key=lambda item: item[2], reverse=True)

    results: List[RankedCandidate] = []
    for rank, (c, ctx_score, final) in enumerate(evaluated, start=1):
        results.append(RankedCandidate(
            word=c["word"],
            edit_distance=c["edit_distance"],
            phonetic_distance=c["phonetic_distance"],
            frequency=c["frequency"],
            frequency_score=c["frequency_score"],
            context_score=ctx_score,
            final_score=round(final, 4),
            rank=rank
        ))
    return results


def rank_model_4_combined(
    candidates: List[Dict[str, Any]],
    sentence_tokens: List[str],
    target_index: int,
    context_scorer: ContextScorer,
    alpha: float = 0.50,   # Context weight
    beta: float = 0.25,    # Frequency weight
    gamma: float = 0.25    # Spelling distance penalty weight
) -> List[RankedCandidate]:
    """
    Model 4 (Combined Hybrid Scoring - IDEA.md Stage 4):
    FinalScore(candidate) = alpha * ContextScore + beta * FrequencyScore - gamma * NormalizedEditDist
    Combines sentence contextual probability, word frequency, and phonetic edit distance.
    """
    evaluated = []
    for c in candidates:
        ctx_score = context_scorer.score_candidate(c["word"], sentence_tokens, target_index)
        freq_score = c["frequency_score"]
        # Normalize edit distance penalty to [0.0, 1.0] (capped at distance 4)
        norm_dist = min(1.0, c["phonetic_distance"] / 4.0)
        dist_sim = 1.0 - norm_dist

        # Combined weighted score
        final = (alpha * ctx_score) + (beta * freq_score) + (gamma * dist_sim)
        evaluated.append((c, ctx_score, max(0.0, min(1.0, final))))

    evaluated.sort(key=lambda item: item[2], reverse=True)

    results: List[RankedCandidate] = []
    for rank, (c, ctx_score, final) in enumerate(evaluated, start=1):
        results.append(RankedCandidate(
            word=c["word"],
            edit_distance=c["edit_distance"],
            phonetic_distance=c["phonetic_distance"],
            frequency=c["frequency"],
            frequency_score=c["frequency_score"],
            context_score=ctx_score,
            final_score=round(final, 4),
            rank=rank
        ))
    return results
