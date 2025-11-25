
import pytest
from common.exceptions.exception import CacheUnavailableError, UserNotFoundError
from common.types.enums import AntifraudDecisionType

from app.services.checkers.constants import ReasonMessage


async def test_pioneer_check_passes(
    antifraud_service, mock_attempts_service, mock_pioneer_checker, user_passed
):
    mock_pioneer_checker.check.return_value = []

    result = await antifraud_service.pioneer_check(user_passed)

    mock_attempts_service.increment_attempt.assert_awaited_once_with(user_passed.phone)
    mock_pioneer_checker.check.assert_awaited_once_with(user_passed)
    assert result.decision == AntifraudDecisionType.passed
    assert result.reasons == []


async def test_pioneer_check_rejected(
    antifraud_service, mock_attempts_service, mock_pioneer_checker, user_rejected
):
    reasons = [ReasonMessage.MIN_AGE.format(min_age=18)]
    mock_pioneer_checker.check.return_value = reasons

    result = await antifraud_service.pioneer_check(user_rejected)

    mock_attempts_service.increment_attempt.assert_awaited_once_with(user_rejected.phone)
    mock_pioneer_checker.check.assert_awaited_once_with(user_rejected)
    assert result.decision == AntifraudDecisionType.rejected
    assert result.reasons == reasons


async def test_pioneer_check_propagates_cache_error(
    antifraud_service, mock_attempts_service, user_passed
):
    mock_attempts_service.increment_attempt.side_effect = CacheUnavailableError(
        'no cache'
    )

    with pytest.raises(CacheUnavailableError):
        await antifraud_service.pioneer_check(user_passed)


async def test_repeater_check_user_not_found(
        antifraud_service, mock_repository, profile
):
    mock_repository.get_history_by_phone.return_value = []

    with pytest.raises(UserNotFoundError):
        await antifraud_service.repeater_check(
            phone='79990000004', current_profile=profile
        )


async def test_repeater_check_rejected(
        antifraud_service,
        mock_repository,
        mock_repeater_checker,
        history,
        snapshot,
        profile,
):
    mock_repository.get_history_by_phone.return_value = history
    mock_repository.get_snapshot_by_loan_id.return_value = snapshot
    mock_repeater_checker.check.return_value = ['fail reason']

    result = await antifraud_service.repeater_check(
        phone='79990000005', current_profile=profile
    )

    mock_repository.get_history_by_phone.assert_awaited_once_with('79990000005')
    mock_repository.get_snapshot_by_loan_id.assert_awaited_once_with('loan-1')
    mock_repeater_checker.check.assert_awaited_once()
    assert result.decision == AntifraudDecisionType.rejected
    assert result.reasons == ['fail reason']


async def test_repeater_check_passed(
        antifraud_service,
        mock_repository,
        mock_repeater_checker,
        history,
        snapshot,
        profile,
):
    mock_repository.get_history_by_phone.return_value = history
    mock_repository.get_snapshot_by_loan_id.return_value = snapshot
    mock_repeater_checker.check.return_value = []

    result = await antifraud_service.repeater_check(
        phone='79990000006', current_profile=profile
    )

    mock_repository.get_history_by_phone.assert_awaited_once_with('79990000006')
    mock_repository.get_snapshot_by_loan_id.assert_awaited_once_with('loan-1')
    mock_repeater_checker.check.assert_awaited_once()
    assert result.decision == AntifraudDecisionType.passed
    assert result.reasons == []
