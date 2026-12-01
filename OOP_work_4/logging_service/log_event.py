import json
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class LogLevel(Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    ALERT = "ALERT"


class LogSource:
    USER = "USER"
    ORDER = "ORDER"
    PRICE = "PRICE"
    WAREHOUSE = "WAREHOUSE"
    ERROR = "ERROR"
    DELIVERY = "DELIVERY"
    DISCOUNT = "DISCOUNT"


@dataclass(frozen=True)
class LogEvent:
    timestamp: str
    level: LogLevel
    source: str
    message: str

    @staticmethod
    def get_current_timestamp() -> str:
        return datetime.now().replace(microsecond=0).isoformat()

    @classmethod
    def now(cls, level: LogLevel, source: str, message: str) -> "LogEvent":
        return cls(cls.get_current_timestamp(), level, source, message)

    def __str__(self) -> str:
        timestamp = self.timestamp.replace("T", " ")
        return f"[{timestamp}] [{self.level.value}] [{self.source}] {self.message}"


def log_event_from_json(line: str) -> LogEvent:
    data = json.loads(line)
    return LogEvent(data["timestamp"], LogLevel(data["level"]), data["source"], data["message"])


def read_json_log(filename: str) -> list[LogEvent]:
    events = []
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip() != "":
                events.append(log_event_from_json(line))
    return events
