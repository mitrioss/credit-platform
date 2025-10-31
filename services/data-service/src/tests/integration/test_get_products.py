import pytest
from common.types.enums import FlowType, ProductNameType
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_all_products(async_test_client_with_products: AsyncClient):
    """Проверяет получение всех продуктов без фильтра."""
    response = await async_test_client_with_products.get('/api/v1/products')
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 6

    names = {item['name'] for item in data}
    assert ProductNameType.ConsumerLoan in names
    assert ProductNameType.LoyaltyLoan in names


@pytest.mark.asyncio
async def test_get_pioneer_products(async_test_client_with_products: AsyncClient):
    """Проверяет фильтрацию по flow_type=pioneer."""
    expected = {'ConsumerLoan', 'QuickMoney', 'MicroLoan'}

    response = await async_test_client_with_products.get(
        '/api/v1/products',
        params={'flow_type': FlowType.pioneer.value}
    )
    data = response.json()
    names = {item['name'] for item in data}

    assert response.status_code == 200
    assert len(data) == 3
    assert names == expected


@pytest.mark.asyncio
async def test_get_repeater_products(async_test_client_with_products: AsyncClient):
    """Проверяет фильтрацию по flow_type=repeater."""
    expected = {'PrimeCredit', 'AdvantagePlus', 'LoyaltyLoan'}

    response = await async_test_client_with_products.get(
        '/api/v1/products',
        params={'flow_type': FlowType.repeater.value}
    )
    data = response.json()
    names = {item['name'] for item in data}

    assert response.status_code == 200
    assert len(data) == 3
    assert names == expected


@pytest.mark.asyncio
async def test_get_products_invalid_flow_type(
    async_test_client_with_products: AsyncClient
):
    """Проверяет, что при некорректном flow_type возвращается 422."""
    response = await async_test_client_with_products.get(
        '/api/v1/products',
        params={'flow_type': 'invalid_type'}
    )

    assert response.status_code == 422
    assert 'flow_type' in response.text
