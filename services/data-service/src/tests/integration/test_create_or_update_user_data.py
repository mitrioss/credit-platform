import pytest
from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile


async def test_create_profile_and_loan_entry(
    async_test_client,
    real_data_repository,
    test_phone,
    test_profile,
    test_loan_entry
):
    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'profile': test_profile.model_dump(),
            'loan_entry': test_loan_entry.model_dump(mode='json')
        }
    )
    stored_profile_orm = await real_data_repository.get_user_by_phone(test_phone)
    stored_loan_entries_orm = await real_data_repository.get_history_by_phone(
        test_phone
    )
    stored_profile = Profile.model_validate(stored_profile_orm, from_attributes=True)
    stored_loan_entries = [
        LoanEntry.model_validate(entry, from_attributes=True)
        for entry in stored_loan_entries_orm
    ]

    assert response.status_code == 201
    assert stored_profile == test_profile
    assert stored_loan_entries == [test_loan_entry]


async def test_update_profile_and_loan_entry(
    async_test_client,
    real_data_repository,
    test_phone,
    test_profile,
    test_profile_updated,
    test_loan_entry,
    test_loan_entry_updated
):
    await real_data_repository.create_user(test_phone, test_profile)
    await real_data_repository.create_loan_entry(test_phone, test_loan_entry)

    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'profile': test_profile_updated.model_dump(),
            'loan_entry': test_loan_entry_updated.model_dump(mode='json')
        }
    )
    stored_profile_orm = await real_data_repository.get_user_by_phone(test_phone)
    stored_loan_entries_orm = await real_data_repository.get_history_by_phone(
        test_phone
    )
    stored_profile = Profile.model_validate(stored_profile_orm, from_attributes=True)
    stored_loan_entries = [
        LoanEntry.model_validate(entry, from_attributes=True)
        for entry in stored_loan_entries_orm
    ]

    assert response.status_code == 200
    assert stored_profile == test_profile_updated
    assert stored_loan_entries[0].loan_id == test_loan_entry_updated.loan_id
    assert stored_loan_entries[0].status == test_loan_entry_updated.status
    assert stored_loan_entries[0].close_date == test_loan_entry_updated.close_date


async def test_create_profile_success(
    async_test_client,
    real_data_repository,
    test_phone, test_profile
):
    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'profile': test_profile.model_dump()
        }
    )
    stored_profile_orm = await real_data_repository.get_user_by_phone(test_phone)
    stored_profile = Profile.model_validate(stored_profile_orm, from_attributes=True)

    assert response.status_code == 201
    assert stored_profile == test_profile


async def test_update_profile_success(
    async_test_client,
    real_data_repository,
    test_phone,
    test_profile,
    test_profile_updated
):
    await real_data_repository.create_user(test_phone, test_profile)

    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'profile': test_profile_updated.model_dump()
        }
    )
    stored_profile_orm = await real_data_repository.get_user_by_phone(test_phone)
    stored_profile = Profile.model_validate(stored_profile_orm, from_attributes=True)

    assert response.status_code == 200
    assert stored_profile == test_profile_updated


async def test_create_loan_entry_success(
    async_test_client,
    real_data_repository,
    test_phone,
    test_profile,
    test_loan_entry
):
    await real_data_repository.create_user(test_phone, test_profile)

    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'loan_entry': test_loan_entry.model_dump(mode='json')
        }
    )
    stored_loan_entries_orm = await real_data_repository.get_history_by_phone(
        test_phone
    )
    stored_loan_entries = [
        LoanEntry.model_validate(entry, from_attributes=True)
        for entry in stored_loan_entries_orm
    ]

    assert response.status_code == 200
    assert stored_loan_entries == [test_loan_entry]


async def test_update_loan_entry_success(
    async_test_client,
    real_data_repository,
    test_phone,
    test_profile,
    test_loan_entry,
    test_loan_entry_updated
):
    await real_data_repository.create_user(test_phone, test_profile)
    await real_data_repository.create_loan_entry(test_phone, test_loan_entry)

    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'loan_entry': test_loan_entry_updated.model_dump(mode='json')
        }
    )
    stored_loan_entries_orm = await real_data_repository.get_history_by_phone(
        test_phone
    )
    stored_loan_entries = [
        LoanEntry.model_validate(entry, from_attributes=True)
        for entry in stored_loan_entries_orm
    ]

    assert response.status_code == 200
    assert stored_loan_entries[0].loan_id == test_loan_entry_updated.loan_id
    assert stored_loan_entries[0].status == test_loan_entry_updated.status
    assert stored_loan_entries[0].close_date == test_loan_entry_updated.close_date


async def test_create_or_update_user_data_user_no_data(
    async_test_client,
    test_phone,
    ):
    response = await async_test_client.put(
        '/api/v1/user-data',
        json={'phone': test_phone}
    )

    assert response.status_code == 422


async def test_create_loan_entry_user_not_found(
    async_test_client,
    test_phone,
    test_loan_entry
    ):
    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'loan_entry': test_loan_entry.model_dump(mode='json')
        }
    )

    assert response.status_code == 404


async def test_update_loan_entry_user_not_found(
    async_test_client,
    test_phone,
    test_loan_entry_updated
    ):

    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'loan_entry': test_loan_entry_updated.model_dump(mode='json')
        }
    )

    assert response.status_code == 404


async def test_update_loan_entry_not_found(
    async_test_client,
    real_data_repository,
    test_phone,
    test_profile,
    test_loan_entry_updated
):
    await real_data_repository.create_user(test_phone, test_profile)

    response = await async_test_client.put(
        '/api/v1/user-data',
        json={
            'phone': test_phone,
            'loan_entry': test_loan_entry_updated.model_dump(mode='json')
        }
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    'invalid_phone',
    [
    pytest.param('', id='empty_string'),
    pytest.param('19123456789', id='invalid_country_code'),
    pytest.param('712345678', id='too_short'),
    pytest.param('791234567890', id='too_long'),
    pytest.param('7abcdefghij', id='letters_in_phone')
    ]
)
async def test_get_user_data_validation_error(async_test_client, invalid_phone):
    response = await async_test_client.put(
        '/api/v1/user-data',
        json={'phone': invalid_phone}
    )

    assert response.status_code == 422
