"""
Kannada Akshara (Orthographic Syllable) Tokenizer and Linguistic Analyzer.
Decomposes Kannada words into linguistic syllables (aksharas).
Example: "ಪುಸ್ತಕ" -> ["ಪು", "ಸ್ತ", "ಕ"]
Example: "ಹೋಗುತ್ತೇನೆ" -> ["ಹೋ", "ಗು", "ತ್ತೇ", "ನೆ"]
"""

from typing import List, Dict, Set
from .normalizer import (
    KANNADA_CONSONANTS,
    KANNADA_VOWELS,
    KANNADA_MATRAS,
    KANNADA_VIRAMA,
    KANNADA_ANUSVARA,
    KANNADA_VISARGA,
    is_kannada_char,
)


def split_into_aksharas(word: str) -> List[str]:
    """
    Splits a Kannada word into its constituent aksharas (syllabic units).
    Correctly recognizes consonant conjuncts (vattakshara) connected by virama (್),
    vowel matras, and anusvara/visarga.
    """
    if not word:
        return []

    aksharas = []
    current_akshara = []
    i = 0
    n = len(word)

    while i < n:
        char = word[i]
        
        # If non-Kannada character (e.g. English, punctuation, digit)
        if not is_kannada_char(char):
            if current_akshara:
                aksharas.append("".join(current_akshara))
                current_akshara = []
            aksharas.append(char)
            i += 1
            continue

        # Case 1: Independent vowel (ಅ, ಆ, ಇ, etc.)
        if char in KANNADA_VOWELS:
            if current_akshara:
                aksharas.append("".join(current_akshara))
                current_akshara = []
            current_akshara.append(char)
            i += 1
            # Check for following anusvara or visarga
            while i < n and word[i] in (KANNADA_ANUSVARA, KANNADA_VISARGA):
                current_akshara.append(word[i])
                i += 1
            aksharas.append("".join(current_akshara))
            current_akshara = []
            continue

        # Case 2: Consonant (ವ್ಯಂಜನ)
        if char in KANNADA_CONSONANTS:
            # If we already had an akshara and the previous char wasn't virama, flush it
            if current_akshara and not (len(current_akshara) >= 1 and current_akshara[-1] == KANNADA_VIRAMA):
                aksharas.append("".join(current_akshara))
                current_akshara = []

            current_akshara.append(char)
            i += 1

            # Look ahead for conjuncts (Virama + Consonant)
            while i + 1 < n and word[i] == KANNADA_VIRAMA and word[i + 1] in KANNADA_CONSONANTS:
                current_akshara.append(word[i])      # virama
                current_akshara.append(word[i + 1])  # subscript consonant
                i += 2

            # Check for terminal virama (halanta at end of word or segment)
            if i < n and word[i] == KANNADA_VIRAMA:
                current_akshara.append(word[i])
                i += 1

            # Check for vowel matra
            if i < n and word[i] in KANNADA_MATRAS:
                current_akshara.append(word[i])
                i += 1

            # Check for anusvara or visarga
            while i < n and word[i] in (KANNADA_ANUSVARA, KANNADA_VISARGA):
                current_akshara.append(word[i])
                i += 1

            aksharas.append("".join(current_akshara))
            current_akshara = []
            continue

        # Dependent sign or modifier attached unexpectedly
        current_akshara.append(char)
        i += 1

    if current_akshara:
        aksharas.append("".join(current_akshara))

    return aksharas


# Linguistic mapping for commonly confused Kannada phonetic pairs
CONFUSED_PAIRS: Dict[str, Set[str]] = {
    # Short vs Long Vowels (ಹ್ರಸ್ವ - ದೀರ್ಘ)
    '\u0CBF': {'\u0CC0'},          # ಿ <-> ೀ
    '\u0CC0': {'\u0CBF'},
    '\u0CC1': {'\u0CC2'},          # ು <-> ೂ
    '\u0CC2': {'\u0CC1'},
    '\u0CC6': {'\u0CC7'},          # ೆ <-> ೇ
    '\u0CC7': {'\u0CC6'},
    '\u0CCA': {'\u0CCB'},          # ೊ <-> ೋ
    '\u0CCB': {'\u0CCA'},
    '\u0C87': {'\u0C88'},          # ಇ <-> ಈ
    '\u0C88': {'\u0C87'},
    '\u0C89': {'\u0C8A'},          # ಉ <-> ಊ
    '\u0C8A': {'\u0C89'},
    '\u0C8E': {'\u0C8F'},          # ಎ <-> ಏ
    '\u0C8F': {'\u0C8E'},
    '\u0C92': {'\u0C93'},          # ಒ <-> ಓ
    '\u0C93': {'\u0C92'},

    # Alpaprana vs Mahaprana (ಅಲ್ಪಪ್ರಾಣ - ಮಹಾಪ್ರಾಣ)
    '\u0C95': {'\u0C96'},          # ಕ <-> ಖ
    '\u0C96': {'\u0C95'},
    '\u0C97': {'\u0C98'},          # ಗ <-> ಘ
    '\u0C98': {'\u0C97'},
    '\u0C9A': {'\u0C9B'},          # ಚ <-> ಛ
    '\u0C9B': {'\u0C9A'},
    '\u0C9C': {'\u0C9D'},          # ಜ <-> ಝ
    '\u0C9D': {'\u0C9C'},
    '\u0C9F': {'\u0CA0'},          # ಟ <-> ಠ
    '\u0CA0': {'\u0C9F'},
    '\u0CA1': {'\u0CA2'},          # ಡ <-> ಢ
    '\u0CA2': {'\u0CA1'},
    '\u0CA4': {'\u0CA5'},          # ತ <-> ಥ
    '\u0CA5': {'\u0CA4'},
    '\u0CA6': {'\u0CA7'},          # ದ <-> ಧ
    '\u0CA7': {'\u0CA6'},
    '\u0CAA': {'\u0CAB'},          # ಪ <-> ಫ
    '\u0CAB': {'\u0CAA'},
    '\u0CAC': {'\u0CAD'},          # ಬ <-> ಭ
    '\u0CAD': {'\u0CAC'},

    # Sibilants (ಶ, ಷ, ಸ)
    '\u0CB6': {'\u0CB7', '\u0CB8'}, # ಶ <-> ಷ, ಸ
    '\u0CB7': {'\u0CB6', '\u0CB8'}, # ಷ <-> ಶ, ಸ
    '\u0CB8': {'\u0CB6', '\u0CB7'}, # ಸ <-> ಶ, ಷ

    # Retroflex vs Dental (ಲ <-> ಳ, ನ <-> ಣ, ರ <-> ಱ)
    '\u0CB2': {'\u0CB3'},          # ಲ <-> ಳ
    '\u0CB3': {'\u0CB2'},
    '\u0CA8': {'\u0CA3'},          # ನ <-> ಣ
    '\u0CA3': {'\u0CA8'},
    '\u0CB0': {'\u0CB1'},          # ರ <-> ಱ
    '\u0CB1': {'\u0CB0'},
}


def are_phonetically_confused(char1: str, char2: str) -> bool:
    """Check if two Kannada characters are known to be commonly confused in spelling."""
    if char1 == char2:
        return True
    return char2 in CONFUSED_PAIRS.get(char1, set())
