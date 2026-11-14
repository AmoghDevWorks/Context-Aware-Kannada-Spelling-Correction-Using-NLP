"""
Kannada Unicode Normalization and Text Cleaning Module.
Handles Unicode NFC normalization, zero-width characters, punctuation cleanup,
and Kannada character classification.
"""

import unicodedata
import re
from typing import List, Tuple

# Kannada Unicode block: U+0C80 to U+0CFF
KANNADA_RANGE = (0x0C80, 0x0CFF)

# Independent Vowels (ಸ್ವರಗಳು)
KANNADA_VOWELS = {
    '\u0C85', '\u0C86', '\u0C87', '\u0C88', '\u0C89', '\u0C8A', '\u0C8B', '\u0C8C',
    '\u0C8E', '\u0C8F', '\u0C90', '\u0C92', '\u0C93', '\u0C94'
}

# Consonants (ವ್ಯಂಜನಗಳು)
KANNADA_CONSONANTS = {
    '\u0C95', '\u0C96', '\u0C97', '\u0C98', '\u0C99',  # ಕ ಖ ಗ ಘ ಙ
    '\u0C9A', '\u0C9B', '\u0C9C', '\u0C9D', '\u0C9E',  # ಚ ಛ ಜ ಝ ಞ
    '\u0C9F', '\u0CA0', '\u0CA1', '\u0CA2', '\u0CA3',  # ಟ ಠ ಡ ಢ ಣ
    '\u0CA4', '\u0CA5', '\u0CA6', '\u0CA7', '\u0CA8',  # ತ ಥ ದ ಧ ನ
    '\u0CAA', '\u0CAB', '\u0CAC', '\u0CAD', '\u0CAE',  # ಪ ಫ ಬ ಭ ಮ
    '\u0CAF', '\u0CB0', '\u0CB1', '\u0CB2', '\u0CB3',  # ಯ ರ ಱ ಲ ಳ
    '\u0CB5', '\u0CB6', '\u0CB7', '\u0CB8', '\u0CB9',  # ವ ಶ ಷ ಸ ಹ
    '\u0CDE'                                            # ೞ
}

# Dependent Vowel Signs / Matras (ಮಾತ್ರೆಗಳು)
KANNADA_MATRAS = {
    '\u0CBE', '\u0CBF', '\u0CC0', '\u0CC1', '\u0CC2', '\u0CC3', '\u0CC4',
    '\u0CC6', '\u0CC7', '\u0CC8', '\u0CCA', '\u0CCB', '\u0CCC'
}

# Virama / Halanta (ಹಲಂತ)
KANNADA_VIRAMA = '\u0CCD'

# Yogavaahas: Anusvara & Visarga
KANNADA_ANUSVARA = '\u0C82'
KANNADA_VISARGA = '\u0C83'

# Zero-Width Characters
ZWNJ = '\u200C'  # Zero Width Non-Joiner
ZWJ = '\u200D'   # Zero Width Joiner

# Kannada Numerals (೦-೯)
KANNADA_DIGITS = {
    '\u0CE6', '\u0CE7', '\u0CE8', '\u0CE9', '\u0CEA',
    '\u0CEB', '\u0CEC', '\u0CED', '\u0CEE', '\u0CEF'
}


def is_kannada_char(char: str) -> bool:
    """Check if a character falls in the Kannada Unicode block."""
    if not char:
        return False
    code = ord(char[0])
    return KANNADA_RANGE[0] <= code <= KANNADA_RANGE[1]


def contains_kannada(text: str) -> bool:
    """Check if the text contains at least one Kannada character."""
    return any(is_kannada_char(c) for c in text)


def is_kannada_word(word: str) -> bool:
    """Check if the token is predominantly Kannada letters (ignoring punctuation)."""
    clean = re.sub(r'[^\w]', '', word, flags=re.UNICODE)
    if not clean:
        return False
    kannada_count = sum(1 for c in clean if is_kannada_char(c))
    return (kannada_count / len(clean)) >= 0.5


def normalize_kannada(text: str, strip_zwnj: bool = True) -> str:
    """
    Normalizes Kannada text to standard Unicode NFC form.
    Handles zero-width characters, multiple spaces, and visually identical encodings.
    """
    if not text:
        return ""

    # Step 1: Standard Unicode NFC Normalization
    normalized = unicodedata.normalize("NFC", text)

    # Step 2: Handle Zero-width characters
    if strip_zwnj:
        # Strip standalone ZWNJ/ZWJ that are often noise from web scraping or font converters
        normalized = normalized.replace(ZWNJ, "").replace(ZWJ, "")

    # Step 3: Normalize common Indic punctuation / quotes
    normalized = normalized.replace("“", '"').replace("”", '"')
    normalized = normalized.replace("‘", "'").replace("’", "'")
    normalized = normalized.replace("–", "-").replace("—", "-")

    # Step 4: Normalize extra spaces (preserving newline if present)
    lines = normalized.split("\n")
    cleaned_lines = [re.sub(r"[ \t]+", " ", line).strip() for line in lines]
    
    return "\n".join(cleaned_lines)
