import pytest
from common.exceptions.exception import DataServiceUnavailableError

from app.domain.loan_record import LoanRecord


@pytest.mark.asyncio
async def test_get_user_data_found(repo, mock_client, test_user):
    mock_client.get_user_data.return_value = {
        'profile': {'age': test_user.age,
                    'monthly_income': test_user.monthly_income,
                    'employment_type': test_user.employment_type,
                    'has_property': test_user.has_property},
        'history': [
            {
                'loan_id': 'loan_20250101_001',
                'product_name': 'MicroLoan',
                'amount': 1000000,
                'issue_date': '2025-01-01',
                'term_days': 30,
                'status': 'open',
                'close_date': None
            }
        ]
    }

    user, loans = await repo.get_user_data(test_user.phone)

    assert user.phone == test_user.phone
    assert len(loans) == 1
    assert isinstance(loans[0], LoanRecord)


@pytest.mark.asyncio
async def test_get_user_data_not_found(repo, mock_client, test_user):
    mock_client.get_user_data.return_value = None

    result = await repo.get_user_data(test_user.phone)

    assert result is None


@pytest.mark.asyncio
async def test_add_user_calls_put_user_data(repo, mock_client, test_user):
    await repo.add_user(test_user)
    payload = mock_client.put_user_data.call_args[0][0]

    assert mock_client.put_user_data.called
    assert payload.phone == test_user.phone


@pytest.mark.asyncio
async def test_add_loan_record_calls_put_user_data(
    repo,
    mock_client,
    test_user,
    test_product
):
    await repo.add_loan_record(test_user, test_product)
    payload = mock_client.put_user_data.call_args[0][0]

    assert mock_client.put_user_data.called
    assert payload.loan_entry.product_name == test_product.name
    assert payload.loan_entry.amount == test_product.max_amount
    assert payload.phone == test_user.phone


@pytest.mark.asyncio
async def test_add_user_with_loan_success(repo, mock_client, test_user, test_product):
    mock_client.put_user_data.return_value = {'status_code': 201}

    await repo.add_user_with_loan(test_user, test_product)
    payload = mock_client.put_user_data.call_args[0][0]

    assert mock_client.put_user_data.called
    assert payload.profile.age == test_user.age
    assert payload.loan_entry.product_name == test_product.name


@pytest.mark.asyncio
async def test_add_user_with_loan_failure(repo, mock_client, test_user, test_product):
    mock_client.put_user_data.side_effect = Exception('Ka boom')

    with pytest.raises(DataServiceUnavailableError):
        await repo.add_user_with_loan(test_user, test_product)
