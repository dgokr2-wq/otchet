"""Автоматические тесты основных алгоритмов SimpleAnalysis."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from simple_analysis.core import (
    MAX_VALUE,
    MIN_VALUE,
    calculate_range_summary,
    calculate_statistics,
    clean_digital_noise,
    create_dataframe,
    create_demo_dirty_dataset,
    generate_dataset,
    round_to_hundreds,
    split_by_sign,
)
from simple_analysis.exporter import save_analysis_results


class CoreFunctionsTests(unittest.TestCase):
    def test_generate_dataset_size_type_and_range(self) -> None:
        series = generate_dataset(seed=42)
        self.assertEqual(len(series), 1000)
        self.assertTrue(pd.api.types.is_integer_dtype(series.dtype))
        self.assertGreaterEqual(int(series.min()), MIN_VALUE)
        self.assertLessEqual(int(series.max()), MAX_VALUE)

    def test_generate_dataset_is_reproducible_with_seed(self) -> None:
        first = generate_dataset(seed=123)
        second = generate_dataset(seed=123)
        pd.testing.assert_series_equal(first, second)

    def test_clean_digital_noise(self) -> None:
        result = clean_digital_noise(create_demo_dirty_dataset())
        self.assertEqual(result.cleaned.to_list(), [145, -350, 400, 0, 725, 9999, -9999])
        self.assertEqual(result.original_count, 13)
        self.assertEqual(result.empty_count, 2)
        self.assertEqual(result.non_numeric_count, 1)
        self.assertEqual(result.non_integer_count, 1)
        self.assertEqual(result.out_of_range_count, 2)
        self.assertEqual(result.removed_count, 6)

    def test_round_to_hundreds(self) -> None:
        cases = {
            149: 100,
            150: 200,
            151: 200,
            -149: -100,
            -150: -200,
            -151: -200,
            0: 0,
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(round_to_hundreds(source), expected)

    def test_calculate_statistics(self) -> None:
        series = pd.Series([-2, -1, 0, 1, 2, 2])
        stats = calculate_statistics(series)
        self.assertEqual(stats["Минимальное значение"], -2)
        self.assertEqual(stats["Максимальное значение"], 2)
        self.assertEqual(stats["Сумма чисел"], 2)
        self.assertEqual(stats["Количество повторяющихся элементов"], 1)

    def test_create_dataframe(self) -> None:
        series = pd.Series([150, -149, 20])
        frame = create_dataframe(series)
        self.assertEqual(
            list(frame.columns),
            [
                "Исходные значения",
                "Округление до сотен",
                "Сортировка по возрастанию",
                "Сортировка по убыванию",
            ],
        )
        self.assertEqual(frame["Округление до сотен"].to_list(), [200, -100, 0])
        self.assertEqual(frame["Сортировка по возрастанию"].to_list(), [-149, 20, 150])

    def test_split_by_sign(self) -> None:
        table = split_by_sign(pd.Series([-5, -1, 0, 2, 9]))
        self.assertEqual(table["Количество"].to_list(), [2, 1, 2])
        self.assertEqual(int(table["Количество"].sum()), 5)

    def test_range_summary_covers_all_values(self) -> None:
        series = pd.Series([-10000, -5000, -4999, 0, 1, 5000, 5001, 10000])
        table = calculate_range_summary(series)
        self.assertEqual(table["Количество"].to_list(), [2, 2, 2, 2])
        self.assertEqual(int(table["Количество"].sum()), len(series))

    def test_save_analysis_results(self) -> None:
        series = generate_dataset(size=30, seed=7)
        statistics = calculate_statistics(series)
        cleaning_result = clean_digital_noise(create_demo_dirty_dataset())
        with tempfile.TemporaryDirectory() as directory:
            paths = save_analysis_results(directory, series, statistics, cleaning_result)
            self.assertEqual(len(paths), 12)
            for path in paths.values():
                self.assertTrue(Path(path).is_file(), f"Файл не создан: {path}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
