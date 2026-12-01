"""Тесты для dataset_helpers.py"""

from dataset_helpers import (
    filter_dataset,
    group_by_attributes,
    apply_aggregation,
    explode_attribute,
    count_missing_values,
    flatten_single_keys,
)
from aggregations import count_records, mean_value


DATA = [
    {'name': 'Alice', 'country': 'USA', 'age': 25},
    {'name': 'Bob', 'country': 'UK', 'age': 30},
    {'name': 'Charlie', 'country': 'USA', 'age': 25},
]


#Тесты для функции filter_dataset:

def test_filter_dataset_by_value():
    """Тест на фильтрацию по значению поля."""
    result = filter_dataset(DATA, {'country': 'USA'})
    assert [record['name'] for record in result] == ['Alice', 'Charlie']


def test_filter_dataset_by_function():
    """Тест на фильтрацию по функции-условию."""
    result = filter_dataset(DATA, {'age': lambda age: age > 26})
    assert [record['name'] for record in result] == ['Bob']


def test_filter_dataset_several_conditions_are_and():
    """Тест, что несколько условий объединяются через И."""
    result = filter_dataset(DATA, {'country': 'USA', 'age': 25})
    assert len(result) == 2
    result = filter_dataset(DATA, {'country': 'UK', 'age': 25})
    assert result == []


def test_filter_dataset_missing_field_gets_none():
    """Тест, что для отсутствующего поля функция получает None."""
    result = filter_dataset(DATA, {'gender': lambda gender: gender is None})
    assert len(result) == 3


def test_filter_dataset_no_conditions_returns_all():
    """Тест, что без условий возвращаются все записи."""
    assert filter_dataset(DATA, {}) == DATA


def test_filter_dataset_does_not_change_original():
    """Тест, что исходный список не меняется."""
    filter_dataset(DATA, {'country': 'UK'})
    assert len(DATA) == 3


#Тесты для функции group_by_attributes:

def test_group_by_one_attribute_keys_are_tuples():
    """Тест, что при одном поле ключ - кортеж из одного элемента."""
    groups = group_by_attributes(DATA, ['country'])
    assert set(groups.keys()) == {('USA',), ('UK',)}
    assert len(groups[('USA',)]) == 2


def test_group_by_two_attributes():
    """Тест на группировку по двум полям (пример из задания)."""
    groups = group_by_attributes(DATA, ['country', 'age'])
    assert groups == {
        ('USA', 25): [DATA[0], DATA[2]],
        ('UK', 30): [DATA[1]],
    }


def test_group_by_missing_field_gives_none_key():
    """Тест, что отсутствующее поле дает None в ключе."""
    groups = group_by_attributes(DATA, ['gender'])
    assert list(groups.keys()) == [(None,)]


def test_group_by_empty_data():
    """Тест на пустой список."""
    assert not group_by_attributes([], ['country'])


#Тесты для функции apply_aggregation:

def test_apply_aggregation_count():
    """Тест на подсчет записей в каждой группе."""
    groups = group_by_attributes(DATA, ['country'])
    assert apply_aggregation(groups, count_records) == {('USA',): 2, ('UK',): 1}


def test_apply_aggregation_mean_with_field():
    """Тест на среднее по полю в каждой группе."""
    groups = group_by_attributes(DATA, ['country'])
    assert apply_aggregation(groups, mean_value, 'age') == {
        ('USA',): 25,
        ('UK',): 30,
    }


#Тесты для функции explode_attribute:

def test_explode_attribute_makes_record_per_item():
    """Тест, что на каждый элемент списка создается своя запись."""
    data = [{'name': 'A', 'prizes': [1, 2]}, {'name': 'B', 'prizes': [3]}]
    assert explode_attribute(data, 'prizes') == [
        {'name': 'A', 'prizes': 1},
        {'name': 'A', 'prizes': 2},
        {'name': 'B', 'prizes': 3},
    ]


def test_explode_attribute_skips_empty():
    """Тест, что записи с пустым списком или None пропускаются."""
    data = [{'prizes': []}, {'prizes': None}, {}]
    assert not explode_attribute(data, 'prizes')


def test_explode_attribute_does_not_change_original():
    """Тест, что исходные записи сохраняют список."""
    data = [{'name': 'A', 'prizes': [1, 2]}]
    explode_attribute(data, 'prizes')
    assert data == [{'name': 'A', 'prizes': [1, 2]}]


#Тесты для функции count_missing_values:

def test_count_missing_values():
    """Тест на подсчет None и отсутствующих полей."""
    data = [{'a': 1, 'b': None}, {'a': None}, {'a': 3, 'b': 2}]
    assert count_missing_values(data) == {'a': 1, 'b': 2}


def test_count_missing_values_empty():
    """Тест на пустой список."""
    assert count_missing_values([]) == {}


#Тесты для функции flatten_single_keys:

def test_flatten_single_keys():
    """Тест на замену кортежей из одного элемента значениями."""
    assert flatten_single_keys({('USA',): 2, ('UK',): 1}) == {'USA': 2, 'UK': 1}


def test_flatten_single_keys_wrong_length_raises():
    """Тест, что ключ из двух элементов вызывает ValueError."""
    try:
        flatten_single_keys({('USA', 25): 2})
    except ValueError:
        return
    assert False, "ожидался ValueError"
    