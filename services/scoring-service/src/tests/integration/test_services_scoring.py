import pytest
from common.types.enums import EmploymentType

from app.api.v1.schemas.decision import DecisionType


@pytest.mark.asyncio
async def test_pioneer_scoring_accepted(
    async_test_client,
    test_user,
    products_list,
    expected_product
):
    response = await async_test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data': test_user.model_dump(),
            'products': products_list
        }
    )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.accepted
    assert data['product'] == expected_product


@pytest.mark.asyncio
async def test_pioneer_scoring_auto_reject(
    async_test_client,
    test_user,
    products_list
):
    test_user.age = 17

    response = await async_test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data': test_user.model_dump(),
            'products': products_list
        }
    )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None


@pytest.mark.asyncio
async def test_pioneer_scoring_reject(async_test_client, test_user, products_list):
    test_user.age = 18
    test_user.monthly_income = 10_000
    test_user.employment_type = EmploymentType.freelance
    test_user.has_property = False

    response = await async_test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data': test_user.model_dump(),
            'products': products_list
        }
    )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None


@pytest.mark.asyncio
async def test_repeater_scoring_accepted(
    async_test_client,
    test_user,
    products_list,
    expected_product_for_repeater,
    mock_data_service_repo
):
    mock_data_service_repo.get_user_data.return_value = (test_user, [])

    response = await async_test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone': test_user.phone,
            'products': products_list
        }
    )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.accepted
    assert data['product'] == expected_product_for_repeater


@pytest.mark.asyncio
async def test_repeater_scoring_auto_reject(
    async_test_client,
    test_user,
    products_list,
    mock_data_service_repo
):
    test_user.age = 17
    mock_data_service_repo.get_user_data.return_value = (test_user, [])

    response = await async_test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone': test_user.phone,
            'products': products_list
        }
    )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None


@pytest.mark.asyncio
async def test_repeater_scoring_reject(
    async_test_client,
    test_user,
    products_list,
    mock_data_service_repo
):
    test_user.has_property = False
    test_user.age = 18
    test_user.employment_type = EmploymentType.freelance
    mock_data_service_repo.get_user_data.return_value = (test_user, [])

    response = await async_test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone': test_user.phone,
            'products': products_list
        }
    )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None


@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property'),
    [
        pytest.param('89123456789', 18, 50_000, EmploymentType.full_time, True, id='invalid_phone_prefix'),
        pytest.param('79123456789', 'восемнадцать', 50_000, EmploymentType.full_time, True, id='age_not_int'),
        pytest.param('79123456789', 25, 'пятьдесят тысяч', EmploymentType.full_time, True, id='income_not_numeric'),
        pytest.param('79123456789', 26, 50_000, True, True, id='employment_type_not_enum'),
        pytest.param('79123456789', 27, 50_000, EmploymentType.full_time, None, id='has_property_is_none'),
    ]
)
@pytest.mark.asyncio
async def test_get_422_code(
    async_test_client,
    phone, age,
    monthly_income,
    employment_type,
    has_property,
    products_list
):
    user = {
        'phone': phone,
        'age': age,
        'monthly_income': monthly_income,
        'employment_type': employment_type,
        'has_property': has_property
    }

    response = await async_test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data': user,
            'products': products_list
        }
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_404_code_repeater(
    async_test_client,
    products_list,
    mock_data_service_repo
):
    mock_data_service_repo.get_user_data.return_value = None

    response = await async_test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone': '79990009999',
            'products': products_list
        }
    )

    assert response.status_code == 404
    data = response.json()
    assert data['detail'] == 'Пользователь не найден'
