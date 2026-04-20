import abc
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.checkpro_be.domain import exceptions, model, exceptions as domain_exceptions


class AbstractRepository(abc.ABC):
    def __init__(self):
        self.seen = set()

    def _seen(self, instance: model.ExampleModel):
        self.seen.add(instance)

    @abc.abstractmethod
    async def add(self, *args, **kwargs):
        pass

    @abc.abstractmethod
    async def get(self, *args, **kwargs):
        pass


class ExampleRepository(AbstractRepository):
    def __init__(self, session: AsyncSession):
        super().__init__()
        self.session = session

    async def add(self, example: model.ExampleModel):
        await self._add(example)
        self.seen.add(example)

    async def get(self, uuid: uuid.UUID, raise_exception: bool = True) -> model.ExampleModel:
        example = await self._get(uuid)
        if example:
            self._seen(example)
        elif raise_exception:
            raise exceptions.ExampleDomainException("Example not found")
        return example

    async def _add(self, example: model.ExampleModel):
        self.session.add(example)

    async def _get(self, uuid: uuid.UUID) -> model.ExampleModel:
        return (
            (
                await self.session.execute(
                    select(model.ExampleModel)
                    .filter_by(uuid=uuid)
                )
            )
            .scalars()
            .one_or_none()
        )
