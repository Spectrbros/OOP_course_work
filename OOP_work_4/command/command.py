from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class CommandResult:
    success: bool
    message: str


class Command(ABC):
    def __init__(self, facade):
        self._facade = facade

    def execute(self) -> CommandResult:
        try:
            return CommandResult(True, self.run())
        except (ValueError, KeyError) as error:
            return CommandResult(False, self.format_error(error))

    def format_error(self, error) -> str:
        if isinstance(error, KeyError) and len(error.args) > 0:
            return str(error.args[0])
        return str(error)

    @abstractmethod
    def run(self) -> str:
        ...
