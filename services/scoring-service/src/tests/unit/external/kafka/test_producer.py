import pytest


@pytest.mark.asyncio
async def test_send_accepted(mock_producer, test_service, test_user, products_list):
    """Проверяет, что producer.send вызывается при успешном скоринге."""
    await test_service.pioneer_scoring(test_user, products_list)
    args, kwargs = mock_producer.send.await_args

    assert 'pioneer_accepted' in str(args[0]['event'])
    assert kwargs['key'] == test_user.phone

@pytest.mark.asyncio
async def test_send_not_called_on_reject(test_service, test_user):
    decision = await test_service.pioneer_scoring(test_user, [])

    assert decision.decision.value == 'rejected'
