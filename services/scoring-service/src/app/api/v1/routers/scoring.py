from common.exceptions.exception import (
    AntifraudServiceUnavailableError,
    DataServiceUnavailableError,
    UserNotFoundError,
)
from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError

from app.api.depends import get_scoring_service
from app.api.v1.schemas.decision import DecisionResponse
from app.api.v1.schemas.scoring_requests import PioneerRequest, RepeaterRequest
from app.services.scoring_service import ScoringService

scoring_router = APIRouter(tags=['Скоринг клиента'], prefix='/api/v1/scoring')

@scoring_router.post(
    '/pioneer',
    response_model=DecisionResponse,
    summary='Скоринг нового клиента',
    description='Принимает данные пользователя и список продуктов.\n\n'
    'Возвращает решение (accepted/rejected) и подходящий продукт.\n\n'
    'Доступные продукты для pioneer: MicroLoan, QuickMoney, ConsumerLoan',
)
async def pioneer_scoring(
    request: PioneerRequest,
    service: ScoringService = Depends(get_scoring_service)
    ) -> DecisionResponse:
    """Выполняет скоринг нового клиента на основе данных профиля и продуктов."""

    try:
        return await service.pioneer_scoring(request.user_data, request.products)

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    except DataServiceUnavailableError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except AntifraudServiceUnavailableError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@scoring_router.post(
    '/repeater',
    response_model=DecisionResponse,
    summary='Скоринг повторного клиента',
    description='Принимает номер пользователя и список продуктов.\n\n'
    'Возвращает решение (accepted/rejected) и подходящий продукт.\n\n'
    'Доступные продукты для repeater: LoyaltyLoan, AdvantagePlus, PrimeCredit',
)
async def repeater_scoring(
    request: RepeaterRequest,
    service: ScoringService = Depends(get_scoring_service)
) -> DecisionResponse:
    """Выполняет скоринг повторного клиента по телефону и списку продуктов."""

    try:
        return await service.repeater_scoring(request.phone, request.products)

    except UserNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e)) from e

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    except DataServiceUnavailableError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except AntifraudServiceUnavailableError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
