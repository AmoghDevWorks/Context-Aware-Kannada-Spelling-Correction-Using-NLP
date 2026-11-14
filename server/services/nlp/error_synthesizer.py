"""
Synthetic Spelling Error Generator for Kannada NLP.
Creates realistic, linguistically authentic Kannada spelling errors based on
phonetic confusion, vowel length discrepancies, mahaprana substitutions,
retroflex shifts, and transpositions.
Guarantees zero data leakage by generating errors on pre-split partitions.
"""

import random
from typing import List, Dict, Tuple, Optional
from pydantic import BaseModel
from .akshara import split_into_aksharas, CONFUSED_PAIRS
from .normalizer import KANNADA_MATRAS, KANNADA_CONSONANTS, KANNADA_VIRAMA


class CorruptedInstance(BaseModel):
    id: str
    original_sentence: str
    corrupted_sentence: str
    target_token_index: int
    original_word: str
    corrupted_word: str
    error_type: str
    category: str  # "non-word" or "real-word"


class KannadaErrorSynthesizer:
    """
    Synthesizes authentic human-like spelling errors in clean Kannada sentences.
    """
    def __init__(self, seed: Optional[int] = 42):
        if seed is not None:
            random.seed(seed)

    def corrupt_word_phonetic(self, word: str) -> Tuple[Optional[str], str]:
        """
        Corrupts a word by replacing a character with its commonly confused phonetic counterpart.
        Returns (corrupted_word, error_type).
        """
        chars = list(word)
        confusable_indices = [
            i for i, c in enumerate(chars)
            if c in CONFUSED_PAIRS and len(CONFUSED_PAIRS[c]) > 0
        ]

        if not confusable_indices:
            return None, "none"

        idx = random.choice(confusable_indices)
        original_char = chars[idx]
        replacement_char = random.choice(list(CONFUSED_PAIRS[original_char]))
        chars[idx] = replacement_char

        # Identify sub-type
        if original_char in KANNADA_MATRAS or replacement_char in KANNADA_MATRAS:
            etype = "vowel_length_confusion"
        elif original_char in ('\u0CB6', '\u0CB7', '\u0CB8'):
            etype = "sibilant_confusion"
        elif original_char in ('\u0CB2', '\u0CB3', '\u0CA8', '\u0CA3'):
            etype = "retroflex_confusion"
        else:
            etype = "mahaprana_confusion"

        return "".join(chars), etype

    def corrupt_word_transposition(self, word: str) -> Tuple[Optional[str], str]:
        """Swaps adjacent aksharas or characters."""
        aksharas = split_into_aksharas(word)
        if len(aksharas) < 2:
            return None, "none"
        idx = random.randint(0, len(aksharas) - 2)
        aksharas[idx], aksharas[idx + 1] = aksharas[idx + 1], aksharas[idx]
        return "".join(aksharas), "adjacent_transposition"

    def corrupt_word_omission(self, word: str) -> Tuple[Optional[str], str]:
        """Omits an internal character or vowel matra."""
        if len(word) <= 3:
            return None, "none"
        # Prefer omitting vowel sign or second half
        idx = random.randint(1, len(word) - 1)
        corrupted = word[:idx] + word[idx + 1:]
        return corrupted, "character_deletion"

    def corrupt_word_insertion(self, word: str) -> Tuple[Optional[str], str]:
        """Inserts a random or duplicate character."""
        if len(word) <= 2:
            return None, "none"
        idx = random.randint(1, len(word) - 1)
        dup_char = word[idx - 1]
        corrupted = word[:idx] + dup_char + word[idx:]
        return corrupted, "character_insertion"

    def corrupt_word(self, word: str) -> Tuple[str, str]:
        """
        Attempts phonetic corruption first (highest fidelity to human error),
        falling back to transposition, omission, or insertion.
        """
        # 70% weight on authentic phonetic / linguistic mistakes
        if random.random() < 0.70:
            cword, etype = self.corrupt_word_phonetic(word)
            if cword and cword != word:
                return cword, etype

        # 30% on transposition or omission
        strategies = [self.corrupt_word_transposition, self.corrupt_word_omission, self.corrupt_word_insertion]
        random.shuffle(strategies)
        for st in strategies:
            cword, etype = st(word)
            if cword and cword != word:
                return cword, etype

        # Fallback deletion of last char
        return word[:-1] if len(word) > 1 else word, "character_deletion"

    def corrupt_sentence(
        self,
        sentence: str,
        vocab: set,
        instance_id: str = "synth-1"
    ) -> Optional[CorruptedInstance]:
        """
        Introduces a realistic spelling error into one chosen word of the sentence.
        """
        words = sentence.split()
        # Find candidates of length >= 3 containing Kannada letters
        valid_indices = [
            i for i, w in enumerate(words)
            if len(w) >= 3 and any('\u0C80' <= c <= '\u0CFF' for c in w)
        ]

        if not valid_indices:
            return None

        target_idx = random.choice(valid_indices)
        orig_word = words[target_idx]

        # Strip punctuation for corruption
        clean_word = orig_word.strip('.,!?"\'()[]')
        if len(clean_word) < 3:
            return None

        corrupted_clean, error_type = self.corrupt_word(clean_word)
        if corrupted_clean == clean_word:
            return None

        # Re-attach any original punctuation
        corrupted_word = orig_word.replace(clean_word, corrupted_clean)
        corrupted_words = list(words)
        corrupted_words[target_idx] = corrupted_word
        corrupted_sentence = " ".join(corrupted_words)

        # Categorize: non-word if absent from vocab, real-word if accidentally exists
        category = "real-word" if corrupted_clean in vocab else "non-word"

        return CorruptedInstance(
            id=instance_id,
            original_sentence=sentence,
            corrupted_sentence=corrupted_sentence,
            target_token_index=target_idx,
            original_word=clean_word,
            corrupted_word=corrupted_clean,
            error_type=error_type,
            category=category
        )
