import abc
from typing import Generic, Iterable

from simple_view.generic.types import ContextType, ValueType, EnvelopeType


class Source(Generic[ValueType], abc.ABC):
    """
    Базовый класс - адаптер для коллекций.
    Позволяет абстрагировать сложность реализации пагинации в коллекции,
    отделяя ее от логики формирования тела ответа
    """

    @abc.abstractmethod
    async def get_items(self, slice_: slice = None) -> Iterable[ValueType]: ...

    @abc.abstractmethod
    async def get_length(self) -> int: ...


class Paginator(Generic[ValueType, ContextType, EnvelopeType], abc.ABC):
    """Базовая абстракция для всех вариаций пагинаций"""

    @abc.abstractmethod
    async def get_paginated_response(self, source: Source[ValueType], context: ContextType) -> EnvelopeType: ...
