"""
BK-Tree Loader and Candidate Search using Grapheme-Level Levenshtein Distance.
Loads pre-built bktree.json directly without rebuilding.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from .preprocessing import get_graphemes


def grapheme_levenshtein(word1: str, word2: str) -> int:
    """
    Computes Levenshtein edit distance at the Unicode extended grapheme cluster level.
    Identical to the distance function used during BK-tree construction in dataCleaning.
    """
    a = get_graphemes(word1)
    b = get_graphemes(word2)

    if len(a) < len(b):
        a, b = b, a

    previous = list(range(len(b) + 1))

    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            insert_cost = current[j - 1] + 1
            delete_cost = previous[j] + 1
            replace_cost = previous[j - 1] + (char_a != char_b)
            current.append(min(insert_cost, delete_cost, replace_cost))
        previous = current

    return previous[-1]


class BKTree:
    """
    Burkhard-Keller Metric Tree loaded from pre-serialized JSON.
    """
    def __init__(self, root_data: Optional[Dict[str, Any]] = None):
        self.root: Optional[Dict[str, Any]] = root_data
        self.is_loaded: bool = root_data is not None

    def load(self, bktree_path: str):
        """
        Loads the pre-constructed BK-tree structure from disk.
        """
        path = Path(bktree_path)
        if not path.exists():
            raise FileNotFoundError(f"BK-tree file not found: {bktree_path}")

        with open(path, "r", encoding="utf-8") as f:
            self.root = json.load(f)

        self.is_loaded = True

    def search(self, word: str, max_distance: int = 2) -> List[Dict[str, Any]]:
        """
        Searches the BK-tree for candidates within max_distance of the target word.
        Uses the triangle inequality to prune non-matching subtrees.
        """
        results: List[Dict[str, Any]] = []
        if self.root is None:
            return results

        stack = [self.root]

        while stack:
            node = stack.pop()
            node_word = node["word"]

            dist = grapheme_levenshtein(word, node_word)

            if dist <= max_distance:
                results.append({
                    "word": node_word,
                    "distance": dist
                })

            lower = dist - max_distance
            upper = dist + max_distance

            children = node.get("children", {})
            for edge_str, child in children.items():
                edge = int(edge_str)
                if lower <= edge <= upper:
                    stack.append(child)

        return results
