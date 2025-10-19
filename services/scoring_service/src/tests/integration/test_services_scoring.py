from fastapi.testclient import TestClient
import pytest

from app.api.v1.schemas.decision import DecisionType
from app.api.v1.schemas.user import EmploymentType
from app.service import app

client = TestClient(app)

def test_pioneer_scoring_accepted(
        test_user,
        products_list,
        expected_product,
        test_repo,
        monkeypatch
        ):
    monkeypatch.setattr('app.api.v1.routers.pioneer_scoring.user_repository', test_repo)

    response = client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user':test_user,
            'products': products_list
            }
        )
    data = response.json()
    except_user = test_repo.get_user_by_id(1).model_dump()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.accepted
    assert data['product'] == expected_product
    assert len(test_repo.data_user) == 1
    assert test_user == except_user

def test_pioneer_scoring_auto_reject(test_user, products_list, test_repo, monkeypatch):
    monkeypatch.setattr('app.api.v1.routers.pioneer_scoring.user_repository', test_repo)
    test_user['age'] = 17

    response = client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user':test_user,
            'products': products_list
            }
        )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None
    assert len(test_repo.data_user) == 0

def test_pioneer_scoring_reject(test_user, products_list, test_repo, monkeypatch):
    monkeypatch.setattr('app.api.v1.routers.pioneer_scoring.user_repository', test_repo)
    test_user['age'] = 18
    test_user['monthly_income'] = 10_000
    test_user['employment_type'] = 'freelance'
    test_user['has_property'] = False
    response = client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user':test_user,
            'products': products_list
            }
        )
    data = response.json()

    assert response.status_code == 200
    assert data['decision'] == DecisionType.rejected
    assert data['product'] is None
    assert len(test_repo.data_user) == 0

@pytest.mark.parametrize(
    ('phone', 'age', 'monthly_income', 'employment_type', 'has_property'),
    [
        ('89123456789', 18, 50_000, EmploymentType.full_time, True),
        ('79123456789', 'восемнадцать', 50_000, EmploymentType.full_time, True),
        ('79123456789', 25, 'пятьдесят тысяч', EmploymentType.full_time, True),
        ('79123456789', 26, 50_000, True, True),
        ('79123456789', 27, 50_000, EmploymentType.full_time, None),
    ]
)
def test_get_422_code(phone, age, monthly_income, employment_type, has_property, products_list):
    user = {
        'phone': phone,
        'age': age,
        'monthly_income': monthly_income,
        'employment_type': employment_type,
        'has_property': has_property
    }

    response = client.post(
        '/api/v1/scoring/pioneer',
        json={
            'user': user,
            'products': products_list
        }
    )

    assert response.status_code == 422
