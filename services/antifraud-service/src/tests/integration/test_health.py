from http import HTTPStatus

import pytest


@pytest.mark.asyncio
async def test_live_returns_200_ok(async_test_client):
    """Проверяет, что /health/live всегда возвращает 200 OK."""
    response = await async_test_client.get('/health/live')
    assert response.status_code == HTTPStatus.OK



@pytest.mark.asyncio
async def test_ready_returns_200_when_data_service_status(
    async_test_client,
    setup_health_dependencies
):
    """Проверяет, что при доступном antifraude-service возвращается 200 OK."""
    setup_health_dependencies(data_service_status=True, redis_status=True)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.OK
    assert response.text == ''


@pytest.mark.asyncio
async def test_ready_returns_503_when_data_service_unavailable(
    async_test_client,
    setup_health_dependencies
):
    """Проверяет, что при недоступном antifraude-service возвращается 503."""
    setup_health_dependencies(data_service_status=False, redis_status=True)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    data = response.json()
    assert 'data-service is unavailable' in data['detail']


@pytest.mark.asyncio
async def test_ready_returns_503_when_kafka_unavailable(
    async_test_client,
    setup_health_dependencies
):
    """Проверяет, что при недоступной Redis возвращается 503."""
    setup_health_dependencies(data_service_status=True, redis_status=False)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    assert 'Redis is unavailable' in response.json()['detail']


@pytest.mark.asyncio
async def test_ready_returns_503_when_both_unavailable(
    async_test_client,
    setup_health_dependencies
):
    """Проверяет, что при падении PostgreSQL и Kafka возвращается 503 с ошибками."""
    setup_health_dependencies(data_service_status=False, redis_status=False)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    detail = response.json()['detail']
    assert 'data-service is unavailable' in detail
    assert 'Redis is unavailable' in detail
