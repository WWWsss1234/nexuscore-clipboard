import threading
from datetime import datetime
from pathlib import Path
from core.contracts import LogLevel

class FileLogger:
    def __init__(self, log_path: str = "nexus.log") -> None:
        self._path = Path(log_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def log(self, level: LogLevel, module: str, message: str) -> None:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{ts}] [{level.value}] [{module}] {message}\n"
        with self._lock:
            with self._path.open("a", encoding="utf-8") as f:
                f.write(line)
                f.flush()