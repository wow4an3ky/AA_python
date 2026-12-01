"""
Реализация переиспользуемого интерфейса для добавления
и удаления полей в списке плоских словарей.

Функции:
- add_attribute(data, name, function, overwrite=False): добавляет
в каждый словарь поле name, значение которого считается функцией
от всего словаря.

- add_attributes(data, functions, overwrite=False): добавляет
сразу несколько полей, функции задаются словарем
{имя_поля: функция}.

- remove_attribute(data, name): удаляет поле из каждого словаря.

- remove_attributes(data, names): удаляет сразу несколько полей.
"""


from typing import Any, Callable


def add_attribute(
    data: list[dict],
    name: str,
    function: Callable[[dict], Any],
    overwrite: bool = False,
) -> list[dict]:
    """Добавляет в каждый словарь списка поле name = function(словарь)."""
    new_data = []
    for record in data:
        if name in record and not overwrite:
            raise ValueError(f"Поле '{name}' уже существует")
        new_record = dict(record)
        new_record[name] = function(record)
        new_data.append(new_record)
    return new_data


def add_attributes(
    data: list[dict],
    functions: dict[str, Callable[[dict], Any]],
    overwrite: bool = False,
) -> list[dict]:
    """Добавляет несколько полей по словарю {имя_поля: функция}."""
    new_data = data
    for name, function in functions.items():
        new_data = add_attribute(new_data, name, function, overwrite)
    return new_data


def remove_attribute(data: list[dict], name: str) -> list[dict]:
    """Удаляет поле name из каждого словаря"""
    return [
        {key: value for key, value in record.items() if key != name}
        for record in data
    ]


def remove_attributes(data: list[dict], names: list[str]) -> list[dict]:
    """Удаляет несколько полей из каждого словаря."""
    names_to_remove = set(names)
    return [
        {key: value for key, value in record.items() if key not in names_to_remove}
        for record in data
    ]
