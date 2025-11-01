import pytest
from common.types.enums import FlowType

from app.api.v1.schemas.schema import FlowResponse


@pytest.mark.asyncio
async def test_get_pioneer_products_from_cache(mocker, test_service, test_phone):
    cached_data = [{
        'name': 'MicroLoan',
        'max_amount': 100000,
        'term_days': 90,
        'interest_rate_daily': '4.3'
    }]
    test_service.repository.get_user_by_phone = mocker.AsyncMock(return_value=None)
    test_service.repository.get_products = mocker.AsyncMock()
    test_service.cache.get = mocker.AsyncMock(return_value=cached_data)

    result = await test_service.get_products(test_phone)

    assert isinstance(result, FlowResponse)
    assert result.flow_type == FlowType.pioneer
    assert result.available_products[0].name == cached_data[0]['name']

    test_service.repository.get_products.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_repeater_products_not_in_cache(
    mocker,
    test_service,
    test_phone,
    sample_pioneer_products
):
    test_service.repository.get_user_by_phone = mocker.AsyncMock(
        return_value={'phone': test_phone}
    )
    test_service.repository.get_products = mocker.AsyncMock(
        return_value=sample_pioneer_products
    )
    test_service.cache.get = mocker.AsyncMock(return_value=None)
    test_service.cache.set = mocker.AsyncMock()

    result = await test_service.get_products(test_phone)

    assert result.flow_type == FlowType.repeater
    assert result.available_products == sample_pioneer_products
    test_service.repository.get_products.assert_awaited_once_with(FlowType.repeater)
    test_service.cache.set.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_products_cache_disabled(
    mocker,
    test_service,
    test_phone,
    sample_repeater_products
):
    test_service.repository.get_user_by_phone = mocker.AsyncMock(return_value=None)
    test_service.repository.get_products = mocker.AsyncMock(
        return_value=sample_repeater_products
    )
    test_service.cache.get = mocker.AsyncMock(side_effect=Exception('Ka-boom'))

    test_service.cache.set = mocker.AsyncMock()

    result = await test_service.get_products(test_phone)

    assert result.flow_type == FlowType.pioneer
    assert result.available_products == sample_repeater_products
    test_service.repository.get_products.assert_awaited_once()
