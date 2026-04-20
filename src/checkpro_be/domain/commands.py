# pylint: disable=too-few-public-methods


from dataclasses import dataclass


class Command:
    pass


@dataclass(kw_only=True, slots=True, frozen=True)
class ExampleCommand(Command):
    uuid: uuid.UUID
