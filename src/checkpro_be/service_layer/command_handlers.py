from typing import Callable, Type

from src.checkpro_be.domain import commands, exceptions, model
from src.checkpro_be.service_layer import unit_of_work
from src.checkpro_be.service_layer.service_functions import (
    get_or_create_account,
    get_or_create_member,
    get_or_create_space,
)


async def handle_example_command(
    cmd: commands.ExampleCommand,
    uow: unit_of_work.AbstractUnitOfWork,
):
    async with uow:
        example_model = model.ExampleModel.create(cmd.uuid)
        uow.example_models.add(example_model)
        await uow.commit()


COMMAND_HANDLERS: dict[Type[commands.Command], Callable] = {
    commands.ExampleCommand: handle_example_command,
}
