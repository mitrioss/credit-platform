import pytest
from common.exceptions.exception import (
    ClientConnectionError,
    ClientHttpError,
    DataServiceUnavailableError,
)
from common.types.enums import FlowType


@pytest.mark.asyncio
async def test_get_products_success(mocker, test_client):
    test_client.get = mocker.AsyncMock(return_value=[{'name': 'Loan'}])

    result = await test_client.get_products(FlowType.pioneer)

    assert result == [{'name': 'Loan'}]
    test_client.get.assert_awaited_once_with(f'/api/v1/products?flow_type={FlowType.pioneer.value}')


@pytest.mark.asyncio
async def test_get_user_data_success(mocker, test_client):
    test_client.get = mocker.AsyncMock(return_value={'profile': {'age': 25}})

    data = await test_client.get_user_data('79000000000')

    assert data == {'profile': {'age': 25}}
    test_client.get.assert_awaited_once_with('/api/v1/user-data?phone=79000000000')


@pytest.mark.asyncio
async def test_get_user_data_404_returns_none(mocker, test_client):
    error = ClientHttpError(status_code=404, message='Not found')
    test_client.get = mocker.AsyncMock(side_effect=error)

    result = await test_client.get_user_data('79000000000')
    assert result is None


@pytest.mark.asyncio
async def test_get_products_http_error(mocker, test_client):
    test_client.get = mocker.AsyncMock(
        side_effect=ClientHttpError(500, 'Internal error')
    )

    with pytest.raises(DataServiceUnavailableError):
        await test_client.get_products(FlowType.pioneer)


@pytest.mark.asyncio
async def test_get_products_connection_error(mocker, test_client):
    test_client.get = mocker.AsyncMock(side_effect=ClientConnectionError('timeout'))

    with pytest.raises(DataServiceUnavailableError):
        await test_client.get_products(FlowType.repeater)


@pytest.mark.asyncio
async def test_get_user_data_connection_error(mocker, test_client):
    test_client.get = mocker.AsyncMock(
        side_effect=ClientConnectionError('network down')
    )

    with pytest.raises(DataServiceUnavailableError):
        await test_client.get_user_data('79000000000')

