from typing import cast

from fastapi import Request

from app.external.kafka.scoring_consumer import ScoringServiceConsumer
from app.services.data_service import DataService
from app.services.product_service import ProductService
from app.services.profile_snapshot_service import ProfileSnapshotService


def get_data_service(request: Request) -> DataService:
    """Возвращает DataService, сохранённый в State."""

    return cast(DataService, request.state.data_service)

def get_product_service(request: Request) -> ProductService:
    """Возвращает ProductService, сохранённый в State."""

    return cast(ProductService, request.state.product_service)

def get_snapshot_service(request: Request) -> ProfileSnapshotService:
    """Возвращает ProfileSnapshotService, сохранённый в State."""

    return cast(ProfileSnapshotService, request.state.profile_snapshot_service)

def get_consumer(request: Request) -> ScoringServiceConsumer:
    """Возвращает ScoringServiceConsumer, сохранённый в State."""

    return cast(ScoringServiceConsumer, request.state.consumer)
