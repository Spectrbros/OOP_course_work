from logging_service.log_event import LogEvent, LogLevel, LogSource
from logging_service.logger import ILogger


class ErrorHandler:
    def __init__(self, logger: ILogger) -> None:
        self.logger = logger

    def report(self, error, source: str = LogSource.ERROR) -> str:
        message = str(error)
        self.logger.log(LogEvent.now(LogLevel.ERROR, source, message))
        return message
