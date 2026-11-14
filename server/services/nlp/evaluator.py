"""
Evaluation Metrics Engine for Kannada Spelling Correction.
Computes:
- Correction Accuracy (%)
- Top-3 Accuracy (%)
- Character Error Rate (CER)
- Word Error Rate (WER)
- Correction Precision (%)
- False Correction Rate (%) on clean control sentences
- Latency (ms)
"""

import time
from typing import List, Dict, Any, Callable, Optional
from pydantic import BaseModel
from .distance import levenshtein_distance


class ModelEvalResult(BaseModel):
    model_name: str
    total_test_instances: int
    accuracy: float            # Top-1 accuracy (%)
    top_3_accuracy: float      # Top-3 accuracy (%)
    cer: float                 # Character Error Rate (0.0 to 1.0)
    wer: float                 # Word Error Rate (0.0 to 1.0)
    precision: float           # Precision of corrections (%)
    false_correction_rate: float # % of clean words erroneously modified
    avg_latency_ms: float      # average processing time per sentence in ms
    sample_details: List[Dict[str, Any]] = []


def compute_cer(hypothesis: str, reference: str) -> float:
    """
    Computes Character Error Rate: Levenshtein(hypothesis, reference) / len(reference).
    """
    ref_len = len(reference)
    if ref_len == 0:
        return 0.0 if len(hypothesis) == 0 else 1.0
    dist = levenshtein_distance(hypothesis, reference)
    return round(min(1.0, dist / ref_len), 4)


def compute_wer(hypothesis: str, reference: str) -> float:
    """
    Computes Word Error Rate: Word-level edit distance / word count of reference.
    """
    hyp_words = hypothesis.split()
    ref_words = reference.split()
    ref_len = len(ref_words)
    if ref_len == 0:
        return 0.0 if len(hyp_words) == 0 else 1.0

    # Word-level Levenshtein
    len_h, len_r = len(hyp_words), len(ref_words)
    dp = list(range(len_r + 1))
    for i in range(1, len_h + 1):
        new_dp = [i] + [0] * len_r
        for j in range(1, len_r + 1):
            cost = 0 if hyp_words[i - 1] == ref_words[j - 1] else 1
            new_dp[j] = min(new_dp[j - 1] + 1, dp[j] + 1, dp[j - 1] + cost)
        dp = new_dp

    dist = dp[len_r]
    return round(min(1.0, dist / ref_len), 4)


def evaluate_model_pipeline(
    model_name: str,
    correct_fn: Callable[[str], Dict[str, Any]],
    test_instances: List[Dict[str, Any]],
    clean_instances: Optional[List[str]] = None,
    max_sample_details: int = 10
) -> ModelEvalResult:
    """
    Evaluates a spelling correction pipeline on a test set and clean control set.
    """
    total = len(test_instances)
    if total == 0:
        return ModelEvalResult(
            model_name=model_name,
            total_test_instances=0,
            accuracy=0.0,
            top_3_accuracy=0.0,
            cer=0.0,
            wer=0.0,
            precision=0.0,
            false_correction_rate=0.0,
            avg_latency_ms=0.0
        )

    correct_top1 = 0
    correct_top3 = 0
    total_cer = 0.0
    total_wer = 0.0
    total_corrections_made = 0
    true_positive_corrections = 0
    latencies = []
    sample_details = []

    for idx, inst in enumerate(test_instances):
        corrupted_sent = inst["corrupted_sentence"]
        gold_sent = inst["original_sentence"]
        target_orig_word = inst["original_word"]
        target_error_word = inst.get("corrupted_word", "")

        t0 = time.perf_counter()
        result = correct_fn(corrupted_sent)
        t1 = time.perf_counter()
        latencies.append((t1 - t0) * 1000.0)

        corrected_sent = result.get("corrected_text", corrupted_sent)
        tokens_info = result.get("tokens", [])

        # Check CER and WER against gold reference
        inst_cer = compute_cer(corrected_sent, gold_sent)
        inst_wer = compute_wer(corrected_sent, gold_sent)
        total_cer += inst_cer
        total_wer += inst_wer

        # Check if the intended word was selected
        matched_tok = None
        for tok in tokens_info:
            if tok.get("is_error", False):
                total_corrections_made += 1
                chosen = tok.get("replacement")
                candidates = [c["word"] for c in tok.get("candidates", [])]

                if chosen == target_orig_word:
                    true_positive_corrections += 1
                    correct_top1 += 1

                if target_orig_word in candidates[:3]:
                    correct_top3 += 1

                matched_tok = tok
                break

        # Save details for inspection in UI
        if len(sample_details) < max_sample_details:
            sample_details.append({
                "id": inst.get("id", f"sample-{idx}"),
                "corrupted_sentence": corrupted_sent,
                "gold_sentence": gold_sent,
                "corrected_sentence": corrected_sent,
                "error_word": target_error_word,
                "gold_word": target_orig_word,
                "selected_word": matched_tok.get("replacement") if matched_tok else None,
                "is_correct": (matched_tok.get("replacement") == target_orig_word) if matched_tok else False,
                "candidates": [c["word"] for c in matched_tok.get("candidates", [])[:5]] if matched_tok else [],
                "cer": inst_cer,
                "wer": inst_wer,
            })

    # Test False Correction Rate on Clean Sentences (Control Set)
    false_corrections = 0
    clean_words_total = 0
    if clean_instances:
        for clean_sent in clean_instances:
            clean_res = correct_fn(clean_sent)
            for tok in clean_res.get("tokens", []):
                clean_words_total += 1
                if tok.get("is_error", False) and tok.get("replacement") != tok.get("clean_text"):
                    false_corrections += 1

    fcr = round((false_corrections / max(1, clean_words_total)) * 100.0, 2)
    prec = round((true_positive_corrections / max(1, total_corrections_made)) * 100.0, 2)
    acc = round((correct_top1 / total) * 100.0, 2)
    top3_acc = round((correct_top3 / total) * 100.0, 2)
    avg_cer = round(total_cer / total, 4)
    avg_wer = round(total_wer / total, 4)
    avg_lat = round(sum(latencies) / len(latencies), 2)

    return ModelEvalResult(
        model_name=model_name,
        total_test_instances=total,
        accuracy=acc,
        top_3_accuracy=top3_acc,
        cer=avg_cer,
        wer=avg_wer,
        precision=prec,
        false_correction_rate=fcr,
        avg_latency_ms=avg_lat,
        sample_details=sample_details
    )
