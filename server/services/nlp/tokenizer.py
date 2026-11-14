"""
Kannada Sentence and Word Tokenizer with Character Offsets.
Preserves original spans and non-alphabetic delimiters to allow exact sentence reconstruction.
"""

import re
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from .normalizer import normalize_kannada, is_kannada_word, is_kannada_char


class TokenSpan(BaseModel):
    index: int
    text: str              # raw token including attached punctuation
    clean_text: str        # cleaned word without leading/trailing punctuation
    prefix_punct: str      # leading punctuation (e.g. quotes, brackets)
    suffix_punct: str      # trailing punctuation (e.g. comma, period, question mark)
    start: int             # start char offset in original text
    end: int               # end char offset in original text
    is_kannada: bool       # whether the token is Kannada text
    is_error: bool = False
    replacement: Optional[str] = None


class SentenceTokens(BaseModel):
    sentence_id: int
    original_text: str
    tokens: List[TokenSpan]


def tokenize_sentences(text: str) -> List[str]:
    """
    Splits text into sentences using standard punctuation, Kannada danda, and newlines.
    """
    if not text:
        return []
    
    # Split on sentence boundaries: . ! ? । ॥ or newline
    pattern = r'(?<=[.!?।॥\n])\s+'
    raw_sentences = re.split(pattern, text)
    sentences = [s.strip() for s in raw_sentences if s.strip()]
    return sentences if sentences else [text.strip()]


def tokenize_words_with_spans(sentence: str) -> List[TokenSpan]:
    """
    Tokenizes a sentence into words while preserving exact character offsets
    and separating trailing/leading punctuation.
    """
    if not sentence:
        return []

    tokens: List[TokenSpan] = []
    # Regex to find words and their surrounding spans
    # Matches non-whitespace chunks
    pattern = re.compile(r'\S+')

    token_idx = 0
    for match in pattern.finditer(sentence):
        raw_word = match.group(0)
        start = match.start()
        end = match.end()

        # Separate leading punctuation (e.g., ", ', (, [, {)
        lead_match = re.match(r'^[^\w\u0C80-\u0CFF]+', raw_word)
        prefix_punct = lead_match.group(0) if lead_match else ""

        # Separate trailing punctuation (e.g., ., ,, !, ?, ), ], })
        trail_match = re.search(r'[^\w\u0C80-\u0CFF]+$', raw_word)
        suffix_punct = trail_match.group(0) if trail_match else ""

        # Clean core word
        clean_text = raw_word
        if prefix_punct:
            clean_text = clean_text[len(prefix_punct):]
        if suffix_punct:
            clean_text = clean_text[:-len(suffix_punct)]

        is_kannada = is_kannada_word(clean_text) if clean_text else False

        token = TokenSpan(
            index=token_idx,
            text=raw_word,
            clean_text=clean_text,
            prefix_punct=prefix_punct,
            suffix_punct=suffix_punct,
            start=start,
            end=end,
            is_kannada=is_kannada,
            is_error=False,
            replacement=None,
        )
        tokens.append(token)
        token_idx += 1

    return tokens


def reconstruct_sentence(tokens: List[TokenSpan], original_sentence: str) -> str:
    """
    Reconstructs the sentence by replacing error tokens with their chosen replacements,
    retaining original spacing and punctuation.
    """
    if not tokens:
        return original_sentence

    # Sort tokens by start descending to replace from end to beginning without altering earlier offsets
    sorted_tokens = sorted(tokens, key=lambda t: t.start, reverse=True)
    chars = list(original_sentence)

    for tok in sorted_tokens:
        if tok.replacement is not None and tok.replacement != tok.clean_text:
            # Reconstruct the token with its prefix and suffix punctuation
            new_token_text = f"{tok.prefix_punct}{tok.replacement}{tok.suffix_punct}"
            chars[tok.start:tok.end] = list(new_token_text)

    return "".join(chars)
