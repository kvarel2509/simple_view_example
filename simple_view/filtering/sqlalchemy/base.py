import abc
from typing import Generic

from sqlalchemy import ColumnExpressionArgument, Select

from simple_view.generic.types import ContextType, SQLAlchemyRowType


class WhereConditionBuilder(Generic[ContextType], abc.ABC):
    @abc.abstractmethod
    def build(self, context: ContextType) -> ColumnExpressionArgument[bool]: ...


def apply_filters(
        query: Select[SQLAlchemyRowType],
        condition_builder: WhereConditionBuilder[ContextType],
        context: ContextType
) -> Select[SQLAlchemyRowType]:
    condition = condition_builder.build(context)
    return query.where(condition)
