"""
Evaluation Controller for Kannada NLP API.
Handles benchmark test runs on synthetic and real-world datasets,
and retrieves curated test datasets for analysis.
"""

import os
import json
from typing import Dict, Any, List
try:
    from ..services.spell_service import spell_service, DATA_DIR
except (ImportError, ValueError):
    from services.spell_service import spell_service, DATA_DIR


def run_benchmark_controller(dataset_type: str = "synthetic") -> Dict[str, Any]:
    return spell_service.run_benchmark(dataset_type=dataset_type)


def get_test_datasets_controller() -> Dict[str, Any]:
    """Returns sample entries from both test datasets for UI inspection."""
    real_path = os.path.join(DATA_DIR, "test_real_world.json")
    synth_path = os.path.join(DATA_DIR, "test_synthetic.json")
    clean_path = os.path.join(DATA_DIR, "test_clean.json")

    real_samples = []
    if os.path.exists(real_path):
        with open(real_path, "r", encoding="utf-8") as f:
            real_samples = json.load(f)

    synth_samples = []
    if os.path.exists(synth_path):
        with open(synth_path, "r", encoding="utf-8") as f:
            synth_samples = json.load(f)

    clean_samples = []
    if os.path.exists(clean_path):
        with open(clean_path, "r", encoding="utf-8") as f:
            clean_samples = json.load(f)

    return {
        "real_world": {
            "count": len(real_samples),
            "samples": real_samples
        },
        "synthetic": {
            "count": len(synth_samples),
            "samples": synth_samples
        },
        "clean_controls": {
            "count": len(clean_samples),
            "samples": clean_samples
        }
    }
