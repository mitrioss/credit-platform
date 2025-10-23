import logging
import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class TimingMiddleware(BaseHTTPMiddleware):
    """Middleware для измерения времени обработки HTTP-запросов."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """Логирует длительность обработки запроса в миллисекундах."""
        start_time = time.time()
        response = await call_next(request)
        end_time = time.time()
        duration = (end_time - start_time) * 1000
        logger.info(f'Request to {request.url.path} took {duration:.2f} ms')
        return response
