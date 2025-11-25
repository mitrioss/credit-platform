from unittest.mock import call

import pytest
from common.exceptions.exception import CacheUnavailableError


async def test_is_connected_returns_false_without_client(redis_client):
    assert await redis_client.is_connected() is False


async def test_is_connected_returns_true_when_ping_ok(redis_client, mock_redis_client):
    mock_redis_client.ping.return_value = True
    redis_client._client = mock_redis_client

    assert await redis_client.is_connected() is True
    mock_redis_client.ping.assert_awaited_once()


async def test_is_connected_returns_false_on_ping_error(
        redis_client, mock_redis_client
):
    mock_redis_client.ping.side_effect = Exception('ping failed')
    redis_client._client = mock_redis_client

    assert await redis_client.is_connected() is False
    mock_redis_client.ping.assert_awaited_once()


async def test_connect_initializes_redis_and_pings(redis_client, mocker):
    mock_redis_cls = mocker.patch('app.external.redis.client.Redis')
    mock_redis = mocker.AsyncMock()
    mock_redis.ping.return_value = True
    mock_redis_cls.return_value = mock_redis

    await redis_client.connect()

    mock_redis_cls.assert_called_once_with(
        host='localhost',
        port=6379,
        decode_responses=True,
    )
    mock_redis.ping.assert_awaited_once()


async def test_connect_raises_on_error(redis_client, mocker):
    mock_redis_cls = mocker.patch('app.external.redis.client.Redis')
    mock_redis = mocker.AsyncMock()
    mock_redis.ping.side_effect = Exception('boom')
    mock_redis_cls.return_value = mock_redis

    with pytest.raises(CacheUnavailableError):
        await redis_client.connect()


async def test_set_raises_if_not_connected(redis_client):
    with pytest.raises(CacheUnavailableError):
        await redis_client.set('key', 'value')


async def test_set_raises_on_error(redis_client, mock_redis_client):
    mock_redis_client.set.side_effect = Exception('fail')
    redis_client._client = mock_redis_client

    with pytest.raises(CacheUnavailableError):
        await redis_client.set('key', 'value')


async def test_set_writes_with_prefix(redis_client, mock_redis_client):
    redis_client._client = mock_redis_client

    await redis_client.set('key', 'value')

    mock_redis_client.set.assert_awaited_once_with('af:key', 'value', ex=60)


async def test_scan_keys_returns_all_results(redis_client, mock_redis_client):
    mock_redis_client.scan.side_effect = [
        (1, ['af:key1']),
        (0, ['af:key2']),
    ]
    redis_client._client = mock_redis_client

    result = await redis_client.scan_keys('key*')

    assert result == ['af:key1', 'af:key2']
    assert mock_redis_client.scan.await_args_list == [
        call(cursor=0, match='af:key*'),
        call(cursor=1, match='af:key*'),
    ]


async def test_scan_keys_raises_if_not_connected(redis_client):
    with pytest.raises(CacheUnavailableError):
        await redis_client.scan_keys('key*')


async def test_scan_keys_raises_on_error(redis_client, mock_redis_client):
    mock_redis_client.scan.side_effect = Exception('scan fail')
    redis_client._client = mock_redis_client

    with pytest.raises(CacheUnavailableError):
        await redis_client.scan_keys('key*')
