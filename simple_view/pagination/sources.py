import abc
from typing import Generic, Iterator, Any, TypeVar, cast

from sqlalchemy import Select, select, func, Result, Row
from sqlalchemy.ext.asyncio import AsyncSession

from simple_view.generic.types import ValueType, TranslatedModelType, SQLAlchemyRowType
from simple_view.pagination.base import Source


class SQLAlchemyRowSource(Generic[SQLAlchemyRowType], Source[Row[SQLAlchemyRowType]]):
    """Базовая реализация коллекции для SQLAlchemy"""

    def __init__(self, session: AsyncSession, query: Select[SQLAlchemyRowType]):
        self.session = session
        self.query = query

    async def get_items(self, slice_: slice = None) -> Result[SQLAlchemyRowType]:
        query = self.query
        if slice_:
            query = self.query.slice(slice_.start, slice_.stop)
        result = await self.session.execute(query)
        return result

    async def get_length(self) -> int:
        stmt = select(func.count()).select_from(self.query.subquery())
        result = await self.session.scalar(stmt)
        return cast(int , result)


class SourceModelTranslator(Generic[ValueType, TranslatedModelType], Source[ValueType], abc.ABC):
    """Абстракция-адаптер, которая принимает класс коллекции и преобразует ее элементы в целевой формат"""

    def __init__(self, source: Source[ValueType]):
        self.source = source

    async def get_items(self, slice_: slice = None) -> Iterator[TranslatedModelType]:
        paginated_source = await self.source.get_items(slice_)
        return (self.translate_to_response_model(i) for i in paginated_source)

    @abc.abstractmethod
    def translate_to_response_model(self, raw_model: ValueType) -> TranslatedModelType:
        ...

    async def get_length(self) -> int:
        return await self.source.get_length()
