import pytest
from common.exceptions.exception import DataServiceUnavailableError
from common.types.enums import FlowType


@pytest.mark.asyncio
async def test_pioneer_get_flow(
    async_test_client,
    mock_data_service_repo,
    pioneer_expected_products
):
    mock_data_service_repo.get_user_by_phone.return_value = None

    response = await async_test_client.post(
        '/api/v1/products/',
        json={'phone': '79923456789'}
    )
    data = response.json()

    assert response.status_code == 200
    assert data['flow_type'] == FlowType.pioneer
    assert data['available_products'] == pioneer_expected_products

@pytest.mark.asyncio
async def test_repeater_get_flow(
    async_test_client,
    mock_data_service_repo,
    repeater_expected_products
):
    mock_data_service_repo.get_user_by_phone.return_value = '79123456789'

    response = await async_test_client.post(
        '/api/v1/products/',
        json={'phone': '79123456789'}
    )
    data = response.json()

    assert response.status_code == 200
    assert data['flow_type'] == FlowType.repeater
    assert data['available_products'] == repeater_expected_products

@pytest.mark.asyncio
@pytest.mark.parametrize('phone', [
    '',
    '19123456789',
    '9123456789',
    '791234567890',
    '7qwertyuiop'
])
async def test_invalid_phones(async_test_client, phone):
    response = await async_test_client.post('/api/v1/products/', json={'phone': phone})
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_data_service_unavailable_returns_502(
    async_test_client,
    mock_product_service
):
    mock_product_service.repository.get_user_by_phone.side_effect = (
        DataServiceUnavailableError('Ka boom')
    )

    response = await async_test_client.post(
        '/api/v1/products/', json={'phone': '79123456789'}
    )

    assert response.status_code == 502
