# pylint: disable=broad-except, attribute-defined-outside-init

from typing import Callable, Type, Union

import sentry_sdk

from src.checkpro_be.domain import commands, events
from src.checkpro_be.utils import logger

from . import unit_of_work

Message = Union[commands.Command, events.Event]


class MessageBus:
    def __init__(
        self,
        uow_factory: unit_of_work.AbstractUnitOfWorkFactory,
        event_handlers: dict[Type[events.Event], list[Callable]],
        command_handlers: dict[Type[commands.Command], Callable],
        suppress_events: bool = False,
    ):
        self.uow_factory: unit_of_work.AbstractUnitOfWorkFactory = uow_factory
        self.event_handlers: dict[Type[events.Event], list[Callable]] = event_handlers
        self.command_handlers: dict[Type[commands.Command], Callable] = command_handlers
        self.suppress_events: bool = suppress_events

    async def handle(self, message: Message):
        uow = self.uow_factory.create_unit_of_work()
        message_queue = [message]
        while message_queue:
            message = message_queue.pop(0)
            if isinstance(message, events.Event):
                await self.handle_event(message, message_queue, uow)
            elif isinstance(message, commands.Command):
                await self.handle_command(message, message_queue, uow)
            else:
                raise Exception(f"{message} was not an Event or Command")

    async def handle_event(
        self,
        event: events.Event,
        message_queue: list[Message],
        uow: unit_of_work.AbstractUnitOfWork,
    ):
        for handler in self.event_handlers[type(event)]:
            try:
                logger.debug("handling event %s with handler %s", event, handler)
                await handler(event, uow)
                if not self.suppress_events:
                    message_queue.extend(uow.collect_new_events())
            except Exception as e:
                sentry_sdk.capture_exception(e)
                logger.info("Exception handling event %s", event)
                continue

    async def handle_command(
        self,
        command: commands.Command,
        message_queue: list[Message],
        uow: unit_of_work.AbstractUnitOfWork,
    ):
        logger.debug("handling command %s", command)
        try:
            handler = self.command_handlers[type(command)]
            await handler(command, uow)
            if not self.suppress_events:
                message_queue.extend(uow.collect_new_events())
        except Exception:
            logger.exception("Exception handling command %s", command)
            raise
