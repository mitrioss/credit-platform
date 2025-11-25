from http import HTTPStatus

import pytest


async def test_live_returns_200_ok(async_test_client):
    """Проверяет, что /health/live всегда возвращает 200 OK."""
    response = await async_test_client.get('/health/live')
    assert response.status_code == HTTPStatus.OK


async def test_ready_returns_200_when_all_ok(
    async_test_client,
    setup_health_dependencies
):
    """
    Проверяет, что при доступных PostgreSQL и Kafka возвращается 200 OK.
    """
    setup_health_dependencies(postgres_status=True, kafka_status=True)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.OK
    assert response.text == ''


async def test_ready_returns_503_when_kafka_unavailable(
    async_test_client,
    setup_health_dependencies
):
    """Проверяет, что при недоступной Kafka возвращается 503."""
    setup_health_dependencies(postgres_status=True, kafka_status=False)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    assert 'Kafka is unavailable' in response.json()['detail']


async def test_ready_returns_503_when_postgres_unavailable(
    async_test_client,
    setup_health_dependencies
):
    """Проверяет, что при недоступной PostgreSQL возвращается 503."""
    setup_health_dependencies(postgres_status=False, kafka_status=True)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    assert 'PostgreSQL is unavailable' in response.json()['detail']


@pytest.mark.asyncio
async def test_ready_returns_503_when_both_unavailable(
    async_test_client,
    setup_health_dependencies
):
    """Проверяет, что при падении PostgreSQL и Kafka возвращается 503 c ошибками."""
    setup_health_dependencies(postgres_status=False, kafka_status=False)

    response = await async_test_client.get('/health/ready')
    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    detail = response.json()['detail']
    assert 'PostgreSQL is unavailable' in detail
    assert 'Kafka is unavailable' in detail
