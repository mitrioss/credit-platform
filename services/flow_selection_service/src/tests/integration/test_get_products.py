import pytest
from common.types.enums import FlowType
from fastapi.testclient import TestClient

from app.service import app

client = TestClient(app)

def test_pioneer_get_flow(test_client, pioneer_expected_products):
    phone = '79123456789'

    response = test_client.post('/api/v1/products/', json={'phone': phone})
    data = response.json()

    assert response.status_code == 200
    assert data['flow_type'] == FlowType.pioneer
    assert data['available_products'] == pioneer_expected_products

def test_repeater_get_flow(test_client, test_repo, repeater_expected_products):
    phone = '79123456789'
    test_repo.add_user(phone)


    response = test_client.post('/api/v1/products/', json={'phone': phone})
    data = response.json()

    assert response.status_code == 200
    assert data['flow_type'] == FlowType.repeater
    assert data['available_products'] == repeater_expected_products

@pytest.mark.parametrize('phone', [
    '',
    '19123456789',
    '9123456789',
    '791234567890',
    '7qwertyuiop'
])
def test_invalid_phones(phone):
    response = client.post('/api/v1/products/', json={'phone': phone})

    assert response.status_code == 422
