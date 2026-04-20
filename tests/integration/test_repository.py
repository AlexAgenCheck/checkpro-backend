import pytest
import uuid

from src.checkpro_be.adapters.repository import ExampleRepository
from src.checkpro_be.domain import exceptions


class TestExampleRepository:
    async def test_add(self, sqlite_session_factory, generate_example_instance):
        session = sqlite_session_factory()
        repository = ExampleRepository(session)
        example = generate_example_instance()

        await repository.add(example)

        assert example in repository.seen

    async def test_get(self, sqlite_session_factory, generate_example_instance):
        session = sqlite_session_factory()
        repository = ExampleRepository(session)
        example = generate_example_instance()
        await repository.add(example)

        repository = ExampleRepository(session)
        assert example == await repository.get(example.uuid)
        assert example in repository.seen

    async def test_get_raises_exception_if_example_not_found(
        self, sqlite_session_factory, generate_example_instance
    ):
        session = sqlite_session_factory()
        repository = ExampleRepository(session)
        example = generate_example_instance()
        await repository.add(example)

        with pytest.raises(exceptions.ExampleDomainException):
            await repository.get(uuid.uuid4())
