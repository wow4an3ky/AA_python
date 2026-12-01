"""Тесты для prizes_configs.py."""

from prizes_configs import PRIZE_CONFIG, prize_processor


PRIZE_RAW = {
    'awardYear': '2001',
    'category': {'en': 'Economic Sciences', 'no': 'Økonomi'},
    'prizeAmount': 10000000,
    'prizeAmountAdjusted': 15547541,
    'prizeStatus': 'received',
    'motivation': {'en': 'for something'},
}

PRIZE_EXPECTED = {
    'prize_amount': 10000000,
    'prize_amount_adjusted': 15547541,
    'award_year': 2001,
    'category_en': 'Economic Sciences',
    'prize_status': 'received',
}


#Тесты функции prize_processor:

def test_prize_processor_empty_and_none():
    """Тест, что пустой список и None дают пустой список."""
    processor = prize_processor()
    assert processor([]) == []
    assert processor(None) == []


def test_prize_processor_missing_fields_become_none():
    """Тест на заполнение пустых полей - None, а остальных - обработка."""
    result = prize_processor()([{'awardYear': '2004'}])
    assert result == [{
        'prize_amount': None,
        'prize_amount_adjusted': None,
        'award_year': 2004,
        'category_en': None,
        'prize_status': None,
    }]


def test_prize_processor_single_prize():
    """Тест обработки одного приза в плоский словарь."""
    processor = prize_processor()
    assert processor([PRIZE_RAW]) == [PRIZE_EXPECTED]


def test_prize_processor_award_year_is_int():
    """Тест проверка типа данных в award_year после обработки."""
    result = prize_processor()([PRIZE_RAW])
    assert isinstance(result[0]['award_year'], int)


def test_prize_processor_several_prizes_keep_order():
    """Тест сохранения порядка и статуса при обработки нескольких призов."""
    second_prize = dict(PRIZE_RAW, awardYear='1975', prizeStatus='declined')
    result = prize_processor()([PRIZE_RAW, second_prize])
    assert [prize['award_year'] for prize in result] == [2001, 1975]
    assert result[1]['prize_status'] == 'declined'


#Тесты с PRIZE_CONFIG

def test_config_prize_has_expected_attributes():
    """Тест на наличие в PRIZE_CONFIG атрибутов и сохранение порядка."""
    assert list(PRIZE_CONFIG.keys()) == [
        'prize_amount',
        'prize_amount_adjusted',
        'award_year',
        'category_en',
        'prize_status',
    ]


def test_prize_processor_does_not_change_config():
    """Тест на влияние вызова prize_processor() на глобальный PRIZE_CONFIG."""
    prize_processor()
    assert PRIZE_CONFIG['award_year'] == ['awardYear']
