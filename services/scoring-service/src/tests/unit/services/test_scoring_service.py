import pytest
from common.exceptions.exception import UserNotFoundError

from app.api.v1.schemas.decision import DecisionType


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
    test_user,
    products_list
):
    test_user.age = 17
    mock_repo.add_user = mocker.AsyncMock()
    mock_repo.add_loan_record = mocker.AsyncMock()

    result = await test_service.pioneer_scoring(test_user, products_list)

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
    test_user,
    products_list
):
    mock_repo.get_user_data = mocker.AsyncMock(return_value=(test_user, []))
    mock_repo.add_loan_record = mocker.AsyncMock()

    result = await test_service.repeater_scoring(test_user.phone, products_list)
    args, kwargs = mock_producer.send.await_args

    assert args[0]['event'] == 'repeater_accepted'
    assert kwargs['key'] == test_user.phone
    assert result.decision == DecisionType.accepted
    assert result.product is not None

    mock_producer.send.assert_awaited_once()

@pytest.mark.asyncio
async def test_repeater_scoring_rejected(
    mocker,
    test_service,
    mock_repo,
    mock_producer,
    test_user,
    products_list
):
    test_user.age = 17

    mock_repo.get_user_data = mocker.AsyncMock(return_value=(test_user, []))
    mock_repo.add_loan_record = mocker.AsyncMock()

    result = await test_service.repeater_scoring(test_user.phone, products_list)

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
    test_user,
    products_list,
):
    """Если кафка падает логика не меняется"""
    mock_repo.get_user_data = mocker.AsyncMock(return_value=(test_user, []))
    mock_producer.send.side_effect = Exception('Kafka unavailable')

    result = await test_service.repeater_scoring(test_user.phone, products_list)

    assert result.decision == DecisionType.accepted
    mock_producer.send.assert_awaited_once()
