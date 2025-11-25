from common.types.enums import EmploymentType, ProductNameType, StatusType

from app.domain.loan import LoanEntry
from app.domain.profile_snapshot import ProfileSnapshot


async def test_returns_none_when_user_data_is_none(repository, mock_client):
    mock_client.get_user_data.return_value = None

    result = await repository.get_history_by_phone('79001234567')

    mock_client.get_user_data.assert_awaited_once_with('79001234567')
    assert result is None


async def test_get_history_by_phone_returns_history_none(repository, mock_client):
    mock_client.get_user_data.return_value = {'history': []}

    result = await repository.get_history_by_phone('79001234567')

    mock_client.get_user_data.assert_awaited_once_with('79001234567')
    assert result == []


async def test_get_history_by_phone_success(repository, mock_client):
    history_entry = {
        'loan_id': 'loan-42',
        'product_name': ProductNameType.MicroLoan,
        'amount': 50_000,
        'issue_date': '2024-01-10',
        'term_days': 30,
        'interest_rate_daily': '0.7',
        'overdue': False,
        'status': StatusType.open,
        'close_date': None,
    }
    mock_client.get_user_data.return_value = {'history': [history_entry]}

    result = await repository.get_history_by_phone('79001234567')

    mock_client.get_user_data.assert_awaited_once_with('79001234567')
    assert len(result) == 1
    assert isinstance(result[0], LoanEntry)
    assert result[0].loan_id == history_entry['loan_id']
    assert result[0].product_name == ProductNameType.MicroLoan
    assert result[0].status == StatusType.open


async def test_get_snapshot_by_loan_id_success(repository, mock_client):
    snapshot_data = {
        'id': 1,
        'profile_id': 101,
        'loan_id': 'loan-99',
        'age': 30,
        'monthly_income': 120_000,
        'employment_type': EmploymentType.full_time,
        'has_property': True,
        'snapshot_date': '2024-01-15',
    }
    mock_client.get_loan_snapshot.return_value = snapshot_data

    result = await repository.get_snapshot_by_loan_id('loan-99')

    mock_client.get_loan_snapshot.assert_awaited_once_with('loan-99')
    assert isinstance(result, ProfileSnapshot)
    assert result.loan_id == 'loan-99'
    assert result.employment_type == EmploymentType.full_time
