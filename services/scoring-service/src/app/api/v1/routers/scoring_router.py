from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError

from app.api.v1.schemas.decision import DecisionResponse
from app.api.v1.schemas.user import PioneerRequest, RepeaterRequest
from app.data_sources.repositories.user_repository import (
    UserRepository,
    populate_repository,
)
from app.services.scoring_service import ScoringService, UserNotFoundError

scoring_router = APIRouter(tags=['Скоринг клиента'], prefix='/api/v1/scoring')

user_repository = UserRepository()

def get_user_repository() -> UserRepository:
    """Возвращает репозиторий с тестовыми данными"""
    populate_repository(user_repository)
    return user_repository

def get_scoring_service(
        user_repository: UserRepository = Depends(get_user_repository)
) -> ScoringService:
    return ScoringService(user_repository)

@scoring_router.post(
    '/pioneer',
    response_model=DecisionResponse,
    summary='Скоринг нового клиента',
    description='Принимает данные пользователя и список продуктов. '
    'Возвращает решение (accepted/rejected) и подходящий продукт.'
    'Доступные продукты для pioneer: MicroLoan, QuickMoney, ConsumerLoan',
)
def pioneer_scoring(
    request: PioneerRequest,
    service: ScoringService = Depends(get_scoring_service)
    ) -> DecisionResponse:
    try:
        return service.pioneer_scoring(request.user_data, request.products)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@scoring_router.post(
    '/repeater',
    response_model=DecisionResponse,
    summary='Скоринг повторного клиента',
    description='Принимает номер пользователя и список продуктов. '
    'Возвращает решение (accepted/rejected) и подходящий продукт. '
    'Доступные продукты для repeater: LoyaltyLoan, AdvantagePlus, PrimeCredit',
)
def repeater_scoring(
    request: RepeaterRequest,
    service: ScoringService = Depends(get_scoring_service)
) -> DecisionResponse:
    try:
        return service.repeater_scoring(request.phone, request.products)
    except UserNotFoundError as e:
            raise HTTPException(status_code=404, detail='User not found') from e
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
