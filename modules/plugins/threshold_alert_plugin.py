from core.contracts import IEventBus, ILogger, LogLevel
from core.models import DomainEvent

class ThresholdAlertPlugin:
    def __init__(self, critical_temp: float) -> None:
        self._critical_temp = critical_temp
        self._logger: ILogger | None = None

    @property
    def name(self) -> str:
        return "ThresholdAlertPlugin"

    def initialize(self, bus: IEventBus, logger: ILogger) -> None:
        self._logger = logger
        bus.subscribe("telemetry.updated", self._on_telemetry)

    def _on_telemetry(self, event: DomainEvent) -> None:
        if ":" not in event.payload:
            return
        dev_id, raw = event.payload.split(":", 1)
        temp = float(raw)
        if temp >= self._critical_temp and self._logger:
            self._logger.log(LogLevel.WARN, self.name,
                             f"ТРЕВОГА! Перегрев {dev_id} ({temp:.1f} C)")

    def shutdown(self) -> None:
        if self._logger:
            self._logger.log(LogLevel.INFO, self.name, "Остановка")