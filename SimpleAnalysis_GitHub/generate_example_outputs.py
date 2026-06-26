"""Создание воспроизводимого примера выходных файлов в папке example_output."""

from pathlib import Path

from simple_analysis.core import (
    calculate_statistics,
    clean_digital_noise,
    create_demo_dirty_dataset,
    generate_dataset,
)
from simple_analysis.exporter import save_analysis_results


def main() -> None:
    output = Path(__file__).resolve().parent / "example_output"
    series = generate_dataset(seed=42)
    statistics = calculate_statistics(series)
    cleaning = clean_digital_noise(create_demo_dirty_dataset())
    paths = save_analysis_results(output, series, statistics, cleaning)
    print("Пример результатов создан:")
    for path in paths.values():
        print(path)


if __name__ == "__main__":
    main()
