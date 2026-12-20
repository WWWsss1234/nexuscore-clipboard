from pathlib import Path
import shutil

from core.contracts import IEventBus, ILogger, LogLevel
from core.models import DomainEvent

class SaveImagePlugin:
    def __init__(self, target_dir: str = "out") -> None:
        self._target_dir = Path(target_dir)
        self._target_dir.mkdir(parents=True, exist_ok=True)
        self._logger: ILogger | None = None

    @property
    def name(self) -> str:
        return "SaveImagePlugin"

    def initialize(self, bus: IEventBus, logger: ILogger) -> None:
        self._logger = logger
        bus.subscribe("clipboard.image", self._on_image)

    def _on_image(self, event: DomainEvent) -> None:
        src = Path(event.payload)
        if not src.exists():
            if self._logger:
                self._logger.log(LogLevel.ERROR, self.name, f"Файл не найден: {src}")
            return
        dst = self._target_dir / f"saved_{src.name}"
        shutil.copy2(src, dst)
        if self._logger:
            self._logger.log(LogLevel.INFO, self.name, f"Сохранено: {dst}")

    def shutdown(self) -> None:
        if self._logger:
            self._logger.log(LogLevel.INFO, self.name, "Остановка")