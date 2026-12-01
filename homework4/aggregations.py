"""
Функции для расчета метрик по списку плоских словарей.

Все агрегации принимают список словарей и название поля:
aggregation(records, field)
поэтому их можно передавать в apply_aggregation из dataset_helpers.
Значения None при расчете игнорируются.

Функции:
- get_values(records, field): список непустых значений поля.
- count_records(records, field=None): число записей
(или число записей с непустым полем field).
- count_unique(records, field): число уникальных значений поля.
- sum_values, mean_value, median_value, min_value, max_value:
сумма, среднее, медиана, минимум и максимум по полю
(None, если непустых значений нет).
- top_n(metrics, n, largest): n ключей с наибольшими
(или наименьшими) значениями метрики.
"""


import statistics
from typing import Any, Optional


def get_values(records: list[dict], field: str) -> list:
    """Возвращает непустые значения поля из списка словарей."""
    return [
        record[field] for record in records
        if record.get(field) is not None
    ]


def count_records(records: list[dict], field: Optional[str] = None) -> int:
    """Считает записи, в которых указанное field записано."""
    if field is None:
        return len(records)
    return len(get_values(records, field))


def count_unique(records: list[dict], field: str) -> int:
    """Считает уникальные непустые значения поля."""
    return len(set(get_values(records, field)))


def sum_values(records: list[dict], field: str) -> Any:
    """Сумма значений поля (0, если значений нет)."""
    return sum(get_values(records, field))


def mean_value(records: list[dict], field: str) -> Optional[float]:
    """Среднее значение поля или None, если значений нет."""
    values = get_values(records, field)
    return statistics.mean(values) if values else None


def median_value(records: list[dict], field: str) -> Optional[float]:
    """Медиана значений поля или None, если значений нет."""
    values = get_values(records, field)
    return statistics.median(values) if values else None


def min_value(records: list[dict], field: str) -> Any:
    """Минимальное значение поля или None, если значений нет."""
    values = get_values(records, field)
    return min(values) if values else None


def max_value(records: list[dict], field: str) -> Any:
    """Максимальное значение поля или None, если значений нет."""
    values = get_values(records, field)
    return max(values) if values else None


def top_n(metrics: dict, n: int = 5, largest: bool = True) -> list[tuple]:
    """Возвращает n пар (ключ, значение) с наибольшими значениями метрики
    (или с наименьшими, если largest=False)."""
    items = [(key, value) for key, value in metrics.items() if value is not None]
    items.sort(key=lambda item: item[1], reverse=largest)
    return items[:n]
