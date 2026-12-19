from typing import Generic, TypeVar, Sequence, Callable, List, Iterator, Any

T = TypeVar('T')
U = TypeVar('U')


class Seq(Generic[T]):
    """Ленивая обертка над последовательностью."""

    def __init__(self, source: Sequence[T]) -> None:
        """Инициализация ленивой последовательности."""
        self._source = source
        self._ops: list[Callable[[Iterator[Any]], Iterator[Any]]] = []

    def map(self, fn: Callable[[T], U]) -> 'Seq[U]':
        """Ленивое применение функции fn к каждому элементу."""
        new = Seq.__new__(Seq)
        new._source = self._source
        new._ops = self._ops + [lambda it: map(fn, it)]
        return new

    def filter(self, pred: Callable[[T], bool]) -> 'Seq[T]':
        """Ленивая фильтрация элементов по предикату pred."""
        new = Seq.__new__(Seq)
        new._source = self._source
        new._ops = self._ops + [lambda it: filter(pred, it)]
        return new

    def take(self, n: int) -> List[Any]:
        """Возвращение списка из n элементов после применения операций."""
        if n <= 0:
            return []
        it: Iterator[Any] = iter(self._source)
        for op in self._ops:
            it = op(it)
        result = []
        for x in it:
            result.append(x)
            if len(result) == n:
                break
        return result


if __name__ == '__main__':
    numbers = [1, 2, 3, 4, 5]
    seq = Seq(numbers)
    res = seq.filter(lambda n: n % 2 == 0).map(lambda n: n + 10).take(3)
    assert res == [12, 14]

    source = [1, 2, 3, 4, 5, 6, 7, 8]
    result = (
        Seq(source)
        .filter(lambda n: n % 2 == 0)
        .map(lambda n: f"n={n}")
        .take(2)
    )
    assert result == ["n=2", "n=4"]