
import pytest
from common.types.enums import EmploymentType

from app.api.v1.schemas.responses import ProfileSnapshot
from app.services.exceptions import DataNotFoundError


async def test_get_snapshot_by_loan_id_success(
        snapshot_service, snapshot_repo, snapshot_data
):
    snapshot_repo.get_snapshot_by_loan_id.return_value = snapshot_data


    result = await snapshot_service.get_snapshot_by_loan_id('loan-1')

    snapshot_repo.get_snapshot_by_loan_id.assert_awaited_once_with('loan-1')
    assert isinstance(result, ProfileSnapshot)
    assert result.loan_id == 'loan-1'
    assert result.employment_type == EmploymentType.full_time


async def test_get_snapshot_by_loan_id_raises_not_found(
    snapshot_service, snapshot_repo
):
    snapshot_repo.get_snapshot_by_loan_id.return_value = None

    with pytest.raises(DataNotFoundError):
        await snapshot_service.get_snapshot_by_loan_id('missing')

    snapshot_repo.get_snapshot_by_loan_id.assert_awaited_once_with('missing')


async def test_create_snapshot_calls_repo(snapshot_service, snapshot_repo, mocker):
    profile = mocker.Mock()
    loan_entry = mocker.Mock()

    await snapshot_service.create_snapshot(profile, loan_entry)

    snapshot_repo.create_snapshot.assert_awaited_once_with(profile, loan_entry)
