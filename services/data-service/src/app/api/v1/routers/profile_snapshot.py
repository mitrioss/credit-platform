from fastapi import APIRouter, Depends, HTTPException, status

from app.api.depends import get_snapshot_service
from app.api.v1.schemas.responses import ProfileSnapshot
from app.services.exceptions import DataNotFoundError
from app.services.profile_snapshot_service import ProfileSnapshotService

snapshot_router = APIRouter(tags=['Profile Snapshots'], prefix='/api/v1')


@snapshot_router.get(
    '/loans/{loan_id}/profile-snapshot',
    response_model=ProfileSnapshot,
    summary='Получить snapshot профиля по займу',
    description='Возвращает замороженный профиль пользователя, '
    'связанный с указанным loan_entry_id.'
)
async def get_snapshot_by_loan_id(
    loan_id: str,
    snapshot_service: ProfileSnapshotService = Depends(get_snapshot_service),
) -> ProfileSnapshot:
    """
    Возвращает snapshot профиля, связанный с указанным loan_id.
    """

    try:
        return await snapshot_service.get_snapshot_by_loan_id(loan_id)

    except DataNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
