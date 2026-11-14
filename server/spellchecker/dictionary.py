"""
Kannada Dictionary and Frequency Lookup.
Loads and caches vocabulary.json and word_frequencies.json into memory.
"""

import json
from pathlib import Path
from typing import Dict, Set, Optional


class KannadaDictionary:
    """
    In-memory vocabulary lookup and word frequency manager.
    """
    def __init__(self):
        self.vocabulary: Set[str] = set()
        self.word_frequencies: Dict[str, int] = {}
        self.is_loaded: bool = False

    def load(self, vocab_path: str, freqs_path: str):
        """
        Loads vocabulary and frequency JSON files into memory.
        """
        v_path = Path(vocab_path)
        f_path = Path(freqs_path)

        if not v_path.exists():
            raise FileNotFoundError(f"Vocabulary file not found: {vocab_path}")
        if not f_path.exists():
            raise FileNotFoundError(f"Word frequencies file not found: {freqs_path}")

        with open(v_path, "r", encoding="utf-8") as f:
            vocab_list = json.load(f)
            self.vocabulary = set(vocab_list)

        with open(f_path, "r", encoding="utf-8") as f:
            self.word_frequencies = json.load(f)

        self.is_loaded = True

    def is_known(self, word: str) -> bool:
        """
        Returns True if the word is in the vocabulary, False otherwise.
        """
        return word in self.vocabulary

    def get_frequency(self, word: str) -> int:
        """
        Returns the corpus frequency for a given word (0 if unknown).
        """
        return self.word_frequencies.get(word, 0)

    def __len__(self) -> int:
        return len(self.vocabulary)
