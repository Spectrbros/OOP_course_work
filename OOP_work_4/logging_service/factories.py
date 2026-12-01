from logging_service.formatters import CsvFormatter, JsonFormatter, TextFormatter
from logging_service.logger import ILogger
from logging_service.loggers import ConsoleLogger, FileLogger, NullLogger


FORMATTERS = {
    "text": TextFormatter,
    "json": JsonFormatter,
    "csv": CsvFormatter,
}

LOGGERS = {
    "console": ConsoleLogger,
    "null": NullLogger,
}


def create_formatter(type_name: str):
    key = type_name.lower()
    if key not in FORMATTERS:
        raise ValueError(f"Unknown log format: {type_name}. Available: text, json, csv")
    return FORMATTERS[key]()


def create_logger(type_name: str, filename: str | None = None) -> ILogger:
    key = type_name.lower()
    if key == "file":
        return FileLogger(filename if filename is not None else "shop.log")
    if key not in LOGGERS:
        raise ValueError(f"Unknown logger type: {type_name}. Available: console, file, null")
    return LOGGERS[key]()
