import abc
from typing import Generic, Hashable, Callable, Any

from simple_view.generic.exceptions import ValueIsNotFoundInContext
from simple_view.generic.types import ContextType, ValueType


class ValueExtractStrategy(Generic[ContextType, ValueType], abc.ABC):
    @abc.abstractmethod
    def extract(self, context: ContextType) -> ValueType: ...


class FlatDictKey(Generic[ValueType], ValueExtractStrategy[dict[Hashable, Any], ValueType]):
    def __init__(self, key: Hashable) -> None:
        self.key = key

    def extract(self, context: dict[Hashable, Any]) -> ValueType:
        try:
            return context[self.key]
        except KeyError:
            raise ValueIsNotFoundInContext


class Function(Generic[ContextType, ValueType], ValueExtractStrategy[ContextType, ValueType]):
    def __init__(self, func: Callable[[ContextType], ValueType]) -> None:
        self.func = func

    def extract(self, context: ContextType) -> ValueType:
        try:
            return self.func(context)
        except:
            raise ValueIsNotFoundInContext


class Attribute(Generic[ContextType, ValueType], ValueExtractStrategy[ContextType, ValueType]):
    def __init__(self, attr_name: str) -> None:
        self.attr_name = attr_name

    def extract(self, context: ContextType) -> ValueType:
        try:
            return getattr(context, self.attr_name)
        except AttributeError:
            raise ValueIsNotFoundInContext


class Constant(Generic[ContextType, ValueType], ValueExtractStrategy[ContextType, ValueType]):
    def __init__(self, value: ValueType) -> None:
        self.value = value

    def extract(self, context: ContextType) -> ValueType:
        return self.value


class IsNotNone(Generic[ContextType, ValueType], ValueExtractStrategy[ContextType, ValueType]):
    def __init__(self, value_extractor: ValueExtractStrategy[ContextType, ValueType]):
        self.value_extractor = value_extractor

    def extract(self, context: ContextType) -> ValueType:
        value = self.value_extractor.extract(context)
        if value is None:
            raise ValueIsNotFoundInContext
        return value
