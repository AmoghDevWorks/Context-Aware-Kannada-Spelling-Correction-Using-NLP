"""
Kannada Spell Checking and Correction Core Service.
Coordinates Normalization, Tokenization, Lexicon Lookup, Contextual Language Modeling,
Candidate Ranking across all 4 experimental models, and Comparative Evaluation.
"""

import os
import json
from typing import Dict, List, Any, Optional
from pydantic import BaseModel

from .nlp.normalizer import normalize_kannada
from .nlp.tokenizer import (
    tokenize_sentences,
    tokenize_words_with_spans,
    reconstruct_sentence,
    TokenSpan
)
from .nlp.lexicon import KannadaLexicon
from .nlp.language_model import KannadaNGramLM
from .nlp.rankers import (
    rank_model_1_baseline,
    rank_model_2_frequency,
    rank_model_3_contextual,
    rank_model_4_combined,
    RankedCandidate
)
from .nlp.evaluator import evaluate_model_pipeline, ModelEvalResult
from .nlp.error_synthesizer import KannadaErrorSynthesizer

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


class CheckRequest(BaseModel):
    text: str
    model_type: str = "combined"  # "baseline", "frequency", "contextual", "combined"
    alpha: float = 0.50          # Context weight
    beta: float = 0.25           # Frequency weight
    gamma: float = 0.25          # Distance penalty weight
    max_candidates: int = 10


