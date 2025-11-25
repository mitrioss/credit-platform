import pytest
from common.schemas.antifraud_request import PioneerRequest, RepeaterRequest
from common.types.enums import AntifraudDecisionType

from app.api.v1.schemas.antifraud_response import AntifraudResponse
from app.services.antifraud_service import AntifraudService


@pytest.mark.asyncio
async def test_check_pioneer_passed(mock_client, test_user):
    mock_client.pioneer_check.return_value = AntifraudResponse(
        decision=AntifraudDecisionType.passed,
        reasons=[],
    )
    service = AntifraudService(mock_client)

    result = await service.check_pioneer(test_user)

    mock_client.pioneer_check.assert_awaited_once()
    sent_request = mock_client.pioneer_check.call_args.args[0]
    assert isinstance(sent_request, PioneerRequest)
    assert sent_request.user_data == test_user
    assert result is True


@pytest.mark.asyncio
async def test_check_repeater_rejected(mock_client, test_profile):
    mock_client.repeater_check.return_value = AntifraudResponse(
        decision=AntifraudDecisionType.rejected,
        reasons=['risk'],
    )
    service = AntifraudService(mock_client)

    result = await service.check_repeater('79990000002', test_profile)

    mock_client.repeater_check.assert_awaited_once()
    sent_request = mock_client.repeater_check.call_args.args[0]
    assert isinstance(sent_request, RepeaterRequest)
    assert sent_request.phone == '79990000002'
    assert sent_request.current_profile == test_profile
    assert result is False
