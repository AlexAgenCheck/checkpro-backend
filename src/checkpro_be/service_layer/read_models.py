from dataclasses import dataclass


# * Read models for the example domain model.
# * Read models are populated from raw SQL queries and used to build API responses.
@dataclass(slots=True, frozen=True)
class ExampleReadModel:
    uuid: uuid.UUID

    def __str__(self) -> str:
        return self.uuid

    def __repr__(self) -> str:
        return f"ExampleReadModel(uuid={self.uuid})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ExampleReadModel):
            return False
        return self.__key() == other.__key()

    def __key(self) -> tuple[uuid.UUID, None]:
        return (self.uuid, None)

    def __hash__(self) -> int:
        return hash(self.__key())
