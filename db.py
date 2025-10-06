from __future__ import annotations

import asyncio
from typing import List

from sqlalchemy import ForeignKey
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

engine = create_async_engine("sqlite+aiosqlite:///test.db", echo=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)


class Base(AsyncAttrs, DeclarativeBase):
    pass


class B(Base):
    __tablename__ = "b"
    id: Mapped[int] = mapped_column(primary_key=True)
    a_id: Mapped[int] = mapped_column(ForeignKey("a.id"))
    b1: Mapped[int]
    b2: Mapped[int]


class A(Base):
    __tablename__ = "a"
    id: Mapped[int] = mapped_column(primary_key=True)
    a1: Mapped[str]
    a2: Mapped[str]
    bs: Mapped[List[B]] = relationship()


async def insert_objects() -> None:
    async with async_session() as session:
        async with session.begin():
            session.add_all(
                [
                    A(bs=[B(b1=2, b2=1)], a1="1", a2="1"),
                    A(bs=[B(b1=2, b2=1)], a1="1", a2="2"),
                    A(bs=[B(b1=1, b2=2)], a1="2", a2="1"),
                    A(bs=[B(b1=1, b2=2)], a1="2", a2="2"),
                ]
            )


async def async_main() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await insert_objects()
    await engine.dispose()


def main():
    asyncio.run(async_main())
