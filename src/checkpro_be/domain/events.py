# pylint: disable=too-few-public-methods


from dataclasses import dataclass

import uuid

class Event:
    pass


@dataclass(kw_only=True, slots=True, frozen=True)
class ExampleModelCreatedEvent(Event):
    uuid: uuid.UUID
