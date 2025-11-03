"""
Модуль для генерации отчетов на основе данных о продуктах.

Использует паттерн Registry для расширяемости - новые отчеты можно добавлять
через декоратор @ReportRegistry.register без изменения существующего кода.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Callable
from collections import defaultdict

from .readers import Product


class ReportStrategy(ABC):
    """Абстрактный класс для стратегии генерации отчета."""

    @abstractmethod
    def generate(self, products: List[Product]) -> List[Dict[str, Any]]:
        """
        Генерирует отчет на основе списка продуктов.

        Args:
            products: Список продуктов

        Returns:
            Список словарей с данными отчета
        """
        pass

    @abstractmethod
    def get_columns(self) -> List[str]:
        """
        Возвращает названия колонок для отчета.

        Returns:
            Список названий колонок
        """
        pass


class AverageRatingReport(ReportStrategy):
    """Отчет по среднему рейтингу брендов."""

    def generate(self, products: List[Product]) -> List[Dict[str, Any]]:
        """
        Генерирует отчет со средним рейтингом по брендам.

        Args:
            products: Список продуктов

        Returns:
            Список словарей с brand и rating, отсортированный по убыванию рейтинга
        """
        if not products:
            return []

        # Группировка по брендам и подсчет среднего рейтинга
        brand_ratings = defaultdict(list)

        for product in products:
            brand_ratings[product.brand].append(product.rating)

        # Вычисление среднего рейтинга для каждого бренда
        result = []
        for brand, ratings in brand_ratings.items():
            avg_rating = sum(ratings) / len(ratings)
            result.append({
                'brand': brand,
                'rating': round(avg_rating, 2)
            })

        # Сортировка по убыванию рейтинга
        result.sort(key=lambda x: x['rating'], reverse=True)

        return result

    def get_columns(self) -> List[str]:
        """Возвращает названия колонок для отчета."""
        return ['brand', 'rating']


class ReportRegistry:
    """
    Реестр отчетов для управления доступными типами отчетов.

    Паттерн Registry позволяет легко добавлять новые отчеты без изменения
    существующего кода - достаточно использовать декоратор @ReportRegistry.register
    """

    _reports: Dict[str, ReportStrategy] = {}

    @classmethod
    def register(cls, name: str) -> Callable:
        """
        Декоратор для регистрации нового отчета.

        Args:
            name: Название отчета

        Returns:
            Декоратор

        Example:
            @ReportRegistry.register("new-report")
            class NewReport(ReportStrategy):
                ...
        """
        def decorator(report_class: type) -> type:
            if not issubclass(report_class, ReportStrategy):
                raise TypeError(f"Класс {report_class.__name__} должен наследоваться от ReportStrategy")

            cls._reports[name] = report_class()
            return report_class

        return decorator

    @classmethod
    def get_report(cls, name: str) -> ReportStrategy:
        """
        Получает экземпляр отчета по имени.

        Args:
            name: Название отчета

        Returns:
            Экземпляр ReportStrategy

        Raises:
            ValueError: Если отчет с таким именем не зарегистрирован
        """
        if name not in cls._reports:
            available = ', '.join(cls.get_available_reports())
            raise ValueError(
                f"Отчет '{name}' не поддерживается. Доступные отчеты: {available}"
            )

        return cls._reports[name]

    @classmethod
    def get_available_reports(cls) -> List[str]:
        """
        Возвращает список доступных отчетов.

        Returns:
            Список названий отчетов
        """
        return list(cls._reports.keys())

    @classmethod
    def is_registered(cls, name: str) -> bool:
        """
        Проверяет, зарегистрирован ли отчет.

        Args:
            name: Название отчета

        Returns:
            True если отчет зарегистрирован, иначе False
        """
        return name in cls._reports


# Регистрация встроенных отчетов
ReportRegistry.register("average-rating")(AverageRatingReport)


def generate_report(report_name: str, products: List[Product]) -> tuple[List[Dict[str, Any]], List[str]]:
    """
    Вспомогательная функция для генерации отчета.

    Args:
        report_name: Название отчета
        products: Список продуктов

    Returns:
        Кортеж (данные отчета, названия колонок)

    Raises:
        ValueError: Если отчет не поддерживается
    """
    report = ReportRegistry.get_report(report_name)
    data = report.generate(products)
    columns = report.get_columns()

    return data, columns
