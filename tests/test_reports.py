"""Тесты для модуля reports и formatters."""

import pytest

from src.readers import Product
from src.reports import (
    AverageRatingReport,
    ReportRegistry,
    ReportStrategy,
    generate_report
)
from src.formatters import TableFormatter, format_report


class TestAverageRatingReport:
    """Тесты для класса AverageRatingReport."""

    def test_generate_empty_products(self):
        """Тест генерации отчета с пустым списком продуктов."""
        report = AverageRatingReport()
        result = report.generate([])

        assert result == []

    def test_generate_single_brand(self):
        """Тест генерации отчета с одним брендом."""
        products = [
            Product("iPhone 15", "apple", 999, 4.8),
            Product("MacBook Pro", "apple", 2499, 4.9),
        ]
        report = AverageRatingReport()
        result = report.generate(products)

        assert len(result) == 1
        assert result[0]['brand'] == 'apple'
        assert result[0]['rating'] == 4.85  # (4.8 + 4.9) / 2

    def test_generate_multiple_brands(self):
        """Тест генерации отчета с несколькими брендами."""
        products = [
            Product("iPhone 15", "apple", 999, 4.8),
            Product("MacBook Pro", "apple", 2499, 4.9),
            Product("Galaxy S24", "samsung", 899, 4.7),
            Product("Galaxy Tab", "samsung", 699, 4.5),
            Product("Redmi Note", "xiaomi", 249, 4.3),
        ]
        report = AverageRatingReport()
        result = report.generate(products)

        assert len(result) == 3

        # Проверка сортировки по убыванию рейтинга
        assert result[0]['brand'] == 'apple'
        assert result[0]['rating'] == 4.85
        assert result[1]['brand'] == 'samsung'
        assert result[1]['rating'] == 4.6
        assert result[2]['brand'] == 'xiaomi'
        assert result[2]['rating'] == 4.3

    def test_get_columns(self):
        """Тест получения списка колонок."""
        report = AverageRatingReport()
        columns = report.get_columns()

        assert columns == ['brand', 'rating']

    def test_rating_rounding(self):
        """Тест округления рейтинга до 2 знаков после запятой."""
        products = [
            Product("Product 1", "test", 100, 4.666),
            Product("Product 2", "test", 100, 4.333),
        ]
        report = AverageRatingReport()
        result = report.generate(products)

        assert result[0]['rating'] == 4.5  # (4.666 + 4.333) / 2 = 4.4995 -> 4.5


class TestReportRegistry:
    """Тесты для класса ReportRegistry."""

    def test_get_registered_report(self):
        """Тест получения зарегистрированного отчета."""
        report = ReportRegistry.get_report("average-rating")

        assert isinstance(report, AverageRatingReport)

    def test_get_unregistered_report(self):
        """Тест получения незарегистрированного отчета."""
        with pytest.raises(ValueError) as exc_info:
            ReportRegistry.get_report("non-existent-report")

        assert "не поддерживается" in str(exc_info.value)

    def test_get_available_reports(self):
        """Тест получения списка доступных отчетов."""
        available = ReportRegistry.get_available_reports()

        assert isinstance(available, list)
        assert "average-rating" in available

    def test_is_registered(self):
        """Тест проверки регистрации отчета."""
        assert ReportRegistry.is_registered("average-rating") is True
        assert ReportRegistry.is_registered("non-existent") is False

    def test_register_custom_report(self):
        """Тест регистрации кастомного отчета."""

        @ReportRegistry.register("test-custom-report")
        class CustomReport(ReportStrategy):
            def generate(self, products):
                return [{"test": "data"}]

            def get_columns(self):
                return ["test"]

        assert ReportRegistry.is_registered("test-custom-report")
        report = ReportRegistry.get_report("test-custom-report")
        assert isinstance(report, CustomReport)

        # Очистка после теста
        ReportRegistry._reports.pop("test-custom-report", None)

    def test_register_non_strategy_class(self):
        """Тест регистрации класса, не наследующего ReportStrategy."""
        with pytest.raises(TypeError):
            @ReportRegistry.register("invalid-report")
            class InvalidReport:
                pass


class TestGenerateReport:
    """Тесты для функции generate_report."""

    def test_generate_average_rating_report(self):
        """Тест генерации отчета через вспомогательную функцию."""
        products = [
            Product("iPhone 15", "apple", 999, 4.8),
            Product("Galaxy S24", "samsung", 899, 4.7),
        ]

        data, columns = generate_report("average-rating", products)

        assert len(data) == 2
        assert columns == ['brand', 'rating']

    def test_generate_nonexistent_report(self):
        """Тест генерации несуществующего отчета."""
        products = [Product("iPhone 15", "apple", 999, 4.8)]

        with pytest.raises(ValueError):
            generate_report("nonexistent-report", products)


class TestTableFormatter:
    """Тесты для класса TableFormatter."""

    def test_format_empty_data(self):
        """Тест форматирования пустых данных."""
        formatter = TableFormatter(['brand', 'rating'])
        result = formatter.format([])

        assert "Нет данных для отображения" in result

    def test_format_with_data(self):
        """Тест форматирования данных с нумерацией."""
        formatter = TableFormatter(['brand', 'rating'])
        data = [
            {'brand': 'apple', 'rating': 4.85},
            {'brand': 'samsung', 'rating': 4.6},
        ]
        result = formatter.format(data, add_numbering=True)

        # Проверяем наличие данных в выводе
        assert 'apple' in result
        assert 'samsung' in result
        assert '4.85' in result
        assert '4.6' in result
        # Проверяем наличие нумерации
        assert '1' in result
        assert '2' in result

    def test_format_without_numbering(self):
        """Тест форматирования без нумерации."""
        formatter = TableFormatter(['brand', 'rating'])
        data = [
            {'brand': 'apple', 'rating': 4.85},
        ]
        result = formatter.format(data, add_numbering=False)

        assert 'apple' in result
        assert '4.85' in result

    def test_format_float_values(self):
        """Тест форматирования float значений."""
        formatter = TableFormatter(['brand', 'rating'])
        data = [
            {'brand': 'test', 'rating': 4.123456},
        ]
        result = formatter.format(data, add_numbering=False)

        # Проверяем, что число округлено до 2 знаков
        assert '4.12' in result


class TestFormatReport:
    """Тесты для функции format_report."""

    def test_format_report_with_data(self):
        """Тест форматирования отчета."""
        data = [
            {'brand': 'apple', 'rating': 4.85},
            {'brand': 'samsung', 'rating': 4.6},
        ]
        columns = ['brand', 'rating']

        result = format_report(data, columns, add_numbering=True)

        assert 'apple' in result
        assert 'samsung' in result
        assert '4.85' in result

    def test_format_report_empty_data(self):
        """Тест форматирования пустого отчета."""
        result = format_report([], ['brand', 'rating'], add_numbering=True)

        assert "Нет данных для отображения" in result
