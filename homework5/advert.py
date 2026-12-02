"""
Домашняя работа №5 - карточка объявлений:
Обращение к поля объявления в JSON через точку,
проверка цены, вывод короткой карточки и 
добавление цвета с помощью миксина.
"""


import json
import keyword


def _convert(value):
    """Рекурсивно превращает данные из формата JSON в удобные объекты."""
    if isinstance(value, dict):
        return _Node(value)
    if isinstance(value, list):
        return [_convert(item) for item in value]
    return value


def _set_attributes(obj, mapping, skip=()):
    """Создает атрибуты объекта из ключей словаря."""
    for key, value in mapping.items():
        if key in skip:
            continue
        if keyword.iskeyword(key):
            key += '_'
        setattr(obj, key, _convert(value))


class _Node:
    """Вложенный объект: ключи словаря делаются атрибутами."""

    def __init__(self, mapping):
        """Инициализация."""
        _set_attributes(self, mapping)


class Advert:
    """Работать с полями и выводить короткую карточку."""

    def __init__(self, mapping):
        """Инициализация."""
        if 'title' not in mapping:
            raise ValueError('Заголовок отсутствует!')
        _set_attributes(self, mapping, skip=('price',))
        self.price = mapping.get('price', 0)

    @property
    def price(self):
        """Цена объявления."""
        return self._price

    @price.setter
    def price(self, value):
        """Установить цену самостоятельно."""
        if value < 0:
            raise ValueError('Цена должна быть >= 0!')
        self._price = value

    def __str__(self):
        """Оформление короткой карточки."""
        return f'{self.title} | {self.price} ₽'


class ColorizeMixin:
    """С двух сторон результат __str__ в ANSI-коды цвета."""

    def __str__(self):
        """Перевод в код цвета."""
        text = super().__str__()
        return f'\x1b[{self.repr_color_code}m{text}\x1b[0m'


class ColoredAdvert(ColorizeMixin, Advert):
    """Объявление желтым цветом."""

    # Через super() вызывается метод Advert.__str__,
    # потому что Advert стоит после ColorMixin,
    # если считать по MRO
    repr_color_code = 33


class Label:
    """Подпись с текстом."""

    def __init__(self, text):
        """Инициализация."""
        self.text = text

    def __str__(self):
        """Как текст позиционируется."""
        return f'Label: {self.text}'


class GreenLabel(ColorizeMixin, Label):
    """Подпись зеленым цветом."""

    repr_color_code = 32


if __name__ == '__main__':
    listing = json.loads('''{
    "title": "Вельш-корги",
    "price": 1000,
    "class": "dogs",
    "location": {"address": "Тишково"},
    "photos": [{"url": "https://example.com/corgi.jpg"}]
    }''')
    ad = Advert(listing)
    assert ad.location.address == 'Тишково'
    assert ad.photos[0].url == 'https://example.com/corgi.jpg'
    assert ad.class_ == 'dogs'

    free_ad = Advert({'title': 'Учебник'})
    assert free_ad.price == 0
    free_ad.price = 200
    assert free_ad.price == 200

    assert str(ad) == 'Вельш-корги | 1000 ₽'
    assert str(free_ad) == 'Учебник | 200 ₽'
    assert str(ColoredAdvert(listing)) == '\x1b[33mВельш-корги | 1000 ₽\x1b[0m'
    assert str(GreenLabel('привет')) == '\x1b[32mLabel: привет\x1b[0m'

    # Создание без title:
    try:
        Advert({'price': 10})
        raise AssertionError('ожидался ValueError')
    except ValueError:
        print('Отсутствует title!')

    # Создание с отрицательной ценой:
    try:
        Advert({'title': 'x', 'price': -1})
        raise AssertionError('ожидался ValueError')
    except ValueError:
        print('При создании цена отрицательная!')

    # Присваивание отрицательной цены:
    try:
        free_ad.price = -5
        raise AssertionError('ожидался ValueError')
    except ValueError:
        print('При изменении цена отрицательная!')

    # Проверка на сохранение цены
    assert free_ad.price == 200

    print('Все проверки пройдены')
    print(ColoredAdvert(listing))
