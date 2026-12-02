"""
Вспомогательные функции для работы со списками плоских словарей
(аналоги простейших операций SQL).

Функции:
- filter_dataset(data, conditions): фильтрация (аналог WHERE).

- group_by_attributes(data, attributes): группировка по значениям
полей (аналог GROUP BY), ключи результата - кортежи.

- apply_aggregation(groups, aggregation, field=None): применяет
агрегацию из aggregations.py к каждой группе.

- explode_attribute(data, attribute): разворачивает поле-список
в отдельные записи (аналог pandas.explode).

- count_missing_values(data): считает пропуски по каждому полю.

- flatten_single_keys(groups): превращает ключи-кортежи из одного
элемента в обычные значения, например ('USA',) -> 'USA'.
"""


from typing import Any, Callable, Optional


def filter_dataset(data: list[dict], conditions: dict) -> list[dict]:
    """Оставляет записи, которые удовлетворяют всем условиям."""
    def matches(record: dict) -> bool:
        for field, condition in conditions.items():
            value = record.get(field)
            if callable(condition):
                if not condition(value):
                    return False
            elif value != condition:
                return False
        return True

    return [record for record in data if matches(record)]


def group_by_attributes(
    data: list[dict], attributes: list[str]
) -> dict[tuple, list[dict]]:
    """Группирует записи по значениям полей attributes."""
    groups = {}
    for record in data:
        key = tuple(record.get(attribute) for attribute in attributes)
        groups.setdefault(key, []).append(record)
    return groups


def apply_aggregation(
    groups: dict[tuple, list[dict]],
    aggregation: Callable[[list[dict], Optional[str]], Any],
    field: Optional[str] = None,
) -> dict[tuple, Any]:
    """Применяет агрегацию к каждой группе и возвращает {ключ: значение}."""
    return {
        key: aggregation(records, field)
        for key, records in groups.items()
    }


def explode_attribute(data: list[dict], attribute: str) -> list[dict]:
    """Разворачивает поле-список: для каждого элемента списка создается
    копия записи, в которой поле равно этому элементу."""
    exploded = []
    for record in data:
        for item in record.get(attribute) or []:
            new_record = dict(record)
            new_record[attribute] = item
            exploded.append(new_record)
    return exploded


def count_missing_values(data: list[dict]) -> dict[str, int]:
    """Считает, сколько раз в каждом поле встретилось None или
    отсутствие поля."""
    fields = []
    for record in data:
        for field in record:
            if field not in fields:
                fields.append(field)
    return {
        field: sum(1 for record in data if record.get(field) is None)
        for field in fields
    }


def flatten_single_keys(groups: dict[tuple, Any]) -> dict:
    """Заменяет ключи-кортежи из одного элемента на сам элемент."""
    flat = {}
    for key, value in groups.items():
        if len(key) != 1:
            raise ValueError(f"Ключ {key} состоит не из одного элемента")
        flat[key[0]] = value
    return flat
