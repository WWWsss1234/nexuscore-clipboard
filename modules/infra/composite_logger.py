import threading
from core.contracts import ILogger, LogLevel

class CompositeLogger:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._loggers: list[ILogger] = []

    def add_logger(self, logger: ILogger) -> None:
        with self._lock:
            self._loggers.append(logger)

    def log(self, level: LogLevel, module: str, message: str) -> None:
        with self._lock:
            loggers = list(self._loggers)
        for lg in loggers:
            lg.log(level, module, message)