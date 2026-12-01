"""
Создание конфигов для людей-лауреатов и организаций-лауреатов,
а также вспомогательные функции и фабрики процессоров.
"""


from json_dict_processing import create_processor
from prizes_configs import prize_processor


def process_year(year_string):
    """Извлекает год из строки даты формата 'YYYY-MM-DD'."""
    if not year_string:
        return None
    try:
        return int(str(year_string)[:4])
    except ValueError:
        return None


#process_year должна быть объявлена выше конфигов:
#prize_processor() импортирует ее из этого модуля
#при создании PERSON_CONFIG и ORG_CONFIG.
PERSON_CONFIG = {
    'id': (['id'], int),
    'name': ['knownName', 'en'],
    'gender': ['gender'],
    'birth_year': (['birth', 'date'], process_year),
    'country_birth': ['birth', 'place', 'country', 'en'],
    'country_now': ['birth', 'place', 'countryNow', 'en'],
    'prizes_relevant': (['nobelPrizes'], prize_processor()),
}


ORG_CONFIG = {
    'id': (['id'], int),
    'name': ['orgName', 'en'],
    'founded_year': (['founded', 'date'], process_year),
    'country_founded': ['founded', 'place', 'country', 'en'],
    'country_now': ['founded', 'place', 'countryNow', 'en'],
    'prizes_relevant': (['nobelPrizes'], prize_processor()),
}


def person_processor():
    """Создает процессор для данных о людях-лауреатах."""
    return create_processor(PERSON_CONFIG, list_processor=False)


def org_processor():
    """Создает процессор для данных о организациях-лауреатах."""
    return create_processor(ORG_CONFIG, list_processor=False)


#Процессоры создаются 1 раз, чтобы не собирать
#их заново для каждого лауреата.
_PERSON_PROCESSOR = person_processor()
_ORG_PROCESSOR = org_processor()


def process_persons(person_dict: dict) -> dict:
    """Обрабатывает словарь одного человека-лауреата."""
    return _PERSON_PROCESSOR(person_dict)


def process_orgs(org_dict: dict) -> dict:
    """Обрабатывает словарь одной организации-лауреата."""
    return _ORG_PROCESSOR(org_dict)
