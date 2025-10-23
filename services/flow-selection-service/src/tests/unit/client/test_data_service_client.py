import json

import httpx
import pytest
from common.exceptions.exception import ClientConnectionError, ClientHttpError


@pytest.mark.asyncio
async def test_get_success_json(mocker, test_client, mock_session):
    """Успешный запрос с корректным JSON-ответом."""
    mock_response = mocker.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {'result': 'ok'}
    mock_session.request.return_value = mock_response

    result = await test_client.get('/ping')
    assert result == {'result': 'ok'}


@pytest.mark.asyncio
async def test_put_success_text_response(mocker, test_client, mock_session):
    """Ответ не JSON, а текст — возвращается dict с ключом text."""
    mock_response = mocker.MagicMock()
    mock_response.status_code = 200
    mock_response.json.side_effect = json.JSONDecodeError('err', 'doc', 0)
    mock_response.text = 'ok'
    mock_session.request.return_value = mock_response

    data = mocker.MagicMock()
    data.model_dump_json.return_value = '{"key": "value"}'

    result = await test_client.put('/save', data)
    assert result == {'text': 'ok'}
    mock_session.request.assert_awaited_once()


@pytest.mark.asyncio
async def test_http_error_raises_client_http_error(mocker, test_client, mock_session):
    """Код ответа >=400 вызывает ClientHttpError."""
    mock_response = mocker.MagicMock()
    mock_response.status_code = 404
    mock_response.text = 'Not found'
    mock_session.request.return_value = mock_response

    with pytest.raises(ClientHttpError) as e:
        await test_client.get('/missing')
    assert e.value.status_code == 404
    assert 'Not found' in e.value.message


@pytest.mark.asyncio
async def test_retry_on_connection_error(mocker, test_client, mock_session):
    """При httpx.RequestError происходит ретрай указанное количество раз."""
    mock_session.request.side_effect = [
        httpx.RequestError('timeout'),
        mocker.MagicMock(status_code=200, json=lambda: {'ok': True})
    ]

    result = await test_client.get('/retry-test')
    assert result == {'ok': True}
    assert mock_session.request.await_count == 2


@pytest.mark.asyncio
async def test_connection_error_after_retries(test_client, mock_session):
    """После всех ретраев выбрасывается ClientConnectionError."""
    mock_session.request.side_effect = httpx.RequestError('network error')

    with pytest.raises(ClientConnectionError):
        await test_client.get('/fail')
    assert mock_session.request.await_count == test_client.retries + 1


@pytest.mark.asyncio
async def test_payload_sent_correctly(mocker, test_client, mock_session):
    data = mocker.MagicMock()
    data.model_dump_json.return_value = '{"x": 1}'

    mock_response = mocker.MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {'ok': True}
    mock_session.request.return_value = mock_response

    await test_client.put('/endpoint', data)
    mock_session.request.assert_awaited_once_with(
        'PUT', 'http://test/endpoint', json={'x': 1}
    )
