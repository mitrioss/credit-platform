import pytest
from common.exceptions.exception import (
    AntifraudServiceUnavailableError,
    ClientConnectionError,
    ClientHttpError,
)


async def test_pioneer_check_success(antifraud_client, mocker):
    antifraud_client.post.return_value = {'decision': 'passed', 'reasons': []}

    result = await antifraud_client.pioneer_check(data=mocker.Mock())

    antifraud_client.post.assert_awaited_once_with(
        '/api/v1/antifraud/pioneer/check', mocker.ANY
    )
    assert result.decision == 'passed'
    assert result.reasons == []


async def test_repeater_check_success(antifraud_client, mocker):
    antifraud_client.post.return_value = {
        'decision': 'rejected',
        'reasons': ['some reason'],
    }

    result = await antifraud_client.repeater_check(data=mocker.Mock())

    antifraud_client.post.assert_awaited_once_with(
        '/api/v1/antifraud/repeater/check', mocker.ANY
    )
    assert result.decision == 'rejected'
    assert result.reasons == ['some reason']


async def test_post_raises_on_http_error(antifraud_client):
    antifraud_client.post.side_effect = ClientHttpError(500, 'boom')

    with pytest.raises(AntifraudServiceUnavailableError):
        await antifraud_client.pioneer_check(data=None)


async def test_post_raises_on_connection_error(antifraud_client):
    antifraud_client.post.side_effect = ClientConnectionError('timeout')

    with pytest.raises(AntifraudServiceUnavailableError):
        await antifraud_client.repeater_check(data=None)
