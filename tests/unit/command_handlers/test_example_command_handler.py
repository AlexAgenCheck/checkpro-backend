import uuid

from src.checkpro_be.domain import commands
from tests.unit.conftest import BootstrapTestApp


class TestExampleCommandHandler:
    async def test_handle_example_command(
        self, bootstrap_unit_test_app: BootstrapTestApp
    ):
        bus = bootstrap_unit_test_app()
        cmd = commands.ExampleCommand(
            uuid=uuid.uuid4(),
        )

        await bus.handle(cmd)

        example = await bus.uow_factory.create_unit_of_work().example_models.get(
            cmd.uuid
        )

        assert example is not None, "Example not found"
        assert example.uuid == cmd.uuid, "Example UUID does not match"
