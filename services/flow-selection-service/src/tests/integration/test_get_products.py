import pytest
from common.exceptions.exception import DataServiceUnavailableError
from common.types.enums import FlowType


@pytest.mark.asyncio
async def test_products_from_cache(
    mocker,
    async_test_client,
    product_service,
    mock_data_service_client,
):
    """Если данные уже есть в кэше — репозиторий не вызывается."""
    mock_data_service_client.get_user_data = mocker.AsyncMock(return_value=None)
    cached_data = [
        {
            'name': 'MicroLoan',
            'max_amount': 100000,
            'term_days': 90,
            'interest_rate_daily': '4.3'
        }
    ]
    product_service.cache.get.return_value = cached_data

    response = await async_test_client.post(
        '/api/v1/products/',
        json={'phone': '79123456789'}
    )
    data = response.json()

    assert response.status_code == 200
    assert data['available_products'][0]['name'] == 'MicroLoan'
    mock_data_service_client.get_products.assert_not_awaited()

@pytest.mark.asyncio
async def test_products_from_repository(
    mocker,
    async_test_client,
    product_service,
    mock_data_service_client
):
    """Если в кэше нет данных — берём продукты из репозитория и сохраняем в кэш."""
    product_service.cache.get.return_value = None
    mock_data_service_client.get_user_data = mocker.AsyncMock(return_value=None)
    mock_data_service_client.get_products.return_value = [
        {
            'name': 'ConsumerLoan',
            'max_amount': 500000,
            'term_days': 365,
            'interest_rate_daily': '1.5'
        }
    ]

    response = await async_test_client.post(
        '/api/v1/products/',
        json={'phone': '79123456789'}
    )
    data = response.json()

    assert response.status_code == 200
    assert data['available_products'][0]['name'] == 'ConsumerLoan'
    product_service.cache.set.assert_called_once()

@pytest.mark.asyncio
async def test_repeater_flow(
    mocker,
    async_test_client,
    product_service,
    mock_data_service_client
):
    """Если пользователь найден — выбирается flow_type=repeater."""
    product_service.cache.get.return_value = None

    mock_data_service_client.get_user_data = mocker.AsyncMock(
        return_value={
            'phone': '79123456789',
            'profile': {
                'age': 35,
                'monthly_income': 150_000_00,
                'employment_type': 'full_time',
                'has_property': True,
                },
            'history': []
        }
    )
    mock_data_service_client.get_products = mocker.AsyncMock(
        return_value=[
            {
                'name': 'LoyaltyLoan',
                'max_amount': 200000,
                'term_days': 180,
                'interest_rate_daily': '2.5'
            }
        ]
    )

    response = await async_test_client.post(
        '/api/v1/products/',
        json={'phone': '79999999999'}
    )
    data = response.json()

    assert response.status_code == 200
    assert data['flow_type'] == FlowType.repeater
    assert data['available_products'][0]['name'] == 'LoyaltyLoan'

    mock_data_service_client.get_products.assert_awaited_once_with(FlowType.repeater)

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
    mock_data_service_client
):
    mock_data_service_client.get_user_data.side_effect = DataServiceUnavailableError(
        'Ka-boom'
    )

    response = await async_test_client.post(
        '/api/v1/products/',
        json={'phone': '79123456789'}
    )

    assert response.status_code == 502
