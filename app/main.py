from app.container import ServiceContainer
from core.contracts import (
    IClipboard, ICommandDispatcher, IDeviceRepository, IEventBus, ILogger,
)
from core.models import DeviceCommand, TelemetryPacket
from modules.infra.clipboard_reader import ClipboardImageReader
from modules.infra.composite_logger import CompositeLogger
from modules.infra.console_logger import ConsoleLogger
from modules.infra.file_logger import FileLogger
from modules.infra.memory_device_repo import InMemoryDeviceRepo
from modules.infra.mock_command_dispatcher import MockCommandDispatcher
from modules.infra.sync_event_bus import SyncEventBus
from modules.plugins.metrics_collector_plugin import MetricsCollectorPlugin
from modules.plugins.save_image_plugin import SaveImagePlugin
from modules.plugins.threshold_alert_plugin import ThresholdAlertPlugin
from modules.services.clipboard_service import ClipboardService
from modules.services.control_service import ControlService
from modules.services.telemetry_service import TelemetryService

def main() -> None:
    container = ServiceContainer()

    composite = CompositeLogger()
    composite.add_logger(ConsoleLogger())
    composite.add_logger(FileLogger("nexus.log"))
    logger = container.register_singleton(ILogger, composite)

    bus  = container.register_singleton(IEventBus, SyncEventBus())
    repo = container.register_singleton(IDeviceRepository, InMemoryDeviceRepo())
    clip = container.register_singleton(IClipboard, ClipboardImageReader("out"))
    dispatcher = container.register_singleton(ICommandDispatcher, MockCommandDispatcher())

    telemetry = container.register_singleton(
        TelemetryService, TelemetryService(repo=repo, bus=bus, logger=logger)
    )
    clipboard_svc = container.register_singleton(
        ClipboardService, ClipboardService(clipboard=clip, bus=bus, logger=logger)
    )
    control = container.register_singleton(
        ControlService,
        ControlService(repo=repo, dispatcher=dispatcher, bus=bus, logger=logger),
    )

    container.add_plugin(ThresholdAlertPlugin(80.0))
    container.add_plugin(MetricsCollectorPlugin())
    container.add_plugin(SaveImagePlugin("out"))
    container.start_plugins()

    telemetry.register_device("SRV-01", "Главный узел")
    telemetry.process_packet(TelemetryPacket("SRV-01", 45.2, 12.1, 1700000100))
    telemetry.process_packet(TelemetryPacket("SRV-01", 84.7, 12.0, 1700000200))

    control.send_command(DeviceCommand("SRV-01", "COOLING_ON", "admin"))
    control.send_command(DeviceCommand("SRV-01", "REBOOT", "admin"))
    control.send_command(DeviceCommand("UNKNOWN", "REBOOT", "admin"))

    clipboard_svc.capture()

    container.stop_plugins()

if __name__ == "__main__":
    main()