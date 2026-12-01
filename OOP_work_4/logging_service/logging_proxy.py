import sys

from logging_service.factories import create_formatter, create_logger
from logging_service.logger import ILogger
from logging_service.loggers import NullLogger


class LoggingProxy(ILogger):
    def __init__(self, current_logger: ILogger | None = None, formatter=None) -> None:
        if isinstance(formatter, str):
            formatter = create_formatter(formatter)
        super().__init__(formatter)
        self.current_logger = current_logger if current_logger is not None else NullLogger()

    def log(self, data) -> None:
        record = self.format_data(data)
        try:
            self.current_logger.log(record)
        except OSError as error:
            print(f"Logging error: {error}", file=sys.stderr)

    def set_logger(self, logger, filename: str | None = None) -> None:
        if isinstance(logger, str):
            logger = create_logger(logger, filename)
        if logger is self.current_logger:
            return
        old_logger = self.current_logger
        self.current_logger = logger
        old_logger.close()

    def set_formatter(self, formatter) -> None:
        if isinstance(formatter, str):
            formatter = create_formatter(formatter)
        self.formatter = formatter

    def close(self) -> None:
        self.current_logger.close()

    def __str__(self) -> str:
        return f"LoggingProxy(logger={self.current_logger.name}, formatter={type(self.formatter).__name__})"
