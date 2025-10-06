import typing
from typing import Annotated

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func, column

from db import async_session, A, B
from simple_view.filtering.sqlalchemy.base import apply_filters
from simple_view.filtering.sqlalchemy.logical_composites import And, Or
from simple_view.filtering.sqlalchemy.simple import Optional, Exact, In
from simple_view.generic.value_extract import IsNotNone, Attribute, Function
from simple_view.ordering.sqlalchemy.base import apply_ordering
from simple_view.ordering.sqlalchemy.base_template.base import BaseTemplateOrderConditionBuilder
from simple_view.ordering.sqlalchemy.base_template.order_condition_create_strategies import \
    MinusPrefixColumnMapOrderConditionCreateStrategy
from simple_view.pagination.base import Paginator
from simple_view.pagination.sources import SQLAlchemyRowSource, SourceModelTranslator
from simple_view.pagination.templates import LimitOffsetSliceMixin

# Определяем pydantic модель для параметров пагинации. Будет использоваться по всему проекту
class LimitOffsetParams(BaseModel):
    limit: int = Field(default=2)
    offset: int = Field(default=0)


# Определяем, как будет выглядеть тело ответа в ручках с пагинацией
class ResponseMeta(BaseModel):
    limit: int
    offset: int
    count: int


class Response[T](BaseModel):
    meta: ResponseMeta
    items: list[T]


# Определяем логику работы пагинатора. Пагинатор будет использоваться всеми ручками
class SimplePaginator(LimitOffsetSliceMixin, Paginator):
    limit_extractor = Function(lambda x: x.limit)
    offset_extractor = Function(lambda x: x.offset)

    async def get_paginated_response(self, source, context):
        limit = self.limit_extractor.extract(context)
        offset = self.offset_extractor.extract(context)
        slice_ = self.create_slice(limit, offset)
        return Response(
            meta=ResponseMeta(
                limit=limit,
                offset=offset,
                count=await source.get_length()
            ),
            items=list(await source.get_items(slice_))
        )


# Определяем специфичные параметры для ручек, наследуем общие параметры.
class CustomParams(LimitOffsetParams, BaseModel):
    search: str | None = None  # Поиск значения в нескольких полях
    a1: str | None = None # Поиск значения в связанной таблице
    a2: list[str] | None = None # Поиск одного из перечисленных значений
    b1: int | None = None # Поиск значения в целевой таблице
    b2: int | None = None
    sum_b1b2: int | None = None # Сумма полей целевой таблицы
    concat_a1a2: str | None = None # Конкатенация полей связанной таблицы
    sort_by: list[typing.Literal['a1', 'a2', 'b1', 'b2', 'sum_b1b2']] | None = None # Варианты сортировки


# Для примера определим 2 разных представления данных.
class Item1(BaseModel):
    a1_field: str
    a2_field: str
    b1_field: int
    b2_field: int


class Item2(BaseModel):
    a1_f: str
    a2_f: str
    b1_f: int


# Примерный вид репозитория.
class Repository:
    # Конфигурация фильтрации
    filter_condition_builder = And([
        # Первый аргумент - условие для сравнения
        # Второй аргумент - описание способа извлечь значение фильтра из переданного контекста
        Optional(Exact(A.a1, IsNotNone(Attribute('a1')))),
        Optional(In(A.a2, IsNotNone(Attribute('a2')))),
        Optional(Exact(B.b1, IsNotNone(Attribute('b1')))),
        Optional(Exact(B.b2, IsNotNone(Attribute('b2')))),
        # Этого поля нет в запросе
        Optional(Exact(B.b1 + B.b2, IsNotNone(Attribute('sum_b1b2')))),
        Optional(Or([
            Exact(A.a1, IsNotNone(Attribute('search'))),
            Exact(A.a2, IsNotNone(Attribute('search'))),
        ])),
        # это поле есть в запросе, но оно получение через SQL запрос и не декларировано в таблицах
        Optional(Exact(column('concat_a1a2'), IsNotNone(Attribute('concat_a1a2'))))
    ])
    # Конфигурация сортировки
    # Первый аргумент - это описание способа извлечь метку сортировки из переданного контекста
    # Второй аргумент - это сопоставление меток с условием сортировки
    order_condition_builder = BaseTemplateOrderConditionBuilder(
        order_aliases_extractor=IsNotNone(Attribute('sort_by')),
        order_condition_create_strategy=MinusPrefixColumnMapOrderConditionCreateStrategy(
            column_map={'a1': A.a1, 'a2': A.a2, 'b1': B.b1, 'b2': B.b2, 'sum_b1b2': B.b1 + B.b2}
        )
    )

    def __init__(self, session):
        self.session = session

    async def get_list(self, ctx):
        stmt = select(B, A, func.concat(A.a1, A.a2).label('concat_a1a2')).join(A)
        stmt = apply_filters(stmt, self.filter_condition_builder, ctx)
        stmt = apply_ordering(stmt, self.order_condition_builder, ctx)
        return SQLAlchemyRowSource(self.session, stmt)


# Определение вариаций представления данных
class Adapter1(SourceModelTranslator):
    def translate_to_response_model(self, raw_model):
        return Item1(
            a1_field=raw_model[1].a1,
            a2_field=raw_model[1].a2,
            b1_field=raw_model[0].b1,
            b2_field=raw_model[0].b2,
        )


class Adapter2(SourceModelTranslator):
    def translate_to_response_model(self, raw_model):
        return Item2(
            a1_f=raw_model[1].a1,
            a2_f=raw_model[1].a2,
            b1_f=raw_model[0].b1,
        )

# В данном кейсе пагинация и фильтрация/сортировка отделены.
# Это сделано для того, чтобы можно было на 1 результат вызова репозитория создавать разные представления.
# Есть идеи доработок, чтобы срез применять на уровне репозитория, чтобы создавался новый Source.
# Но это не цель данного примера
class UseCase:
    def __init__(self, repo, adapter):
        self.repo = repo
        self.adapter = adapter
        self.paginator = SimplePaginator()

    async def get_list(self, ctx):
        res = await self.repo.get_list(ctx)
        adapter = self.adapter(res)
        return await self.paginator.get_paginated_response(adapter, ctx)


app = FastAPI()


@app.get("/1")
async def first(params: Annotated[CustomParams, Query()]):
    async with async_session() as session:
        adapter = Adapter1
        repo = Repository(session)
        use_case = UseCase(repo, adapter)
        return await use_case.get_list(params)


@app.get("/2")
async def second(params: Annotated[CustomParams, Query()]):
    async with async_session() as session:
        adapter = Adapter2
        repo = Repository(session)
        use_case = UseCase(repo, adapter)
        return await use_case.get_list(params)
