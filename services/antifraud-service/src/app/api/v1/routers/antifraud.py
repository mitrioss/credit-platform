from common.exceptions.exception import (
    CacheUnavailableError,
    DataServiceUnavailableError,
    UserNotFoundError,
)
from common.schemas.antifraud_request import PioneerRequest, RepeaterRequest
from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError

from app.api.depends import get_antifraud_service
from app.api.v1.schemas.responses import DecisionResponse
from app.services.antifraud_service import AntifraudService

antifraud_router = APIRouter(tags=['Проверка клиента'], prefix='/api/v1/antifraud')

@antifraud_router.post(
    '/pioneer/check',
    response_model=DecisionResponse,
    summary='Проверка нового клиента',
    description=(
        'Принимает профиль нового клиента: phone (формат 7XXXXXXXXXX), \n\n'
        'Возвращает решение passed/rejected и, при отказе, список reasons.'
    ),
)
async def pioneer_check(
    request: PioneerRequest,
    service: AntifraudService = Depends(get_antifraud_service)
    ) -> DecisionResponse:
    """Выполняет проверку нового клиента на основе данных профиля и кол-во заявок."""

    try:
        return await service.pioneer_check(request.user_data)

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    except CacheUnavailableError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@antifraud_router.post(
    '/repeater/check',
    response_model=DecisionResponse,
    summary='Проверка повторного клиента',
    description=(
        'Принимает phone (формат 7XXXXXXXXXX) и current_profile:\n\n'
        'Возвращает решение passed/rejected и список reasons при отказе.'
    ),
)
async def repeater_check(
    request: RepeaterRequest,
    service: AntifraudService = Depends(get_antifraud_service)
) -> DecisionResponse:
    """Выполняет проверку повторного клиента на основе данных профиля и истории."""

    try:
        return await service.repeater_check(request.phone, request.current_profile)

    except UserNotFoundError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    except DataServiceUnavailableError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
