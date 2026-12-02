"""Тесты для atribute_manager.py"""

from atribute_manager import (
    add_attribute,
    add_attributes,
    remove_attribute,
    remove_attributes,
)


DATA = [
    {'name': 'Alice', 'age': 25},
    {'name': 'Bob', 'age': 30},
]


#Тесты для функции add_attribute:

def test_add_attribute_computes_from_record():
    """Тест, что новое поле считается функцией от записи."""
    result = add_attribute(DATA, 'is_adult', lambda record: record['age'] >= 18)
    assert result == [
        {'name': 'Alice', 'age': 25, 'is_adult': True},
        {'name': 'Bob', 'age': 30, 'is_adult': True},
    ]


def test_add_attribute_does_not_change_original():
    """Тест, что исходные данные не меняются."""
    add_attribute(DATA, 'x', lambda record: 1)
    assert DATA == [
        {'name': 'Alice', 'age': 25},
        {'name': 'Bob', 'age': 30},
    ]


def test_add_attribute_existing_field_raises():
    """Тест, что без overwrite существующее поле не затирается."""
    try:
        add_attribute(DATA, 'age', lambda record: 0)
    except ValueError:
        return
    assert False, "ожидался ValueError"


def test_add_attribute_overwrite():
    """Тест, что с overwrite=True существующее поле перезаписывается."""
    result = add_attribute(DATA, 'age', lambda record: 0, overwrite=True)
    assert [record['age'] for record in result] == [0, 0]


def test_add_attribute_empty_data():
    """Тест на пустой список."""
    assert not add_attribute([], 'x', lambda record: 1)


#Тесты для функции add_attributes:

def test_add_attributes_several_fields():
    """Тест на добавление нескольких полей сразу."""
    result = add_attributes(DATA, {
        'double_age': lambda record: record['age'] * 2,
        'upper_name': lambda record: record['name'].upper(),
    })
    assert result[0] == {
        'name': 'Alice', 'age': 25, 'double_age': 50, 'upper_name': 'ALICE',
    }


def test_add_attributes_can_use_previous_field():
    """Тест, что следующее поле может использовать предыдущее."""
    result = add_attributes(DATA, {
        'double_age': lambda record: record['age'] * 2,
        'quad_age': lambda record: record['double_age'] * 2,
    })
    assert result[1]['quad_age'] == 120


#Тесты для функций remove_attribute и remove_attributes:

def test_remove_attribute():
    """Тест на удаление одного поля."""
    assert remove_attribute(DATA, 'age') == [{'name': 'Alice'}, {'name': 'Bob'}]


def test_remove_attribute_missing_field():
    """Тест, что удаление несуществующего поля ничего не ломает."""
    assert remove_attribute(DATA, 'x') == DATA


def test_remove_attribute_does_not_change_original():
    """Тест, что исходные данные не меняются при удалении."""
    remove_attribute(DATA, 'age')
    assert 'age' in DATA[0]


def test_remove_attributes_several_fields():
    """Тест на удаление нескольких полей."""
    assert remove_attributes(DATA, ['name', 'age']) == [{}, {}]
    