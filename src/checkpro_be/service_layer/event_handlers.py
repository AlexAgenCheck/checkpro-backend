from typing import Callable, Type

from src.checkpro_be.domain import events

EVENT_HANDLERS: dict[Type[events.Event], list[Callable]] = {
    events.ExampleModelCreatedEvent: [],
}
