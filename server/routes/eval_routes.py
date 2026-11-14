"""
FastAPI Routes for Evaluation and Benchmarking.
"""

from fastapi import APIRouter, Query
try:
    from ..controllers.eval_controller import (
        run_benchmark_controller,
        get_test_datasets_controller
    )
except (ImportError, ValueError):
    from controllers.eval_controller import (
        run_benchmark_controller,
        get_test_datasets_controller
    )

router = APIRouter(prefix="/api/eval", tags=["Evaluation & Benchmarks"])


@router.get("/benchmark")
def run_benchmark(dataset_type: str = Query("real_world", description="'real_world' or 'synthetic'")):
    """
    Executes comparative evaluation across all 4 models on the requested dataset.
    Returns Accuracy, Top-3 Accuracy, CER, WER, Precision, False Correction Rate, and Latency.
    """
    return run_benchmark_controller(dataset_type=dataset_type)


@router.get("/datasets")
def get_test_datasets():
    """
    Retrieves sample records from synthetic, real-world, and clean control datasets.
    """
    return get_test_datasets_controller()
