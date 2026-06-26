"""Основные алгоритмы обработки данных проекта SimpleAnalysis.

Модуль не зависит от графического интерфейса, поэтому его функции можно
проверять автоматическими тестами и повторно использовать в других проектах.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Any, Iterable

import numpy as np
import pandas as pd

DATASET_SIZE = 1000
MIN_VALUE = -10_000
MAX_VALUE = 10_000


@dataclass(frozen=True)
class CleaningResult:
    """Результат проверки и очистки набора данных."""

    cleaned: pd.Series
    removed: pd.DataFrame
    original_count: int
    empty_count: int
    non_numeric_count: int
    non_integer_count: int
    out_of_range_count: int

    @property
    def removed_count(self) -> int:
        """Общее количество удаленных элементов."""

        return len(self.removed)


def generate_dataset(
    size: int = DATASET_SIZE,
    lower: int = MIN_VALUE,
    upper: int = MAX_VALUE,
    seed: int | None = None,
) -> pd.Series:
    """Сформировать Series из случайных целых чисел.

    Args:
        size: количество элементов в наборе.
        lower: нижняя граница диапазона, включительно.
        upper: верхняя граница диапазона, включительно.
        seed: необязательное зерно генератора для воспроизводимого результата.

    Raises:
        ValueError: если переданы некорректные границы или размер.
    """

    if size <= 0:
        raise ValueError("Количество элементов должно быть положительным.")
    if lower > upper:
        raise ValueError("Нижняя граница не может быть больше верхней.")

    generator = random.Random(seed)
    values = [generator.randint(lower, upper) for _ in range(size)]
    return pd.Series(values, name="Исходные значения", dtype="int64")


def create_demo_dirty_dataset() -> list[Any]:
    """Вернуть набор с типичными примерами цифрового мусора.

    Набор специально содержит корректные числа, числовые строки, дробное
    значение, пустой элемент, нечисловую строку и числа вне диапазона.
    """

    return [
        145,
        "-350",
        72.5,
        None,
        "ошибка",
        15_000,
        -12_000,
        400,
        0,
        "725",
        9_999,
        -9_999,
        "",
    ]


def _is_empty(value: Any) -> bool:
    """Определить, является ли значение пустым."""

    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def clean_digital_noise(
    values: Iterable[Any],
    lower: int = MIN_VALUE,
    upper: int = MAX_VALUE,
) -> CleaningResult:
    """Очистить данные от пустых, нечисловых, дробных и недопустимых значений.

    Алгоритм для каждого элемента последовательно проверяет:
    1. отсутствие пустого значения;
    2. возможность преобразования к числу;
    3. целочисленность;
    4. принадлежность диапазону ``[lower; upper]``.

    Корректные числовые строки, например ``"725"``, преобразуются к ``int``.
    Для каждого удаленного элемента сохраняется причина удаления.
    """

    if lower > upper:
        raise ValueError("Нижняя граница не может быть больше верхней.")

    source = list(values)
    accepted: list[int] = []
    rejected: list[dict[str, Any]] = []
    counters = {
        "Пустое значение": 0,
        "Не является числом": 0,
        "Не является целым числом": 0,
        "Вне допустимого диапазона": 0,
    }

    for index, original in enumerate(source):
        if _is_empty(original):
            reason = "Пустое значение"
        elif isinstance(original, bool):
            reason = "Не является числом"
        else:
            try:
                numeric = float(str(original).strip()) if isinstance(original, str) else float(original)
            except (TypeError, ValueError, OverflowError):
                reason = "Не является числом"
            else:
                if not math.isfinite(numeric):
                    reason = "Не является числом"
                elif not numeric.is_integer():
                    reason = "Не является целым числом"
                elif not lower <= numeric <= upper:
                    reason = "Вне допустимого диапазона"
                else:
                    accepted.append(int(numeric))
                    continue

        counters[reason] += 1
        rejected.append({"Индекс": index, "Исходное значение": repr(original), "Причина удаления": reason})

    cleaned = pd.Series(accepted, name="Очищенные значения", dtype="int64")
    removed = pd.DataFrame(
        rejected,
        columns=["Индекс", "Исходное значение", "Причина удаления"],
    )
    return CleaningResult(
        cleaned=cleaned,
        removed=removed,
        original_count=len(source),
        empty_count=counters["Пустое значение"],
        non_numeric_count=counters["Не является числом"],
        non_integer_count=counters["Не является целым числом"],
        out_of_range_count=counters["Вне допустимого диапазона"],
    )


def calculate_statistics(series: pd.Series) -> dict[str, float | int]:
    """Рассчитать основные статистические характеристики Series."""

    if series.empty:
        raise ValueError("Нельзя рассчитать статистику для пустого набора.")

    numeric = pd.to_numeric(series, errors="raise")
    return {
        "Минимальное значение": int(numeric.min()),
        "Максимальное значение": int(numeric.max()),
        "Сумма чисел": int(numeric.sum()),
        "Среднее значение": float(numeric.mean()),
        "Медиана": float(numeric.median()),
        "Среднеквадратическое отклонение pandas": float(numeric.std(ddof=1)),
        "Среднеквадратическое отклонение numpy": float(np.std(numeric.to_numpy(), ddof=1)),
        "Количество повторяющихся элементов": int(numeric.duplicated().sum()),
        "Количество повторяющихся уникальных значений": int((numeric.value_counts() > 1).sum()),
    }


def round_to_hundreds(value: int | float) -> int:
    """Округлить число до сотен по правилу половины от нуля."""

    if not math.isfinite(float(value)):
        raise ValueError("Округляемое значение должно быть конечным числом.")
    sign = 1 if value >= 0 else -1
    return int(sign * math.floor(abs(float(value)) / 100 + 0.5) * 100)


def create_dataframe(series: pd.Series) -> pd.DataFrame:
    """Сформировать DataFrame с исходными и преобразованными данными."""

    if series.empty:
        raise ValueError("Нельзя сформировать DataFrame из пустого Series.")

    source = pd.to_numeric(series, errors="raise").astype("int64").reset_index(drop=True)
    rounded = source.apply(round_to_hundreds).astype("int64")
    ascending = source.sort_values(ascending=True).reset_index(drop=True)
    descending = source.sort_values(ascending=False).reset_index(drop=True)
    return pd.DataFrame(
        {
            "Исходные значения": source,
            "Округление до сотен": rounded,
            "Сортировка по возрастанию": ascending,
            "Сортировка по убыванию": descending,
        }
    )


def split_by_sign(series: pd.Series) -> pd.DataFrame:
    """Разделить значения на отрицательные, нулевые и положительные группы."""

    numeric = pd.to_numeric(series, errors="raise")
    groups = [
        ("Отрицательные значения", numeric[numeric < 0]),
        ("Нулевые значения", numeric[numeric == 0]),
        ("Положительные значения", numeric[numeric > 0]),
    ]

    rows: list[dict[str, float | int | str]] = []
    for label, subset in groups:
        rows.append(
            {
                "Признак": label,
                "Количество": int(len(subset)),
                "Сумма": int(subset.sum()) if len(subset) else 0,
                "Среднее": round(float(subset.mean()), 4) if len(subset) else 0.0,
                "Минимум": int(subset.min()) if len(subset) else 0,
                "Максимум": int(subset.max()) if len(subset) else 0,
            }
        )
    return pd.DataFrame(rows)


def calculate_range_summary(series: pd.Series) -> pd.DataFrame:
    """Рассчитать агрегированные показатели по четырем диапазонам."""

    numeric = pd.to_numeric(series, errors="raise")
    ranges = [
        ("[-10000; -5000]", numeric[(numeric >= -10_000) & (numeric <= -5_000)]),
        ("[-4999; 0]", numeric[(numeric >= -4_999) & (numeric <= 0)]),
        ("[1; 5000]", numeric[(numeric >= 1) & (numeric <= 5_000)]),
        ("[5001; 10000]", numeric[(numeric >= 5_001) & (numeric <= 10_000)]),
    ]

    rows: list[dict[str, float | int | str]] = []
    for label, subset in ranges:
        rows.append(
            {
                "Диапазон": label,
                "Количество": int(len(subset)),
                "Сумма": int(subset.sum()) if len(subset) else 0,
                "Среднее": round(float(subset.mean()), 4) if len(subset) else 0.0,
                "Минимум": int(subset.min()) if len(subset) else 0,
                "Максимум": int(subset.max()) if len(subset) else 0,
            }
        )
    return pd.DataFrame(rows)
