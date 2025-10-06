from typing import Any

from sqlalchemy import ColumnExpressionArgument, SQLColumnExpression

from simple_view.ordering.sqlalchemy.base_template.base import OrderConditionCreateStrategy


class ColumnMapOrderConditionCreateStrategy(OrderConditionCreateStrategy[list[str]]):
    def __init__(self, column_map: dict[str, SQLColumnExpression[Any]]) -> None:
        self.column_map = column_map

    def build_condition(self, value: list[str]) -> list[ColumnExpressionArgument[Any]]:
        return [
            self.column_map[i]
            for i in value
        ]


class MinusPrefixColumnMapOrderConditionCreateStrategy(OrderConditionCreateStrategy[list[str]]):
    def __init__(self, column_map: dict[str, SQLColumnExpression[Any]]) -> None:
        self.column_map = column_map

    def build_condition(self, value: list[str]) -> list[ColumnExpressionArgument[Any]]:
        return [
            self.column_map[i[1:]].desc()
            if i.startswith('-')
            else self.column_map[i].asc()
            for i in value
        ]
