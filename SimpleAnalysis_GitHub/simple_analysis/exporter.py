"""Сохранение результатов анализа во внешние файлы."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import matplotlib.pyplot as plt
import pandas as pd

from .core import CleaningResult, calculate_range_summary, create_dataframe, round_to_hundreds, split_by_sign
from .plots import build_histogram, build_line_plot, build_range_bar_chart, build_sorted_plot


def format_statistics(statistics: Mapping[str, float | int]) -> str:
    """Подготовить статистику для записи в текстовый файл."""

    lines = ["СТАТИСТИЧЕСКИЕ ХАРАКТЕРИСТИКИ"]
    for name, value in statistics.items():
        if isinstance(value, float):
            lines.append(f"{name}: {value:.4f}")
        else:
            lines.append(f"{name}: {value}")
    return "\n".join(lines) + "\n"


def save_analysis_results(
    directory: str | Path,
    series: pd.Series,
    statistics: Mapping[str, float | int],
    cleaning_result: CleaningResult,
) -> dict[str, Path]:
    """Сохранить таблицы, статистику и графики в указанную папку."""

    output = Path(directory)
    output.mkdir(parents=True, exist_ok=True)

    dataframe = create_dataframe(series)
    rounded = series.apply(round_to_hundreds).rename("Значения, округленные до сотен")
    groups = split_by_sign(series)
    ranges = calculate_range_summary(series)

    paths = {
        "dataset": output / "dataset.csv",
        "rounded": output / "rounded_dataset.csv",
        "dataframe": output / "dataframe_result.csv",
        "statistics": output / "statistics_result.txt",
        "cleaned": output / "cleaned_dataset.csv",
        "removed": output / "removed_digital_noise.csv",
        "groups": output / "groups_by_sign.csv",
        "ranges": output / "ranges_summary.csv",
        "line_plot": output / "line_plot.png",
        "histogram": output / "histogram_rounded_to_hundreds.png",
        "sorted_plot": output / "sorted_values_plot.png",
        "range_chart": output / "ranges_bar_chart.png",
    }

    series.to_csv(paths["dataset"], index=False, encoding="utf-8-sig")
    rounded.to_csv(paths["rounded"], index=False, encoding="utf-8-sig")
    dataframe.to_csv(paths["dataframe"], index=False, encoding="utf-8-sig")
    cleaning_result.cleaned.to_csv(paths["cleaned"], index=False, encoding="utf-8-sig")
    cleaning_result.removed.to_csv(paths["removed"], index=False, encoding="utf-8-sig")
    groups.to_csv(paths["groups"], index=False, encoding="utf-8-sig")
    ranges.to_csv(paths["ranges"], index=False, encoding="utf-8-sig")
    paths["statistics"].write_text(format_statistics(statistics), encoding="utf-8")

    figures = [
        (build_line_plot(series), paths["line_plot"]),
        (build_histogram(rounded), paths["histogram"]),
        (build_sorted_plot(dataframe), paths["sorted_plot"]),
        (build_range_bar_chart(ranges), paths["range_chart"]),
    ]
    for figure, path in figures:
        figure.savefig(path)
        plt.close(figure)

    return paths
