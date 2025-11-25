from http import HTTPStatus

from common.exceptions.exception import (
    CacheUnavailableError,
    DataServiceUnavailableError,
    UserNotFoundError,
)
from common.types.enums import AntifraudDecisionType

from app.api.v1.schemas.responses import DecisionResponse


async def test_pioneer_check_passed(
        async_test_client, mock_antifraud_service, pioneer_payload
):
    mock_antifraud_service.pioneer_check.return_value = DecisionResponse(
        decision=AntifraudDecisionType.passed,
        reasons=[],
    )

    response = await async_test_client.post(
        '/api/v1/antifraud/pioneer/check', json=pioneer_payload
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'decision': 'passed', 'reasons': []}
    mock_antifraud_service.pioneer_check.assert_awaited_once()


async def test_pioneer_check_rejected(
        async_test_client, mock_antifraud_service, pioneer_payload
):
    mock_antifraud_service.pioneer_check.return_value = DecisionResponse(
        decision=AntifraudDecisionType.rejected,
        reasons=['fail'],
    )

    response = await async_test_client.post(
        '/api/v1/antifraud/pioneer/check', json=pioneer_payload
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'decision': 'rejected', 'reasons': ['fail']}


async def test_pioneer_check_cache_error(
        async_test_client, mock_antifraud_service, pioneer_payload
):
    mock_antifraud_service.pioneer_check.side_effect = CacheUnavailableError(
        'cache fail'
    )

    response = await async_test_client.post(
        '/api/v1/antifraud/pioneer/check', json=pioneer_payload
    )

    assert response.status_code == HTTPStatus.BAD_GATEWAY
    assert 'cache fail' in response.json()['detail']


async def test_repeater_check_passed(
        async_test_client, mock_antifraud_service, repeater_payload
):
    mock_antifraud_service.repeater_check.return_value = DecisionResponse(
        decision=AntifraudDecisionType.passed,
        reasons=[],
    )

    response = await async_test_client.post(
        '/api/v1/antifraud/repeater/check', json=repeater_payload
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'decision': 'passed', 'reasons': []}
    mock_antifraud_service.repeater_check.assert_awaited_once()


async def test_repeater_check_user_not_found(
        async_test_client, mock_antifraud_service, repeater_payload
):
    mock_antifraud_service.repeater_check.side_effect = UserNotFoundError('not found')

    response = await async_test_client.post(
        '/api/v1/antifraud/repeater/check', json=repeater_payload
    )

    assert response.status_code == HTTPStatus.BAD_GATEWAY
    assert 'not found' in response.json()['detail']


async def test_repeater_check_data_service_unavailable(
    async_test_client, mock_antifraud_service, repeater_payload
):
    mock_antifraud_service.repeater_check.side_effect = DataServiceUnavailableError(
        'data down'
    )

    response = await async_test_client.post(
        '/api/v1/antifraud/repeater/check', json=repeater_payload
    )

    assert response.status_code == HTTPStatus.BAD_GATEWAY
    assert 'data down' in response.json()['detail']
