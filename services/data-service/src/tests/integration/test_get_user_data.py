import pytest


@pytest.mark.asyncio
async def test_get_user_data(
    async_test_client,
    real_data_repository,
    test_phone,
    test_profile
):
    await real_data_repository.create_user(test_phone, test_profile)

    response = await async_test_client.get(f'/api/v1/user-data?phone={test_phone}')
    assert response.status_code == 200

    data = response.json()
    assert data['phone'] == test_phone
    assert data['profile'] == test_profile.model_dump()

@pytest.mark.asyncio
async def test_get_user_data_not_found(async_test_client, test_phone):
    response = await async_test_client.get(f'/api/v1/user-data?phone={test_phone}')
    assert response.status_code == 404
    assert response.json()['detail'] == (
        f'Пользователь с номером {test_phone} не найден'
    )

@pytest.mark.asyncio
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
    response = await async_test_client.get(f'/api/v1/user-data?phone={invalid_phone}')
    assert response.status_code == 422
