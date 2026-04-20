from typing import Protocol

import pytest

from src.checkpro_be import bootstrap
from src.checkpro_be.adapters import repository
from src.checkpro_be.service_layer import messagebus, unit_of_work


class FakeExampleModelsRepository(repository.AbstractRepository):
    def __init__(self, example_models):
        super().__init__()
        self._example_models = set(example_models)

    async def add(self, example_model):
        self._example_models.add(example_model)

    async def get(self, uuid, raise_exception=True):
        return next((e for e in self._example_models if e.uuid == uuid), None)

class FakeUnitOfWorkFactory(unit_of_work.AbstractUnitOfWorkFactory):
    def create_unit_of_work(self) -> unit_of_work.AbstractUnitOfWork:
        if hasattr(self, "_uow"):
            return self._uow
        else:
            self._uow = FakeUnitOfWork()
        return self._uow


class FakeUnitOfWork(unit_of_work.AbstractUnitOfWork):
    def __init__(self):
        self.example_models = FakeExampleModelsRepository([])
        self.committed = False

    async def _commit(self):
        self.committed = True

    async def rollback(self):
        pass


class BootstrapTestApp(Protocol):
    def __call__(
        self,
        start_orm: bool = False,
        uow_factory: unit_of_work.AbstractUnitOfWorkFactory = None,
        suppress_events: bool = False,
    ) -> messagebus.MessageBus: ...


@pytest.fixture
def bootstrap_unit_test_app():
    def _bootstrap_unit_test_app(
        uow_factory: unit_of_work.AbstractUnitOfWorkFactory = FakeUnitOfWorkFactory,
        suppress_events: bool = False,
    ) -> messagebus.MessageBus:
        return bootstrap.bootstrap(
            start_orm=False,
            uow_factory=uow_factory(),
            suppress_events=suppress_events,
        )

    return _bootstrap_unit_test_app
