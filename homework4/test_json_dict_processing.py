"""Тесты для json_dict_processing.py"""

from json_dict_processing import (
    extract_nested_value,
    process_dictionary_with_config,
    process_list_of_dicts_with_config,
    create_processor,
)


#Тесты для функции extract_nested_value:

def test_extract_nested_value_deep_path():
    """Тест на большую вложенность."""
    data = {'a': {'b': {'c': 13}}}
    assert extract_nested_value(data, ['a', 'b', 'c']) == 13


def test_extract_nested_value_return_middle_object():
    """Тест на неполное разворачивание словаря."""
    data = {'a': {'b': 13}}
    assert extract_nested_value(data, ['a']) == {'b': 13}


def test_extract_nested_value_list_index():
    """Тест значение - список и обращение через индекс."""
    data = {'a': [{'b': 3}, {'c': 13}]}
    assert extract_nested_value(data, ['a', 1, 'c']) == 13


def test_extract_nested_value_list_index_out_of_range():
    """Тест значение - список и обращение через индекс вне."""
    data = {'a': [{'b': 13}]}
    assert extract_nested_value(data, ['a', 3, 'b']) is None


def test_extract_nested_value_list_with_str_key():
    """Тест значение - список и обращение неизвестный ключ."""
    data = {'a': [1, 3]}
    assert extract_nested_value(data, ['a', 'b']) is None


def test_extract_nested_value_empty_path():
    """Тест пустой список ключей для раскрытия."""
    data = {'a': 13}
    assert extract_nested_value(data, []) == data


def test_extract_nested_value_wrong_key():
    """Тест на неправильный ключ в списке."""
    data = {'a': {'b': 13}}
    assert extract_nested_value(data, ['a', 'c']) is None
    assert extract_nested_value(data, ['c', 'b']) is None


def test_extract_nested_value_none_in_the_middle():
    """Тест на неопределенный ключ в середине."""
    data = {'a': None}
    assert extract_nested_value(data, ['a', 'b']) is None


def test_extract_nested_value_stops_container():
    """Тест на строку, которая дальше не раскрывается."""
    data = {'a': 'text'}
    assert extract_nested_value(data, ['a', 'b']) is None


#Тесты для функции process_dictionary_with_config:

def test_process_dictionary_raw_attribute():
    """Тест атрибут извлекается по вложенному пути без обработки."""
    data = {'a': {'b': 'c'}}
    config = {'b': ['a', 'b']}
    assert process_dictionary_with_config(data, config) == {'b': 'c'}


def test_process_dictionary_mixed_config():
    """Тест смешанный конфиг: сырые, обработанные и пустые атрибуты вместе."""
    data = {'id': '13', 'info': {'name': 'Vova', 'born': '2004-05-31'}}
    config = {
        'id': (['id'], int),
        'name': ['info', 'name'],
        'born_year': (['info', 'born'], lambda date: int(date[:4])),
        'country': ['info', 'country'],
    }
    assert process_dictionary_with_config(data, config) == {
        'id': 13,
        'name': 'Vova',
        'born_year': 2004,
        'country': None,
    }


def test_process_dictionary_result_is_flat_and_has_all_config_keys():
    """Тест на плоский результат, содержащий все ключи конфига по порядку."""
    config = {'a': ['x'], 'b': ['y'], 'c': (['z'], str)}
    result = process_dictionary_with_config({}, config)
    assert list(result.keys()) == ['a', 'b', 'c']


def test_process_dictionary_attribute_with_function():
    """Тест атрибут с функцией обработки преобразется и тип сохраняется."""
    data = {'a': '13'}
    config = {'a': (['a'], int)}
    result = process_dictionary_with_config(data, config)
    assert result == {'a': 13}
    assert isinstance(result['a'], int)


def test_process_dictionary_missing_attribute_is_none():
    """Тест отсутствющий атрибут по пути дает None."""
    data = {'a': 13}
    config = {'x': ['no', 'such', 'path']}
    assert process_dictionary_with_config(data, config) == {'x': None}


def test_process_dictionary_function_not_called_for_missing_value():
    """Тест обработчик не вызывается при отсутствии значения."""
    data = {}
    config = {'a': (['a'], int)}
    assert process_dictionary_with_config(data, config) == {'a': None}


#Тесты для функции process_list_of_dicts_with_config:

def test_process_list_of_dicts_empty_and_none():
    """Тест пустой список и None дают пустой список."""
    config = {'a': ['a']}
    assert process_list_of_dicts_with_config([], config) == []
    assert process_list_of_dicts_with_config(None, config) == []


def test_process_list_of_dicts():
    """Тест конфиг применяется к каждому словарю списка."""
    data = [{'a': '3'}, {'a': '13'}]
    config = {'a': (['a'], int)}
    assert process_list_of_dicts_with_config(data, config) == [
        {'a': 3},
        {'a': 13},
    ]


#Тесты для функции create_processor:

def test_create_processor_matches_direct_call():
    """Тест на эквивалентность процессора из create_processor и прямого вызова функции."""
    config = {'name': ['a', 'b']}
    data = {'a': {'b': 'value'}}
    processor = create_processor(config, list_processor=False)
    assert processor(data) == process_dictionary_with_config(data, config)


def test_create_processor_keeps_configs_independent():
    """Тест для процессоров, созданные разными конфигами на независимость."""
    first = create_processor({'x': ['a']})
    second = create_processor({'x': ['b']})
    data = {'a': 1, 'b': 13}
    assert first(data) == {'x': 1}
    assert second(data) == {'x': 13}


def test_create_processor_dict_mode():
    """Тест на обработку одного словаря."""
    config = {'a': (['a'], int)}
    processor = create_processor(config)
    assert processor({'a': '13'}) == {'a': 13}


def test_create_processor_list_mode():
    """Тест на обработку списка словарей."""
    config = {'a': (['a'], int)}
    processor = create_processor(config, list_processor=True)
    assert processor([{'a': '1'}, {'a': '13'}]) == [{'a': 1}, {'a': 13}]
    