"""
Обработка словарей призов и фабрика процессора.
"""

from json_dict_processing import create_processor


#award_year - год вручения берется строкой, так как
#process_year лежит в laureates_configs.py, а прямой импорт
#оттуда дал бы циклический импорт. Преобразование в int
#подставляется в prize_processor(), поэтому для обработки
#призов лучше использовать его, а не PRIZE_CONFIG напрямую.
PRIZE_CONFIG = {
    'prize_amount': ['prizeAmount'],
    'prize_amount_adjusted': ['prizeAmountAdjusted'],
    'award_year': ['awardYear'],
    'category_en': ['category', 'en'],
    'prize_status': ['prizeStatus'],
}


def prize_processor():
    """Создает процессор для обработки списков призов."""

    #Во избежание циклического импорта делаем его в функции
    from laureates_configs import process_year

    #Локальная копия конфига с подставленной функцией
    config = dict(PRIZE_CONFIG)
    config['award_year'] = (['awardYear'], process_year)
    return create_processor(config, list_processor=True)
