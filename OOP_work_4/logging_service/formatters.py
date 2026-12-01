import json
from abc import ABC, abstractmethod

from logging_service.log_event import LogEvent


class ILogFormatter(ABC):
    @abstractmethod
    def format(self, event: LogEvent) -> str:
        ...


class TextFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        timestamp = event.timestamp.replace("T", " ")
        return f"[{timestamp}] [{event.level.value}] [{event.source}] {event.message}"


class JsonFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        data = {
            "timestamp": event.timestamp,
            "level": event.level.value,
            "source": event.source,
            "message": event.message,
        }
        return json.dumps(data, ensure_ascii=False)


class CsvFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        timestamp = event.timestamp.replace("T", " ")
        source = self.clean(event.source)
        message = self.clean(event.message)
        return f"{timestamp};{event.level.value};{source};{message}"

    def clean(self, value: str) -> str:
        return str(value).replace(";", " ").replace("\r", " ").replace("\n", " ")
