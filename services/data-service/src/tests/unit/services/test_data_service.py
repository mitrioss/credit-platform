import pytest
from common.schemas.user_data_request import UserDataRequest

from app.services.exceptions import DataConflictError, DataNotFoundError


@pytest.mark.asyncio
async def test_get_user_data_by_phone_success(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_loan_entry
    ):
    mock_repo.get_user_by_phone.return_value = test_profile
    mock_repo.get_history_by_phone.return_value = [test_loan_entry]

    response = await test_service.get_user_data_by_phone(test_phone)

    assert response.phone == test_phone
    assert response.profile == test_profile
    assert response.history[0] == test_loan_entry

    mock_repo.get_user_by_phone.assert_awaited_once_with(test_phone)
    mock_repo.get_history_by_phone.assert_awaited_once_with(test_phone)


@pytest.mark.asyncio
async def get_user_data_by_phone_not_found(test_service, test_phone):
    with pytest.raises(
        DataNotFoundError,
        match=f'Пользователь с номером {test_phone} не найден'):
        await test_service.get_user_data_by_phone(test_phone)

@pytest.mark.asyncio
async def test_create_profile_and_loan_entry(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_loan_entry,
):
    mock_repo.get_user_by_phone.return_value = None
    mock_repo.get_history_by_phone.return_value = [test_loan_entry]
    user_data = UserDataRequest(
        phone=test_phone,
        profile=test_profile,
        loan_entry=test_loan_entry,
    )


    status = await test_service.create_or_update_user_data(user_data)
    mock_repo.get_user_by_phone.return_value = test_profile
    response = await test_service.get_user_data_by_phone(test_phone)

    assert status == 201
    assert response.phone == test_phone
    assert response.profile == test_profile
    assert response.history == [test_loan_entry]

    mock_repo.get_user_by_phone.assert_awaited_with(test_phone)
    mock_repo.create_user.assert_awaited_once_with(test_phone, test_profile)
    mock_repo.create_loan_entry.assert_awaited_once_with(test_phone, test_loan_entry)
    mock_repo.get_history_by_phone.assert_awaited_with(test_phone)

@pytest.mark.asyncio
async def test_update_profile_and_create_loan_entry(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_profile_updated,
    test_loan_entry
    ):
    mock_repo.get_user_by_phone.return_value = test_profile
    mock_repo.get_history_by_phone.return_value = [test_loan_entry]

    user_data = UserDataRequest(
        phone=test_phone,
        profile=test_profile_updated,
        loan_entry=test_loan_entry
        )

    await test_service.create_or_update_user_data(user_data)
    mock_repo.get_user_by_phone.return_value = test_profile_updated
    response = await test_service.get_user_data_by_phone(test_phone)

    assert response.phone == test_phone
    assert response.profile == test_profile_updated
    assert response.history[0] == test_loan_entry

    mock_repo.get_user_by_phone.assert_awaited_with(test_phone)
    mock_repo.update_user.assert_awaited_once_with(test_phone, test_profile_updated)
    mock_repo.create_user.assert_not_awaited()
    mock_repo.create_loan_entry.assert_awaited_once_with(test_phone, test_loan_entry)
    mock_repo.update_loan_entry.assert_not_awaited()
    mock_repo.get_history_by_phone.assert_awaited_with(test_phone)

@pytest.mark.asyncio
async def test_update_profile_and_loan_entry(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_profile_updated,
    test_loan_entry,
    test_loan_entry_updated,
):
    mock_repo.get_user_by_phone.return_value = test_profile
    mock_repo.get_history_by_phone.return_value = [test_loan_entry]
    updated_entry = test_loan_entry.model_copy(update={
        'status': test_loan_entry_updated.status,
        'close_date': test_loan_entry_updated.close_date
        }
    )
    user_data = UserDataRequest(
        phone=test_phone,
        profile=test_profile_updated,
        loan_entry=test_loan_entry_updated,
    )

    status = await test_service.create_or_update_user_data(user_data)

    mock_repo.get_user_by_phone.return_value = test_profile_updated
    mock_repo.get_history_by_phone.return_value = [updated_entry]

    response = await test_service.get_user_data_by_phone(test_phone)

    assert status == 200
    assert response.phone == test_phone
    assert response.profile == test_profile_updated
    assert response.history == [updated_entry]

    mock_repo.get_user_by_phone.assert_awaited_with(test_phone)
    mock_repo.get_history_by_phone.assert_awaited_with(test_phone)

    mock_repo.update_user.assert_awaited_once_with(test_phone, test_profile_updated)
    mock_repo.create_user.assert_not_awaited()

    mock_repo.create_loan_entry.assert_not_awaited()
    mock_repo.update_loan_entry.assert_awaited_once_with(
        test_phone,
        test_loan_entry_updated
    )

@pytest.mark.asyncio
async def test_create_profile_success(
    test_service,
    mock_repo,
    test_phone,
    test_profile
    ):
    mock_repo.get_user_by_phone.return_value = None
    user_data = UserDataRequest(phone=test_phone, profile=test_profile)

    status = await test_service.create_or_update_user_data(user_data)
    mock_repo.get_user_by_phone.return_value = test_profile
    response = await test_service.get_user_data_by_phone(test_phone)

    assert status == 201
    assert response.phone == test_phone
    assert response.profile == test_profile

    mock_repo.create_user.assert_awaited_once_with(test_phone, test_profile)
    mock_repo.update_user.assert_not_awaited()
    mock_repo.get_history_by_phone.assert_awaited_with(test_phone)

