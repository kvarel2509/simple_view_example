import abc
from typing import Iterable, Generic, Any

from sqlalchemy import ColumnExpressionArgument

from simple_view.generic.exceptions import ValueIsNotFoundInContext
from simple_view.generic.types import ContextType, ValueType
from simple_view.generic.value_extract import ValueExtractStrategy
from simple_view.ordering.sqlalchemy.base import OrderConditionBuilder


class OrderConditionCreateStrategy(Generic[ValueType], abc.ABC):
    @abc.abstractmethod
    def build_condition(self, value: ValueType) -> Iterable[ColumnExpressionArgument[Any]]: ...


class BaseTemplateOrderConditionBuilder(Generic[ContextType, ValueType], OrderConditionBuilder[ContextType]):
    order_aliases_extractor: ValueExtractStrategy[ContextType, ValueType]
    order_condition_create_strategy: OrderConditionCreateStrategy[ValueType]

    def __init__(self, order_aliases_extractor, order_condition_create_strategy):
        self.order_aliases_extractor = order_aliases_extractor
        self.order_condition_create_strategy = order_condition_create_strategy

    def build(self, context: ContextType) -> Iterable[ColumnExpressionArgument[Any]]:
        try:
            value = self.order_aliases_extractor.extract(context)
            return self.order_condition_create_strategy.build_condition(value)
        except ValueIsNotFoundInContext:
            return []
