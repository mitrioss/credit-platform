import asyncio
import json
from typing import Any, Dict, Protocol

import httpx

from common.exceptions.exception import ClientConnectionError, ClientHttpError


class RequestData(Protocol):
    """Протокол для объектов, умеющих сериализоваться в JSON."""

    def model_dump(self) -> Dict[str, Any]:
        ...


class Client:
    """Асинхронный клиент с ретраями для взаимодействия с REST-сервисами."""

    def __init__(
            self, base_url: str, 
            timeout,
            retries, 
            retry_delay, 
            session: httpx.AsyncClient
    ):
        self.base_url = base_url.rstrip('/')
        self.client_session = session
        self.timeout = timeout
        self.retries = retries
        self.retry_delay = retry_delay

    async def _request(self, method: str, uri: str, data: RequestData | None = None):        
        """Выполняет HTTP-запрос с учётом количества повторных попыток.

        Возвращает JSON-ответ (или текст, если JSON отсутствует) и выкидывает
        исключения при ошибках статуса или соединения.
        """

        full_url = f"{self.base_url}/{uri.lstrip('/')}"
        payload = data.model_dump() if data else None
        
        for attempt in range(self.retries + 1):
            try:
                response = await self.client_session.request(
                    method,
                    full_url,
                    json=payload,
                    timeout=self.timeout,
                )

                if response.status_code >= 400:
                    raise ClientHttpError(response.status_code, response.text)
                
                try:
                    return response.json()
                
                except json.JSONDecodeError:
                    return {"text": response.text}

            except ClientHttpError:
                raise
            
            except httpx.RequestError as e:
                if attempt < self.retries:
                    await asyncio.sleep(self.retry_delay)
                    continue
                
                raise ClientConnectionError(
                    f"Connection failed after {self.retries + 1} attempts: {e}"
                ) from e

    async def get(self, uri: str) -> Any:
        """Отправляет GET-запрос на указанный URI и возвращает ответ."""
        return await self._request("GET", uri)

    async def put(self, uri: str, data: RequestData) -> Any:
        """Отправляет PUT-запрос с телом `data` и возвращает ответ."""
        return await self._request("PUT", uri, data)
    
    async def post(self, uri: str, data: RequestData | None = None) -> dict[str, Any]:
        """Отправляет POST-запрос с телом `data` и возвращает ответ."""
        
        return await self._request("POST", uri, data)
