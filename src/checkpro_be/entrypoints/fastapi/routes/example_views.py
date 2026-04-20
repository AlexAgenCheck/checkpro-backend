from fastapi import APIRouter, Depends

from src.checkpro_be.bootstrap import bus
from src.checkpro_be.entrypoints.fastapi.constants import (
    GOOGLE_CHAT_ROUTER_PREFIX,
    CHECKPRO,
)
from src.checkpro_be.entrypoints.fastapi.google.common import (
    verify_google_chat_request,
)
from src.checkpro_be.entrypoints.fastapi.google.event_handlers.common import (
    EventHandler,
)
from src.checkpro_be.entrypoints.fastapi.google.event_handlers.factories import (
    EventHandlerFactory,
    event_handlers,
    get_event_handler_factory,
)
from src.checkpro_be.entrypoints.fastapi.schemas import (
    GoogleChatEvent,
)

example_views_router = APIRouter(
    tags=["example"],
    prefix="<some-prefix>",
)


@example_views_router.post("/<some-path>")
async def on_event(
    uuid: uuid.UUID,  # uuid generated and sent from the client
):
    # build command from payload & dispatch it to the bus
    command = ExampleCommand(
        uuid=uuid,
    )
    await bus.handle(command)

    return {"uuid": uuid}
