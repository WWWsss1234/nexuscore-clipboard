from typing import Any, TypeVar
from core.contracts import IEventBus, ILogger, IPlugin

TInterface = TypeVar("TInterface")

class ServiceContainer:
    def __init__(self) -> None:
        self._services: dict[type[Any], Any] = {}
        self._plugins: list[IPlugin] = []

    def register_singleton(self, interface: type[TInterface], instance: TInterface) -> TInterface:
        if not isinstance(instance, interface):
            raise TypeError(f"{type(instance).__name__} не реализует {interface.__name__}")
        self._services[interface] = instance
        return instance

    def resolve(self, interface: type[TInterface]) -> TInterface:
        if interface not in self._services:
            raise KeyError(f"Сервис {interface.__name__} не зарегистрирован")
        return self._services[interface]  # type: ignore

    def add_plugin(self, plugin: IPlugin) -> None:
        if not isinstance(plugin, IPlugin):
            raise TypeError(f"{type(plugin).__name__} не реализует IPlugin")
        self._plugins.append(plugin)

    def start_plugins(self) -> None:
        bus = self.resolve(IEventBus)
        logger = self.resolve(ILogger)
        for p in self._plugins:
            p.initialize(bus, logger)

    def stop_plugins(self) -> None:
        for p in reversed(self._plugins):
            p.shutdown()