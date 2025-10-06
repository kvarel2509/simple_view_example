import abc
from typing import Generic, Iterable, Any

from sqlalchemy import ColumnExpressionArgument, Select

from simple_view.generic.types import ContextType, SQLAlchemyRowType


class OrderConditionBuilder(Generic[ContextType], abc.ABC):
    @abc.abstractmethod
    def build(self, context: ContextType) -> Iterable[ColumnExpressionArgument[Any]]: ...


def apply_ordering(
        query: Select[SQLAlchemyRowType],
        condition_builder: OrderConditionBuilder[ContextType],
        context: ContextType,
) -> Select[SQLAlchemyRowType]:
    condition = condition_builder.build(context)
    return query.order_by(*condition)
