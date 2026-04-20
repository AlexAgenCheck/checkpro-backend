import uuid
from datetime import datetime
from enum import StrEnum

from src.checkpro_be.domain import events, exceptions
from src.checkpro_be.domain.events import ExampleModelCreatedEvent


class AbstractBaseModel(ABC):
    def __init__(
        self,
        uuid: uuid.UUID,
        id: int | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> None:
        self.id: int | None = id
        self.uuid: uuid.UUID | None = uuid
        self.created_at: datetime = created_at
        self.updated_at: datetime = updated_at
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}<{id(self)}>"
    
    def __key(self) -> tuple[int | None, uuid.UUID | None]:
        return (self.id, self.uuid)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.__key() == other.__key()

    def __hash__(self) -> int:
        return hash(self.__key())


class ExampleModel(AbstractBaseModel):
    def __init__(
        self,
        uuid: uuid.UUID,
        id: int | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> None:
        super().__init__(
            uuid=uuid,
            id=id,
            created_at=created_at,
            updated_at=updated_at,
        )

    @staticmethod
    def create(uuid: uuid.UUID, *args, **kwargs) -> "ExampleModel":
        example_model = ExampleModel(
            uuid=uuid,
            *args,
            **kwargs,
        )
        return example_model
    
    # * Domain methods go here
