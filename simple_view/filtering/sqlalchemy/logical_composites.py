from typing import Generic, Iterable

from sqlalchemy import and_, ColumnExpressionArgument, or_

from simple_view.filtering.sqlalchemy.base import WhereConditionBuilder
from simple_view.generic.types import ContextType


class And(Generic[ContextType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            where_condition_builders: Iterable[WhereConditionBuilder[ContextType]]
    ):
        self.where_condition_builders = where_condition_builders

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return and_(*[i.build(context) for i in self.where_condition_builders])


class Or(Generic[ContextType], WhereConditionBuilder[ContextType]):
    def __init__(
            self,
            where_condition_builders: Iterable[WhereConditionBuilder[ContextType]]
    ):
        self.where_condition_builders = where_condition_builders

    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]:
        return or_(*[i.build(context) for i in self.where_condition_builders])
