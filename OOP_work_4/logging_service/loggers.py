from logging_service.formatters import ILogFormatter
from logging_service.logger import ILogger


class ConsoleLogger(ILogger):
    def log(self, data) -> None:
        print(self.format_data(data))


class FileLogger(ILogger):
    def __init__(self, filename: str, formatter: ILogFormatter | None = None) -> None:
        super().__init__(formatter)
        self.filename = filename
        self.file = open(filename, "a", encoding="utf-8")

    @property
    def name(self) -> str:
        return f"FileLogger({self.filename})"

    def log(self, data) -> None:
        record = self.format_data(data)
        if self.file is None or self.file.closed:
            self.file = open(self.filename, "a", encoding="utf-8")
        self.file.write(record + "\n")
        self.file.flush()

    def close(self) -> None:
        if self.file is not None and not self.file.closed:
            self.file.close()
        self.file = None

    def __enter__(self) -> "FileLogger":
        return self

    def __exit__(self, error_type, error, traceback) -> bool:
        self.close()
        return False


class NullLogger(ILogger):
    def log(self, data) -> None:
        pass
