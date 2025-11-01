from typing import Any, Protocol


class CacheProtocol(Protocol):
    """Протокол для взаимодействия с кэшем."""

    async def get(self, key: str) -> Any | None: ...

    async def set(self, key: str, value: Any) -> None: ...

    async def delete(self, key: str) -> None:  ...
