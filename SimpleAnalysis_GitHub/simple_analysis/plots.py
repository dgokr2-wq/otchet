"""Построение графиков проекта SimpleAnalysis."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import pandas as pd


def build_line_plot(series: pd.Series) -> Figure:
    """Построить линейный график исходных значений."""

    figure, axis = plt.subplots(figsize=(8.8, 3.9), dpi=100)
    axis.plot(series.index, series.values)
    axis.set_title("Линейный график исходных значений Series")
    axis.set_xlabel("Номер элемента")
    axis.set_ylabel("Значение")
    axis.grid(True)
    figure.tight_layout()
    return figure


def build_histogram(rounded_series: pd.Series) -> Figure:
    """Построить гистограмму значений, округленных до сотен."""

    figure, axis = plt.subplots(figsize=(8.8, 3.9), dpi=100)
    axis.hist(rounded_series, bins=40)
    axis.set_title("Гистограмма значений, округленных до сотен")
    axis.set_xlabel("Значения после округления до сотен")
    axis.set_ylabel("Количество элементов")
    axis.grid(True)
    figure.tight_layout()
    return figure


def build_sorted_plot(dataframe: pd.DataFrame) -> Figure:
    """Построить графики сортировки по возрастанию и убыванию."""

    figure, axis = plt.subplots(figsize=(8.8, 3.9), dpi=100)
    axis.plot(dataframe.index, dataframe["Сортировка по возрастанию"], label="По возрастанию")
    axis.plot(dataframe.index, dataframe["Сортировка по убыванию"], label="По убыванию")
    axis.set_title("Сравнение отсортированных значений")
    axis.set_xlabel("Номер элемента")
    axis.set_ylabel("Значение")
    axis.legend()
    axis.grid(True)
    figure.tight_layout()
    return figure


def build_range_bar_chart(range_table: pd.DataFrame) -> Figure:
    """Построить столбчатую диаграмму количества элементов по диапазонам."""

    figure, axis = plt.subplots(figsize=(8.8, 3.9), dpi=100)
    axis.bar(range_table["Диапазон"], range_table["Количество"])
    axis.set_title("Количество элементов по диапазонам")
    axis.set_xlabel("Диапазон значений")
    axis.set_ylabel("Количество элементов")
    axis.grid(True, axis="y")
    figure.tight_layout()
    return figure
