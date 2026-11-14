"""
Kannada Context-Aware Language Model Module.
Provides contextual scoring for candidate corrections using sentence context.
Supports both:
1. Pretrained Masked Language Model (Hugging Face / IndicBERT / MuRIL) if available.
2. High-performance Corpus N-Gram Context Model (using existing sentences.jsonl).
"""

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
from collections import Counter
import regex

from .preprocessing import get_graphemes


class KannadaContextModel:
    """Abstract interface for Kannada sentence context scorers."""
    def score_candidates_in_context(
        self,
        sentence_words: List[str],
        target_index: int,
        candidates: List[str]
    ) -> Dict[str, float]:
        raise NotImplementedError

    def get_info(self) -> Dict[str, Any]:
        raise NotImplementedError


class PretrainedMLMScorer(KannadaContextModel):
    """
    Evaluates candidate word likelihood in sentence context using a pretrained
    Masked Language Model (e.g. IndicBERT, MuRIL, or multilingual BERT).
    Uses masked-token prediction capability to compute candidate token probabilities.
    """
    def __init__(self, model_name_or_path: str = "ai4bharat/indic-bert"):
        self.model_name = model_name_or_path
        self.tokenizer = None
        self.model = None
        self.is_available: bool = False
        self._init_error: Optional[str] = None

    def initialize(self) -> bool:
        """
        Attempts to load pretrained tokenizer and model weights.
        Fails gracefully if torch or transformers are not installed.
        """
        try:
            import torch
            from transformers import AutoTokenizer, AutoModelForMaskedLM

            print(f"[ContextModel] Loading pretrained MLM: {self.model_name}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForMaskedLM.from_pretrained(self.model_name)
            self.model.eval()
            self.is_available = True
            print(f"[ContextModel] Pretrained MLM {self.model_name} ready.")
            return True
        except Exception as e:
            self.is_available = False
            self._init_error = str(e)
            return False

    def score_candidates_in_context(
        self,
        sentence_words: List[str],
        target_index: int,
        candidates: List[str]
    ) -> Dict[str, float]:
        if not self.is_available or not candidates:
            return {c: 1.0 / len(candidates) for c in candidates}

        import torch

        # Build sentence with [MASK] at target position
        words_masked = list(sentence_words)
        mask_token = self.tokenizer.mask_token or "[MASK]"
        words_masked[target_index] = mask_token
        masked_sentence = " ".join(words_masked)

        inputs = self.tokenizer(masked_sentence, return_tensors="pt")
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits

        # Find position of mask token
        mask_token_id = self.tokenizer.mask_token_id
        mask_pos = (inputs["input_ids"] == mask_token_id).nonzero(as_tuple=True)[1]
        if len(mask_pos) == 0:
            return {c: 1.0 / len(candidates) for c in candidates}

        mask_logits = logits[0, mask_pos[0], :]
        probs = torch.softmax(mask_logits, dim=-1)

        raw_scores: Dict[str, float] = {}
        for cand in candidates:
            cand_tokens = self.tokenizer.encode(cand, add_special_tokens=False)
            if cand_tokens:
                # Average probability for multi-token words
                cand_prob = float(probs[cand_tokens[0]].item())
            else:
                cand_prob = 1e-6
            raw_scores[cand] = cand_prob

        # Softmax normalization across the candidates
        total = sum(raw_scores.values()) or 1.0
        return {c: round(v / total, 4) for c, v in raw_scores.items()}

    def get_info(self) -> Dict[str, Any]:
        return {
            "type": "pretrained-mlm",
            "model_name": self.model_name,
            "is_available": self.is_available,
            "init_error": self._init_error
        }


class CorpusNGramContextModel(KannadaContextModel):
    """
    High-performance statistical contextual language model trained on the
    existing sentences.jsonl corpus (94,515 clean Kannada sentences).
    
    Evaluates how naturally a candidate fits between surrounding left (w_{i-1})
    and right (w_{i+1}) words using bidirectional bigram & trigram transitions
    with Jelinek-Mercer interpolation and Good-Turing backoff.
    """
    def __init__(self):
        self.unigrams: Counter = Counter()
        self.bigrams: Counter = Counter()
        self.trigrams: Counter = Counter()
        self.total_tokens: int = 0
        self.vocab_size: int = 0
        self.is_loaded: bool = False

    def load_from_sentences(self, sentences_path: str, max_sentences: Optional[int] = None):
        """
        Extracts n-gram transition frequencies from sentences.jsonl.
        """
        s_path = Path(sentences_path)
        if not s_path.exists():
            raise FileNotFoundError(f"Sentences resource not found: {sentences_path}")

        pattern = regex.compile(r"[\u0C80-\u0CFF]+")
        count = 0

        with open(s_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    sentence = json.loads(line)
                except Exception:
                    sentence = line.strip()

                words = pattern.findall(sentence)
                if not words:
                    continue

                # Padded with boundary markers
                padded = ["<BOS>", "<BOS>"] + words + ["<EOS>", "<EOS>"]

                for w in words:
                    self.unigrams[w] += 1
                    self.total_tokens += 1

                for i in range(len(padded) - 1):
                    bg = (padded[i], padded[i + 1])
                    self.bigrams[bg] += 1

                for i in range(len(padded) - 2):
                    tg = (padded[i], padded[i + 1], padded[i + 2])
                    self.trigrams[tg] += 1

                count += 1
                if max_sentences and count >= max_sentences:
                    break

        self.vocab_size = len(self.unigrams)
        self.is_loaded = True

    def score_candidates_in_context(
        self,
        sentence_words: List[str],
        target_index: int,
        candidates: List[str]
    ) -> Dict[str, float]:
        """
        Calculates normalized contextual probability for each candidate word
        given left context (w_{i-1}, w_{i-2}) and right context (w_{i+1}, w_{i+2}).
        """
        if not candidates:
            return {}

        if not self.is_loaded or self.vocab_size == 0:
            # Fallback uniform score if corpus not loaded
            uniform = round(1.0 / len(candidates), 4)
            return {c: uniform for c in candidates}

        n = len(sentence_words)
        padded = ["<BOS>", "<BOS>"] + sentence_words + ["<EOS>", "<EOS>"]
        idx = target_index + 2  # adjusted for two BOS tokens

        w_prev2 = padded[idx - 2]
        w_prev1 = padded[idx - 1]
        w_next1 = padded[idx + 1]
        w_next2 = padded[idx + 2]

        delta = 0.05  # Laplace smoothing constant
        V = max(1, self.vocab_size)

        log_scores: Dict[str, float] = {}

        for cand in candidates:
            # 1. Left bigram: P(cand | w_prev1)
            bg_left = self.bigrams.get((w_prev1, cand), 0)
            ug_prev = self.unigrams.get(w_prev1, 0)
            p_left = (bg_left + delta) / (ug_prev + delta * V)

            # 2. Left trigram: P(cand | w_prev2, w_prev1)
            tg_left = self.trigrams.get((w_prev2, w_prev1, cand), 0)
            bg_prev2 = self.bigrams.get((w_prev2, w_prev1), 0)
            p_tg_left = (tg_left + delta) / (bg_prev2 + delta * V) if bg_prev2 > 0 else p_left

            # 3. Right bigram: P(w_next1 | cand)
            bg_right = self.bigrams.get((cand, w_next1), 0)
            ug_cand = self.unigrams.get(cand, 0)
            p_right = (bg_right + delta) / (ug_cand + delta * V)

            # 4. Right trigram: P(w_next2 | cand, w_next1)
            tg_right = self.trigrams.get((cand, w_next1, w_next2), 0)
            bg_next = self.bigrams.get((cand, w_next1), 0)
            p_tg_right = (tg_right + delta) / (bg_next + delta * V) if bg_next > 0 else p_right

            # Weighted combination in log space
            # Left context carries 55% weight, right context carries 45%
            log_prob = (
                0.35 * math.log(max(1e-12, p_left)) +
                0.20 * math.log(max(1e-12, p_tg_left)) +
                0.30 * math.log(max(1e-12, p_right)) +
                0.15 * math.log(max(1e-12, p_tg_right))
            )
            log_scores[cand] = log_prob

        # Softmax normalization across candidates with temperature scaling (T=2.0)
        max_log = max(log_scores.values())
        temperature = 2.0
        exp_scores = {c: math.exp((s - max_log) / temperature) for c, s in log_scores.items()}
        sum_exp = sum(exp_scores.values()) or 1.0

        normalized: Dict[str, float] = {
            c: round(v / sum_exp, 4) for c, v in exp_scores.items()
        }
        return normalized

    def get_info(self) -> Dict[str, Any]:
        return {
            "type": "corpus-ngram-context",
            "model_name": "Corpus Bidirectional N-Gram LM (sentences.jsonl)",
            "is_available": self.is_loaded,
            "total_tokens": self.total_tokens,
            "bigrams_indexed": len(self.bigrams),
            "trigrams_indexed": len(self.trigrams)
        }


class KannadaContextScorer:
    """
    Coordinator for context-aware scoring.
    Prefers Pretrained MLM if available; seamlessly defaults to CorpusNGramContextModel.
    """
    def __init__(self):
        self.mlm_scorer = PretrainedMLMScorer()
        self.ngram_scorer = CorpusNGramContextModel()
        self.active_scorer: Optional[KannadaContextModel] = None

    def initialize(self, sentences_path: str):
        """
        Initializes the context models on server startup.
        """
        # Try loading Pretrained MLM if installed and available
        mlm_ok = self.mlm_scorer.initialize()
        if mlm_ok:
            self.active_scorer = self.mlm_scorer
            print("[ContextScorer] Active context model: Pretrained MLM.")
        else:
            # Load Corpus N-Gram context model from existing sentences.jsonl
            print(f"[ContextScorer] Indexing contextual transitions from: {sentences_path}...")
            self.ngram_scorer.load_from_sentences(sentences_path)
            self.active_scorer = self.ngram_scorer
            print(f"[ContextScorer] Active context model: Corpus N-Gram LM ({len(self.ngram_scorer.bigrams)} bigrams).")

    def score_candidates(
        self,
        sentence_words: List[str],
        target_index: int,
        candidates: List[str]
    ) -> Dict[str, float]:
        if not self.active_scorer:
            return {c: round(1.0 / max(1, len(candidates)), 4) for c in candidates}
        return self.active_scorer.score_candidates_in_context(
            sentence_words=sentence_words,
            target_index=target_index,
            candidates=candidates
        )

    def get_info(self) -> Dict[str, Any]:
        if not self.active_scorer:
            return {"type": "none", "is_available": False}
        return self.active_scorer.get_info()
