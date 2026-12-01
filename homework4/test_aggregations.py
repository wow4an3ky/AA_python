"""Тесты для aggregations.py"""

from aggregations import (
    get_values,
    count_records,
    count_unique,
    sum_values,
    mean_value,
    median_value,
    min_value,
    max_value,
    top_n,
)


RECORDS = [
    {'name': 'Alice', 'age': 20, 'country': 'USA'},
    {'name': 'Bob', 'age': 30, 'country': 'UK'},
    {'name': 'Charlie', 'age': 70, 'country': 'USA'},
    {'name': 'Dave', 'age': None, 'country': 'USA'},
    {'name': 'Eve', 'country': None},
]


#Тесты для функции get_values:

def test_get_values_skips_none_and_missing():
    """Тест, что None и отсутствующие поля пропускаются."""
    assert get_values(RECORDS, 'age') == [20, 30, 70]


#Тесты для функций подсчета:

def test_count_records_all():
    """Тест на подсчет всех записей без указания поля."""
    assert count_records(RECORDS) == 5


def test_count_records_with_field():
    """Тест на подсчет только записей с заполненным полем."""
    assert count_records(RECORDS, 'age') == 3


def test_count_records_empty():
    """Тест на пустой список."""
    assert count_records([]) == 0


def test_count_unique():
    """Тест на подсчет уникальных значений без учета None."""
    assert count_unique(RECORDS, 'country') == 2


#Тесты для функций sum, mean, median, min, max:

def test_sum_values():
    """Тест на сумму значений поля."""
    assert sum_values(RECORDS, 'age') == 120


def test_mean_value():
    """Тест на среднее значение поля."""
    assert mean_value(RECORDS, 'age') == 40


def test_median_value():
    """Тест, что медиана отличается от среднего."""
    assert median_value(RECORDS, 'age') == 30


def test_median_value_even_count():
    """Тест на медиану при четном числе значений."""
    records = [{'x': 1}, {'x': 2}, {'x': 3}, {'x': 4}]
    assert median_value(records, 'x') == 2.5


def test_min_and_max_value():
    """Тест на минимум и максимум."""
    assert min_value(RECORDS, 'age') == 20
    assert max_value(RECORDS, 'age') == 70


def test_aggregations_without_values_return_none():
    """Тест, что без значений среднее, медиана, min и max дают None."""
    records = [{'x': None}, {}]
    assert mean_value(records, 'x') is None
    assert median_value(records, 'x') is None
    assert min_value(records, 'x') is None
    assert max_value(records, 'x') is None
    assert mean_value([], 'x') is None


def test_sum_values_without_values_is_zero():
    """Тест, что сумма пустого набора равна нулю."""
    assert sum_values([], 'x') == 0


#Тесты для функции top_n:

def test_top_n_largest():
    """Тест на n наибольших значений по убыванию."""
    metrics = {'a': 1, 'b': 5, 'c': 3, 'd': 4}
    assert top_n(metrics, 2) == [('b', 5), ('d', 4)]


def test_top_n_smallest():
    """Тест на n наименьших значений по возрастанию."""
    metrics = {'a': 1, 'b': 5, 'c': 3}
    assert top_n(metrics, 2, largest=False) == [('a', 1), ('c', 3)]


def test_top_n_skips_none():
    """Тест, что значения None не попадают в топ."""
    metrics = {'a': None, 'b': 2}
    assert top_n(metrics, 5) == [('b', 2)]


def test_top_n_more_than_available():
    """Тест, что при n больше размера словаря возвращаются все элементы."""
    assert top_n({'a': 1}, 10) == [('a', 1)]


def test_top_n_tuple_keys():
    """Тест на ключи-кортежи (результат group_by_attributes)."""
    metrics = {('USA',): 3, ('UK',): 7}
    assert top_n(metrics, 1) == [(('UK',), 7)]
    