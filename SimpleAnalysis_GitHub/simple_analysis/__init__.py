"""Пакет программного средства SimpleAnalysis."""

from .core import (
    DATASET_SIZE,
    MAX_VALUE,
    MIN_VALUE,
    CleaningResult,
    calculate_range_summary,
    calculate_statistics,
    clean_digital_noise,
    create_dataframe,
    create_demo_dirty_dataset,
    generate_dataset,
    round_to_hundreds,
    split_by_sign,
)

__all__ = [
    "DATASET_SIZE",
    "MAX_VALUE",
    "MIN_VALUE",
    "CleaningResult",
    "calculate_range_summary",
    "calculate_statistics",
    "clean_digital_noise",
    "create_dataframe",
    "create_demo_dirty_dataset",
    "generate_dataset",
    "round_to_hundreds",
    "split_by_sign",
]
