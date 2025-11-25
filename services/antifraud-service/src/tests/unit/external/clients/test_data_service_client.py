import pytest
from common.exceptions.exception import (
    ClientConnectionError,
    ClientHttpError,
    DataServiceUnavailableError,
)


async def test_get_user_data_success(data_service_client):
    data_service_client.get.return_value = {'profile': {'id': 1}}

    result = await data_service_client.get_user_data('79001234567')

    data_service_client.get.assert_awaited_once_with(
        '/api/v1/user-data?phone=79001234567'
    )
    assert result == {'profile': {'id': 1}}


async def test_get_user_data_returns_404(data_service_client):
    data_service_client.get.side_effect = ClientHttpError(404, 'not found')

    result = await data_service_client.get_user_data('79001234567')

    assert result is None


async def test_get_user_data_raises_500(data_service_client):
    data_service_client.get.side_effect = ClientHttpError(500, 'oops')

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.get_user_data('79001234567')


async def test_get_user_data_raises_timeout(data_service_client):
    data_service_client.get.side_effect = ClientConnectionError('timeout')

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.get_user_data('79001234567')


async def test_get_snapshot_success(data_service_client):
    data_service_client.get.return_value = {'loan_id': 'loan-1'}

    result = await data_service_client.get_loan_snapshot('loan-1')

    data_service_client.get.assert_awaited_once_with(
        '/api/v1/loans/loan-1/profile-snapshot'
    )
    assert result == {'loan_id': 'loan-1'}


async def test_get_snapshot_raises_404(data_service_client):
    data_service_client.get.side_effect = ClientHttpError(404, 'missing')

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.get_loan_snapshot('loan-unknown')


async def test_get_snapshot_raises_on_connection_error(data_service_client):
    data_service_client.get.side_effect = ClientConnectionError('offline')

    with pytest.raises(DataServiceUnavailableError):
        await data_service_client.get_loan_snapshot('loan-1')
