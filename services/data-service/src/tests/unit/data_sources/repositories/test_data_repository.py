import pytest

from app.services.exceptions import DataConflictError, DataNotFoundError


@pytest.mark.asyncio
async def test_create_and_get_user_success(test_repo, test_phone, test_profile):
    await test_repo.create_user(test_phone, test_profile)
    profile = await test_repo.get_user_by_phone(test_phone)

    assert test_phone == test_repo.data_user[1][0]
    assert test_profile == profile

@pytest.mark.asyncio
async def test_create_user_conflict(test_repo, test_phone, test_profile):
    await test_repo.create_user(test_phone, test_profile)

    with pytest.raises(
        DataConflictError,
        match=(f'Пользователь с номером телефона {test_phone}'f' уже существует')
    ):
        await test_repo.create_user(test_phone, test_profile)

@pytest.mark.asyncio
async def test_create_and_get_loan_entry_success(
    test_repo,
    test_phone,
    test_profile,
    test_loan_entry
    ):
    await test_repo.create_user(test_phone, test_profile)
    await test_repo.create_loan_entry(test_phone, test_loan_entry)
    history = await test_repo.get_history_by_phone(test_phone)

    assert history[0] == test_loan_entry

@pytest.mark.asyncio
async def test_create_loan_entry_conflict(
    test_repo,
    test_phone,
    test_profile,
    test_loan_entry
    ):
    await test_repo.create_user(test_phone, test_profile)
    await test_repo.create_loan_entry(test_phone, test_loan_entry)

    with pytest.raises(
        DataConflictError,
        match=(
            f'Запись с loan_id {test_loan_entry.loan_id} уже существует'
            f' для пользователя с номером телефона {test_phone}')
        ):
        await test_repo.create_loan_entry(test_phone, test_loan_entry)

@pytest.mark.asyncio
async def test_create_loan_entry_user_not_found(
    test_repo,
    test_phone,
    test_loan_entry
    ):
    with pytest.raises(
        DataNotFoundError,
        match=f'Пользователь с номером телефона {test_phone} не найден'):
        await test_repo.create_loan_entry(test_phone, test_loan_entry)

@pytest.mark.asyncio
async def test_update_loan_entry_success(
    test_repo,
    test_phone,
    test_profile,
    test_loan_entry,
    test_loan_entry_updated
    ):
    await test_repo.create_user(test_phone, test_profile)
    await test_repo.create_loan_entry(test_phone, test_loan_entry)

    await test_repo.update_loan_entry(test_phone, test_loan_entry_updated)
    history = await test_repo.get_history_by_phone(test_phone)
    test_status = test_loan_entry_updated.status
    test_close_date = test_loan_entry_updated.close_date

    assert history[0].status == test_status
    assert history[0].close_date == test_close_date

@pytest.mark.asyncio
async def test_update_loan_entry_not_found(
    test_repo,
    test_phone,
    test_profile,
    test_loan_entry_updated
    ):
    await test_repo.create_user(test_phone, test_profile)

    with pytest.raises(
        DataNotFoundError,
        match=(
            f'Запись с loan_id {test_loan_entry_updated.loan_id}'
            f' не найдена для пользователя с номером телефона {test_phone}')
    ):
        await test_repo.update_loan_entry(test_phone, test_loan_entry_updated)

@pytest.mark.asyncio
async def test_update_loan_entry_user_not_found(
    test_repo,
    test_phone,
    test_loan_entry_updated
    ):
    with pytest.raises(
        DataNotFoundError,
        match=f'Пользователь с номером телефона {test_phone} не найден'
    ):
        await test_repo.update_loan_entry(test_phone, test_loan_entry_updated)
