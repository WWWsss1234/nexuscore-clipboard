from core.contracts import IEventBus, ILogger, LogLevel
from core.models import DomainEvent

class MetricsCollectorPlugin:
    def __init__(self) -> None:
        self._logger: ILogger | None = None
        self._devices = 0
        self._packets = 0
        self._min_temp: float | None = None
        self._max_temp: float | None = None

    @property
    def name(self) -> str:
        return "MetricsCollectorPlugin"

    def initialize(self, bus: IEventBus, logger: ILogger) -> None:
        self._logger = logger
        bus.subscribe("device.registered", self._on_device)
        bus.subscribe("telemetry.updated", self._on_telemetry)

    def _on_device(self, _: DomainEvent) -> None:
        self._devices += 1

    def _on_telemetry(self, event: DomainEvent) -> None:
        if ":" not in event.payload:
            return
        _, raw = event.payload.split(":", 1)
        t = float(raw)
        self._packets += 1
        self._min_temp = t if self._min_temp is None else min(self._min_temp, t)
        self._max_temp = t if self._max_temp is None else max(self._max_temp, t)

    def shutdown(self) -> None:
        if self._logger:
            self._logger.log(
                LogLevel.INFO, self.name,
                f"Итог: устройств={self._devices}, пакетов={self._packets}, "
                f"minT={self._min_temp}, maxT={self._max_temp}",
            )