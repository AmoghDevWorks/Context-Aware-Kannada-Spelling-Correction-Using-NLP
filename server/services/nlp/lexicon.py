"""
Kannada Lexicon and Candidate Generator using BK-Tree and Inverted Indexing.
Provides sub-millisecond candidate lookup within edit distance thresholds,
word existence verification, and frequency score calculations.
"""

import math
from typing import Dict, List, Tuple, Optional, Set
from .distance import levenshtein_distance, weighted_kannada_distance


class BKTreeNode:
    def __init__(self, word: str):
        self.word: str = word
        self.children: Dict[int, BKTreeNode] = {}


class BKTree:
    """
    Burkhard-Keller metric tree for fast discrete metric space search.
    Guarantees sub-millisecond candidate lookup by exploiting triangle inequality.
    """
    def __init__(self):
        self.root: Optional[BKTreeNode] = None

    def insert(self, word: str):
        if not self.root:
            self.root = BKTreeNode(word)
            return

        current = self.root
        while True:
            dist = levenshtein_distance(word, current.word)
            if dist == 0:
                return  # Word already present
            if dist in current.children:
                current = current.children[dist]
            else:
                current.children[dist] = BKTreeNode(word)
                break

    def search(self, target: str, max_dist: int) -> List[Tuple[str, int]]:
        """
        Searches all words in the tree with distance <= max_dist.
        Returns list of (word, edit_distance).
        """
        if not self.root:
            return []

        results: List[Tuple[str, int]] = []
        candidates_to_visit = [self.root]

        while candidates_to_visit:
            node = candidates_to_visit.pop()
            d = levenshtein_distance(target, node.word)

            if d <= max_dist:
                results.append((node.word, d))

            # Triangle inequality pruning:
            # |d(node, target) - d(node, child)| <= d(child, target) <= d(node, target) + d(node, child)
            # Only children with d - max_dist <= edge_weight <= d + max_dist can possibly be in range
            low = d - max_dist
            high = d + max_dist

            for edge_dist, child in node.children.items():
                if low <= edge_dist <= high:
                    candidates_to_visit.append(child)

        return results


class KannadaLexicon:
    """
    High-performance Kannada lexicon and vocabulary manager.
    Stores word frequencies and provides fast candidate generation.
    """
    def __init__(self):
        self.vocab: Set[str] = set()
        self.frequencies: Dict[str, int] = {}
        self.total_tokens: int = 0
        self.max_frequency: int = 1
        self.bk_tree: BKTree = BKTree()
        # Partition by length for secondary fast filtering
        self.by_length: Dict[int, List[str]] = {}

    def add_word(self, word: str, count: int = 1):
        word = word.strip()
        if not word:
            return

        is_new = word not in self.vocab
        self.vocab.add(word)
        self.frequencies[word] = self.frequencies.get(word, 0) + count
        self.total_tokens += count
        if self.frequencies[word] > self.max_frequency:
            self.max_frequency = self.frequencies[word]

        if is_new:
            self.bk_tree.insert(word)
            l = len(word)
            if l not in self.by_length:
                self.by_length[l] = []
            self.by_length[l].append(word)

    def load_words(self, word_counts: Dict[str, int]):
        """Load vocabulary from a dictionary of word -> frequency."""
        for word, count in word_counts.items():
            self.add_word(word, count)

    def is_known(self, word: str) -> bool:
        """Returns True if the word is in the recognized vocabulary."""
        return word in self.vocab

    def get_frequency(self, word: str) -> int:
        """Returns raw frequency count for the word."""
        return self.frequencies.get(word, 0)

    def get_freq_score(self, word: str) -> float:
        """
        Returns log-normalized frequency score between 0.0 and 1.0.
        Uses Laplace smoothing log(1 + count) / log(1 + max_count).
        """
        count = self.get_frequency(word)
        if count <= 0:
            return 0.0
        return math.log(1 + count) / math.log(1 + self.max_frequency)

    def get_candidates(
        self,
        word: str,
        max_distance: int = 2,
        max_candidates: int = 15,
        use_phonetic_weighting: bool = True
    ) -> List[Dict[str, any]]:
        """
        Generates candidate corrections for a suspected misspelled word.
        Returns candidate details including edit distance, phonetic distance,
        and frequency score.
        """
        # Step 1: BK-tree candidate search
        bk_matches = self.bk_tree.search(word, max_dist=max_distance)

        # Fallback length-bounded scan if BK-tree returns very few
        if len(bk_matches) < 3 and max_distance < 3:
            w_len = len(word)
            for l in range(max(1, w_len - 1), w_len + 2):
                if l in self.by_length:
                    for v in self.by_length[l]:
                        if not any(v == m[0] for m in bk_matches):
                            d = levenshtein_distance(word, v)
                            if d <= max_distance + 1:
                                bk_matches.append((v, d))

        candidates = []
        for cand_word, raw_dist in bk_matches:
            if cand_word == word and raw_dist == 0:
                continue

            # Compute phonetically-weighted distance if enabled
            if use_phonetic_weighting:
                phonetic_dist = weighted_kannada_distance(word, cand_word)
            else:
                phonetic_dist = float(raw_dist)

            freq = self.get_frequency(cand_word)
            freq_score = self.get_freq_score(cand_word)

            candidates.append({
                "word": cand_word,
                "edit_distance": raw_dist,
                "phonetic_distance": phonetic_dist,
                "frequency": freq,
                "frequency_score": round(freq_score, 4),
            })

        # Pre-sort by distance ascending, then frequency descending
        candidates.sort(key=lambda c: (c["phonetic_distance"], -c["frequency"]))
        return candidates[:max_candidates]