@pytest.mark.asyncio
async def test_update_profile_success(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_profile_updated
    ):
    mock_repo.get_user_by_phone.return_value = test_profile
    user_data = UserDataRequest(phone=test_phone, profile=test_profile_updated)

    await test_service.create_or_update_user_data(user_data)
    mock_repo.get_user_by_phone.return_value = test_profile_updated
    response = await test_service.get_user_data_by_phone(test_phone)

    assert response.phone == test_phone
    assert response.profile == test_profile_updated

    mock_repo.create_user.assert_not_awaited()
    mock_repo.update_user.assert_awaited_once_with(test_phone, test_profile_updated)
    mock_repo.get_user_by_phone.assert_awaited_with(test_phone)

@pytest.mark.asyncio
async def test_create_loan_entry_success(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_loan_entry
    ):
    mock_repo.get_user_by_phone.return_value = test_profile
    mock_repo.get_history_by_phone.return_value = [test_loan_entry]
    user_data = UserDataRequest(
        phone=test_phone,
        profile=test_profile,
        loan_entry=test_loan_entry
    )

    await test_service.create_or_update_user_data(user_data)
    response = await test_service.get_user_data_by_phone(test_phone)

    assert response.phone == test_phone
    assert response.profile == test_profile
    assert response.history[0] == test_loan_entry

    mock_repo.create_loan_entry.assert_awaited_once_with(test_phone, test_loan_entry)
    mock_repo.get_history_by_phone.assert_awaited_with(test_phone)

@pytest.mark.asyncio
async def test_update_loan_entry_success(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_loan_entry,
    test_loan_entry_updated
    ):
    mock_repo.get_user_by_phone.return_value = test_profile
    mock_repo.get_history_by_phone.return_value = [test_loan_entry]
    updated_entry = test_loan_entry.model_copy(update={
        'status': test_loan_entry_updated.status,
        'close_date': test_loan_entry_updated.close_date
        }
    )

    user_data = UserDataRequest(
        phone=test_phone,
        profile=test_profile,
        loan_entry=test_loan_entry_updated
    )

    status = await test_service.create_or_update_user_data(user_data)

    mock_repo.get_history_by_phone.return_value = [updated_entry]

    response = await test_service.get_user_data_by_phone(test_phone)

    assert status == 200
    assert response.phone == test_phone
    assert response.history == [updated_entry]

    mock_repo.get_history_by_phone.assert_awaited_with(test_phone)

    mock_repo.create_loan_entry.assert_not_awaited()
    mock_repo.update_loan_entry.assert_awaited_once_with(
        test_phone,
        test_loan_entry_updated
    )

@pytest.mark.asyncio
async def test_create_or_update_user_data_user_no_data(test_service, test_phone):
    user_data = UserDataRequest(
        phone=test_phone,
    )

    with pytest.raises(
        DataNotFoundError,
        match='Нужно передать хотя бы profile или loan_entry'
    ):
        await test_service.create_or_update_user_data(user_data)

@pytest.mark.asyncio
async def test_create_loan_entry_user_not_found(
    test_service,
    mock_repo,
    test_phone,
    test_loan_entry
    ):
    mock_repo.get_user_by_phone.return_value = None
    user_data = UserDataRequest(
        phone=test_phone,
        loan_entry=test_loan_entry
    )

    with pytest.raises(
        DataNotFoundError,
        match=f'Пользователь с номером {test_phone} не найден'
    ):
        await test_service.create_or_update_user_data(user_data)

@pytest.mark.asyncio
async def test_create_loan_entry_conflict(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_loan_entry
    ):

    mock_repo.get_user_by_phone.return_value = test_profile
    mock_repo.get_history_by_phone.return_value = [test_loan_entry]
    mock_repo.create_loan_entry.side_effect = DataConflictError(
        f'Запись с loan_id {test_loan_entry.loan_id} уже существует для пользователя'
        f' с номером телефона {test_phone}'
    )
    user_data = UserDataRequest(
        phone=test_phone,
        profile=test_profile,
        loan_entry=test_loan_entry
    )

    with pytest.raises(
        DataConflictError,
        match=(
            f'Запись с loan_id {test_loan_entry.loan_id} уже существует'
            f' для пользователя с номером телефона {test_phone}'
        )
    ):
        await test_service.create_or_update_user_data(user_data)

@pytest.mark.asyncio
async def test_update_loan_entry_not_found(
    test_service,
    mock_repo,
    test_phone,
    test_profile,
    test_loan_entry_updated
    ):
    mock_repo.get_user_by_phone.return_value = test_profile
    mock_repo.update_loan_entry.side_effect = DataNotFoundError(
        f'Запись с loan_id {test_loan_entry_updated.loan_id} не найдена '
        f'для пользователя с номером телефона {test_phone}'
    )
    user_data = UserDataRequest(
        phone=test_phone,
        profile=test_profile,
        loan_entry=test_loan_entry_updated
    )

    with pytest.raises(
        DataNotFoundError,
        match=(
            f'Запись с loan_id {test_loan_entry_updated.loan_id}'
            f' не найдена для пользователя с номером телефона {test_phone}'
        )
    ):
        await test_service.create_or_update_user_data(user_data)
