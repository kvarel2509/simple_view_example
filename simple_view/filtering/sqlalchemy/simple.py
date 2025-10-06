from typing import Generic, Iterable

from sqlalchemy import ColumnExpressionArgument, and_, SQLColumnExpression

from simple_view.filtering.sqlalchemy.base import WhereConditionBuilder
from simple_view.generic.exceptions import ValueIsNotFoundInContext
from simple_view.generic.types import ContextType, ValueType
from simple_view.generic.value_extract import ValueExtractStrategy


class Exact(Generic[ContextType, ValueType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            expression: SQLColumnExpression[ValueType],
            value_extractor: ValueExtractStrategy[ContextType, ValueType]
    ) -> None:
        self.expression = expression
        self.value_extractor = value_extractor

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return and_(self.expression == self.value_extractor.extract(context))


class In(Generic[ContextType, ValueType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            expression: SQLColumnExpression[ValueType],
            value_extractor: ValueExtractStrategy[ContextType, Iterable[ValueType]]
    ) -> None:
        self.expression = expression
        self.value_extractor = value_extractor

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return self.expression.in_(self.value_extractor.extract(context))


class GreaterThan(Generic[ContextType, ValueType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            expression: SQLColumnExpression[ValueType],
            value_extractor: ValueExtractStrategy[ContextType, ValueType]
    ) -> None:
        self.expression = expression
        self.value_extractor = value_extractor

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return and_(self.expression > self.value_extractor.extract(context))


class LessThan(Generic[ContextType, ValueType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            expression: SQLColumnExpression[ValueType],
            value_extractor: ValueExtractStrategy[ContextType, ValueType]
    ) -> None:
        self.expression = expression
        self.value_extractor = value_extractor

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return and_(self.expression < self.value_extractor.extract(context))


class GreaterThanOrEqual(Generic[ContextType, ValueType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            expression: SQLColumnExpression[ValueType],
            value_extractor: ValueExtractStrategy[ContextType, ValueType]
    ) -> None:
        self.expression = expression
        self.value_extractor = value_extractor

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return and_(self.expression >= self.value_extractor.extract(context))


class LessThanOrEqual(Generic[ContextType, ValueType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            expression: SQLColumnExpression[ValueType],
            value_extractor: ValueExtractStrategy[ContextType, ValueType]
    ) -> None:
        self.expression = expression
        self.value_extractor = value_extractor

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return and_(self.expression <= self.value_extractor.extract(context))


class Optional(Generic[ContextType], WhereConditionBuilder[ContextType]):
    def __init__(self, where_condition_builder: WhereConditionBuilder[ContextType]):
        self.where_condition_builder = where_condition_builder

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        try:
            return self.where_condition_builder.build(context)
        except ValueIsNotFoundInContext:
            return and_(True)
