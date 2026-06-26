"""Графическое приложение SimpleAnalysis."""

from __future__ import annotations

import io
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd

from simple_analysis.core import (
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
from simple_analysis.exporter import format_statistics, save_analysis_results
from simple_analysis.plots import (
    build_histogram,
    build_line_plot,
    build_range_bar_chart,
    build_sorted_plot,
)


class SimpleAnalysisApp:
    """Главное окно программного средства."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("SimpleAnalysis — анализ числовых данных")
        self.root.geometry("1260x840")
        self.root.minsize(1120, 720)

        self.series: pd.Series | None = None
        self.dataframe: pd.DataFrame | None = None
        self.statistics: dict[str, float | int] | None = None
        self.cleaning_result: CleaningResult | None = None
        self.group_table: pd.DataFrame | None = None
        self.range_table: pd.DataFrame | None = None
        self.canvas: FigureCanvasTkAgg | None = None

        self._build_interface()

    def _build_interface(self) -> None:
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(main, width=360)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left.pack_propagate(False)

        right = ttk.Frame(main)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        ttk.Label(
            left,
            text="Индивидуальное задание\n«SimpleAnalysis»",
            font=("Times New Roman", 16, "bold"),
            justify=tk.CENTER,
        ).pack(pady=(0, 12))

        info = (
            "Язык: Python\n"
            "Интерфейс: Tkinter\n"
            "Библиотеки: NumPy, pandas, matplotlib\n\n"
            "Dataset: 1000 целых чисел\n"
            "Диапазон: от -10000 до 10000\n\n"
            "Реализованы генерация, очистка, статистика, "
            "DataFrame, группировка, графики, экспорт и тестирование."
        )
        ttk.Label(left, text=info, justify=tk.LEFT, wraplength=335).pack(pady=(0, 12), anchor="w")

        buttons = [
            ("1. Получить Dataset / Series", self.generate_dataset_action),
            ("2. Рассчитать характеристики", self.calculate_statistics_action),
            ("3. Построить линейный график", self.show_line_plot),
            ("4. Построить гистограмму", self.show_histogram),
            ("5. Сформировать DataFrame", self.create_dataframe_action),
            ("6. Показать графики сортировок", self.show_sorted_plot),
            ("7. Сводная информация о DataFrame", self.show_dataframe_summary),
            ("8. Очистка цифрового мусора", self.clean_digital_noise_action),
            ("9. Разделение по признакам", self.split_by_sign_action),
            ("10. Суммарные данные по диапазонам", self.range_summary_action),
            ("11. Диаграмма диапазонов", self.show_range_chart),
            ("12. Сохранить результаты", self.save_results_action),
            ("Очистить окно вывода", self.clear_output),
        ]
        for text, command in buttons:
            ttk.Button(left, text=text, command=command).pack(fill=tk.X, pady=3)

        ttk.Separator(left, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=12)
        self.status_var = tk.StringVar(value="Данные еще не сформированы.")
        ttk.Label(left, textvariable=self.status_var, wraplength=335, foreground="blue").pack(anchor="w")

        ttk.Label(right, text="Окно вывода результатов", font=("Times New Roman", 14, "bold")).pack(
            anchor="w", pady=(0, 6)
        )
        output_frame = ttk.Frame(right)
        output_frame.pack(fill=tk.BOTH, expand=True)

        self.text = tk.Text(output_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(output_frame, orient=tk.VERTICAL, command=self.text.yview)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.configure(yscrollcommand=scroll.set)

        self.graph_frame = ttk.Frame(right)
        self.graph_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.write_output(
            "Программа готова к работе.\n"
            "Сначала нажмите «1. Получить Dataset / Series», затем выполняйте остальные операции.\n"
            "Кнопка очистки использует специальный демонстрационный набор с цифровым мусором."
        )

    def write_output(self, text: object = "") -> None:
        value = str(text)
        self.text.insert(tk.END, value + "\n")
        self.text.see(tk.END)
        print(value)

    def clear_output(self) -> None:
        self.text.delete("1.0", tk.END)
        self._clear_graph()
        self.status_var.set("Окно вывода очищено.")

    def _clear_graph(self) -> None:
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
        for widget in self.graph_frame.winfo_children():
            widget.destroy()

    def _show_figure(self, figure) -> None:
        self._clear_graph()
        self.canvas = FigureCanvasTkAgg(figure, master=self.graph_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        plt.close(figure)

    def _require_series(self) -> bool:
        if self.series is None:
            messagebox.showwarning("Нет данных", "Сначала сформируйте Dataset первой кнопкой.")
            return False
        return True

    def generate_dataset_action(self) -> None:
        self.series = generate_dataset()
        self.dataframe = None
        self.statistics = None
        self.group_table = None
        self.range_table = None
        self.write_output("=" * 90)
        self.write_output("1. ПОЛУЧЕНИЕ DATASET / SERIES")
        self.write_output("Сгенерирован набор из 1000 целых чисел в диапазоне [-10000; 10000].")
        self.write_output("Первые 20 значений Series:")
        self.write_output(self.series.head(20).to_string())
        self.write_output(f"Размер Series: {self.series.size} элементов.")
        self.write_output(f"Тип объекта: {type(self.series)}")
        self.status_var.set("Dataset сформирован: 1000 значений.")

    def calculate_statistics_action(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        self.statistics = calculate_statistics(self.series)
        self.write_output("=" * 90)
        self.write_output(format_statistics(self.statistics).rstrip())
        self.status_var.set("Статистические характеристики рассчитаны.")

    def show_line_plot(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        self._show_figure(build_line_plot(self.series))
        self.write_output("Построен линейный график исходного Series.")
        self.status_var.set("Линейный график построен.")

    def show_histogram(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        rounded = self.series.apply(round_to_hundreds)
        self._show_figure(build_histogram(rounded))
        self.write_output("Построена гистограмма значений, округленных до сотен.")
        self.status_var.set("Гистограмма построена.")

    def create_dataframe_action(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        self.dataframe = create_dataframe(self.series)
        self.write_output("=" * 90)
        self.write_output("5. ФОРМИРОВАНИЕ DATAFRAME")
        self.write_output(self.dataframe.head(25).to_string(index=True))
        self.status_var.set("DataFrame сформирован.")

    def show_sorted_plot(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        if self.dataframe is None:
            self.dataframe = create_dataframe(self.series)
        self._show_figure(build_sorted_plot(self.dataframe))
        self.write_output("Построены графики сортировки по возрастанию и убыванию.")
        self.status_var.set("Графики сортировок построены.")

    def show_dataframe_summary(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        if self.dataframe is None:
            self.dataframe = create_dataframe(self.series)
        buffer = io.StringIO()
        self.dataframe.info(buf=buffer)
        self.write_output("=" * 90)
        self.write_output("7. СВОДНАЯ ИНФОРМАЦИЯ О DATAFRAME")
        self.write_output(buffer.getvalue())
        self.write_output("Пропущенные значения по столбцам:")
        self.write_output(self.dataframe.isna().sum().to_string())
        self.write_output("Описательная статистика:")
        self.write_output(self.dataframe.describe().to_string())
        self.status_var.set("Сводная информация получена.")

    def clean_digital_noise_action(self) -> None:
        dirty_values = create_demo_dirty_dataset()
        self.cleaning_result = clean_digital_noise(dirty_values)
        result = self.cleaning_result
        self.write_output("=" * 90)
        self.write_output("8. ОЧИСТКА ДАННЫХ ОТ ЦИФРОВОГО МУСОРА")
        self.write_output(f"Исходный демонстрационный набор: {dirty_values}")
        self.write_output(f"Количество элементов до очистки: {result.original_count}")
        self.write_output(f"Пустых значений: {result.empty_count}")
        self.write_output(f"Нечисловых значений: {result.non_numeric_count}")
        self.write_output(f"Нецелых значений: {result.non_integer_count}")
        self.write_output(f"Значений вне диапазона: {result.out_of_range_count}")
        self.write_output(f"Количество элементов после очистки: {len(result.cleaned)}")
        self.write_output("Очищенный набор:")
        self.write_output(result.cleaned.to_list())
        self.write_output("Удаленные элементы и причины:")
        self.write_output(result.removed.to_string(index=False))
        self.status_var.set("Цифровой мусор обнаружен и удален.")

    def split_by_sign_action(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        self.group_table = split_by_sign(self.series)
        self.write_output("=" * 90)
        self.write_output("9. РАЗДЕЛЕНИЕ ДАННЫХ ПО ПРИЗНАКАМ")
        self.write_output(self.group_table.to_string(index=False))
        self.status_var.set("Данные разделены по признакам.")

    def range_summary_action(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        self.range_table = calculate_range_summary(self.series)
        self.write_output("=" * 90)
        self.write_output("10. СУММАРНЫЕ ДАННЫЕ ПО ДИАПАЗОНАМ")
        self.write_output(self.range_table.to_string(index=False))
        self.status_var.set("Сводка по диапазонам рассчитана.")

    def show_range_chart(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        if self.range_table is None:
            self.range_table = calculate_range_summary(self.series)
        self._show_figure(build_range_bar_chart(self.range_table))
        self.write_output("Построена диаграмма количества элементов по диапазонам.")
        self.status_var.set("Диаграмма диапазонов построена.")

    def save_results_action(self) -> None:
        if not self._require_series():
            return
        assert self.series is not None
        directory = filedialog.askdirectory(title="Выберите папку для сохранения результатов")
        if not directory:
            return
        if self.statistics is None:
            self.statistics = calculate_statistics(self.series)
        if self.cleaning_result is None:
            self.cleaning_result = clean_digital_noise(create_demo_dirty_dataset())
        paths = save_analysis_results(directory, self.series, self.statistics, self.cleaning_result)
        self.write_output("=" * 90)
        self.write_output("12. СОХРАНЕНИЕ РЕЗУЛЬТАТОВ")
        for name, path in paths.items():
            self.write_output(f"Сохранено [{name}]: {Path(path).resolve()}")
        self.status_var.set("Результаты успешно сохранены.")
        messagebox.showinfo("Готово", "Таблицы, статистика и графики сохранены.")


def main() -> None:
    root = tk.Tk()
    SimpleAnalysisApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
