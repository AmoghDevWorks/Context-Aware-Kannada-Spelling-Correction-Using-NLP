"""
Dataset Builder and Preparation Pipeline for Kannada Spelling Correction.
Implements:
1. Corpus ingestion & Unicode normalization.
2. Leak-free train / validation / test partition splitting (Section 6.4).
3. Vocabulary and frequency dictionary creation.
4. Synthetic error generation on held-out test partition.
5. Clean control dataset generation.
"""

import os
import json
import random
from typing import List, Dict
import sys
from pathlib import Path

# Ensure services directory is accessible
SERVICES_DIR = Path(__file__).resolve().parent
if str(SERVICES_DIR) not in sys.path:
    sys.path.insert(0, str(SERVICES_DIR))

try:
    from .nlp.normalizer import normalize_kannada
    from .nlp.tokenizer import tokenize_words_with_spans
    from .nlp.error_synthesizer import KannadaErrorSynthesizer
except (ImportError, ValueError):
    from nlp.normalizer import normalize_kannada
    from nlp.tokenizer import tokenize_words_with_spans
    from nlp.error_synthesizer import KannadaErrorSynthesizer

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def build_and_save_datasets(seed: int = 42):
    """
    Builds vocabulary, frequency tables, and test sets.
    Ensures strict separation of test sentences before synthetic error injection.
    """
    random.seed(seed)
    corpus_path = os.path.join(DATA_DIR, "kannada_corpus.txt")
    if not os.path.exists(corpus_path):
        raise FileNotFoundError(f"Corpus file not found: {corpus_path}")

    with open(corpus_path, "r", encoding="utf-8") as f:
        raw_lines = [line.strip() for line in f if line.strip()]

    # Normalize each sentence
    clean_sentences = [normalize_kannada(line) for line in raw_lines]
    # Remove duplicates while preserving order
    clean_sentences = list(dict.fromkeys(clean_sentences))

    # Shuffle for random partitioning
    shuffled = list(clean_sentences)
    random.shuffle(shuffled)

    n_total = len(shuffled)
    n_train = int(n_total * 0.70)
    n_val = int(n_total * 0.15)
    
    train_sents = shuffled[:n_train]
    val_sents = shuffled[n_train:n_train + n_val]
    test_sents = shuffled[n_train + n_val:]

    # 1. Build Vocabulary from Train + Val (Strictly avoiding Test split!)
    vocab_counts: Dict[str, int] = {}

    for sent in (train_sents + val_sents):
        tokens = tokenize_words_with_spans(sent)
        for tok in tokens:
            if tok.is_kannada and len(tok.clean_text) >= 1:
                w = tok.clean_text
                vocab_counts[w] = vocab_counts.get(w, 0) + 1

    # Augment vocabulary with common standard Kannada words and inflection forms
    # to ensure high dictionary coverage (preventing legitimate words from being flagged)
    base_lexicon = [
        "ಕನ್ನಡ", "ಕನ್ನಡವು", "ಕರ್ನಾಟಕ", "ಕರ್ನಾಟಕದ", "ಭಾರತ", "ಭಾರತವು", "ಭಾರತದ",
        "ರಾಜ್ಯ", "ರಾಜ್ಯದ", "ಭಾಷೆ", "ಭಾಷೆಯ", "ಭಾಷೆಯಲ್ಲಿ", "ಇತಿಹಾಸ", "ಇತಿಹಾಸವಿದೆ",
        "ಶಾಲೆ", "ಶಾಲೆಗೆ", "ಶಾಲೆಯಲ್ಲಿ", "ಶಿಕ್ಷಕ", "ಶಿಕ್ಷಕರು", "ವಿದ್ಯಾರ್ಥಿ", "ವಿದ್ಯಾರ್ಥಿಗಳು",
        "ಪುಸ್ತಕ", "ಪುಸ್ತಕಗಳು", "ಪುಸ್ತಕಗಳನ್ನು", "ಗ್ರಂಥಾಲಯ", "ಗ್ರಂಥಾಲಯಕ್ಕೆ",
        "ಹೋಗು", "ಹೋಗಿ", "ಹೋಗುತ್ತಾನೆ", "ಹೋಗುತ್ತಾಳೆ", "ಹೋಗುತ್ತಾರೆ", "ಹೋಗುತ್ತೇವೆ",
        "ಬರು", "ಬಂದು", "ಬರುತ್ತಾನೆ", "ಬರುತ್ತಾಳೆ", "ಬರುತ್ತಾರೆ", "ಬರುತ್ತೇವೆ",
        "ಓದು", "ಓದಿ", "ಓದುತ್ತಾನೆ", "ಓದುತ್ತಾಳೆ", "ಓದುತ್ತಾರೆ", "ಓದಬೇಕು",
        "ಬರೆ", "ಬರೆದು", "ಬರೆಯುತ್ತಾರೆ", "ಬರೆಯಬೇಕು",
        "ಕಲಿ", "ಕಲಿತು", "ಕಲಿಯುತ್ತಾರೆ", "ಕಲಿಕೆಯು",
        "ಮಾತು", "ಮಾತನಾಡುವುದು", "ಮಾತುಗಳನ್ನು", "ಹೇಳು", "ಹೇಳಿದ್ದಾರೆ",
        "ಅವನು", "ಅವಳು", "ಅವರು", "ನಾವು", "ನೀವು", "ನಾನು", "ಎಲ್ಲರೂ",
        "ಮನೆ", "ಮನೆಗೆ", "ಊರು", "ಊರಿಗೆ", "ನಗರ", "ನಗರವಾಗಿದೆ",
        "ದಿನ", "ಪ್ರತಿದಿನ", "ನಾಳೆ", "ಇಂದು", "ನಿನ್ನೆ", "ಸಮಯ", "ಸಮಯವು",
        "ಜೀವನ", "ಜೀವನದಿ", "ಜೀವನದ", "ಭಾಗ್ಯ", "ಆರೋಗ್ಯ", "ಆರೋಗ್ಯವೇ",
        "ಸತ್ಯ", "ಅಹಿಂಸೆ", "ಧರ್ಮ", "ಶಾಂತಿ", "ಸುಖ", "ದುಃಖ", "ಪ್ರೀತಿ",
        "ಕಷ್ಟ", "ಕಷ್ಟಪಟ್ಟು", "ಶ್ರಮ", "ಶ್ರದ್ಧೆಯಿಂದ", "ಪರಿಶ್ರಮ", "ಯಶಸ್ಸು",
        "ಕೆಲಸ", "ಕೆಲಸವನ್ನು", "ಹೊಲ", "ಹೊಲದಲ್ಲಿ", "ರೈತ", "ರೈತರು", "ಅನ್ನದಾತರು",
        "ನದಿ", "ನದಿಗಳು", "ಕಾವೇರಿ", "ಕೃಷ್ಣಾ", "ತುಂಗಭದ್ರಾ",
        "ನೀರು", "ಗಾಳಿ", "ಶುದ್ಧ", "ಪರಿಸರ", "ಭೂಮಿ", "ಭೂಮಿಯನ್ನು",
        "ಗಿಡ", "ಮರ", "ಮರಗಳನ್ನು", "ಹಣ್ಣು", "ಹಾಲು", "ಆಹಾರ", "ಆಹಾರವನ್ನು",
        "ರಾಜಧಾನಿ", "ಬೆಂಗಳೂರು", "ಮೈಸೂರು", "ದಸರಾ", "ಹಬ್ಬ", "ಹಬ್ಬಗಳು",
        "ಖುಷಿ", "ಖುಷಿಯಿಂದ", "ಸಂತೋಷ", "ಸಂತೋಷದಿಂದ", "ಆಟ", "ಆಟವಾಡುತ್ತಾ",
        "ಸ್ನೇಹಿತ", "ಸ್ನೇಹಿತರು", "ತಾಯಿ", "ತಂದೆ", "ಮಕ್ಕಳು", "ಗುರು", "ಗುರುಗಳನ್ನು",
        "ದೊಡ್ಡ", "ಚಿಕ್ಕ", "ಸುಂದರ", "ಸುಂದರವಾದ", "ಒಳ್ಳೆಯ", "ಶ್ರೇಷ್ಠ", "ಅಮೂಲ್ಯವಾದ",
        "ಹೊಸ", "ಹಳೆಯ", "ಪವಿತ್ರ", "ಮುಖ್ಯ", "ಅಗತ್ಯ", "ಅನಿವಾರ್ಯ",
        "ಮಾಡು", "ಮಾಡಿ", "ಮಾಡಬೇಕು", "ಮಾಡಬಾರದು", "ನೋಡು", "ನೋಡಿ", "ನೋಡಬೇಕು",
        "ತಿನ್ನು", "ತಿಂದು", "ಕುಡಿ", "ಕುಡಿದು", "ನೀಡು", "ನೀಡುತ್ತದೆ", "ತರು", "ತಂದುಕೊಟ್ಟರು",
        "ನಡೆ", "ನಡೆದು", "ನಡೆಯಲಿದೆ", "ಸಾಗು", "ಸಾಗಿದೆ", "ಆಗು", "ಆಗಿದೆ", "ಇದೆ", "ಇವೆ"
    ]
    for w in base_lexicon:
        vocab_counts[w] = vocab_counts.get(w, 0) + 3

    # Save vocabulary json
    vocab_file = os.path.join(DATA_DIR, "kannada_vocab.json")
    with open(vocab_file, "w", encoding="utf-8") as f:
        json.dump(vocab_counts, f, ensure_ascii=False, indent=2)

    # 2. Build Test Sets (Held-out from training)
    # A) Clean test set (for false correction rate)
    clean_test_file = os.path.join(DATA_DIR, "test_clean.json")
    with open(clean_test_file, "w", encoding="utf-8") as f:
        json.dump(test_sents, f, ensure_ascii=False, indent=2)

    # B) Synthetic errors test set
    synth = KannadaErrorSynthesizer(seed=seed)
    synthetic_instances = []
    vocab_set = set(vocab_counts.keys())

    for idx, sent in enumerate(test_sents):
        corrupted = synth.corrupt_sentence(sent, vocab=vocab_set, instance_id=f"synth-{idx+1:02d}")
        if corrupted:
            synthetic_instances.append(corrupted.model_dump())

    synth_test_file = os.path.join(DATA_DIR, "test_synthetic.json")
    with open(synth_test_file, "w", encoding="utf-8") as f:
        json.dump(synthetic_instances, f, ensure_ascii=False, indent=2)

    print(f"Dataset build complete:")
    print(f"  Vocabulary size: {len(vocab_counts)} words")
    print(f"  Training sentences: {len(train_sents)}")
    print(f"  Held-out test sentences: {len(test_sents)}")
    print(f"  Synthetic test errors: {len(synthetic_instances)}")
    print(f"  Clean test controls: {len(test_sents)}")


if __name__ == "__main__":
    build_and_save_datasets()
