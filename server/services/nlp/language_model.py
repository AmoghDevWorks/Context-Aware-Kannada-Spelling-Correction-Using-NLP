"""
Kannada Contextual Language Model.
Implements an Interpolated N-gram (Trigram, Bigram, Unigram) Language Model with
Kneser-Ney / Jelinek-Mercer smoothing to evaluate candidate likelihood within sentence context.
Also provides an abstract ContextScorer base class for pluggable Neural / Transformer models.
"""

import math
from typing import Dict, List, Tuple, Optional
from collections import defaultdict, Counter


class ContextScorer:
    """Abstract interface for contextual scoring of candidates in a sentence."""
    def score_candidate(
        self,
        candidate: str,
        tokens: List[str],
        target_index: int
    ) -> float:
        raise NotImplementedError


class KannadaNGramLM(ContextScorer):
    """
    Interpolated Trigram Language Model tailored for Kannada context evaluation.
    Evaluates how naturally a candidate word fits between its preceding (left)
    and succeeding (right) words.
    """
    def __init__(
        self,
        lambda3: float = 0.5,
        lambda2: float = 0.35,
        lambda1: float = 0.14,
        epsilon: float = 0.01
    ):
        self.unigrams: Counter = Counter()
        self.bigrams: Counter = Counter()
        self.trigrams: Counter = Counter()
        self.bigram_contexts: Counter = Counter()
        self.total_unigrams: int = 0

        # Linear interpolation weights
        self.lambda3 = lambda3
        self.lambda2 = lambda2
        self.lambda1 = lambda1
        self.epsilon = epsilon

        # Special boundary tokens
        self.START_TOKEN = "<BOS>"
        self.END_TOKEN = "<EOS>"

    def train_on_sentences(self, sentences: List[List[str]]):
        """Train n-gram counts from tokenized sentences."""
        for sent in sentences:
            if not sent:
                continue

            padded = [self.START_TOKEN, self.START_TOKEN] + sent + [self.END_TOKEN]

            for word in sent:
                self.unigrams[word] += 1
                self.total_unigrams += 1

            for i in range(len(padded) - 1):
                bg = (padded[i], padded[i + 1])
                self.bigrams[bg] += 1
                self.bigram_contexts[padded[i]] += 1

            for i in range(len(padded) - 2):
                tg = (padded[i], padded[i + 1], padded[i + 2])
                self.trigrams[tg] += 1

    def conditional_prob(self, word: str, w_prev1: str, w_prev2: str) -> float:
        """
        Computes interpolated conditional probability P(word | w_prev2, w_prev1).
        """
        # Trigram component
        tg_count = self.trigrams.get((w_prev2, w_prev1, word), 0)
        bg_prev_count = self.bigrams.get((w_prev2, w_prev1), 0)
        p3 = (tg_count / bg_prev_count) if bg_prev_count > 0 else 0.0

        # Bigram component
        bg_count = self.bigrams.get((w_prev1, word), 0)
        ug_prev_count = self.unigrams.get(w_prev1, 0)
        p2 = (bg_count / ug_prev_count) if ug_prev_count > 0 else 0.0

        # Unigram component
        ug_count = self.unigrams.get(word, 0)
        p1 = (ug_count / self.total_unigrams) if self.total_unigrams > 0 else 0.0

        # Interpolated estimate
        prob = (
            self.lambda3 * p3 +
            self.lambda2 * p2 +
            self.lambda1 * p1 +
            self.epsilon * (1.0 / max(1, len(self.unigrams) + 1))
        )
        return prob

    def score_candidate(
        self,
        candidate: str,
        tokens: List[str],
        target_index: int
    ) -> float:
        """
        Scores how well 'candidate' fits at target_index in the list of tokens.
        Considers both left-to-candidate and candidate-to-right transitions.
        Returns a normalized score in [0.0, 1.0].
        """
        n = len(tokens)
        if n == 0 or target_index < 0 or target_index >= n:
            return 0.5

        # Padded context
        padded = [self.START_TOKEN, self.START_TOKEN] + tokens + [self.END_TOKEN, self.END_TOKEN]
        idx = target_index + 2  # shift due to two BOS tokens

        # 1. Probability of candidate given left context
        w_prev2 = padded[idx - 2]
        w_prev1 = padded[idx - 1]
        p_cand = self.conditional_prob(candidate, w_prev1, w_prev2)

        # 2. Probability of following word given candidate as context
        w_next1 = padded[idx + 1]
        p_next1 = self.conditional_prob(w_next1, candidate, w_prev1)

        # 3. Probability of second following word given candidate
        w_next2 = padded[idx + 2]
        p_next2 = self.conditional_prob(w_next2, w_next1, candidate)

        # Geometric combination in log space
        log_prob = (
            math.log(max(1e-9, p_cand)) * 0.50 +
            math.log(max(1e-9, p_next1)) * 0.35 +
            math.log(max(1e-9, p_next2)) * 0.15
        )

        # Map log-probability from roughly [-15.0, 0.0] into [0.0, 1.0]
        # -15 -> 0.0, 0 -> 1.0
        normalized = max(0.0, min(1.0, (log_prob + 15.0) / 15.0))
        return round(normalized, 4)
