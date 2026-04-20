# pylint: disable=attribute-defined-outside-init
from __future__ import annotations

import abc
from logging import getLogger
from typing import Protocol

from sqlalchemy import AsyncAdaptedQueuePool
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session

from src.checkpro_be import configs
from src.checkpro_be.adapters import repository

logger = getLogger(__name__)


engine = create_async_engine(
    configs.get_settings().DATABASE_URL,
    pool_size=10,
    max_overflow=15,
    poolclass=AsyncAdaptedQueuePool,
)

DEFAULT_SESSION_FACTORY = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
)


class AbstractUnitOfWorkFactory(Protocol):
    def __init__(self, session_factory: async_sessionmaker = DEFAULT_SESSION_FACTORY):
        self.session_factory = session_factory

    def create_unit_of_work(self) -> AbstractUnitOfWork: ...


class AbstractUnitOfWork(abc.ABC):
    example_models: repository.ExampleRepository
    session: Session

    async def __aenter__(self) -> AbstractUnitOfWork:
        return self

    async def __aexit__(self, *args):
        await self.rollback()

    async def commit(self):
        await self._commit()

    def collect_new_events(self):
        if not hasattr(self, "example_models"):
            logger.error(
                "No example models found in unit of work - was SqlAlchemyUnitOfWork.__aenter__ not called?"
            )
            return []
        for example_model in self.example_models.seen:
            while example_model.events:
                yield example_model.events.pop(0)

        return []

    @abc.abstractmethod
    async def _commit(self):
        raise NotImplementedError

    @abc.abstractmethod
    async def rollback(self):
        raise NotImplementedError


class SqlAlchemyUnitOfWorkFactory(AbstractUnitOfWorkFactory):
    def create_unit_of_work(self) -> SqlAlchemyUnitOfWork:
        return SqlAlchemyUnitOfWork(self.session_factory)


class SqlAlchemyUnitOfWork(AbstractUnitOfWork):
    def __init__(self, session_factory=DEFAULT_SESSION_FACTORY):
        self.session_factory = session_factory

    async def __aenter__(self):
        self.session: AsyncSession = self.session_factory()
        self.example_models = repository.ExampleRepository(self.session)
        return await super().__aenter__()

    async def __aexit__(self, *args):
        await super().__aexit__(*args)
        await self.session.close()

    async def _commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()
