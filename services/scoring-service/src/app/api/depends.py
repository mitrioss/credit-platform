from typing import cast

from fastapi import Request

from app.services.scoring_service import ScoringService


def get_scoring_service(request: Request) -> ScoringService:
    """Возвращает ScoringService, сохранённый в State"""

    return cast(ScoringService, request.state.scoring_service)
