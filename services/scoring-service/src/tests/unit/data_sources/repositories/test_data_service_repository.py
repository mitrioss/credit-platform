from common.schemas.loan import LoanEntry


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
                'interest_rate_daily': '10.5',
                'term_days': 30,
                'status': 'open',
                'close_date': None
            }
        ]
    }

    user, loans = await repo.get_user_data(test_user.phone)

    assert user.age == test_user.age
    assert user.monthly_income == test_user.monthly_income
    assert len(loans) == 1
    assert isinstance(loans[0], LoanEntry)


async def test_get_user_data_not_found(repo, mock_client, test_user):
    mock_client.get_user_data.return_value = None

    result = await repo.get_user_data(test_user.phone)

    assert result is None
