from core.contracts import IClipboard, IEventBus, ILogger, LogLevel
from core.models import DomainEvent
from core.result import Result

class ClipboardService:
    def __init__(self, clipboard: IClipboard, bus: IEventBus, logger: ILogger) -> None:
        self._clipboard = clipboard
        self._bus = bus
        self._logger = logger

    def capture(self) -> Result[None]:
        if not self._clipboard.has_image():
            self._logger.log(LogLevel.WARN, "ClipboardService", "В буфере нет картинки")
            return Result.fail("В буфере нет изображения")

        res = self._clipboard.read_image()
        if not res.is_ok:
            self._logger.log(LogLevel.ERROR, "ClipboardService", res.error)
            return Result.fail(res.error)

        img = res.value
        self._logger.log(LogLevel.INFO, "ClipboardService",
                         f"Картинка прочитана: {img.width}x{img.height} -> {img.path}")
        self._bus.publish(DomainEvent("clipboard.image", img.path))
        return Result.ok(None)