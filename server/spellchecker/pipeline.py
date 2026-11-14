"""
Spelling Correction Pipeline for Kannada NLP.
Coordinates preprocessing, dictionary verification, BK-tree candidate retrieval,
contextual language-model evaluation, and hybrid candidate ranking.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
from .preprocessing import normalize_text, tokenize_kannada_words
from .dictionary import KannadaDictionary
from .bktree import BKTree
from .correction import generate_candidates
from .context_model import KannadaContextScorer
from .ranking import rank_candidates_contextual, rank_candidates_baseline, DEFAULT_WEIGHTS


class SpellingCorrectionPipeline:
    """
    Main Kannada Spelling Correction Pipeline coordinator.
    Supports both traditional baseline ranking and context-aware candidate ranking.
    """
    def __init__(self):
        self.dictionary: KannadaDictionary = KannadaDictionary()
        self.bktree: BKTree = BKTree()
        self.context_scorer: KannadaContextScorer = KannadaContextScorer()
        self.is_ready: bool = False

    def load_resources(self, resources_dir: str):
        """
        Loads vocabulary, word frequencies, BK-tree, and initializes the context model.
        Executed once during server startup.
        """
        r_dir = Path(resources_dir)
        vocab_path = r_dir / "vocabulary.json"
        freqs_path = r_dir / "word_frequencies.json"
        bktree_path = r_dir / "bktree.json"
        sentences_path = r_dir / "sentences.jsonl"

        # 1. Load dictionary and corpus frequencies
        self.dictionary.load(str(vocab_path), str(freqs_path))

        # 2. Load serialized BK-tree
        self.bktree.load(str(bktree_path))

        # 3. Initialize contextual language model (loads from sentences.jsonl)
        if sentences_path.exists():
            self.context_scorer.initialize(str(sentences_path))

        self.is_ready = True

    def process(
        self,
        text: str,
        top_n: int = 5,
        use_context: bool = True,
        weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Processes Kannada text, flags potential spelling errors, and generates ranked candidates.
        Allows toggling between context-aware ranking and frequency-based baseline.
        """
        if not self.is_ready:
            raise RuntimeError("Pipeline resources have not been loaded yet.")

        # Step A: Preprocessing (Unicode NFC Normalization)
        normalized = normalize_text(text)

        # Step B: Tokenization (preserving original positions and punctuation)
        tokens = tokenize_kannada_words(normalized)
        sentence_words = [t["word"] for t in tokens]

        errors: List[Dict[str, Any]] = []

        for token in tokens:
            word = token["word"]
            token_idx = token["index"]

            # Step C: Dictionary Lookup
            if self.dictionary.is_known(word):
                # Word is recognized in vocabulary; keep unchanged
                continue

            # Word is absent from vocabulary -> Flag as potential spelling error
            # Step D: BK-tree Candidate Generation (distances 1 and 2)
            raw_candidates = generate_candidates(word, self.bktree, max_distance=2)

            # Exclude identical matches
            filtered_cands = [c for c in raw_candidates if c["word"] != word]

            # Step E: Candidate Ranking (Context-Aware or Baseline)
            if use_context and self.context_scorer.active_scorer:
                ranked = rank_candidates_contextual(
                    candidates=filtered_cands,
                    sentence_words=sentence_words,
                    target_index=token_idx,
                    context_scorer=self.context_scorer,
                    dictionary=self.dictionary,
                    weights=weights,
                    top_n=top_n
                )
                method = "context-aware"
            else:
                ranked = rank_candidates_baseline(
                    candidates=filtered_cands,
                    dictionary=self.dictionary,
                    top_n=top_n
                )
                method = "frequency-baseline"

            errors.append({
                "word": word,
                "position": {
                    "start": token["start"],
                    "end": token["end"],
                    "index": token_idx
                },
                "suggestions": ranked
            })

        return {
            "original_text": normalized,
            "potential_errors_count": len(errors),
            "ranking_method": "context-aware" if (use_context and self.context_scorer.active_scorer) else "frequency-baseline",
            "context_model": self.context_scorer.get_info() if use_context else {"type": "none"},
            "errors": errors
        }


# Global singleton instance
pipeline = SpellingCorrectionPipeline()
