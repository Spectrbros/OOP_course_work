from abc import ABC, abstractmethod

from logging_service.formatters import ILogFormatter, TextFormatter
from logging_service.log_event import LogEvent


class ILogger(ABC):
    def __init__(self, formatter: ILogFormatter | None = None) -> None:
        self.formatter = formatter if formatter is not None else TextFormatter()

    @property
    def name(self) -> str:
        return type(self).__name__

    def set_formatter(self, formatter: ILogFormatter) -> None:
        self.formatter = formatter

    def format_data(self, data) -> str:
        if isinstance(data, LogEvent):
            return self.formatter.format(data)
        return str(data)

    @abstractmethod
    def log(self, data) -> None:
        ...

    def close(self) -> None:
        pass
