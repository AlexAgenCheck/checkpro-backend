from src.checkpro_be.domain import model
from tests.conftest import (
    AccountGenerator,
    MemberGenerator,
    SpaceGenerator,
    _TestAccountGenerator,
)

from src.checkpro_be.domain.events import ExampleModelCreatedEvent
import uuid


class TestInstantiation:
    def test_create_new_example(self):
        example = model.ExampleModel.create(uuid=uuid.uuid4())
        assert example.events == [ExampleModelCreatedEvent(uuid=example.uuid)], "Missing expected ExampleModelCreatedEvent"
