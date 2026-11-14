"""
Candidate Generation and Ranking for Kannada Spelling Correction.
Keeps candidate generation and candidate ranking strictly separate for modularity.
"""

from typing import List, Dict, Any
from .bktree import BKTree
from .dictionary import KannadaDictionary


def generate_candidates(
    word: str,
    bktree: BKTree,
    max_distance: int = 2
) -> List[Dict[str, Any]]:
    """
    Searches BK-tree for candidates within edit distance of 1 and 2.
    """
    return bktree.search(word, max_distance=max_distance)


def rank_candidates(
    candidates: List[Dict[str, Any]],
    dictionary: KannadaDictionary,
    top_n: int = 5
) -> List[Dict[str, Any]]:
    """
    Ranks candidate suggestions using:
    1. Lowest edit distance.
    2. Highest word frequency when edit distances are equal.
    
    Returns the top N suggestions with edit distance and frequency.
    """
    # Enrich candidates with corpus frequencies
    enriched: List[Dict[str, Any]] = []
    for cand in candidates:
        word = cand["word"]
        dist = cand["distance"]
        freq = dictionary.get_frequency(word)
        enriched.append({
            "word": word,
            "distance": dist,
            "frequency": freq
        })

    # Sort: distance ascending (lowest first), frequency descending (highest first)
    enriched.sort(key=lambda item: (item["distance"], -item["frequency"]))

    return enriched[:top_n]
