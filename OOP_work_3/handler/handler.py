from abc import ABC


class Handler(ABC):
    def __init__(self):
        self._next = None

    def set_next(self, handler):
        self._next = handler
        return handler

    def handle(self, tokens):
        command = self.process(tokens)
        if command is not None:
            return command
        if self._next is not None:
            return self._next.handle(tokens)
        return None

    def process(self, tokens):
        return None