class SpellService:
    def __init__(self):
        self.lexicon = KannadaLexicon()
        self.lm = KannadaNGramLM()
        self.synthesizer = KannadaErrorSynthesizer()
        self.is_initialized = False

    def initialize(self):
        """Loads vocabulary and trains language model on Kannada corpus."""
        if self.is_initialized:
            return

        # 1. Load Vocabulary
        vocab_path = os.path.join(DATA_DIR, "kannada_vocab.json")
        if os.path.exists(vocab_path):
            with open(vocab_path, "r", encoding="utf-8") as f:
                vocab_counts = json.load(f)
                self.lexicon.load_words(vocab_counts)

        # 2. Train Contextual Language Model
        corpus_path = os.path.join(DATA_DIR, "kannada_corpus.txt")
        if os.path.exists(corpus_path):
            with open(corpus_path, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f if line.strip()]

            tokenized_corpus = []
            for line in lines:
                toks = [
                    t.clean_text for t in tokenize_words_with_spans(normalize_kannada(line))
                    if t.is_kannada and t.clean_text
                ]
                if toks:
                    tokenized_corpus.append(toks)

            self.lm.train_on_sentences(tokenized_corpus)

        self.is_initialized = True

    def check_sentence(
        self,
        sentence: str,
        model_type: str = "combined",
        alpha: float = 0.50,
        beta: float = 0.25,
        gamma: float = 0.25,
        max_candidates: int = 10
    ) -> Dict[str, Any]:
        """
        Processes a single sentence, detects errors, generates candidates,
        and ranks them according to the selected model.
        """
        self.initialize()
        normalized_sent = normalize_kannada(sentence)
        tokens: List[TokenSpan] = tokenize_words_with_spans(normalized_sent)

        # Extract clean words for context model
        clean_word_list = [t.clean_text for t in tokens]

        token_results = []
        error_count = 0

        for idx, tok in enumerate(tokens):
            if not tok.is_kannada or not tok.clean_text:
                # Non-Kannada token (digits, English, pure punctuation)
                token_results.append({
                    **tok.model_dump(),
                    "candidates": [],
                    "is_error": False,
                    "replacement": None
                })
                continue

            word = tok.clean_text
            is_known = self.lexicon.is_known(word)

            if is_known:
                # Word is recognized in lexicon
                token_results.append({
                    **tok.model_dump(),
                    "candidates": [],
                    "is_error": False,
                    "replacement": word
                })
            else:
                # Misspelled or unrecognized word
                error_count += 1
                tok.is_error = True

                # Generate candidates using BK-tree
                raw_candidates = self.lexicon.get_candidates(
                    word=word,
                    max_distance=2,
                    max_candidates=15,
                    use_phonetic_weighting=True
                )

                # If no candidates at distance 2, expand search slightly
                if not raw_candidates:
                    raw_candidates = self.lexicon.get_candidates(
                        word=word,
                        max_distance=3,
                        max_candidates=10,
                        use_phonetic_weighting=True
                    )

                # Rank candidates based on chosen model
                ranked: List[RankedCandidate] = []
                if model_type == "baseline":
                    ranked = rank_model_1_baseline(raw_candidates)
                elif model_type == "frequency":
                    ranked = rank_model_2_frequency(raw_candidates)
                elif model_type == "contextual":
                    ranked = rank_model_3_contextual(
                        candidates=raw_candidates,
                        sentence_tokens=clean_word_list,
                        target_index=idx,
                        context_scorer=self.lm
                    )
                else:  # combined
                    ranked = rank_model_4_combined(
                        candidates=raw_candidates,
                        sentence_tokens=clean_word_list,
                        target_index=idx,
                        context_scorer=self.lm,
                        alpha=alpha,
                        beta=beta,
                        gamma=gamma
                    )

                # Limit candidate list
                ranked = ranked[:max_candidates]

                # Select best candidate if confidence is adequate
                replacement = ranked[0].word if ranked else word
                tok.replacement = replacement

                token_results.append({
                    **tok.model_dump(),
                    "candidates": [r.model_dump() for r in ranked],
                    "is_error": True,
                    "replacement": replacement
                })

        # Reconstruct full sentence with replacements
        corrected_text = reconstruct_sentence(tokens, normalized_sent)

        return {
            "original_text": normalized_sent,
            "corrected_text": corrected_text,
            "model_used": model_type,
            "error_count": error_count,
            "tokens": token_results
        }

    def check_text(
        self,
        text: str,
        model_type: str = "combined",
        alpha: float = 0.50,
        beta: float = 0.25,
        gamma: float = 0.25,
        max_candidates: int = 10
    ) -> Dict[str, Any]:
        """
        Handles multi-sentence text.
        """
        self.initialize()
        sentences = tokenize_sentences(text)
        if not sentences:
            return {
                "original_text": text,
                "corrected_text": text,
                "model_used": model_type,
                "error_count": 0,
                "tokens": [],
                "sentences": []
            }

        sent_results = []
        total_errors = 0
        all_tokens = []
        corrected_sentences = []

        for sent in sentences:
            res = self.check_sentence(
                sentence=sent,
                model_type=model_type,
                alpha=alpha,
                beta=beta,
                gamma=gamma,
                max_candidates=max_candidates
            )
            sent_results.append(res)
            total_errors += res["error_count"]
            all_tokens.extend(res["tokens"])
            corrected_sentences.append(res["corrected_text"])

        return {
            "original_text": text,
            "corrected_text": " ".join(corrected_sentences),
            "model_used": model_type,
            "error_count": total_errors,
            "tokens": all_tokens,
            "sentences": sent_results
        }

    def compare_models(self, sentence: str) -> Dict[str, Any]:
        """
        Runs all 4 models simultaneously on the same sentence for side-by-side comparison.
        """
        self.initialize()
        m1 = self.check_sentence(sentence, model_type="baseline")
        m2 = self.check_sentence(sentence, model_type="frequency")
        m3 = self.check_sentence(sentence, model_type="contextual")
        m4 = self.check_sentence(sentence, model_type="combined")

        return {
            "original_text": sentence,
            "models": {
                "baseline": {
                    "name": "Model 1: Dictionary + Edit Distance",
                    "corrected_text": m1["corrected_text"],
                    "error_count": m1["error_count"],
                    "tokens": m1["tokens"]
                },
                "frequency": {
                    "name": "Model 2: Edit Distance + Word Frequency",
                    "corrected_text": m2["corrected_text"],
                    "error_count": m2["error_count"],
                    "tokens": m2["tokens"]
                },
                "contextual": {
                    "name": "Model 3: Sentence Context LM",
                    "corrected_text": m3["corrected_text"],
                    "error_count": m3["error_count"],
                    "tokens": m3["tokens"]
                },
                "combined": {
                    "name": "Model 4: Combined Hybrid (Context + Freq + Dist)",
                    "corrected_text": m4["corrected_text"],
                    "error_count": m4["error_count"],
                    "tokens": m4["tokens"]
                }
            }
        }

    def run_benchmark(self, dataset_type: str = "synthetic") -> Dict[str, Any]:
        """
        Evaluates all 4 models on the requested test dataset.
        """
        self.initialize()
        
        # Load requested dataset
        if dataset_type == "real_world":
            path = os.path.join(DATA_DIR, "test_real_world.json")
        else:
            path = os.path.join(DATA_DIR, "test_synthetic.json")

        if not os.path.exists(path):
            raise FileNotFoundError(f"Test dataset not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            test_instances = json.load(f)

        # Load clean instances for control testing
        clean_path = os.path.join(DATA_DIR, "test_clean.json")
        clean_instances = []
        if os.path.exists(clean_path):
            with open(clean_path, "r", encoding="utf-8") as f:
                clean_instances = json.load(f)

        results = {}
        for m_type, label in [
            ("baseline", "Model 1 (Baseline)"),
            ("frequency", "Model 2 (Frequency)"),
            ("contextual", "Model 3 (Contextual LM)"),
            ("combined", "Model 4 (Combined Hybrid)")
        ]:
            eval_res = evaluate_model_pipeline(
                model_name=label,
                correct_fn=lambda s, m=m_type: self.check_sentence(s, model_type=m),
                test_instances=test_instances,
                clean_instances=clean_instances
            )
            results[m_type] = eval_res.model_dump()

        return {
            "dataset_type": dataset_type,
            "total_test_instances": len(test_instances),
            "total_clean_controls": len(clean_instances),
            "models": results
        }


# Singleton service instance
spell_service = SpellService()
