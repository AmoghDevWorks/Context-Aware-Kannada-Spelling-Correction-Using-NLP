"""
Candidate Ranking Engine for Kannada Spelling Correction.
Combines:
1. Grapheme Edit Distance Score
2. Corpus Word Frequency Score
3. Contextual Language-Model Score
"""

import math
from typing import List, Dict, Any, Optional
from .dictionary import KannadaDictionary
from .context_model import KannadaContextScorer

# Default research weights balancing context, distance, and frequency
DEFAULT_WEIGHTS = {
    "context": 0.50,
    "distance": 0.30,
    "frequency": 0.20
}


def normalize_distance_score(distance: int, max_dist: int = 2) -> float:
    """
    Normalizes edit distance into [0.0, 1.0] where distance 1 receives a higher score than distance 2.
    Formula: max(0.0, 1.0 - (distance - 1) / max_dist)
    - Distance 1 -> 1.0
    - Distance 2 -> 0.5
    - Distance 3+ -> 0.0
    """
    if distance <= 0:
        return 1.0
    score = 1.0 - ((distance - 1) / max(1, max_dist))
    return max(0.0, min(1.0, round(score, 4)))


def normalize_frequency_score(frequency: int, max_frequency: int) -> float:
    """
    Log-Laplace normalized frequency score in [0.0, 1.0].
    Formula: log(1 + freq) / log(1 + max_freq)
    Prevents extremely frequent words from dominating candidates orders of magnitude smaller.
    """
    if frequency <= 0 or max_frequency <= 0:
        return 0.0
    score = math.log(1 + frequency) / math.log(1 + max(1, max_frequency))
    return max(0.0, min(1.0, round(score, 4)))


def rank_candidates_contextual(
    candidates: List[Dict[str, Any]],
    sentence_words: List[str],
    target_index: int,
    context_scorer: KannadaContextScorer,
    dictionary: KannadaDictionary,
    weights: Optional[Dict[str, float]] = None,
    top_n: int = 5
) -> List[Dict[str, Any]]:
    """
    Ranks candidate corrections using Combined Hybrid Scoring:
    FinalScore = (w_context * ContextScore) + (w_dist * DistanceScore) + (w_freq * FreqScore)
    """
    if not candidates:
        return []

    w = weights if weights else DEFAULT_WEIGHTS
    w_context = float(w.get("context", 0.50))
    w_distance = float(w.get("distance", 0.30))
    w_frequency = float(w.get("frequency", 0.20))

    # Normalize weights so they sum to 1.0
    w_sum = (w_context + w_distance + w_frequency) or 1.0
    w_context /= w_sum
    w_distance /= w_sum
    w_frequency /= w_sum

    # Maximum frequency in corpus for normalization (sample top ceiling)
    max_freq = 50000

    cand_words = [c["word"] for c in candidates]

    # Calculate contextual scores for all candidates in parallel for this sentence slot
    context_scores = context_scorer.score_candidates(
        sentence_words=sentence_words,
        target_index=target_index,
        candidates=cand_words
    )

    ranked: List[Dict[str, Any]] = []

    for c in candidates:
        word = c["word"]
        dist = c["distance"]
        freq = dictionary.get_frequency(word)

        # 1. Distance score [0.0, 1.0]
        s_dist = normalize_distance_score(dist, max_dist=2)

        # 2. Frequency score [0.0, 1.0]
        s_freq = normalize_frequency_score(freq, max_freq)

        # 3. Contextual LM score [0.0, 1.0]
        s_context = float(context_scores.get(word, 0.0))

        # 4. Combined weighted final score
        combined = (w_context * s_context) + (w_distance * s_dist) + (w_frequency * s_freq)
        combined_score = max(0.0, min(1.0, round(combined, 4)))

        ranked.append({
            "word": word,
            "distance": dist,
            "frequency": freq,
            "context_score": s_context,
            "combined_score": combined_score,
            "distance_score": s_dist,
            "frequency_score": s_freq
        })

    # Sort candidates by combined_score descending
    ranked.sort(key=lambda item: item["combined_score"], reverse=True)

    return ranked[:top_n]


def rank_candidates_baseline(
    candidates: List[Dict[str, Any]],
    dictionary: KannadaDictionary,
    top_n: int = 5
) -> List[Dict[str, Any]]:
    """
    Baseline ranking: uses edit distance and corpus frequency only (no context).
    1. Lowest edit distance.
    2. Highest frequency when distance is equal.
    """
    enriched: List[Dict[str, Any]] = []
    max_freq = 50000

    for c in candidates:
        word = c["word"]
        dist = c["distance"]
        freq = dictionary.get_frequency(word)
        s_dist = normalize_distance_score(dist, max_dist=2)
        s_freq = normalize_frequency_score(freq, max_freq)
        
        # 60% distance + 40% frequency
        score = (0.60 * s_dist) + (0.40 * s_freq)

        enriched.append({
            "word": word,
            "distance": dist,
            "frequency": freq,
            "context_score": 0.0,
            "combined_score": round(score, 4)
        })

    enriched.sort(key=lambda item: (item["distance"], -item["frequency"]))
    return enriched[:top_n]
