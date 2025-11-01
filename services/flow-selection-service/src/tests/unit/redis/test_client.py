import json
from unittest.mock import AsyncMock

import pytest

from app.external.redis.client import RedisClient


@pytest.mark.asyncio
async def test_set_calls_redis_with_correct_args():
    client = RedisClient(host='localhost', port=6379, ttl=60)
    mock_redis = AsyncMock()
    client._client = mock_redis

    await client.set('key', {'a': 1})

    mock_redis.set.assert_awaited_once_with(
        'key',
        json.dumps({'a': 1}, ensure_ascii=False),
        ex=60,
    )


@pytest.mark.asyncio
async def test_get_returns_deserialized_value():
    client = RedisClient(host='localhost', port=6379, ttl=60)
    mock_redis = AsyncMock()
    mock_redis.get.return_value = json.dumps({'a': 1})
    client._client = mock_redis

    value = await client.get('key')
    assert value == {'a': 1}
    mock_redis.get.assert_awaited_once_with('key')


@pytest.mark.asyncio
async def test_get_returns_none_if_no_client():
    client = RedisClient(host='localhost', port=6379, ttl=60)
    client._client = None
    result = await client.get('key')
    assert result is None


@pytest.mark.asyncio
async def test_delete_handles_missing_client():
    client = RedisClient(host='localhost', port=6379, ttl=60)
    client._client = None
    await client.delete('key')


@pytest.mark.asyncio
async def test_connect_sets_client(monkeypatch):
    mock_redis = AsyncMock()
    monkeypatch.setattr('app.external.redis.client.Redis', lambda **_: mock_redis)

    client = RedisClient('localhost', 6379, 60)
    await client.connect()

    assert client._client is mock_redis
