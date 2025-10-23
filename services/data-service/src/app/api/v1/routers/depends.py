
from typing import cast

from fastapi import Request

from app.services.data_service import DataService


def get_data_service(request: Request) -> DataService:
    return cast(DataService, request.state.data_service)
