import pytest
from common.exceptions.exception import (
    ClientConnectionError,
    ClientHttpError,
    DataServiceUnavailableError,
    UserNotFoundError,
)


@pytest.mark.asyncio
async def test_get_user_data_success(mocker, data_service_client):
    mocker.patch.object(
        data_service_client,
        'get',
        return_value={'phone': '79990000001'}
    )

    result = await data_service_client.get_user_data('79990000001')

    assert result == {'phone': '79990000001'}
    data_service_client.get.assert_awaited_once_with(
        '/api/v1/user-data?phone=79990000001'
    )


@pytest.mark.asyncio
async def test_get_user_data_not_found(mocker, data_service_client):
    error = ClientHttpError(status_code=404, message='Not found')
    mocker.patch.object(data_service_client, 'get', side_effect=error)

    with pytest.raises(UserNotFoundError):
        await data_service_client.get_user_data('79990000001')


@pytest.mark.asyncio
async def test_get_user_data_http_error(mocker, data_service_client):
    error = ClientHttpError(status_code=500, message='Server error')
    mocker.patch.object(data_service_client, 'get', side_effect=error)

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.get_user_data('79990000001')


@pytest.mark.asyncio
async def test_get_user_data_connection_error(mocker, data_service_client):
    mocker.patch.object(
        data_service_client,
        'get',
        side_effect=ClientConnectionError('Network down')
    )

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.get_user_data('79990000001')


@pytest.mark.asyncio
async def test_get_user_data_unexpected_error(mocker, data_service_client):
    mocker.patch.object(
        data_service_client,
        'get',
        side_effect=RuntimeError('Unexpected')
        )

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.get_user_data('79990000001')

@pytest.mark.asyncio
async def test_put_user_data_success(mocker, data_service_client):
    mocker.patch.object(data_service_client, 'put', return_value={'status': 'ok'})

    result = await data_service_client.put_user_data({'phone': '79990000001'})

    assert result == {'status': 'ok'}
    data_service_client.put.assert_awaited_once_with(
        '/api/v1/user-data',
        {'phone': '79990000001'}
    )


@pytest.mark.asyncio
async def test_put_user_data_conflict_raises_value_error(mocker, data_service_client):
    error = ClientHttpError(status_code=409, message='Conflict')
    mocker.patch.object(data_service_client, 'put', side_effect=error)

    with pytest.raises(ValueError):
        await data_service_client.put_user_data({'phone': '79990000001'})


@pytest.mark.asyncio
async def test_put_user_data_not_found(mocker, data_service_client):
    error = ClientHttpError(status_code=404, message='Not found')
    mocker.patch.object(data_service_client, 'put', side_effect=error)

    with pytest.raises(UserNotFoundError):
        await data_service_client.put_user_data({'phone': '79990000001'})


@pytest.mark.asyncio
async def test_put_user_data_http_error(mocker, data_service_client):
    error = ClientHttpError(status_code=500, message='Internal error')
    mocker.patch.object(data_service_client, 'put', side_effect=error)

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.put_user_data({'phone': '79990000001'})


@pytest.mark.asyncio
async def test_put_user_data_connection_error(mocker, data_service_client):
    mocker.patch.object(
        data_service_client,
        'put',
        side_effect=ClientConnectionError('Network lost')
    )

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.put_user_data({'phone': '79990000001'})


@pytest.mark.asyncio
async def test_put_user_data_unexpected_error(mocker, data_service_client):
    mocker.patch.object(data_service_client, 'put', side_effect=RuntimeError('Boom'))

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.put_user_data({'phone': '79990000001'})
