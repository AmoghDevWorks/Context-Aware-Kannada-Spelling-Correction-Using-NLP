"""
Text Preprocessing for Kannada NLP Spelling Correction.
Handles Unicode NFC normalization, grapheme-cluster-aware operations,
and tokenization with character span tracking.
"""

import unicodedata
from typing import List, Dict, Any
import regex


def normalize_text(text: str) -> str:
    """
    Applies Unicode NFC normalization to ensure canonical decomposition
    and composition of Kannada characters.
    """
    if not text:
        return ""
    return unicodedata.normalize("NFC", text)


def get_graphemes(word: str) -> List[str]:
    """
    Extracts extended grapheme clusters from a word usin+g Unicode regex.
    """
    if not word:
        return []
    return regex.findall(r"\X", word)


def tokenize_kannada_words(text: str) -> List[Dict[str, Any]]:
    """
    Tokenizes normalized Kannada text into Kannada words while preserving
    exact start/end character offsets and token indices.
    
    Handles punctuation and repeated words accurately.
    """
    if not text:
        return []

    tokens: List[Dict[str, Any]] = []
    # Pattern to match sequences of Kannada script characters
    pattern = regex.compile(r"[\u0C80-\u0CFF]+")

    for idx, match in enumerate(pattern.finditer(text)):
        word = match.group(0)
        tokens.append({
            "word": word,
            "start": match.start(),
            "end": match.end(),
            "index": idx
        })

    return tokens
