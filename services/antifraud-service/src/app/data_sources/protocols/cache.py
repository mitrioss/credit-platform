from typing import Any, Protocol


class CacheProtocol(Protocol):
    async def is_connected(self) -> bool:
        ...

    async def set(self, key: str, value: Any) -> None:
        ...

    async def scan_keys(self, pattern: str) -> list[str]:
        ...
