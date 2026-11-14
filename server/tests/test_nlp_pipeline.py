"""
Comprehensive Unit and Integration Test Suite for Kannada NLP Spelling Correction System.
Uses Python's built-in unittest module.
"""

import unittest
import sys
from pathlib import Path

# Ensure server root is in sys.path
SERVER_DIR = Path(__file__).resolve().parent.parent
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

try:
    from services.nlp.normalizer import (
        normalize_kannada,
        is_kannada_char,
        is_kannada_word,
        contains_kannada
    )
    from services.nlp.akshara import (
        split_into_aksharas,
        are_phonetically_confused
    )
    from services.nlp.distance import (
        levenshtein_distance,
        damerau_levenshtein_distance,
        weighted_kannada_distance
    )
    from services.nlp.tokenizer import (
        tokenize_words_with_spans,
        reconstruct_sentence,
        tokenize_sentences
    )
    from services.nlp.evaluator import compute_cer, compute_wer
    from services.spell_service import spell_service
except (ImportError, ValueError):
    from server.services.nlp.normalizer import (
        normalize_kannada,
        is_kannada_char,
        is_kannada_word,
        contains_kannada
    )
    from server.services.nlp.akshara import (
        split_into_aksharas,
        are_phonetically_confused
    )
    from server.services.nlp.distance import (
        levenshtein_distance,
        damerau_levenshtein_distance,
        weighted_kannada_distance
    )
    from server.services.nlp.tokenizer import (
        tokenize_words_with_spans,
        reconstruct_sentence,
        tokenize_sentences
    )
    from server.services.nlp.evaluator import compute_cer, compute_wer
    from server.services.spell_service import spell_service


class TestKannadaNLPPipeline(unittest.TestCase):

    def test_normalization(self):
        raw = "ಕನ್ನಡ\u200cದಲ್ಲಿ   ಬರೆಯಿರಿ..."
        clean = normalize_kannada(raw)
        self.assertNotIn("\u200c", clean)
        self.assertNotIn("  ", clean)
        self.assertTrue(is_kannada_char("ಕ"))
        self.assertFalse(is_kannada_char("A"))
        self.assertTrue(contains_kannada("ಇದು ಕನ್ನಡ"))

    def test_akshara_tokenization(self):
        # "ಪುಸ್ತಕ" has 3 aksharas: ["ಪು", "ಸ್ತ", "ಕ"]
        aksharas = split_into_aksharas("ಪುಸ್ತಕ")
        self.assertEqual(aksharas, ["ಪು", "ಸ್ತ", "ಕ"])

        # "ಸ್ವತಂತ್ರ" -> ["ಸ್ವ", "ತಂ", "ತ್ರ"]
        aksharas2 = split_into_aksharas("ಸ್ವತಂತ್ರ")
        self.assertEqual(aksharas2, ["ಸ್ವ", "ತಂ", "ತ್ರ"])

        # Check phonetic confusion
        self.assertTrue(are_phonetically_confused("ಿ", "ೀ"))
        self.assertTrue(are_phonetically_confused("ಕ", "ಖ"))
        self.assertTrue(are_phonetically_confused("ಶ", "ಸ"))
        self.assertFalse(are_phonetically_confused("ಕ", "ಪ"))

    def test_distance_metrics(self):
        # Identical strings
        self.assertEqual(levenshtein_distance("ಕನ್ನಡ", "ಕನ್ನಡ"), 0)
        self.assertEqual(weighted_kannada_distance("ಕನ್ನಡ", "ಕನ್ನಡ"), 0.0)

        # 1 edit
        self.assertEqual(levenshtein_distance("ಪುಸ್ತಕ್", "ಪುಸ್ತಕ"), 1)
        # Transposition
        self.assertEqual(damerau_levenshtein_distance("ಅಬ", "ಬಅ"), 1)

        # Phonetic discount test: 'ಶಾಲೆ' vs 'ಸಾಲೆ' (ಶ vs ಸ should be discounted to 0.5)
        w_dist = weighted_kannada_distance("ಶಾಲೆ", "ಸಾಲೆ")
        self.assertLess(w_dist, 1.0)

    def test_tokenizer_and_reconstruction(self):
        sent = "ಅವನು ಶಾಲೆಗೆ ಹೋಗುತ್ತಾನೆ!"
        tokens = tokenize_words_with_spans(sent)
        self.assertEqual(len(tokens), 3)
        self.assertEqual(tokens[0].clean_text, "ಅವನು")
        self.assertEqual(tokens[1].clean_text, "ಶಾಲೆಗೆ")
        self.assertEqual(tokens[2].clean_text, "ಹೋಗುತ್ತಾನೆ")
        self.assertEqual(tokens[2].suffix_punct, "!")

        # Test reconstruction with replacement
        tokens[1].replacement = "ಕಾಲೇಜಿಗೆ"
        reconstructed = reconstruct_sentence(tokens, sent)
        self.assertEqual(reconstructed, "ಅವನು ಕಾಲೇಜಿಗೆ ಹೋಗುತ್ತಾನೆ!")

    def test_cer_wer(self):
        ref = "ಅವನು ಶಾಲೆಗೆ ಹೋಗುತ್ತಾನೆ"
        hyp = "ಅವನು ಶಾಲೆಗೆ ಹೋಗುತ್ತಾನೆ"
        self.assertEqual(compute_cer(hyp, ref), 0.0)
        self.assertEqual(compute_wer(hyp, ref), 0.0)

        hyp_err = "ಅವನು ಸಾಲೆಗೆ ಹೋಗುತ್ತಾನೆ"
        self.assertEqual(compute_wer(hyp_err, ref), round(1 / 3, 4))

    def test_spell_pipeline(self):
        spell_service.initialize()
        res = spell_service.check_sentence("ಅವನು ಸಾಲೆಗೆ ಹೊಗುತ್ತಾನೆ.", model_type="combined")
        self.assertGreaterEqual(res["error_count"], 1)
        self.assertIn("ಶಾಲೆಗೆ", res["corrected_text"])
        self.assertIn("ಹೋಗುತ್ತಾನೆ", res["corrected_text"])

    def test_compare_models(self):
        spell_service.initialize()
        res = spell_service.compare_models("ಅವನು ಸಾಲೆಗೆ ಹೊಗುತ್ತಾನೆ.")
        self.assertIn("baseline", res["models"])
        self.assertIn("frequency", res["models"])
        self.assertIn("contextual", res["models"])
        self.assertIn("combined", res["models"])


if __name__ == "__main__":
    unittest.main()
