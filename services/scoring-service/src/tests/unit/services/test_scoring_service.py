import pytest
from common.exceptions.exception import UserNotFoundError
from common.schemas.user import User
from common.types.enums import EmploymentType

from app.api.v1.schemas.decision import DecisionType
from app.domain.repeater import RepeaterData


@pytest.mark.asyncio
async def test_pioneer_scoring_accepted(
    mocker,
    test_service,
    mock_repo,
    mock_producer,
    test_user,
    products_list
):
    mock_repo.add_user = mocker.AsyncMock(return_value=1)
    mock_repo.get_user_data = mocker.AsyncMock(return_value=(test_user, []))
    mock_repo.add_loan_record = mocker.AsyncMock()
    test_service.pioneer_scorer.score_and_select_product.return_value = products_list[-1]

    result = await test_service.pioneer_scoring(test_user, products_list)
    args, kwargs = mock_producer.send.await_args

    assert args[0]['event'] == 'pioneer_accepted'
    assert kwargs['key'] == test_user.phone
    assert result.decision == DecisionType.accepted
    assert result.product is not None

    mock_producer.send.assert_awaited_once()

@pytest.mark.asyncio
async def test_pioneer_scoring_rejected(
    mocker,
    test_service,
    mock_repo,
    products_list
):
    user = User(
        phone='79123456789',
        age=18,
        monthly_income=10_000,
        employment_type=EmploymentType.freelance,
        has_property=False
    )
    mock_repo.add_user = mocker.AsyncMock()
    mock_repo.add_loan_record = mocker.AsyncMock()
    test_service.pioneer_scorer.score_and_select_product.side_effect = None
    test_service.pioneer_scorer.score_and_select_product.return_value = None

    result = await test_service.pioneer_scoring(user, products_list)

    assert result.decision == DecisionType.rejected
    assert result.product is None

    mock_repo.add_user.assert_not_called()
    mock_repo.add_loan_record.assert_not_called()


@pytest.mark.asyncio
async def test_repeater_scoring_accepted(
    mocker,
    test_service,
    mock_repo,
    mock_producer,
    test_profile,
    products_list
):

    mock_repo.get_user_data = mocker.AsyncMock(
        return_value=RepeaterData(profile=test_profile, history=[])
    )
    mock_repo.add_loan_record = mocker.AsyncMock()
    test_service.repeater_scorer.score_and_select_product.return_value = products_list[-1]

    result = await test_service.repeater_scoring('79123456789', products_list)
    args, kwargs = mock_producer.send.await_args

    assert args[0]['event'] == 'repeater_accepted'
    assert kwargs['key'] == '79123456789'
    assert result.decision == DecisionType.accepted
    assert result.product is not None

    mock_producer.send.assert_awaited_once()

@pytest.mark.asyncio
async def test_repeater_scoring_rejected(
    mocker,
    test_service,
    mock_repo,
    mock_producer,
    test_profile,
    products_list
):
    mock_repo.get_user_data = mocker.AsyncMock(
        return_value=RepeaterData(profile=test_profile, history=[])
    )
    mock_repo.add_loan_record = mocker.AsyncMock()
    test_service.repeater_scorer.score_and_select_product.return_value = None

    result = await test_service.repeater_scoring('79123456789', products_list)

    assert result.decision == DecisionType.rejected
    assert result.product is None
    mock_producer.send.assert_not_awaited()
    mock_repo.add_loan_record.assert_not_called()

@pytest.mark.asyncio
async def test_repeater_scoring_user_not_found(
    mocker,
    test_service,
    mock_repo,
    test_user,
    products_list
):
    mock_repo.get_user_data = mocker.AsyncMock(return_value=None)

    with pytest.raises(UserNotFoundError):
        await test_service.repeater_scoring(test_user.phone, products_list)

@pytest.mark.asyncio
async def test_repeater_scoring_kafka_send_error_logged(
    mocker,
    test_service,
    mock_repo,
    mock_producer,
    test_profile,
    products_list,
):
    """Если кафка падает логика не меняется"""
    mock_repo.get_user_data = mocker.AsyncMock(
        return_value=RepeaterData(profile=test_profile, history=[])
    )
    test_service.repeater_scorer.score_and_select_product.return_value = products_list[-1]
    mock_producer.send.side_effect = Exception('Kafka unavailable')

    result = await test_service.repeater_scoring('79123456789', products_list)

    assert result.decision == DecisionType.accepted
    mock_producer.send.assert_awaited_once()
