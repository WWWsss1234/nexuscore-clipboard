from core.contracts import (
    ICommandDispatcher,
    IDeviceRepository,
    IEventBus,
    ILogger,
    LogLevel,
)
from core.models import DeviceCommand, DeviceStatus, DomainEvent
from core.result import Result

class ControlService:
    def __init__(
        self,
        repo: IDeviceRepository,
        dispatcher: ICommandDispatcher,
        bus: IEventBus,
        logger: ILogger,
    ) -> None:
        self._repo = repo
        self._dispatcher = dispatcher
        self._bus = bus
        self._logger = logger

    def send_command(self, command: DeviceCommand) -> Result[None]:
        dev_res = self._repo.find_by_id(command.device_id)
        if not dev_res.is_ok:
            self._logger.log(LogLevel.ERROR, "ControlService", f"Команда отклонена: {dev_res.error}")
            return Result.fail(dev_res.error)

        device = dev_res.value
        if device.status == DeviceStatus.OFFLINE:
            msg = f"Устройство {device.id} в статусе OFFLINE — команда невозможна"
            self._logger.log(LogLevel.WARN, "ControlService", msg)
            return Result.fail(msg)

        dispatch_res = self._dispatcher.dispatch(command)
        if not dispatch_res.is_ok:
            self._logger.log(LogLevel.ERROR, "ControlService", f"Ошибка отправки: {dispatch_res.error}")
            return dispatch_res

        payload = f"{command.device_id}:{command.command_name}:{command.issued_by}"
        self._bus.publish(DomainEvent(topic="command.dispatched", payload=payload))
        self._logger.log(LogLevel.INFO, "ControlService",
                         f"Команда {command.command_name} отправлена на {command.device_id}")
        return Result.ok(None)