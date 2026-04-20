import uuid
from sqlalchemy import text

from src.checkpro_be.domain import model
from src.checkpro_be.service_layer import unit_of_work


async def insert_example(session, uuid):
    await session.execute(
        text("INSERT INTO examples (uuid) VALUES (:uuid)"),
        dict(
            uuid=uuid,
        ),
    )


class TestSqlAlchemyUnitOfWork:
    async def test_uow_can_retrieve_an_example(self, sqlite_session_factory):
        async with sqlite_session_factory() as session:
            await insert_example(session, uuid.uuid4())
            await session.commit()

        uow = unit_of_work.SqlAlchemyUnitOfWork(sqlite_session_factory)
        async with uow:
            example = await uow.example_models.get(uuid=uuid.uuid4())
            assert example is not None
            assert example.uuid == uuid.uuid4()

    async def test_uow_can_add_an_example(self, sqlite_session_factory):
        uow = unit_of_work.SqlAlchemyUnitOfWork(sqlite_session_factory)
        async with uow:
            await uow.example_models.add(model.ExampleModel(uuid=uuid.uuid4()))
            await uow.commit()

        uow = unit_of_work.SqlAlchemyUnitOfWork(sqlite_session_factory)
        async with uow:
            example = await uow.example_models.get(uuid=uuid.uuid4())
            assert example is not None
            assert example.uuid == uuid.uuid4()
