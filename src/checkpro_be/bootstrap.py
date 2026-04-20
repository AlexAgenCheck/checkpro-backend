import inspect

from src.checkpro_be.adapters import (
    orm,
)
from src.checkpro_be.service_layer import (
    command_handlers,
    event_handlers,
    messagebus,
    unit_of_work,
)


def bootstrap(
    start_orm: bool = True,
    uow_factory: unit_of_work.AbstractUnitOfWorkFactory = unit_of_work.SqlAlchemyUnitOfWorkFactory(),
    suppress_events: bool = False,
) -> messagebus.MessageBus:
    if start_orm:
        orm.start_mappers()

    dependencies = {}
    injected_event_handlers = {
        event_type: [
            inject_dependencies(handler, dependencies) for handler in event_handlers
        ]
        for event_type, event_handlers in event_handlers.EVENT_HANDLERS.items()
    }
    injected_command_handlers = {
        command_type: inject_dependencies(handler, dependencies)
        for command_type, handler in command_handlers.COMMAND_HANDLERS.items()
    }

    return messagebus.MessageBus(
        uow_factory=uow_factory,
        event_handlers=injected_event_handlers,
        command_handlers=injected_command_handlers,
        suppress_events=suppress_events,
    )


def inject_dependencies(handler, dependencies):
    params = inspect.signature(handler).parameters
    deps = {
        name: dependency for name, dependency in dependencies.items() if name in params
    }
    return lambda message, uow: handler(message, uow=uow, **deps)


bus = bootstrap()
