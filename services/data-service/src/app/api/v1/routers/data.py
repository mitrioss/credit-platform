from typing import Annotated

from common.schemas.product import Product
from common.schemas.user import PhoneStr
from common.schemas.user_data_request import UserDataRequest
from common.types.enums import FlowType
from fastapi import APIRouter, Depends, HTTPException
from fastapi.params import Query
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.api.v1.routers.depends import get_data_service, get_product_service
from app.api.v1.schemas.user_data import UserDataResponse
from app.services.data_service import DataService
from app.services.exceptions import DataNotFoundError, InvalidUserDataError
from app.services.product_service import ProductService

data_router = APIRouter(tags=['Работа с данными пользователей'], prefix='/api/v1')

@data_router.get(
    '/products',
    response_model=list[Product],
    summary='Получение списка продуктов с возможностью фильтрации по типу флоу.',
)
async def get_products(
        flow_type: Annotated[
        FlowType | None,
        Query(description='Тип флоу: pioneer / repeater')
    ] = None,
    service: ProductService = Depends(get_product_service)
) -> list[Product]:
    """Получает список продуктов с учётом опционального фильтра по типу флоу.

    Args:
        flow_type: Тип флоу (`pioneer` или `repeater`), используемый для фильтрации.
        service: Сервис, предоставляющий доступ к продуктам.

    Raises:
        HTTPException:
            422 - неверные параметры запроса,
            500 - внутренняя ошибка сервера.

    Returns:
        list[Product]: Список доступных продуктов.
    """
    try:
        return await service.get_products(flow_type)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@data_router.get(
    '/user-data',
    response_model=UserDataResponse,
    summary='Получение данных пользователя по номеру телефона',
)
async def get_user_data_by_phone(
    phone: Annotated[PhoneStr, Query(...)],
    service: DataService = Depends(get_data_service)
) -> UserDataResponse:
    """Получение данных пользователя по номеру телефона.

    Возвращает профиль пользователя и историю займов.

    Args:
        phone: Номер телефона пользователя.
        service: Сервис для работы с данными пользователей.

    Raises:
        HTTPException:
            404 - пользователь не найден,
            422 - ошибка валидации,
            500 - внутренняя ошибка сервера.

    Returns:
        UserDataResponse: Профиль и история займов пользователя.
    """
    try:
        return await service.get_user_data_by_phone(phone)
    except DataNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@data_router.put(
    '/user-data',
    summary='Создание/обновление данных о пользователе',
)
async def create_or_update_user_data(
    data: UserDataRequest,
    service: DataService = Depends(get_data_service)
) -> JSONResponse:
    """Создание или обновление данных пользователя.

    Если пользователя или кредита нет — создаёт новую запись,
    иначе обновляет существующие данные.

    Args:
        data: Данные пользователя.
        service: Сервис для работы с данными пользователей.

    Raises:
        HTTPException:
            404 - пользователь не найден,
            422 - ошибка валидации,
            500 - внутренняя ошибка сервера.

    Returns:
        JSONResponse: Сообщение о результате операции.
    """
    try:
        status_code = await service.create_or_update_user_data(data)
        return JSONResponse(status_code=status_code, content={'message': 'Success'})

    except DataNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except InvalidUserDataError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
