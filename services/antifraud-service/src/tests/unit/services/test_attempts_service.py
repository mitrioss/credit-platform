import pytest
from common.exceptions.exception import CacheUnavailableError


async def test_increment_attempt_success(attempts, cache_mock, mocker):
    mocker.patch('app.services.attempts_service.time.time', return_value=12345.678)

    await attempts.increment_attempt('79990000001')

    cache_mock.set.assert_awaited_once_with('attempts:79990000001:12345678', '1')


async def test_increment_attempt_cache_error(attempts, cache_mock):
    cache_mock.set.side_effect = CacheUnavailableError('no cache')

    with pytest.raises(CacheUnavailableError):
        await attempts.increment_attempt('79990000001')


async def test_get_attempts_count_returns_length(attempts, cache_mock):
    cache_mock.scan_keys.return_value = ['k1', 'k2', 'k3']

    result = await attempts.get_attempts_count('79990000001')

    cache_mock.scan_keys.assert_awaited_once_with('attempts:79990000001:*')
    assert result == 3


async def test_get_attempts_count_cache_error(attempts, cache_mock):
    cache_mock.scan_keys.side_effect = CacheUnavailableError('unavailable')

    with pytest.raises(CacheUnavailableError):
        await attempts.get_attempts_count('79990000001')
