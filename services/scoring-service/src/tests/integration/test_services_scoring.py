import pytest

from app.api.v1.schemas.decision import DecisionType
from app.api.v1.schemas.user import EmploymentType


def test_pioneer_scoring_accepted(
    test_client,
    test_user,
    products_list,
    expected_product,
    test_repo
):
    response = test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data':test_user,
            'products': products_list
            }
        )
    data = response.json()
    user = test_repo.get_user_by_id(1)
    loan_record = test_repo.get_user_loan_records_by_phone(user.phone)

    assert response.status_code == 200
    assert data['decision'] == DecisionType.accepted
    assert data['product'] == expected_product
    assert user.phone == test_user['phone']
    assert loan_record[0].product_name == expected_product['name']

def test_pioneer_scoring_auto_reject(test_client, test_user, products_list):
    test_user['age'] = 17

    response = test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data':test_user,
            'products': products_list
            }
        )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None

def test_pioneer_scoring_reject(test_client, test_user, products_list ):
    test_user['age'] = 18
    test_user['monthly_income'] = 10_000
    test_user['employment_type'] = 'freelance'
    test_user['has_property'] = False

    response = test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data':test_user,
            'products': products_list
            }
        )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None

def test_repeater_scoring_accepted(
    test_client,
    test_user_schema,
    products_list,
    expected_product_for_repeater,
    test_repo
):
    test_repo.add_user(test_user_schema)
    phone = test_user_schema.phone

    response = test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone':phone,
            'products': products_list
            }
        )
    data = response.json()
    loan_record = test_repo.get_user_loan_records_by_phone(phone)

    assert response.status_code == 200
    assert data['decision'] == DecisionType.accepted
    assert data['product'] == expected_product_for_repeater
    assert loan_record[0].product_name == expected_product_for_repeater['name']




def test_repeater_scoring_auto_reject(
    test_client,
    test_repo,
    test_user_schema,
    products_list
):
    test_user_schema.age = 17
    test_repo.add_user(test_user_schema)
    phone = test_user_schema.phone

    response = test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone':phone,
            'products': products_list
            }
        )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None

def test_repeater_scoring_reject(
    test_client,
    test_repo,
    test_user_schema,
    products_list
):
    test_user_schema.has_property = False
    test_user_schema.age = 18
    test_user_schema.employment_type = EmploymentType.freelance
    test_repo.add_user(test_user_schema)
    phone = test_user_schema.phone

    response = test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone':phone,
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
        pytest.param('79123456789', 27, 50_000, EmploymentType.full_time, None,  id='has_property_is_none'),
    ]
)
def test_get_422_code(
    test_client,
     phone,
    age,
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

    response = test_client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user_data': user,
            'products': products_list
        }
    )

    assert response.status_code == 422

def test_get_404_code_repeater(test_client, products_list):
    non_existent_phone = '79990009999'

    response = test_client.post(
        '/api/v1/scoring/repeater',
        json={
            'phone': non_existent_phone,
            'products': products_list
        }
    )

    assert response.status_code == 404
    data = response.json()
    assert data['detail'] == 'User not found'
