"""
Реализация высокоуровневого фукнционала
для решения задач обработки вложенных json-словарей

Функции:
- extract_nested_value(obj, keys): извлекает значение из 
вложенных структур данных по цепочке ключей.

- process_dictionary_with_config(dictionary, config): обрабатывает
один словарь согласно словару-конфигу.

-process_list_of_dicts_with_config(list_of_dicts, config): 
обрабатывает список словарей, эта функция нужна чтобы 
обработать список призов.

-create_processor(config, list_processor=False): создает 
готовый процессор с предзагруженной конфигурацией. В случае, 
если list_processor == True, внутрь процессора подается 
process_list_of_dicts_with_config, 
иначе process_dictionary_with_config.

Форматы конфига:
{
    'атрибут_который_берем_сырым': ['путь', 'к', 'данным'],  
    'атрибут_который_нужно_обработать': 
    (['путь', 'к', 'данным'], функция_обработки)
}
"""


from typing import Any, Union, Callable


def extract_nested_value(obj: Union[dict, list], keys: list) -> Any:
    """Достает значение из вложенной структуры по цепочке ключей."""
    current = obj
    for key in keys:
        if current is None:
            return None
        if isinstance(current, dict):
            current = current.get(key)
        elif isinstance(current, list):
            try:
                current = current[key]
            except (IndexError, TypeError):
                return None
        else:
            return None
    return current


def process_dictionary_with_config(dictionary: dict, config: dict) -> dict:
    """Применяет конфиг к одному словарю."""
    result = {}
    for attribute, path_with_func in config.items():
        if isinstance(path_with_func, tuple):
            path, processor = path_with_func
            raw_value = extract_nested_value(dictionary, path)
            if raw_value is not None:
                result[attribute] = processor(raw_value)
            else:
                result[attribute] = None
        else:
            result[attribute] = extract_nested_value(dictionary, path_with_func)
    return result


def process_list_of_dicts_with_config(
    list_of_dicts: list[dict], config: dict
) -> list[dict]:
    """Применяет конфиг к каждому словарю из списка."""
    if not list_of_dicts:
        return []
    return [
        process_dictionary_with_config(one_dict, config)
        for one_dict in list_of_dicts
    ]


def create_processor(
    config: dict, list_processor: bool = False
) -> Callable[[Any], Any]:
    """Возвращает функцию-процессор с примененным конфигом."""
    if list_processor:
        def processor(data):
            return process_list_of_dicts_with_config(data, config)
    else:
        def processor(data):
            return process_dictionary_with_config(data, config)
    return processor
