# Анализ данных о Нобелевских лауреатах

Финальный проект на Python: разбор вложенного JSON с данными о лауреатах Нобелевской премии, преобразование его в плоский список словарей и исследовательский анализ (EDA) без использования pandas.

Проект состоит из двух этапов:

1. **Подготовка данных.** Универсальный механизм обработки вложенных словарей по конфигу и сборка плоского датасета из людей и организаций.
2. **EDA.** Технический анализ данных и две темы: топ стран по числу лауреатов и гендерное распределение лауреатов.

## Структура проекта

```
laureates.json                        #исходные данные (сырой JSON)
main_laureates_countries_task.ipynb   #главный ноутбук: решение и выводы
json_dict_processing.py               #обработка вложенных словарей по конфигу
prizes_configs.py                     #конфиг и процессор призов
laureates_configs.py                  #конфиги и процессоры людей и организаций
dataset_helpers.py                    #фильтрация, группировка, explode и др.
aggregations.py                       #метрики: count, mean, median, min, max, top_n
atribute_manager.py                   #добавление и удаление полей

#тесты к модулям выше     
test_json_dict_processing.py          
test_prizes_configs.py
test_laureates_configs.py
test_dataset_helpers.py
test_aggregations.py
test_atribute_manager.py
```

## Установка и запуск

Нужен **Python 3.10**. Для графиков в ноутбуке нужна библиотека `matplotlib`, остальные модули используют только стандартную библиотеку.

```bash
pip install matplotlib jupyter pytest
```

Запуск ноутбука (файл `laureates.json` должен лежать рядом с ним):

```bash
jupyter notebook main_laureates_countries_task.ipynb
```

После этого выполните `Kernel → Restart & Run All`.

## Запуск тестов

Тесты лежат рядом с модулями и написаны на обычных `assert`. Запуск из корня проекта:

```bash
pytest
```

## Как это работает

### Этап 1. Обработка вложенных словарей

Сырые данные устроены вложенно (например, страна рождения лежит по пути `birth → place → country → en`). Чтобы не писать для каждого поля отдельный код, поля описываются **конфигом**: словарём, где ключ — имя нового поля, а значение — путь к данным (и, при необходимости, функция обработки).

```python
CONFIG = {
    'name': ['knownName', 'en'],                    # взять значение по пути как есть
    'birth_year': (['birth', 'date'], process_year) # взять по пути и обработать функцией
}
```

Правила работы:

- если путь не найден, поле получает значение `None`;
- функция обработки вызывается только для найденных значений;
- один и тот же механизм работает для людей, организаций и призов, меняются только конфиги.

Основные функции `json_dict_processing.py`:
`extract_nested_value(obj, keys)`: достаёт значение из вложенной структуры по цепочке ключей.
`process_dictionary_with_config(dictionary, config)`: применяет конфиг к одному словарю.
`process_list_of_dicts_with_config(list_of_dicts, config)`: применяет конфиг к списку словарей (нужно для призов).
`create_processor(config, list_processor=False)`: возвращает готовый процессор с предзагруженным конфигом.

Дополнительно:
- `prizes_configs.py` содержит `PRIZE_CONFIG` и `prize_processor()`;
- `laureates_configs.py` содержит `PERSON_CONFIG`, `ORG_CONFIG`, `process_year`, а также `process_persons` и `process_orgs`.

Тип лауреата определяется по ключам: если есть `knownName`, то это человек, иначе организация (`orgName`). К каждой записи добавляется поле `type_` (`'person'` или `'org'`).

### Этап 2. Инструменты для анализа

Небольшая «мини-библиотека» для работы со списками словарей (по аналогии с SQL и pandas).

**`dataset_helpers.py`**
`filter_dataset(data, conditions)`: оставляет записи, подходящие под все условия (значение или функция) .
`group_by_attributes(data, attributes)`: группирует записи, ключи групп — кортежи.
`apply_aggregation(groups, aggregation, field)`: применяет метрику к каждой группе 
`explode_attribute(data, attribute)`: разворачивает поле-список в отдельные записи.
`count_missing_values(data)`: считает пропуски по полям.
`flatten_single_keys(groups)`: заменяет ключи вида `('USA',)` на `'USA'`.

**`aggregations.py`**: `count_records`, `count_unique`, `sum_values`, `mean_value`, `median_value`, `min_value`, `max_value`, `top_n`. Значения `None` при расчёте игнорируются.

**`atribute_manager.py`**: `add_attribute`, `add_attributes`, `remove_attribute`, `remove_attributes`. Функции не изменяют исходные данные, а возвращают новый список.


```python
from dataset_helpers import filter_dataset, group_by_attributes, apply_aggregation, flatten_single_keys
from aggregations import count_records, top_n

with_country = filter_dataset(laureates_data, {'country_now': lambda country: country is not None})
groups = group_by_attributes(with_country, ['country_now'])
counts = flatten_single_keys(apply_aggregation(groups, count_records))
print(top_n(counts, 5))
```

## Основные результаты

**Данные**

- 1028 лауреатов: 1000 людей и 28 организаций, всего 1036 присуждений призов.
- Пропуски небольшие: у людей только страна (0,3%), у организаций страна (14,29%) и год основания (3,57%).
- Все `id` уникальны, но нумерация не сплошная: пропущено 42 номера.

**Страны** (по полю `country_now`, то есть стране рождения в современных границах)

- Лидирует США: 306 лауреатов (30%). Следом идут Великобритания, Германия, Франция и Япония, вместе топ-5 даёт 57,4%.
- США первые в 5 категориях из 6, а в литературе лидирует Франция.

**Гендер**

- Женщин-лауреатов 69 (одна из них получила премию дважды), всего 70 присуждений из 1005 присуждений людям.
- Число лауреаток растёт с 1990-х годов, в 1950-х их не было вовсе.
- Больше всего женщин в премии мира и литературе, меньше всего в экономике.

## Ограничения

- `country_now` показывает страну **рождения**, а не страну, где человек вёл научную работу.
- В данных есть лауреаты 2026 года, поэтому «2020-е» охватывают только 2020–2026 годы и при сравнении с другими десятилетиями их нужно трактовать осторожно.
- Лауреаты с отказом (`declined`) и ограниченным призом (`restricted`) учитываются как обычные присуждения.