from typing import cast

from fastapi import Request

from app.services.antifraud_service import AntifraudService
from app.services.attempts_service import AttemptsService


def get_antifraud_service(request: Request) -> AntifraudService:
    """Возвращает AntifraudService, сохранённый в State"""

    return cast(AntifraudService, request.state.antifraud_service)


def get_attempts_service(request: Request) -> AttemptsService:
    """Возвращает AttemptsService, сохранённый в State"""

    return cast(AttemptsService, request.state.attempts_service)
