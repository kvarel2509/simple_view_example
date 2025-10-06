from typing import TypeVar, Any

ContextType = TypeVar("ContextType")
ValueType = TypeVar("ValueType")
TranslatedModelType = TypeVar("TranslatedModelType")
EnvelopeType = TypeVar("EnvelopeType")
SQLAlchemyRowType = TypeVar("SQLAlchemyRowType", bound=tuple[Any, ...])
