from core.models import DeviceCommand
from core.result import Result

class MockCommandDispatcher:
    def dispatch(self, command: DeviceCommand) -> Result[None]:
        return Result.ok(None)