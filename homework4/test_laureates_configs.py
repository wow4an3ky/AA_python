"""Тесты для laureates_configs.py."""

from laureates_configs import (
    PERSON_CONFIG,
    ORG_CONFIG,
    process_year,
    person_processor,
    org_processor,
    process_persons,
    process_orgs,
)


PRIZE_RAW = {
    'awardYear': '1975',
    'category': {'en': 'Physics'},
    'prizeAmount': 630000,
    'prizeAmountAdjusted': 4304697,
    'prizeStatus': 'received',
}

PRIZE_EXPECTED = {
    'prize_amount': 630000,
    'prize_amount_adjusted': 4304697,
    'award_year': 1975,
    'category_en': 'Physics',
    'prize_status': 'received',
}

PERSON_RAW = {
    'id': '102',
    'knownName': {'en': 'Aage N. Bohr'},
    'gender': 'male',
    'birth': {
        'date': '1922-06-19',
        'place': {
            'country': {'en': 'Denmark'},
            'countryNow': {'en': 'Denmark'},
        },
    },
    'nobelPrizes': [PRIZE_RAW],
}

ORG_RAW = {
    'id': '515',
    'orgName': {'en': 'Institute of International Law'},
    'founded': {
        'date': '1873-09-08',
        'place': {
            'country': {'en': 'Belgium'},
            'countryNow': {'en': 'Belgium'},
        },
    },
    'nobelPrizes': [dict(PRIZE_RAW, awardYear='1904')],
}


#Тесты для функции process_year:

def test_process_year_empty_values():
    """Тест, что None и пустая строка дают None."""
    assert process_year(None) is None
    assert process_year('') is None


def test_process_year_bad_string():
    """Test, что нечисловая строка возвращает None."""
    assert process_year('unknown') is None


def test_process_year_full_date():
    """Тест на извлечение года из полной даты."""
    assert process_year('2004-05-31') == 2004


def test_process_year_only_year():
    """Тест на извлечение года из строки с годом."""
    assert process_year('2004') == 2004


#Тесты для конфигов:

def test_config_person_attributes():
    """Тест на наличие в PERSON_CONFIG атрибутов в нужном порядке."""
    assert list(PERSON_CONFIG.keys()) == [
        'id', 'name', 'gender', 'birth_year',
        'country_birth', 'country_now', 'prizes_relevant',
    ]


def test_config_org_attributes():
    """Тест на наличие в ORG_CONFIG атрибутов в нужном порядке."""
    assert list(ORG_CONFIG.keys()) == [
        'id', 'name', 'founded_year',
        'country_founded', 'country_now', 'prizes_relevant',
    ]


#Тесты для функций person_processor и process_persons:

def test_person_processor_full_record():
    """Тест, что полная запись человека - плоский словарь."""
    expected = {
        'id': 102,
        'name': 'Aage N. Bohr',
        'gender': 'male',
        'birth_year': 1922,
        'country_birth': 'Denmark',
        'country_now': 'Denmark',
        'prizes_relevant': [PRIZE_EXPECTED],
    }
    assert person_processor()(PERSON_RAW) == expected


def test_person_processor_id_is_int():
    """Тест на int в поле id после обработки."""
    assert isinstance(person_processor()(PERSON_RAW)['id'], int)


def test_person_processor_missing_birth_data():
    """Тест на отсутствие birth и заполнением его None, а остальные сохраняются."""
    person = {
        'id': '1',
        'knownName': {'en': 'No Birth'},
        'gender': 'female',
        'nobelPrizes': [PRIZE_RAW],
    }
    result = person_processor()(person)
    assert result['birth_year'] is None
    assert result['country_birth'] is None
    assert result['country_now'] is None
    assert result['name'] == 'No Birth'


def test_person_processor_without_prizes():
    """Тест на отсутствие nobelPrizes и заполнение prizes_relevant None."""
    person = dict(PERSON_RAW)
    del person['nobelPrizes']
    assert person_processor()(person)['prizes_relevant'] is None


def test_process_persons_matches_person_processor():
    """Тест эквивалентности прямого вызова process_persons() и process_persons."""
    assert process_persons(PERSON_RAW) == person_processor()(PERSON_RAW)


#Тесты для функций org_processor и process_orgs:

def test_org_processor_full_record():
    """Тест, что полная запись организации - плоский словарь."""
    expected = {
        'id': 515,
        'name': 'Institute of International Law',
        'founded_year': 1873,
        'country_founded': 'Belgium',
        'country_now': 'Belgium',
        'prizes_relevant': [dict(PRIZE_EXPECTED, award_year=1904)],
    }
    assert org_processor()(ORG_RAW) == expected


def test_org_processor_missing_founded_data():
    """Тест на отсутствие founded и заполнением его None"""
    org = {
        'id': '2',
        'orgName': {'en': 'No Founded'},
        'nobelPrizes': [PRIZE_RAW],
    }
    result = org_processor()(org)
    assert result['founded_year'] is None
    assert result['country_founded'] is None
    assert result['country_now'] is None


def test_process_orgs_matches_org_processor():
    """Тест эквивалентности прямого вызова org_persons() и org_persons."""
    assert process_orgs(ORG_RAW) == org_processor()(ORG_RAW)


def test_person_and_org_results_have_different_keys():
    """Тест на различие наборов полей человека и организации."""
    person_keys = set(process_persons(PERSON_RAW))
    org_keys = set(process_orgs(ORG_RAW))
    assert 'birth_year' in person_keys and 'birth_year' not in org_keys
    assert 'founded_year' in org_keys and 'founded_year' not in person_keys
    