# pylint: disable=redefined-outer-name

import asyncio
import random
from datetime import datetime
from typing import Protocol
from unittest.mock import AsyncMock
import uuid
import pytest
import pytest_asyncio
from fastapi import requests
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker

from src.checkpro_be import bootstrap
from src.checkpro_be.adapters.orm import mapper_registry
from src.checkpro_be.configs import get_settings
from src.checkpro_be.domain import model
from src.checkpro_be.entrypoints.fastapi.main import app
from src.checkpro_be.service_layer import messagebus, unit_of_work


@pytest_asyncio.fixture(scope="function")
async def in_memory_sqlite_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(mapper_registry.metadata.create_all)
        yield engine


@pytest_asyncio.fixture
async def create_db(in_memory_sqlite_db):
    async with in_memory_sqlite_db.begin() as conn:
        await conn.run_sync(mapper_registry.metadata.create_all)
    yield
    async with in_memory_sqlite_db.begin() as conn:
        await conn.run_sync(mapper_registry.metadata.drop_all)


@pytest_asyncio.fixture
def sqlite_session_factory(in_memory_sqlite_db):
    yield sessionmaker(
        bind=in_memory_sqlite_db, expire_on_commit=False, class_=AsyncSession
    )


@pytest_asyncio.fixture
async def sqlite_session(sqlite_session_factory):
    """Provide a properly managed SQLite async session that auto-closes."""
    async with sqlite_session_factory() as session:
        yield session


async def wait_for_webapp_to_come_up():
    async with asyncio.timeout(10):
        return requests.get("http://localhost:9000/health")


async def wait_for_postgres_to_come_up(engine):
    async with asyncio.timeout(10):
        async with engine.connect() as conn:
            return conn


@pytest.fixture(scope="function")
def postgres_async_engine():
    engine = create_async_engine(
        get_settings().DATABASE_URL, isolation_level="SERIALIZABLE"
    )
    yield engine
    engine.sync_engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def postgres_create(postgres_async_engine):
    await wait_for_postgres_to_come_up(postgres_async_engine)
    async with postgres_async_engine.begin() as conn:
        await conn.run_sync(mapper_registry.metadata.create_all)
    yield
    async with postgres_async_engine.begin() as conn:
        await conn.run_sync(mapper_registry.metadata.drop_all)


@pytest.fixture
def postgres_session_factory(postgres_async_engine, postgres_create):
    yield async_sessionmaker(
        bind=postgres_async_engine, expire_on_commit=False, class_=AsyncSession
    )


@pytest_asyncio.fixture
async def postgres_session(postgres_session_factory):
    """Provide a properly managed PostgreSQL async session that auto-closes."""
    async with postgres_session_factory() as session:
        yield session



class BootstrapTestApp(Protocol):
    def __call__(
        self,
        start_orm: bool = False,
        uow: unit_of_work.AbstractUnitOfWork = None,
        uow_factory: unit_of_work.AbstractUnitOfWorkFactory = None,
        suppress_events: bool = False,
    ) -> messagebus.MessageBus: ...


@pytest.fixture
def bootstrap_integration_test_app(
    sqlite_session_factory
) -> BootstrapTestApp:
    def _bootstrap_integration_test_app(
        start_orm: bool = False,
        uow_factory: unit_of_work.AbstractUnitOfWorkFactory = unit_of_work.SqlAlchemyUnitOfWorkFactory(
            sqlite_session_factory
        ),
        suppress_events: bool = True,
    ) -> messagebus.MessageBus:
        return bootstrap.bootstrap(
            start_orm=start_orm,
            uow_factory=uow_factory,
            suppress_events=suppress_events,
        )

    return _bootstrap_integration_test_app


@pytest.fixture()
def client():
    """Create a test client with the test database session."""
    client = TestClient(app, follow_redirects=False)
    yield client


@pytest.fixture()
def uow_fake() -> unit_of_work.AbstractUnitOfWork:
    return AsyncMock(spec=unit_of_work.AbstractUnitOfWork)


class ExampleModelGenerator(Protocol):
    def __call__(
        self,
        uuid: uuid.UUID,
    ) -> model.ExampleModel | dict: ...


@pytest.fixture()
def generate_example_model_data() -> ExampleModelGenerator:
    def _generate_example_model_data(**kwargs) -> dict:
        random_number = random.randint(0, 1000000)

        data = {
            "uuid": kwargs.get("uuid", uuid.uuid4()),
        }
        return data

    return _generate_example_model_data


@pytest.fixture()
def generate_example_model_instance(generate_example_model_data) -> ExampleModelGenerator:
    def _generate_example_model_instance(**kwargs) -> model.ExampleModel:
        data = generate_example_model_data(**kwargs)
        return model.ExampleModel(**data)

    return _generate_example_model_instance
