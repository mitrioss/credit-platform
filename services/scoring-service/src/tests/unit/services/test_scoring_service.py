import pytest

from app.api.v1.schemas.decision import DecisionType
from app.services.scoring_service import UserNotFoundError


def test_pioneer_scoring_accepted(test_service, mock_repo, test_user, products_list):
    mock_repo.add_user.return_value = 1

    result = test_service.pioneer_scoring(test_user, products_list)

    assert result.decision == DecisionType.accepted
    assert result.product is not None

    mock_repo.add_user.assert_called_once_with(test_user)
    mock_repo.add_loan_record.assert_called_once()



def test_pioneer_scoring_rejected(test_service, mock_repo, test_user, products_list):
    test_user.age = 17
    result = test_service.pioneer_scoring(test_user, products_list)

    assert result.decision == DecisionType.rejected
    assert result.product is None

    mock_repo.add_user.assert_not_called()
    mock_repo.add_loan_record.assert_not_called()

def test_repeater_scoring_accepted(test_service, mock_repo, test_user, products_list):
    mock_repo.get_user_by_phone.return_value = test_user
    mock_repo.get_user_loan_records_by_phone.return_value = []

    result = test_service.repeater_scoring(test_user.phone, products_list)

    assert result.decision == DecisionType.accepted
    assert result.product is not None
    mock_repo.add_loan_record.assert_called_once()

def test_repeater_scoring_rejected(test_service, mock_repo, test_user, products_list):
    mock_repo.get_user_by_phone.return_value = test_user

    test_user.age = 17
    result = test_service.repeater_scoring(test_user.phone, products_list)

    assert result.decision == DecisionType.rejected
    assert result.product is None
    mock_repo.add_loan_record.assert_not_called()

def test_repeater_scoring_user_not_found(
    test_service,
    mock_repo,
    test_user,
    products_list
):
    mock_repo.get_user_by_phone.return_value = None

    with pytest.raises(UserNotFoundError):
        test_service.repeater_scoring(test_user.phone, products_list)
