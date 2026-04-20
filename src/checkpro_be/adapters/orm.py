from typing import Any

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    UUID,
    Table,
    event,
    func,
)
from sqlalchemy.orm import registry

from src.checkpro_be.domain import model
from src.checkpro_be.utils import logger

mapper_registry = registry()

example_table = Table(
    "examples",
    mapper_registry.metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("uuid", UUID(as_uuid=True), nullable=False, index=True, unique=True),
    Column("created_at", DateTime(), default=func.now()),
    Column("updated_at", DateTime(), default=func.now(), onupdate=func.now()),
)


def start_mappers() -> None:
    logger.info("Starting mappers")
    mapper_registry.map_imperatively(
        model.ExampleModel,
        example_table,
    )
    logger.info("Mappers started")


# * Attaches events collection to the aggregate root
@event.listens_for(model.ExampleModel, "load")
def receive_example_model_load(example_model: model.ExampleModel, _: Any) -> None:
    example_model.events = []
